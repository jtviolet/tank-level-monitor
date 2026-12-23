import sys; sys.path.insert(0,'/home/claude/tools')
from sexpr import *
import design as D, pcbnew
net=loads(open('/tmp/sch.net').read())
sch={}
for n in find(find1(net,'nets'),'net'):
    name=find1(n,'name')[1]; nodes={(find1(x,'ref')[1],find1(x,'pin')[1]) for x in find(n,'node')}
    sch[name.lstrip('/')]=nodes
want={k:set(v) for k,v in D.nets().items()}
ok=True
for k,v in want.items():
    if k not in sch: print('MISSING net in schematic',k); ok=False; continue
    if sch[k]!=v: print('DIFF',k,'only-sch',sorted(sch[k]-v),'only-design',sorted(v-sch[k])); ok=False
for k,v in sch.items():
    if k not in want and len(v)>1: print('EXTRA multi-node net in schematic',k,sorted(v)); ok=False
print('schematic vs design netlist:', 'MATCH' if ok else 'MISMATCH', len(want),'nets')
# PCB vs design
b=pcbnew.LoadBoard('/home/claude/proj/tank_level_monitor.kicad_pcb')
pcb={}
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if pad.GetNetname(): pcb.setdefault(pad.GetNetname(),set()).add((fp.GetReference(),pad.GetNumber()))
print('pcb vs design netlist:', 'MATCH' if pcb==want else 'MISMATCH')
comps={find1(c,'ref')[1]:(find1(c,'value')[1],find1(c,'footprint')[1]) for c in find(find1(net,'components'),'comp')}
pf={fp.GetReference():(fp.GetValue(),str(fp.GetFPID().GetUniStringLibId())) for fp in b.GetFootprints()}
bad=[(r,comps.get(r),pf.get(r)) for r in set(comps)|set(pf) if comps.get(r)!=pf.get(r)]
print('components sch vs pcb (value, footprint):','MATCH' if not bad else bad[:6], len(comps), len(pf))
