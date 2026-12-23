import pcbnew, sys, os, re, csv, subprocess, shutil, glob, zipfile
sys.path.insert(0,'/home/claude/tools')
import design as D
PROJ='/home/claude/proj/'; OUT='/home/claude/out/'; PCB=PROJ+D.NAME+'.kicad_pcb'
env=dict(os.environ,KICAD6_3DMODEL_DIR='/usr/share/kicad/3dmodels',KICAD7_3DMODEL_DIR='/usr/share/kicad/3dmodels')
def run(*a):
    r=subprocess.run(a,capture_output=True,text=True,env=env,cwd=PROJ)
    if r.returncode: print('ERR',a[:4],r.stdout[-300:],r.stderr[-300:])
    return r
for d in ('gerbers',):
    shutil.rmtree(OUT+d,ignore_errors=True); os.makedirs(OUT+d)
# --- gerbers + drill
run('kicad-cli','pcb','export','gerbers','-o',OUT+'gerbers/','-l','F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts','--no-x2','--no-netlist','--subtract-soldermask','--ev',PCB)
run('kicad-cli','pcb','export','drill','-o',OUT+'gerbers/','--format','excellon','--drill-origin','absolute','--excellon-zeros-format','decimal','--excellon-units','mm','--excellon-separate-th','--excellon-oval-format','alternate',PCB)
z=zipfile.ZipFile(OUT+D.NAME+'_gerbers.zip','w',zipfile.ZIP_DEFLATED)
for f in sorted(glob.glob(OUT+'gerbers/*')): z.write(f,os.path.basename(f))
z.close()
print('gerber files:',sorted(os.path.basename(f) for f in glob.glob(OUT+'gerbers/*')))
# --- BOM (JLCPCB format) and detailed BOM
groups={}
for p in D.P:
    if p['ref'].startswith('H') or p['dnp']: continue
    k=(p['lcsc'],p['fp'].split(':')[1])
    if k not in groups: groups[k]=[(p['value'],p['fp'].split(':')[1],p['lcsc'],p['mpn'],p['desc'],p['cls'],p['tht']),[]]
    groups[k][1].append(p['ref'])
def refkey(r): m=re.match(r'([A-Z]+)(\d+)',r); return (m.group(1),int(m.group(2)))
rows=sorted(groups.values(),key=lambda kv:refkey(sorted(kv[1],key=refkey)[0]))
with open(OUT+'BOM.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','LCSC Part #'])
    for (val,fp,lcsc,mpn,desc,cls,tht),refs in rows: w.writerow([mpn if mpn else val,','.join(sorted(refs,key=refkey)),fp,lcsc])
stock={}
try:
    import jlc
    for c,r in jlc.rows: stock[r[0]]=r[9]
except Exception as e: print('stock lookup unavailable',e)
with open(OUT+'BOM_detailed.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Designators','Qty','Value','Manufacturer Part #','Description','KiCad footprint','LCSC Part #','JLCPCB library class','JLCPCB stock (2026-11-27)','Mount','Populate'])
    for (val,fp,lcsc,mpn,desc,cls,tht),refs in rows:
        w.writerow([','.join(sorted(refs,key=refkey)),len(refs),val,mpn,desc,fp,lcsc,cls,stock.get(lcsc,'not in JLCPCB stock list'),'THT' if tht else 'SMD','yes'])
    for p in D.P:
        if p['dnp']: w.writerow([p['ref'],1,p['value'],p['mpn'],p['desc'],p['fp'].split(':')[1],p['lcsc'],p['cls'],stock.get(p['lcsc'],''),'THT','NO (optional)'])
# --- CPL
ROT=[(r'^TSOT-23-6',270),(r'^SOT-23-5',270),(r'^SOT-23$',180),(r'^VSSOP-10_',270),(r'^USB_C_Receptacle_HRO_TYPE-C-31-M-12',180)]
b=pcbnew.LoadBoard(PCB); mm=pcbnew.ToMM
with open(OUT+'CPL.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Designator','Val','Package','Mid X','Mid Y','Rotation','Layer'])
    for fp in sorted(b.GetFootprints(),key=lambda x:refkey(x.GetReference())):
        ref=fp.GetReference(); p=D.BYREF[ref]
        if ref.startswith('H') or p['dnp']: continue
        name=p['fp'].split(':')[1]
        x,y=mm(fp.GetPosition().x),mm(fp.GetPosition().y)
        if p['tht']:
            xs=[mm(q.GetPosition().x) for q in fp.Pads()]; ys=[mm(q.GetPosition().y) for q in fp.Pads()]
            x=(min(xs)+max(xs))/2; y=(min(ys)+max(ys))/2
        rot=fp.GetOrientationDegrees()
        for pat,c in ROT:
            if re.match(pat,name): rot+=c; break
        w.writerow([ref,p['value'],name,'%.4fmm'%x,'%.4fmm'%(-y),'%g'%(rot%360),'Top'])
# --- STEP, schematic PDF, fab drawings
r=run('kicad-cli','pcb','export','step','--subst-models','-o',OUT+D.NAME+'.step',PCB)
print('step:',os.path.getsize(OUT+D.NAME+'.step')//1024,'kB', [l for l in (r.stdout+r.stderr).splitlines() if 'rror' in l or 'arning' in l or 'not' in l.lower()][:8])
run('kicad-cli','sch','export','pdf','-o',OUT+D.NAME+'_schematic.pdf',PROJ+D.NAME+'.kicad_sch')
run('kicad-cli','pcb','export','pdf','-o',OUT+D.NAME+'_assembly_top.pdf','-l','F.Fab,F.SilkS,Edge.Cuts',PCB)
print(sorted(os.listdir(OUT)))
