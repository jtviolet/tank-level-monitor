"""Small grid maze router (A*, 2 layers, 45-degree moves) driving pcbnew. Own code; no external tools."""
import pcbnew, sys, heapq, math, time
import numpy as np
from scipy import ndimage
sys.path.insert(0,'/home/claude/tools')
import design as D
G=0.1                                   # grid mm
W=int(round(D.BW/G))+1; H=int(round(D.BH/G))+1
CL=0.2; MARGIN=0.1
VIA_D,VIA_DR=0.6,0.3
mmf=pcbnew.ToMM
def gx(x): return int(round(x/G))
class Router:
    def __init__(s,board,widths,default_w=0.2):
        s.b=board; s.widths=widths; s.dw=default_w
        s.netid={}; s.owner=np.zeros((2,H,W),np.int32)   # 0 free, -1 obstacle, n net copper
        s.nosmdvia=np.zeros((H,W),bool)
        s.pads={}      # net -> list of (x,y,layers)
        yy,xx=np.mgrid[0:H,0:W]; s.yy=yy; s.xx=xx
        s._load()
    def nid(s,name):
        if name not in s.netid: s.netid[name]=len(s.netid)+1
        return s.netid[name]
    def stamp_rect(s,l,x0,y0,x1,y1,v):
        a,b_=max(0,int(math.ceil(x0/G-1e-6))),min(W-1,int(math.floor(x1/G+1e-6)))
        c,d=max(0,int(math.ceil(y0/G-1e-6))),min(H-1,int(math.floor(y1/G+1e-6)))
        if a>b_ or c>d: return
        reg=s.owner[l,c:d+1,a:b_+1]
        reg[(reg!=0)&(reg!=v)]=-1; reg[reg==0]=v
    def stamp_disk(s,l,x,y,r,v):
        a,b_=max(0,gx(x-r)-1),min(W-1,gx(x+r)+1); c,d=max(0,gx(y-r)-1),min(H-1,gx(y+r)+1)
        m=((s.xx[c:d+1,a:b_+1]*G-x)**2+(s.yy[c:d+1,a:b_+1]*G-y)**2)<=r*r+1e-9
        reg=s.owner[l,c:d+1,a:b_+1]
        reg[m&(reg!=0)&(reg!=v)]=-1; reg[m&(reg==0)]=v
    def _load(s):
        b=s.b
        # board edge band + outside
        e=0.2
        s.owner[:,:,:gx(e)+1]=-1; s.owner[:,:,W-gx(e)-1:]=-1; s.owner[:,:gx(e)+1,:]=-1; s.owner[:,H-gx(e)-1:,:]=-1
        # rounded corners (r=2): block outside the arc with margin
        r=2.0
        for cx,cy in [(r,r),(D.BW-r,r),(r,D.BH-r),(D.BW-r,D.BH-r)]:
            X=s.xx*G; Y=s.yy*G
            inq=((X<r)|(X>D.BW-r))&((Y<r)|(Y>D.BH-r))
            m=inq&(((X-cx)**2+(Y-cy)**2)>(r-e)**2)&(abs(X-cx)<=r+1)&(abs(Y-cy)<=r+1)
            s.owner[:,m]=-1
        for fp in b.GetFootprints():
            for pad in fp.Pads():
                bb=pad.GetBoundingBox(); x0=mmf(bb.GetLeft())-D.OX; x1=mmf(bb.GetRight())-D.OX; y0=mmf(bb.GetTop())-D.OY; y1=mmf(bb.GetBottom())-D.OY
                px=mmf(pad.GetPosition().x)-D.OX; py=mmf(pad.GetPosition().y)-D.OY
                if pad.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH:
                    rr=mmf(max(pad.GetDrillSize().x,pad.GetDrillSize().y))/2+0.1
                    for l in (0,1): s.stamp_disk(l,px,py,rr,-1)
                    continue
                net=pad.GetNetname()
                v=s.nid(net) if net else -1
                layers=[l for l,L in ((0,pcbnew.F_Cu),(1,pcbnew.B_Cu)) if pad.IsOnLayer(L)]
                for l in layers: s.stamp_rect(l,x0,y0,x1,y1,v)
                if len(layers)==1:   # SMD pad: no vias in pad
                    a,b_=max(0,gx(x0)-1),min(W-1,gx(x1)+1); c,d=max(0,gx(y0)-1),min(H-1,gx(y1)+1)
                    s.nosmdvia[c:d+1,a:b_+1]=True
                if net: s.pads.setdefault(net,[]).append((px,py,layers,fp.GetReference(),pad.GetNumber()))
        for z in b.Zones():
            if z.GetIsRuleArea():
                bb=z.GetBoundingBox(); x0=mmf(bb.GetLeft())-D.OX; x1=mmf(bb.GetRight())-D.OX; y0=mmf(bb.GetTop())-D.OY; y1=mmf(bb.GetBottom())-D.OY
                for l in (0,1): s.owner[l,max(0,gx(y0)):gx(y1-CL)+1,max(0,gx(x0+CL)):gx(x1-CL)+1]=-1
        for fp in b.GetFootprints():       # footprint-embedded keepouts
            for z in fp.Zones():
                bb=z.GetBoundingBox(); x0=mmf(bb.GetLeft())-D.OX; x1=mmf(bb.GetRight())-D.OX; y0=mmf(bb.GetTop())-D.OY; y1=mmf(bb.GetBottom())-D.OY
                for l in (0,1): s.owner[l,max(0,gx(y0)):gx(y1-CL)+1,max(0,gx(x0+CL)):gx(x1-CL)+1]=-1
    def preroute(s,name,w,layer,pts,via_at=()):
        v=s.nid(name); segs=[]
        for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
            n=max(1,int(math.hypot(x2-x1,y2-y1)/0.05))
            for i in range(n+1): s.stamp_disk(layer,x1+(x2-x1)*i/n,y1+(y2-y1)*i/n,w/2,v)
            segs.append((layer,x1,y1,x2,y2,w))
        for (x,y) in via_at:
            for l in (0,1): s.stamp_disk(l,x,y,VIA_D/2,v)
        s.emit(name,w,segs,list(via_at))
    def blocked(s,v,r):
        out=[]
        for l in (0,1):
            foreign=(s.owner[l]!=0)&(s.owner[l]!=v)
            dist=ndimage.distance_transform_edt(~foreign)*G
            out.append(dist<r-1e-6)
        return out
    def route_net(s,name,layer_cost=(1.0,1.25),via_cost=25.0,order=None,maxexp=600000):
        v=s.nid(name); w=s.widths.get(name,s.dw); pads=s.pads[name]
        # de-duplicate pads sharing a position
        tree=np.zeros((2,H,W),bool); segs=[]; vias=[]; fails=[]
        def mark_pad(p):
            for l in p[2]: tree[l,gx(p[1]),gx(p[0])]=True
        todo=list(pads)
        # start with pad nearest to centroid of net (or given)
        first=todo.pop(0); mark_pad(first); connected=[first]
        while todo:
            # nearest unconnected pad to connected set
            best=min(todo,key=lambda p:min((p[0]-q[0])**2+(p[1]-q[1])**2 for q in connected))
            todo.remove(best)
            if tree[best[2][0],gx(best[1]),gx(best[0])]:
                connected.append(best); continue
            wu=w
            path=s.astar(v,w,best,tree,layer_cost,via_cost,maxexp)
            if path is None and w>0.2:
                wu=0.2; path=s.astar(v,wu,best,tree,layer_cost,via_cost,maxexp)
            if path is None:
                fails.append(best); continue
            # commit
            pts=[(l,x*G,y*G) for l,y,x in path]
            pts=[(pts[0][0],best[0],best[1])]+pts
            for (l,y,x) in path:
                tree[l,y,x]=True
            run=[pts[0]]
            for a,b_ in zip(pts,pts[1:]):
                if a[0]!=b_[0]:
                    vias.append((a[1],a[2])); 
                    for l in (0,1): s.stamp_disk(l,a[1],a[2],VIA_D/2,v); tree[l,gx(a[2]),gx(a[1])]=True
                else:
                    segs.append((a[0],a[1],a[2],b_[1],b_[2],wu))
            for (l,y,x) in path: s.stamp_disk(l,x*G,y*G,wu/2,v)
            mark_pad(best); connected.append(best)
        s.emit(name,w,segs,vias)
        return fails
    def astar(s,v,w,src,tree,layer_cost,via_cost,maxexp):
        blk=s.blocked(v,CL+w/2+MARGIN)
        vb=s.blocked(v,CL+VIA_D/2+MARGIN)
        viaok=~(vb[0]|vb[1]|s.nosmdvia)
        tdist=np.minimum(ndimage.distance_transform_edt(~tree[0]),ndimage.distance_transform_edt(~tree[1]))
        # own-pad cells are always allowed for own net (blocked computed against foreign only)
        g=np.full((2,H,W),np.inf,np.float32); par={}
        sx,sy=gx(src[0]),gx(src[1]); pq=[]
        for l in src[2]:
            g[l,sy,sx]=0; heapq.heappush(pq,(float(tdist[sy,sx]),0.0,l,sy,sx,-1))
        MOV=[(1,0,1.0),(-1,0,1.0),(0,1,1.0),(0,-1,1.0),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)]
        n=0; b0,b1=blk; lc=layer_cost
        while pq:
            f,gc,l,y,x,d=heapq.heappop(pq)
            if gc>g[l,y,x]+1e-4: continue
            if tree[l,y,x]:
                path=[(l,y,x)]; k=(l,y,x)
                while k in par: k=par[k]; path.append(k)
                path.reverse(); return s.simplify(path)
            n+=1
            if n>maxexp: return None
            bl=b0 if l==0 else b1
            for i,(dx,dy,c) in enumerate(MOV):
                X=x+dx; Y=y+dy
                if X<0 or Y<0 or X>=W or Y>=H or bl[Y,X]: continue
                if i>=4 and (bl[y,X] or bl[Y,x]): continue
                ng=gc+c*lc[l]+(0.0 if (d==i or d==-1) else 0.7)
                if ng<g[l,Y,X]-1e-4:
                    g[l,Y,X]=ng; par[(l,Y,X)]=(l,y,x); heapq.heappush(pq,(ng+float(tdist[Y,X]),ng,l,Y,X,i))
            if viaok[y,x]:
                l2=1-l; ng=gc+via_cost
                if ng<g[l2,y,x]-1e-4:
                    g[l2,y,x]=ng; par[(l2,y,x)]=(l,y,x); heapq.heappush(pq,(ng+float(tdist[y,x]),ng,l2,y,x,-1))
        return None
    def simplify(s,path): return path
    def emit(s,name,w,segs,vias):
        b=s.b; net=b.FindNet(name)
        # merge collinear consecutive unit segments
        merged=[]
        for sg in segs:
            if merged:
                m=merged[-1]
                if m[0]==sg[0] and m[5]==sg[5] and abs(m[3]-sg[1])<1e-6 and abs(m[4]-sg[2])<1e-6:
                    d1=(m[3]-m[1],m[4]-m[2]); d2=(sg[3]-sg[1],sg[4]-sg[2])
                    n1=math.hypot(*d1); n2=math.hypot(*d2)
                    if n1>1e-6 and n2>1e-6 and abs(d1[0]/n1-d2[0]/n2)<1e-3 and abs(d1[1]/n1-d2[1]/n2)<1e-3:
                        merged[-1]=(m[0],m[1],m[2],sg[3],sg[4],m[5]); continue
            merged.append(sg)
        for l,x1,y1,x2,y2,w in merged:
            if abs(x1-x2)<1e-6 and abs(y1-y2)<1e-6: continue
            t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(D.OX+x1),pcbnew.FromMM(D.OY+y1))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(D.OX+x2),pcbnew.FromMM(D.OY+y2)))
            t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(pcbnew.F_Cu if l==0 else pcbnew.B_Cu); t.SetNet(net); b.Add(t)
        for x,y in vias:
            vi=pcbnew.PCB_VIA(b); vi.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(D.OX+x),pcbnew.FromMM(D.OY+y))); vi.SetViaType(pcbnew.VIATYPE_THROUGH)
            vi.SetWidth(pcbnew.FromMM(VIA_D)); vi.SetDrill(pcbnew.FromMM(VIA_DR)); vi.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); vi.SetNet(net); b.Add(vi)
