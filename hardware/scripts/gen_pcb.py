import pcbnew, json, os, shutil, sys
sys.path.insert(0,'/home/claude/tools')
import design as D
PROJ='/home/claude/proj/'; F='/usr/share/kicad/footprints/'
mm=pcbnew.FromMM
def V(x,y): return pcbnew.VECTOR2I(mm(D.OX+x),mm(D.OY+y))

def write_pro():
    classes=[{"name":"Default","clearance":0.2,"track_width":0.2,"via_diameter":0.6,"via_drill":0.3,"microvia_diameter":0.3,"microvia_drill":0.1,"diff_pair_width":0.2,"diff_pair_gap":0.25,"diff_pair_via_gap":0.25,"bus_width":12,"wire_width":6,"line_style":0,"pcb_color":"rgba(0, 0, 0, 0.000)","schematic_color":"rgba(0, 0, 0, 0.000)"},
             {"name":"Power","clearance":0.2,"track_width":0.4,"via_diameter":0.7,"via_drill":0.35,"microvia_diameter":0.3,"microvia_drill":0.1,"diff_pair_width":0.2,"diff_pair_gap":0.25,"diff_pair_via_gap":0.25,"bus_width":12,"wire_width":6,"line_style":0,"pcb_color":"rgba(0, 0, 0, 0.000)","schematic_color":"rgba(0, 0, 0, 0.000)"}]
    pro={"board":{"design_settings":{"defaults":{},"rules":{"min_clearance":0.15,"min_track_width":0.15,"min_via_diameter":0.5,"min_through_hole_diameter":0.3,"min_via_annular_width":0.13,"min_hole_clearance":0.25,"min_hole_to_hole":0.5,"min_copper_edge_clearance":0.3,"min_silk_clearance":0.0,"solder_mask_to_copper_clearance":0.0,"min_text_height":0.7,"min_text_thickness":0.08,"use_height_for_length_calcs":True,"min_microvia_diameter":0.2,"min_microvia_drill":0.1,"min_connection":0.0,"min_resolved_spokes":1,"min_hole_to_hole":0.25},
          "rule_severities":{"silk_over_copper":"ignore","silk_overlap":"ignore","silk_edge_clearance":"ignore","lib_footprint_issues":"ignore","lib_footprint_mismatch":"ignore","text_height":"ignore","text_thickness":"ignore"},
          "track_widths":[0.0,0.2,0.4,0.6],"via_dimensions":[{"diameter":0.0,"drill":0.0},{"diameter":0.6,"drill":0.3},{"diameter":0.7,"drill":0.35}]}},
         "meta":{"filename":D.NAME+".kicad_pro","version":1},
         "net_settings":{"classes":classes,"meta":{"version":3},"net_colors":None,
                         "netclass_assignments":None,
                         "netclass_patterns":[{"netclass":"Power","pattern":n} for n in D.POWER_NETS]},
         "pcbnew":{"page_layout_descr_file":""},"schematic":{"legacy_lib_dir":"","legacy_lib_list":[]},"sheets":[],"text_variables":{}}
    json.dump(pro,open(PROJ+D.NAME+'.kicad_pro','w'),indent=2)

def build(out):
    os.makedirs(PROJ+'3dmodels',exist_ok=True)
    shutil.copy('/home/claude/ext/espressif-kicad/3dmodels/espressif.3dshapes/ESP32-H2-MINI-1.STEP',PROJ+'3dmodels/')
    b=pcbnew.BOARD()
    ds=b.GetDesignSettings(); ds.SetCopperLayerCount(2)
    nets={}
    for n in D.nets():
        ni=pcbnew.NETINFO_ITEM(b,n); b.Add(ni); nets[n]=ni
    for p in D.P:
        lib,name=p['fp'].split(':')
        path='/home/claude/ext/espressif-kicad/footprints/Espressif.pretty' if lib=='Espressif' else F+lib+'.pretty'
        fp=pcbnew.FootprintLoad(path,name)
        fp.SetFPID(pcbnew.LIB_ID('tlm' if lib=='Espressif' else lib,name))
        fp.SetReference(p['ref']); fp.SetValue(p['value'])
        x,y,rot=p['pcb']; fp.SetPosition(V(x,y)); fp.SetOrientationDegrees(rot)
        fp.SetPath(pcbnew.KIID_PATH('/'+D.uid('sym',p['ref'])))
        if p['lcsc']: fp.SetProperty('LCSC',p['lcsc'])
        if p['mpn']: fp.SetProperty('MPN',p['mpn'])
        for pad in fp.Pads():
            num=pad.GetNumber()
            key=int(num) if num.isdigit() else num
            net=p['nets'].get(key)
            if net: pad.SetNet(nets[net])
        sub={'ESP32-H2-MINI-1':('${KIPRJMOD}/3dmodels/ESP32-H2-MINI-1.STEP',True),
             'SW_Push_1P1T_XKB_TS-1187A':('${KICAD6_3DMODEL_DIR}/Button_Switch_SMD.3dshapes/SW_SPST_PTS645.wrl',False),
             'USB_C_Receptacle_HRO_TYPE-C-31-M-12':('${KICAD6_3DMODEL_DIR}/Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.wrl',False),
             'Fuse_1812_4532Metric':('${KICAD6_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_1812_4532Metric.wrl',False)}
        if name in sub:
            ms=fp.Models(); old=ms[0] if len(ms)>0 else None
            m=pcbnew.FP_3DMODEL(); m.m_Filename=sub[name][0]
            if old is not None and sub[name][1]: m.m_Offset=old.m_Offset; m.m_Rotation=old.m_Rotation; m.m_Scale=old.m_Scale
            ms.clear(); fp.Add3DModel(m)
        if p['ref'].startswith('H'):
            fp.SetAttributes(fp.GetAttributes()|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        if p['dnp']:
            fp.SetAttributes(fp.GetAttributes()|pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        # keep value text off silk, tidy reference text
        fp.Value().SetVisible(False) if fp.Value().GetLayer() in (pcbnew.F_SilkS,) else None
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.7),mm(0.7))); fp.Reference().SetTextThickness(mm(0.12))
        b.Add(fp)
    # outline with rounded corners
    r=2.0; W,H=D.BW,D.BH
    def seg(x1,y1,x2,y2):
        s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x1,y1)); s.SetEnd(V(x2,y2)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
    def arc(sx,sy,mx,my,ex,ey):
        s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(V(sx,sy),V(mx,my),V(ex,ey)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
    k=r*(1-0.70710678)
    seg(r,0,W-r,0); seg(W,r,W,H-r); seg(W-r,H,r,H); seg(0,H-r,0,r)
    arc(0,r,k,k,r,0); arc(W-r,0,W-k,k,W,r); arc(W,H-r,W-k,H-k,W-r,H); arc(r,H,k,H-k,0,H-r)
    # antenna keep-out strip (no copper of any kind on any layer)
    z=pcbnew.ZONE(b); z.SetIsRuleArea(True); _ls=pcbnew.LSET(); _ls.AddLayer(pcbnew.F_Cu); _ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(_ls); z.SetZoneName('antenna keepout (board)')
    z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    o=z.Outline(); o.NewOutline()
    for x,y in [(8,0),(52,0),(52,5.4),(8,5.4)]: o.Append(mm(D.OX+x),mm(D.OY+y))
    b.Add(z)
    # silkscreen
    for t,x,y,sz,rot in D.SILK:
        if sz<=0: continue
        tx=pcbnew.PCB_TEXT(b); tx.SetText(t); tx.SetPosition(V(x,y)); tx.SetLayer(pcbnew.F_SilkS)
        tx.SetTextSize(pcbnew.VECTOR2I(mm(sz),mm(sz))); tx.SetTextThickness(mm(max(0.12,sz*0.15))); tx.SetTextAngleDegrees(rot); b.Add(tx)
    place_refs(b)
    pcbnew.SaveBoard(out,b)
def place_refs(b):
    tomm=pcbnew.ToMM
    def bbx(bb): return (tomm(bb.GetLeft())-D.OX,tomm(bb.GetTop())-D.OY,tomm(bb.GetRight())-D.OX,tomm(bb.GetBottom())-D.OY)
    def hit(a,c,m=0.0): return not (a[2]+m<=c[0] or c[2]+m<=a[0] or a[3]+m<=c[1] or c[3]+m<=a[1])
    fps=list(b.GetFootprints()); court={}; pads=[]
    for fp in fps:
        xs=[]
        for gi in fp.GraphicalItems():
            if gi.GetLayer()==pcbnew.F_CrtYd: xs.append(bbx(gi.GetBoundingBox()))
        if xs: court[fp.GetReference()]=(min(x[0] for x in xs),min(x[1] for x in xs),max(x[2] for x in xs),max(x[3] for x in xs))
        for p in fp.Pads(): pads.append(bbx(p.GetBoundingBox()))
    obst=[]
    for t,x,y,sz,rot in D.SILK:
        if sz>0: w=len(t)*sz*0.9; obst.append((x-w/2,y-sz*0.75,x+w/2,y+sz*0.75))
    for hx,hy in D.HOLES: obst.append((hx-3.3,hy-3.3,hx+3.3,hy+3.3))
    obst.append((8,0,52,5.4))
    SZ=0.7; hidden=[]
    order=sorted(fps,key=lambda f:-(court.get(f.GetReference(),(0,0,0,0))[2]-court.get(f.GetReference(),(0,0,0,0))[0]))
    for fp in order:
        ref=fp.GetReference(); r=fp.Reference()
        r.SetLayer(pcbnew.F_SilkS); r.SetTextAngleDegrees(-fp.GetOrientationDegrees()); r.SetKeepUpright(True)
        if ref.startswith('H') or ref not in court: r.SetVisible(False); continue
        c=court[ref]; w=len(ref)*SZ*0.9; h=SZ
        cx,cy=(c[0]+c[2])/2,(c[1]+c[3])/2
        cands=[(cx,c[1]-h/2-0.15),(cx,c[3]+h/2+0.15),(c[0]-w/2-0.2,cy),(c[2]+w/2+0.2,cy),
               (c[0]+w/2,c[1]-h/2-0.15),(c[2]-w/2,c[1]-h/2-0.15),(c[0]+w/2,c[3]+h/2+0.15),(c[2]-w/2,c[3]+h/2+0.15)]
        if ref=='U1': cands=[(cx,c[3]+h/2+0.15)]+cands
        done=False
        for x,y in cands:
            box=(x-w/2,y-h/2,x+w/2,y+h/2)
            if box[0]<0.6 or box[1]<0.6 or box[2]>D.BW-0.6 or box[3]>D.BH-0.6: continue
            if any(hit(box,o,0.1) for o in obst): continue
            if any(hit(box,p,0.1) for p in pads): continue
            if any(hit(box,cc,0.0) for k,cc in court.items() if k!=ref): continue
            r.SetPosition(V(x,y)); r.SetVisible(True); obst.append(box); done=True; break
        if not done:
            r.SetVisible(False); hidden.append(ref)
    print('refdes hidden on silk (still on F.Fab):',sorted(hidden))
    # every footprint keeps a small centred reference on F.Fab for the assembly drawing
if __name__=='__main__':
    write_pro(); build(PROJ+D.NAME+'.kicad_pcb'); print('ok')
