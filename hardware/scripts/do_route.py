import pcbnew, sys, time
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw
sys.path.insert(0,'/home/claude/tools')
import design as D, gen_pcb
import router as R
from router import Router, G, W, H, gx
PROJ='/home/claude/proj/'
mmf=pcbnew.ToMM
def add_zones(b):
    net=b.FindNet('GND'); zs=[]
    for layer in (pcbnew.F_Cu,pcbnew.B_Cu):
        z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(net); z.SetZoneName('GND_'+('F' if layer==pcbnew.F_Cu else 'B'))
        o=z.Outline(); o.NewOutline()
        for x,y in [(0,0),(D.BW,0),(D.BW,D.BH),(0,D.BH)]: o.Append(pcbnew.FromMM(D.OX+x),pcbnew.FromMM(D.OY+y))
        z.SetLocalClearance(pcbnew.FromMM(0.3)); z.SetMinThickness(pcbnew.FromMM(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
        z.SetThermalReliefGap(pcbnew.FromMM(0.3)); z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.5))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        b.Add(z); zs.append(z)
    return zs
def fill(b):
    f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
def raster_fill(b):
    out=np.zeros((2,H,W),bool)
    for z in b.Zones():
        if z.GetIsRuleArea(): continue
        l=0 if z.GetLayer()==pcbnew.F_Cu else 1
        ps=z.GetFilledPolysList(z.GetLayer())
        img=Image.new('1',(W,H),0); dr=ImageDraw.Draw(img)
        for i in range(ps.OutlineCount()):
            oc=ps.Outline(i)
            pts=[((mmf(oc.CPoint(j).x)-D.OX)/G,(mmf(oc.CPoint(j).y)-D.OY)/G) for j in range(oc.PointCount())]
            if len(pts)>=3: dr.polygon(pts,fill=1)
            for h in range(ps.HoleCount(i)):
                hc=ps.Hole(i,h)
                hp=[((mmf(hc.CPoint(j).x)-D.OX)/G,(mmf(hc.CPoint(j).y)-D.OY)/G) for j in range(hc.PointCount())]
                if len(hp)>=3: dr.polygon(hp,fill=0)
        out[l]|=np.array(img,dtype=bool)
    return out
def gnd_tree(r,gid,fillmask):
    """cells of GND copper connected to the main (largest bottom) GND region"""
    gm=np.stack([(r.owner[l]==gid)|fillmask[l] for l in (0,1)])
    st=np.ones((3,3),int)
    lab=[ndimage.label(gm[l],structure=st)[0] for l in (0,1)]
    # links between layers: THT GND pads and GND vias
    links=[(gx(p[0]),gx(p[1])) for p in r.pads['GND'] if len(p[2])==2]
    for t in r.b.GetTracks():
        if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND':
            links.append((gx(mmf(t.GetPosition().x)-D.OX),gx(mmf(t.GetPosition().y)-D.OY)))
    sizes=np.bincount(lab[1].ravel()); sizes[0]=0
    main={(1,int(sizes.argmax()))}
    changed=True
    while changed:
        changed=False
        for x,y in links:
            a=(0,int(lab[0][y,x])); c=(1,int(lab[1][y,x]))
            if a[1]==0 or c[1]==0: continue
            if (a in main)!=(c in main): main|={a,c}; changed=True
    tree=np.zeros((2,H,W),bool)
    for l,i in main: tree[l]|=(lab[l]==i)
    return tree,lab,main
if __name__=='__main__':
    gen_pcb.write_pro(); gen_pcb.build('/tmp/placed.kicad_pcb')
    WID={n:0.4 for n in D.POWER_NETS}
    for n in ['+24V','VIN_RAW','VIN_F','SW','+5V_BUCK']: WID[n]=0.5
    ORDER=['USB_DP','USB_DN','SW','BST','BUCK_EN','VIN_RAW','VIN_F','+5V_BUCK','SDA','SCL','AIN0','SENS_IN','EN','BOOT','IO8','CC1','CC2','LED1_A','LED2_A','LED3_A','STATUS_LED','VBUS','VSYS','+24V','+24V_SENS','+3V3']
    t0=time.time()
    for attempt in range(8):
        b=pcbnew.LoadBoard('/tmp/placed.kicad_pcb')
        r=Router(b,WID)
        assert set(ORDER)|{'GND'}==set(r.pads), set(r.pads)^set(ORDER)
        for n,w,l,pts,vias in D.PREROUTE: r.preroute(n,w,l,pts,vias)
        blk=np.zeros((H,W),bool)
        for x0,y0,x1,y1 in D.TOP_BLOCK: blk[gx(y0):gx(y1)+1,gx(x0):gx(x1)+1]=True
        blk&=(r.owner[0]==0); r.owner[0][blk]=-1
        failed=[]
        for n in ORDER:
            f=r.route_net(n,layer_cost=(1.0,1.5),via_cost=30.0)
            if f: failed.append(n); print('  attempt',attempt,'FAIL',n,[(x[3],x[4]) for x in f])
        if not failed: break
        ORDER=failed+[n for n in ORDER if n not in failed]     # rip-up: route the failed nets first next time
    nf=len(failed)
    print('signals routed %.0fs, attempts %d, fails %d'%(time.time()-t0,attempt+1,nf))
    print('route order:',' '.join(ORDER))
    r.owner[0][blk]=0
    # ---- ground: pour both layers, then stitch any GND pad the pours do not reach
    add_zones(b); fill(b)
    gid=r.nid('GND')
    for rnd in range(4):
        fm=raster_fill(b)
        tree,lab,main=gnd_tree(r,gid,fm)
        segs=[];vias=[];todo=[]
        for p in r.pads['GND']:
            if not any(tree[l,gx(p[1]),gx(p[0])] for l in p[2]): todo.append(p)
        print('round',rnd,'GND pads not on main pour:',len(todo))
        if not todo: break
        # temporarily treat fill as GND copper for clearance purposes
        saved=r.owner.copy()
        for l in (0,1): r.owner[l][fm[l]&(r.owner[l]==0)]=gid
        v=gid
        for p in todo:
            if any(tree[l,gx(p[1]),gx(p[0])] for l in p[2]): continue
            path=None
            for w in (0.4,0.2):
                path=r.astar(v,w,p,tree,(1.0,1.0),8.0,400000)
                if path is not None: break
            if path is None: print('  GND FAIL',p[3],p[4]); continue
            pts=[(path[0][0],p[0],p[1])]+[(l,x*G,y*G) for l,y,x in path]
            for a,c in zip(pts,pts[1:]):
                if a[0]!=c[0]:
                    vias.append((a[1],a[2]))
                    for l in (0,1): r.stamp_disk(l,a[1],a[2],R.VIA_D/2,v); saved_l=None
                else: segs.append((a[0],a[1],a[2],c[1],c[2],w))
            for (l,y,x) in path:
                r.stamp_disk(l,x*G,y*G,w/2,v); tree[l,y,x]=True
            # everything in the pad's own top-layer island is now connected too
            for l in p[2]:
                i=lab[l][gx(p[1]),gx(p[0])]
                if i: tree[l]|=(lab[l]==i)
        # restore owner but keep new tracks/vias
        newcu=(r.owner==gid)&~((saved==gid))
        r.owner=saved
        for l in (0,1):
            keep=newcu[l]&~fm[l]
            r.owner[l][keep&(r.owner[l]==0)]=gid
        r.emit('GND',0.4,segs,vias)
        fill(b)
    # ---- stitching vias on a lattice, in open areas only
    fm=raster_fill(b)
    foreign=[(r.owner[l]!=0)&(r.owner[l]!=gid) for l in (0,1)]
    dist=[ndimage.distance_transform_edt(~foreign[l])*G for l in (0,1)]
    gcu=[(r.owner[l]==gid) for l in (0,1)]
    dg=[ndimage.distance_transform_edt(~gcu[l])*G for l in (0,1)]   # distance to existing GND tracks/pads/vias
    occ=np.zeros((H,W),bool)
    for fp in b.GetFootprints():
        if fp.GetReference().startswith('H'): continue
        bb=fp.GetBoundingBox(False,False)
        x0=mmf(bb.GetLeft())-D.OX-0.3; x1=mmf(bb.GetRight())-D.OX+0.3; y0=mmf(bb.GetTop())-D.OY-0.3; y1=mmf(bb.GetBottom())-D.OY+0.3
        occ[max(0,gx(y0)):min(H,gx(y1)+1),max(0,gx(x0)):min(W,gx(x1)+1)]=True
    sv=[]
    p=D.STITCH_PITCH; y=2.0
    while y<D.BH-1.5:
        x=2.0
        while x<D.BW-1.5:
            iy,ix=gx(y),gx(x)
            if (not occ[iy,ix]) and fm[1][iy,ix] and dist[0][iy,ix]>=0.8 and dist[1][iy,ix]>=0.8 and dg[0][iy,ix]>=0.5 and dg[1][iy,ix]>=0.5 and not (8-0.6<=x<=52+0.6 and y<=5.4+0.6) and all(( (x-a)**2+(y-c)**2)>3.6**2 for a,c in D.HOLES):
                sv.append((x,y))
            x+=p
        y+=p
    r.emit('GND',0.4,[],sv); fill(b)
    print('stitching vias',len(sv))
    print('total %.0fs, tracks %d'%(time.time()-t0,len(b.GetTracks())))
    pcbnew.SaveBoard(PROJ+D.NAME+'.kicad_pcb',b)
