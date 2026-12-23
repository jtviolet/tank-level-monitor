import sys, os, shutil, datetime
sys.path.insert(0,'/home/claude/tools')
from sexpr import *
import symlib, design as D
PROJ='/home/claude/proj/'
ROOT=D.uid('root')
def S(x): return Sym(x)
def g(v): return round(round(v/1.27)*1.27,4)
# ---------- custom module symbol ----------
def esp_symbol():
    L=[('3V3','3','power_in'),('VBAT','15','power_in'),None,('EN','8','input'),None,('GPIO8','22','bidirectional'),('GPIO9 (BOOT)','23','bidirectional'),('GPIO25','25','bidirectional'),None,
       ('NC','4','no_connect'),('NC','7','no_connect'),('NC','17','no_connect'),('NC','28','no_connect'),('NC','29','no_connect'),('NC','32','no_connect'),('NC','33','no_connect'),('NC','34','no_connect'),('NC','35','no_connect')]
    Rr=[('GPIO0','9'),('GPIO1','10'),('GPIO2','5'),('GPIO3','6'),('GPIO4','18'),('GPIO5','19'),('GPIO10','20'),('GPIO11','21'),('GPIO12','16'),('GPIO13','12'),('GPIO14','13'),('GPIO22','24'),('GPIO23/U0RXD','30'),('GPIO24/U0TXD','31'),None,('GPIO26/USB_D-','26'),('GPIO27/USB_D+','27')]
    def pin(typ,x,y,ang,name,num,hide=False):
        p=[S('pin'),S(typ),S('line'),[S('at'),x,y,ang],[S('length'),2.54]]
        if hide: p.append(S('hide'))
        p+= [[S('name'),name,[S('effects'),[S('font'),[S('size'),1.27,1.27]]]],[S('number'),num,[S('effects'),[S('font'),[S('size'),1.27,1.27]]]]]
        return p
    top=22.86; pins=[]
    y=top
    for it in L:
        if it: pins.append(pin(it[2],-20.32,y,0,it[0],it[1]))
        y-=2.54
    y=top
    for it in Rr:
        if it: pins.append(pin('bidirectional',20.32,y,180,it[0],it[1]))
        y-=2.54
    gnds=[1,2,11,14]+list(range(36,54))
    for i,n in enumerate(gnds): pins.append(pin('power_in' if i==0 else 'passive',0,-30.48,90,'GND',str(n),hide=(i>0)))
    def prop(k,v,x,y,hide=False):
        e=[S('effects'),[S('font'),[S('size'),1.27,1.27]]]+([S('hide')] if hide else [])
        return [S('property'),k,v,[S('at'),x,y,0],e]
    return [S('symbol'),'ESP32-H2-MINI-1',[S('in_bom'),S('yes')],[S('on_board'),S('yes')],
            prop('Reference','U',-17.78,27.94),prop('Value','ESP32-H2-MINI-1',0,27.94),prop('Footprint','tlm:ESP32-H2-MINI-1',0,-35.56,True),
            prop('Datasheet','https://www.espressif.com/sites/default/files/documentation/esp32-h2-mini-1_mini-1u_datasheet_en.pdf',0,-38.1,True),
            [S('symbol'),'ESP32-H2-MINI-1_0_1',[S('rectangle'),[S('start'),-17.78,25.4],[S('end'),17.78,-27.94],[S('stroke'),[S('width'),0.254],[S('type'),S('default')]],[S('fill'),[S('type'),S('background')]]]],
            [S('symbol'),'ESP32-H2-MINI-1_1_1']+pins]
SCHPOS={ # ref: (x,y)
 'J1':(30.48,45.72),'J2':(30.48,71.12),'F1':(63.5,45.72),'D1':(88.9,45.72),'D2':(121.92,45.72),'C1':(147.32,45.72),
 'C2':(25.4,121.92),'C3':(40.64,121.92),'R10':(55.88,121.92),'U3':(88.9,121.92),'C4':(121.92,121.92),'L1':(137.16,121.92),'C5':(152.4,121.92),'C6':(167.64,121.92),
 'D3':(35.56,187.96),'D4':(35.56,210.82),'C7':(71.12,198.12),'U4':(101.6,198.12),'C8':(134.62,198.12),
 'F2':(25.4,259.08),'J3':(55.88,259.08),'R1':(81.28,259.08),'D5':(104.14,259.08),'R2':(132.08,259.08),'C13':(147.32,259.08),'D6':(175.26,259.08),'U2':(215.9,259.08),'C12':(254.0,259.08),'R3':(269.24,259.08),'R4':(284.48,259.08),
 'U1':(254.0,96.52),'C9':(193.04,48.26),'C10':(208.28,48.26),'R7':(177.8,96.52),'C11':(193.04,96.52),'SW1':(208.28,134.62),'R8':(177.8,172.72),'R9':(193.04,172.72),'SW2':(208.28,193.04),
 'R11':(330.2,50.8),'LED1':(330.2,93.98),'R12':(358.14,50.8),'LED2':(358.14,93.98),'R13':(386.08,50.8),'LED3':(386.08,93.98),
 'J4':(332.74,180.34),'R5':(373.38,193.04),'R6':(386.08,193.04),'C14':(398.78,193.04),
 'H1':(350.52,236.22),'H2':(363.22,236.22),'H3':(375.92,236.22),'H4':(388.62,236.22)}
TITLES=[('24V INPUT AND PROTECTION  (12-28V in, PTC + reverse-polarity Schottky + TVS)',20,20),
        ('24V -> 5V SYNCHRONOUS BUCK',20,92),
        ('POWER OR-ING (buck 5V / USB VBUS)  ->  3.3V LDO',20,168),
        ('4-20mA LOOP INTERFACE  (100R shunt: 4-20mA = 0.40-2.00V)  +  ADS1115 (I2C 0x48)',20,232),
        ('ESP32-H2 ZIGBEE MODULE, RESET, BOOT/PAIR',172,20),
        ('STATUS LEDS',322,20),('USB-C (native USB Serial/JTAG, flashing)',322,140),('MOUNTING',345,226)]
NOTES=["NOTES",
 "1. I2C: SDA=GPIO5, SCL=GPIO10 (the ESP32-H2 has no GPIO6/7). Status LED on GPIO4, active high.",
 "2. Buck is 5V (not 3.3V): buck 5V and USB VBUS are diode-ORed into one 3.3V LDO, so the 3.3V rail",
 "   stays at 3.3V from either source and neither source can back-feed the other.",
 "3. Loop protection: F2 limits a shorted sensor cable, D5 clamps the shunt node, R2+D6 limit the ADC pin.",
 "4. ADS1115: use gain 4.096V range, AIN0 single-ended (AIN1-3 grounded). 20mA = 2.000V.",
 "5. J2 is an optional parallel 24V input (not populated). J1, J3 are through-hole."]
def build():
    items=[]; libsyms={}; pwr=[0]
    def U(*k): return [S('uuid'),S(D.uid(*k))]
    def libsym(spec):
        if spec in libsyms: return
        lib,name=spec.split(':')
        d=esp_symbol() if lib=='custom' else symlib.get_symbol(lib,name)
        d[1]=('tlm' if lib=='custom' else lib)+':'+name
        libsyms[spec]=d
    def wire(x1,y1,x2,y2,k):
        items.append([S('wire'),[S('pts'),[S('xy'),x1,y1],[S('xy'),x2,y2]],[S('stroke'),[S('width'),0],[S('type'),S('default')]],U('w',*k)])
    def label(net,x,y,ang,k):
        j='left' if ang in (0,90) else 'right'
        items.append([S('label'),net,[S('at'),x,y,ang],[S('effects'),[S('font'),[S('size'),1.27,1.27]],[S('justify'),S(j),S('bottom')]],U('l',*k)])
    def gnd(x,y,rot,k):
        libsym('power:GND'); pwr[0]+=1; ref='#PWR%03d'%pwr[0]
        items.append([S('symbol'),[S('lib_id'),'power:GND'],[S('at'),x,y,rot],[S('unit'),1],[S('in_bom'),S('yes')],[S('on_board'),S('yes')],[S('dnp'),S('no')],U('p',*k),
            [S('property'),'Reference',ref,[S('at'),x,y+6.35,0],[S('effects'),[S('font'),[S('size'),1.27,1.27]],S('hide')]],
            [S('property'),'Value','GND',[S('at'),x,y+3.81,0],[S('effects'),[S('font'),[S('size'),1.27,1.27]],S('hide')]],
            [S('property'),'Footprint','',[S('at'),x,y,0],[S('effects'),[S('font'),[S('size'),1.27,1.27]],S('hide')]],
            [S('property'),'Datasheet','',[S('at'),x,y,0],[S('effects'),[S('font'),[S('size'),1.27,1.27]],S('hide')]],
            [S('pin'),'1',U('pp',*k)],
            [S('instances'),[S('project'),D.NAME,[S('path'),'/'+ROOT,[S('reference'),ref],[S('unit'),1]]]]])
    for p in D.P:
        spec=p['sym']; libsym(spec); lib,name=spec.split(':'); lid=('tlm' if lib=='custom' else lib)+':'+name
        X,Y=map(g,SCHPOS[p['ref']]); d=libsyms[spec]; pins=symlib.pins(d)
        xs=[q['x'] for q in pins] or [0]; ys=[q['y'] for q in pins] or [0]
        vertical2=len(pins)==2 and pins[0]['x']==pins[1]['x']
        if vertical2: rp=(X+2.54,Y-1.27,'left'); vp=(X+2.54,Y+1.27,'left')
        elif len(pins)<=3 and name not in('BAT54S',): rp=(X,Y-5.08,None); vp=(X,Y+5.08,None)
        else: rp=(X+min(xs)+2.54,(Y-max(max(ys)+5.08,7.62)) if name!='ESP32-H2-MINI-1' else Y-27.94,'left'); vp=(X+min(xs)+12.7,rp[1],'left')
        if name=='BAT54S': rp=(X,Y-7.62,None); vp=(X,Y-5.08,None)
        if name in('Barrel_Jack_Switch','Screw_Terminal_01x02','SW_Push'): rp=(X,Y-7.62,None); vp=(X,Y+7.62 if name!='SW_Push' else Y+3.81,None)
        if name=='MountingHole': rp=(X,Y-3.81,None); vp=(X,Y+3.81,None)
        def eff(j,hide=False):
            e=[S('effects'),[S('font'),[S('size'),1.27,1.27]]]
            if j: e.append([S('justify'),S(j)])
            if hide: e.append(S('hide'))
            return e
        fpid=p['fp'].replace('Espressif:','tlm:')
        sym=[S('symbol'),[S('lib_id'),lid],[S('at'),X,Y,0],[S('unit'),1],[S('in_bom'),S('no' if p['ref'].startswith('H') else 'yes')],[S('on_board'),S('yes')],[S('dnp'),S('yes' if p['dnp'] else 'no')],U('sym',p['ref']),
             [S('property'),'Reference',p['ref'],[S('at'),rp[0],rp[1],0],eff(rp[2])],
             [S('property'),'Value',p['value'],[S('at'),vp[0],vp[1],0],eff(vp[2])],
             [S('property'),'Footprint',fpid,[S('at'),X,Y,0],eff(None,True)],
             [S('property'),'Datasheet','~',[S('at'),X,Y,0],eff(None,True)],
             [S('property'),'LCSC',p['lcsc'],[S('at'),X,Y,0],eff(None,True)],
             [S('property'),'MPN',p['mpn'],[S('at'),X,Y,0],eff(None,True)]]
        for q in pins: sym.append([S('pin'),q['num'],U('pin',p['ref'],q['num'])])
        sym.append([S('instances'),[S('project'),D.NAME,[S('path'),'/'+ROOT,[S('reference'),p['ref']],[S('unit'),1]]]])
        items.append(sym)
        done=set()
        for q in pins:
            num=q['num']; key=int(num) if num.isdigit() else num
            net=p['nets'].get(key)
            px,py=round(X+q['x'],4),round(Y-q['y'],4)
            dx,dy,lang,grot={0:(-1,0,180,270),180:(1,0,0,90),90:(0,1,270,0),270:(0,-1,90,180)}[q['ang']]
            if (px,py,net) in done: continue
            done.add((px,py,net))
            if net is None:
                if q['type']!='no_connect': items.append([S('no_connect'),[S('at'),px,py],U('nc',p['ref'],num)])
                continue
            ex,ey=round(px+dx*2.54,4),round(py+dy*2.54,4)
            wire(px,py,ex,ey,(p['ref'],num))
            if net=='GND': gnd(ex,ey,grot,(p['ref'],num))
            else: label(net,ex,ey,lang,(p['ref'],num))
    for i,(t,x,y) in enumerate(TITLES):
        items.append([S('text'),t,[S('at'),x,y,0],[S('effects'),[S('font'),[S('size'),2.2,2.2],[S('thickness'),0.4],S('bold')],[S('justify'),S('left'),S('bottom')]],U('t',i)])
    items.append([S('text'),Raw('\\n'.join(n.replace('"',"'") for n in NOTES)),[S('at'),172,223,0],[S('effects'),[S('font'),[S('size'),1.3,1.3]],[S('justify'),S('left'),S('bottom')]],U('notes')])
    for i,(x1,y1,x2,y2) in enumerate([(15,86,165+10,86),(15,162,165+10,162),(15,226,315,226),(168,14,168,226),(168,202,318,202),(318,14,318,226),(318,134,405,134),(340,220,405,220)]):
        items.append([S('polyline'),[S('pts'),[S('xy'),x1,y1],[S('xy'),x2,y2]],[S('stroke'),[S('width'),0.15],[S('type'),S('dash')]],U('ln',i)])
    sch=[S('kicad_sch'),[S('version'),20230121],[S('generator'),S('eeschema')],[S('uuid'),S(ROOT)],[S('paper'),'A3'],
         [S('title_block'),[S('title'),'ESP32-H2 Zigbee 4-20mA Tank Level Monitor'],[S('date'),'2026-11-27'],[S('rev'),'1.0'],[S('comment'),1,'24V in, 2-wire 4-20mA hydrostatic level sensor, ADS1115, ESPHome/Zigbee']],
         [S('lib_symbols')]+list(libsyms.values())]+items+[[S('sheet_instances'),[S('path'),'/',[S('page'),'1']]]]
    open(PROJ+D.NAME+'.kicad_sch','w').write(dumps(sch)+'\n')
    # project-local libraries
    lib=[S('kicad_symbol_lib'),[S('version'),20220914],[S('generator'),S('kicad_symbol_editor')],esp_symbol()]
    open(PROJ+'tlm.kicad_sym','w').write(dumps(lib)+'\n')
    os.makedirs(PROJ+'tlm.pretty',exist_ok=True)
    t=open('/home/claude/ext/espressif-kicad/footprints/Espressif.pretty/ESP32-H2-MINI-1.kicad_mod').read()
    import re
    t=re.sub(r'\(model "[^"]*"','(model "${KIPRJMOD}/3dmodels/ESP32-H2-MINI-1.STEP"',t)
    open(PROJ+'tlm.pretty/ESP32-H2-MINI-1.kicad_mod','w').write(t)
    open(PROJ+'sym-lib-table','w').write('(sym_lib_table\n  (lib (name "tlm")(type "KiCad")(uri "${KIPRJMOD}/tlm.kicad_sym")(options "")(descr "Project symbols"))\n)\n')
    open(PROJ+'fp-lib-table','w').write('(fp_lib_table\n  (lib (name "tlm")(type "KiCad")(uri "${KIPRJMOD}/tlm.pretty")(options "")(descr "Project footprints"))\n)\n')
if __name__=='__main__':
    build(); print('sch ok')
