import pcbnew,sys,re
b=pcbnew.LoadBoard('/home/claude/proj/tank_level_monitor.kicad_pcb')
pcbnew.WriteDRCReport(b,'/tmp/drc.rpt',pcbnew.EDA_UNITS_MILLIMETRES,True)
t=open('/tmp/drc.rpt').read()
heads=re.findall(r'\*\* Found (\d+) (.*?) \*\*',t); print(heads)
kinds={}
for m in re.finditer(r'^\[(\w+)\]: (.*)$',t,re.M): kinds[m.group(1)]=kinds.get(m.group(1),0)+1
print(kinds)
