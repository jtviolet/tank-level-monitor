"""Single source of truth for the Tank Level Monitor design: parts, nets, placement."""
import uuid
NAME='tank_level_monitor'
NS=uuid.UUID('6d1f2a0e-5b77-4e0c-9b55-0f4f4b9e7a11')
def uid(*k): return str(uuid.uuid5(NS,'/'.join(map(str,k))))
BW,BH=60.0,45.0          # board size mm
OX,OY=100.0,80.0         # board origin on the KiCad page

R06='Resistor_SMD:R_0603_1608Metric'; R08='Resistor_SMD:R_0805_2012Metric'; R12='Resistor_SMD:R_1206_3216Metric'
C06='Capacitor_SMD:C_0603_1608Metric'; C08='Capacitor_SMD:C_0805_2012Metric'; C12='Capacitor_SMD:C_1206_3216Metric'
LED06='LED_SMD:LED_0603_1608Metric'; SMA='Diode_SMD:D_SMA'; SOD123='Diode_SMD:D_SOD-123'
TB='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'
P=[]  # parts
def part(ref,value,sym,fp,lcsc,mpn,desc,pcb,sch,nets,cls='Basic',dnp=False,tht=False):
    P.append(dict(ref=ref,value=value,sym=sym,fp=fp,lcsc=lcsc,mpn=mpn,desc=desc,pcb=pcb,sch=sch,nets=nets,cls=cls,dnp=dnp,tht=tht))

G='GND'
# ---------------- MCU ----------------
u1={3:'+3V3',15:'+3V3',8:'EN',18:'STATUS_LED',19:'SDA',20:'SCL',22:'IO8',23:'BOOT',26:'USB_DN',27:'USB_DP'}
for n in [1,2,11,14]+list(range(36,54)): u1[n]=G
part('U1','ESP32-H2-MINI-1-N4','custom:ESP32-H2-MINI-1','Espressif:ESP32-H2-MINI-1','C18203134','ESP32-H2-MINI-1-N4','Zigbee/Thread/BLE module, 4MB flash, PCB antenna',(30,8.3,0),(255,95),u1,cls='Extended (pre-order)')
part('C9','10uF','Device:C',C08,'C15850','CL21A106KAYNNNE','10uF 25V X5R 0805',(21.2,10.4,180),(205,60),{1:'+3V3',2:G})
part('C10','100nF','Device:C',C06,'C14663','CC0603KRX7R9BB104','100nF 50V X7R 0603',(21.4,8.6,180),(215,60),{1:'+3V3',2:G})
part('R7','10k','Device:R',R06,'C25804','0603WAF1002T5E','10k 1% 0603',(21.4,12.6,0),(180,60),{1:'+3V3',2:'EN'})
part('C11','1uF','Device:C',C06,'C15849','CL10A105KB8NNNC','1uF 50V X5R 0603',(21.4,14.4,180),(190,60),{1:'EN',2:G})
part('SW1','RESET','Switch:SW_Push','Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A','C318884','TS-1187A-B-A-B','Tactile switch 5.1x5.1mm',(6.5,10.2,0),(190,100),{1:'EN',2:G})
part('R8','10k','Device:R',R06,'C25804','0603WAF1002T5E','10k 1% 0603',(35.4,18.1,180),(180,125),{1:'+3V3',2:'BOOT'})
part('R9','10k','Device:R',R06,'C25804','0603WAF1002T5E','10k 1% 0603',(31.8,18.1,0),(205,125),{1:'+3V3',2:'IO8'})
part('SW2','BOOT/PAIR','Switch:SW_Push','Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A','C318884','TS-1187A-B-A-B','Tactile switch 5.1x5.1mm',(44,10.2,180),(190,165),{1:'BOOT',2:G})
# ---------------- LEDs ----------------
part('R11','10k','Device:R',R08,'C17414','0805W8F1002T5E','10k 1% 0805 (24V LED)',(50.5,9,0),(330,60),{1:'+24V_SENS',2:'LED1_A'})
part('LED1','RED PWR_24V','Device:LED',LED06,'C2286','KT-0603R','LED red 0603',(53.8,9,180),(330,100),{2:'LED1_A',1:G})
part('R12','1k','Device:R',R06,'C21190','0603WAF1001T5E','1k 1% 0603',(50.5,12,0),(355,60),{1:'+3V3',2:'LED2_A'})
part('LED2','GRN PWR_3V3','Device:LED',LED06,'C2986030','19-217/G7C-AN1P2/6T','LED yellow-green 0603 (Vf 2.0V)',(53.8,12,180),(355,100),{2:'LED2_A',1:G},cls='Extended')
part('R13','220R','Device:R',R06,'C22962','0603WAF2200T5E','220R 1% 0603',(50.5,15,0),(380,60),{1:'STATUS_LED',2:'LED3_A'})
part('LED3','BLU STATUS','Device:LED',LED06,'C965807','XL-1608UBC-04','LED blue 0603',(53.8,15,180),(380,100),{2:'LED3_A',1:G},cls='Extended')
# ---------------- 24V input & protection ----------------
part('J1','24V DC IN','Connector:Barrel_Jack_Switch','Connector_BarrelJack:BarrelJack_Horizontal','C720557','DC-005-A200','DC barrel jack 5.5x2.0mm pin (fits 2.1mm plugs), 30V 3A, THT',(12,31.5,90),(30,50),{1:'VIN_RAW',2:G,3:G},cls='Extended',tht=True)
part('J2','24V IN (alt)','Connector:Screw_Terminal_01x02',TB,'C8465','WJ500V-5.08-2P','Screw terminal 2P 5.08mm (optional, not populated)',(22.5,40.2,0),(30,80),{1:'VIN_RAW',2:G},cls='Extended',dnp=True,tht=True)
part('F1','0.5A PTC','Device:Polyfuse','Fuse:Fuse_1812_4532Metric','C70113','mSMD050-60V','Resettable fuse 0.5A hold 60V 1812',(22.5,30.6,0),(65,50),{1:'VIN_RAW',2:'VIN_F'},cls='Extended')
part('D1','SS34','Device:D_Schottky',SMA,'C8678','SS34','Schottky 40V 3A SMA (reverse-polarity)',(29.1,30.6,180),(95,50),{2:'VIN_F',1:'+24V'})
part('D2','SMAJ28A','Device:D_Zener',SMA,'C19077545','SMAJ28A','TVS 28V 400W unidirectional SMA',(29.1,26.9,180),(130,50),{1:'+24V',2:G},cls='Preferred')
part('C1','10uF 50V','Device:C',C12,'C13585','CL31A106KBHNNNE','10uF 50V X5R 1206',(29.1,23.8,180),(160,50),{1:'+24V',2:G})
# ---------------- 5V buck ----------------
part('U3','AP63205WU-7','Regulator_Switching:AP63205WU','Package_TO_SOT_SMD:TSOT-23-6','C2071056','AP63205WU-7','Sync buck 3.8-32V in, 5V 2A fixed',(14,21,0),(75,120),{1:'+5V_BUCK',2:'BUCK_EN',3:'+24V',4:G,5:'SW',6:'BST'},cls='Extended')
part('C2','10uF 50V','Device:C',C12,'C13585','CL31A106KBHNNNE','10uF 50V X5R 1206',(14,25.8,0),(25,120),{1:'+24V',2:G})
part('C3','100nF','Device:C',C06,'C14663','CC0603KRX7R9BB104','100nF 50V X7R 0603',(14,23.6,0),(35,120),{1:'+24V',2:G})
part('R10','100k','Device:R',R06,'C25803','0603WAF1003T5E','100k 1% 0603',(10.4,21.5,90),(45,120),{1:'+24V',2:'BUCK_EN'})
part('C4','100nF','Device:C',C06,'C14663','CC0603KRX7R9BB104','100nF 50V X7R 0603',(15.2,18.2,0),(105,120),{1:'BST',2:'SW'})
part('L1','6.8uH','Device:L','Inductor_SMD:L_Sunlord_SWPA4030S','C167876','FNR4030S6R8MT','6.8uH 1.7A shielded 4x4x3mm',(19.2,20.3,0),(118,120),{1:'SW',2:'+5V_BUCK'},cls='Extended')
part('C5','22uF','Device:C',C08,'C45783','CL21A226MAQNNNE','22uF 25V X5R 0805',(23.4,19.3,0),(130,120),{1:'+5V_BUCK',2:G})
part('C6','22uF','Device:C',C08,'C45783','CL21A226MAQNNNE','22uF 25V X5R 0805',(23.4,21.4,0),(140,120),{1:'+5V_BUCK',2:G})
# ---------------- power OR-ing & 3V3 LDO ----------------
part('D3','B5819W','Device:D_Schottky',SOD123,'C64885','B5819W','Schottky 40V 1A SOD-123 (buck OR-ing)',(27.6,20.3,180),(40,185),{2:'+5V_BUCK',1:'VSYS'},cls='Preferred')
part('D4','B5819W','Device:D_Schottky',SOD123,'C64885','B5819W','Schottky 40V 1A SOD-123 (USB OR-ing)',(47.9,20.9,0),(40,205),{2:'VBUS',1:'VSYS'},cls='Preferred')
part('C7','10uF','Device:C',C08,'C15850','CL21A106KAYNNNE','10uF 25V X5R 0805',(12.3,11.2,90),(75,195),{1:'VSYS',2:G})
part('U4','ME6211C33M5G-N','Regulator_Linear:AP2112K-3.3','Package_TO_SOT_SMD:SOT-23-5','C82942','ME6211C33M5G-N','LDO 3.3V 500mA SOT-23-5',(15.5,11.2,0),(105,195),{1:'VSYS',2:G,3:'VSYS',5:'+3V3'},cls='Extended')
part('C8','10uF','Device:C',C08,'C15850','CL21A106KAYNNNE','10uF 25V X5R 0805',(17.3,8.2,0),(135,195),{1:'+3V3',2:G})
# ---------------- USB-C ----------------
usb={'A4':'VBUS','A9':'VBUS','B4':'VBUS','B9':'VBUS','A1':G,'A12':G,'B1':G,'B12':G,'S1':G,'A5':'CC1','B5':'CC2','A6':'USB_DP','B6':'USB_DP','A7':'USB_DN','B7':'USB_DN'}
part('J4','USB-C','Connector:USB_C_Receptacle_USB2.0_16P','Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12','C165948','TYPE-C-31-M-12','USB-C 16P receptacle',(57.14,26.05,90),(320,180),usb,cls='Extended')
part('R5','5.1k','Device:R',R06,'C23186','0603WAF5101T5E','5.1k 1% 0603',(49.6,28.6,180),(370,205),{1:'CC1',2:G})
part('R6','5.1k','Device:R',R06,'C23186','0603WAF5101T5E','5.1k 1% 0603',(49.6,23.4,180),(380,205),{1:'CC2',2:G})
part('C14','1uF','Device:C',C06,'C15849','CL10A105KB8NNNC','1uF 50V X5R 0603',(49.6,30.6,180),(392,205),{1:'VBUS',2:G})
# ---------------- 4-20mA sensor interface ----------------
part('F2','50mA PTC','Device:Polyfuse','Fuse:Fuse_1206_3216Metric','C2830235','JK-nSMD005/60V','Resettable fuse 50mA hold 60V 1206',(34.6,30.5,270),(40,250),{1:'+24V',2:'+24V_SENS'},cls='Extended')
part('J3','SENSOR 4-20mA','Connector:Screw_Terminal_01x02',TB,'C8465','WJ500V-5.08-2P','Screw terminal 2P 5.08mm, THT',(35.5,40.2,0),(75,255),{1:'+24V_SENS',2:'SENS_IN'},cls='Extended',tht=True)
part('R1','100R 0.1%','Device:R',R12,'C728670','RT1206BRD07100RL','100R 0.1% 25ppm 1206 thin film (shunt)',(40.6,30.4,90),(105,250),{1:'SENS_IN',2:G},cls='Extended')
part('D5','SMAJ10A','Device:D_Zener',SMA,'C353496','SMAJ10A','TVS 10V 400W unidirectional SMA (shunt clamp)',(45.6,30.2,90),(135,250),{1:'SENS_IN',2:G},cls='Extended')
part('R2','2.2k','Device:R',R06,'C4190','0603WAF2201T5E','2.2k 1% 0603',(38.6,29.8,90),(165,250),{1:'SENS_IN',2:'AIN0'})
part('C13','100nF','Device:C',C06,'C14663','CC0603KRX7R9BB104','100nF 50V X7R 0603',(37.0,27.3,270),(178,250),{1:'AIN0',2:G})
part('D6','BAT54S','Diode:BAT54S','Package_TO_SOT_SMD:SOT-23','C7420333','BAT54S','Dual Schottky series SOT-23 (ADC clamp)',(40.6,26.2,180),(205,250),{1:G,2:'+3V3',3:'AIN0'},cls='Preferred')
part('U2','ADS1115IDGSR','Analog_ADC:ADS1115IDGS','Package_SO:VSSOP-10_3x3mm_P0.5mm','C37593','ADS1115IDGSR','16-bit I2C ADC VSSOP-10',(36.5,22.5,90),(255,245),{1:G,3:G,4:'AIN0',5:G,6:G,7:G,8:'+3V3',9:'SDA',10:'SCL'},cls='Extended')
part('C12','100nF','Device:C',C06,'C14663','CC0603KRX7R9BB104','100nF 50V X7R 0603',(39.8,21.2,90),(290,250),{1:'+3V3',2:G})
part('R3','4.7k','Device:R',R06,'C23162','0603WAF4701T5E','4.7k 1% 0603',(32.9,22.4,0),(302,250),{1:'+3V3',2:'SDA'})
part('R4','4.7k','Device:R',R06,'C23162','0603WAF4701T5E','4.7k 1% 0603',(32.9,20.6,0),(314,250),{1:'+3V3',2:'SCL'})
# ---------------- mechanical ----------------
HOLES=[(3.5,3.5),(56.5,3.5),(3.5,41.5),(56.5,41.5)]
for i,(x,y) in enumerate(HOLES):
    part('H%d'%(i+1),'M3','Mechanical:MountingHole','MountingHole:MountingHole_3.2mm_M3','','','M3 mounting hole (NPTH)',(x,y,0),(350+i*12,270),{},cls='-')

BYREF={p['ref']:p for p in P}
POWER_NETS=['GND','+24V','VIN_RAW','VIN_F','+5V_BUCK','SW','VSYS','VBUS','+3V3','+24V_SENS','SENS_IN','BST']
def nets():
    n={}
    for p in P:
        for pin,net in p['nets'].items(): n.setdefault(net,[]).append((p['ref'],str(pin)))
    return n
# silkscreen labels: text, x, y, size, rot
SILK=[('RESET',6.5,14.0,1.0,0),('BOOT / PAIR',44,14.0,1.0,0),
      ('24V',57.0,9,0.9,0),('3V3',57.0,12,0.9,0),('STAT',57.4,15,0.9,0),
      ('USB',56.0,19.8,1.0,0),
      ('12-28V DC  + CENTER',13.2,28.3,0.8,0),('+',22.5,33.55,1.1,0),('-',27.58,33.55,1.1,0),
      ('+24V_SENS',33.5,33.65,0.8,0),('SENS_IN',41.2,33.65,0.8,0),
      ('Tank Level Monitor v1.0',10.6,16.0,0.9,0)]
# hand-placed copper: (net, width, layer(0=F,1=B), points, vias)
PREROUTE=[
 ('GND',0.25,0,[(35.5,24.7),(35.5,23.5),(37.5,23.5)],[]),      # ADS1115 ground comb under the package
 ('GND',0.25,0,[(36.5,24.7),(36.5,22.5)],[(36.5,22.5)]),
 ('GND',0.25,0,[(37.5,24.7),(37.5,20.3)],[]),
 ('GND',0.25,0,[(37.0,20.3),(37.5,20.3)],[]),
 ('GND',0.3,0,[(35.95,15.95),(36.9,16.9)],[(36.9,16.9)]),   # module corner ground pad
 ('GND',0.4,0,[(14.78,23.6),(16.3,23.6)],[(16.3,23.6)]),      # buck input caps: ground vias right at the pads
 ('GND',0.4,0,[(15.48,25.8),(17.0,25.8)],[(17.0,25.8)]),
 ('GND',0.4,0,[(24.35,19.3),(24.35,21.4)],[(24.35,20.35)]),   # buck output caps: shared ground via
]
# top-layer area inside the module pad ring: ground pour only, no signal tracks
TOP_BLOCK=[(24.9,7.0,35.1,15.0),(18.5,18.3,19.9,22.3)]   # module interior; under inductor L1
STITCH_PITCH=2.5
if __name__=='__main__':
    for k,v in sorted(nets().items()): print(k,len(v),v if len(v)<4 else '')
    print(len(P),'parts')
