from layout import *
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
for n,fpath in [("Vera","Vera.ttf"),("Vera-Bold","VeraBd.ttf")]:pdfmetrics.registerFont(TTFont(n,fpath))
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
ink='#132F39';muted='#405D64';teal='#00766E';paper='#EEF4F3';white='#FFFFFF';accent='#9A4924'
def rect(x,y,w,h,color):
 c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def txt(x,y,t,z=10,col=ink,font='Vera',align='left'):
 c.setFillColor(HexColor(col));c.setFont(font,z)
 getattr(c,dict(left='drawString',right='drawRightString',center='drawCentredString')[align])(x,H-y,t)
def title(x,y,t):txt(x,y,t,12,teal,'Vera-Bold')
def para(x,y,w,t,z=8.65):
 lines=simpleSplit(t,'Vera',z,w)
 for i,l in enumerate(lines):txt(x,y+i*11.9,l,z,muted)
 return y+11.9*len(lines)
def banner(a,b):
 rect(0,0,W,75,ink);rect(0,74,W,3,teal)
 txt(29,26,'K E S T R E L     /     A1                                      HARDWARE     +     USB-C  /  NVMe',8.8,'#A3D9CE','Vera-Bold')
 txt(29,57,a,21,white,'Vera-Bold')
 txt(W-30,55,b,10,white,'Vera-Bold','right')
W,H=595,842
c=Canvas('../Review.pdf',pagesize=(W,H));c.setTitle('Kestrel A1  |  Prototype review')
banner('Prototype review','16 DEC 2026    /    KiCad 10.0.8')
txt(30,100,'JMS583    /    USB 3.2 Gen 2    /    PCIe Gen 3 x2    /    M-key 2280',12,ink,'Vera-Bold')
rect(30,112,535,42,paper)
for i,(a,b) in enumerate([('ERC','0 errors or warnings'),('DRC + PARITY','0 issues or opens'),('CONNECTIVITY','286 pins agree'),('FABRICATION','11 plots + 2 drills')]):
 x=40+134*i
 txt(x,127,a,8,teal,'Vera-Bold');txt(x,144,b,10,ink,'Vera-Bold')
title(30,177,'01    Power and attachment')
y=para(30,194,535,'Use a USB-C data host advertising 5 V at 3 A. Two 5.1 kOhm pull-downs feed the JMS583 CC inputs. There is no PD contract or hardware interlock for lower-current ports. U4 ramps the 5 V feed with 1 nF on CT. Only 4.7 uF is directly on VBUS. Check hot plug, disconnect backfeed and cable drop under load.')
y=para(30,y+6,535,'U2 uses 33.2 kOhm / 10 kOhm feedback, 2.2 uH and two local 22 uF capacitors. Nominal output is 3.318 V. The 3 A limit includes bridge I/O and flash. At 5 V and 90% assumed efficiency, 9.9 W needs 2.20 A before the core converter and losses. The bridge generates 1 V through L2. Its AVDD33 output is isolated from the SSD rail.')
print('power end',y)
title(30,300,'02    Differential routing')
rows=[('Link','Target','Width / gap, mm','Skew max, mm','Vias per leg'),('USB SuperSpeed','90 ohm','0.29 / 0.21','0.249','0 or 2'),('PCIe data','85 ohm','0.31 / 0.19','0.041','0'),('100 MHz REFCLK','100 ohm','0.25 / 0.25','0.041','0')]
for i,row in enumerate(rows):
 rect(30,310+i*18,535,18,ink if not i else (paper if i%2 else '#F9FBFB'))
 for x,t in zip([38,164,245,378,490],row):txt(x,322+i*18,t,9,white if not i else ink,'Vera-Bold' if not i else 'Vera')
y=para(30,398,535,'Lengths sum routed centerlines on both sides of each capacitor, excluding pads, package delay and via barrels. Verified polarity, 100 nF USB TX and 220 nF PCIe TX coupling. PCIe stays on F.Cu over ground. B.Cu USB uses a local ground region on In2.Cu. The table shows representative cross sections. Breakouts, bends and tuning vary.')
y=para(30,y+5,535,'A 2D odd-mode electrostatic estimate gives 89.8, 85.4 and 99.0 ohm respectively for the listed geometries. Assumptions include 0.210 mm dielectric, Dk 4.6, 35 um copper and mask Dk 3.5. Have the fab review widths, gaps and reference planes. No channel simulation or eye test has been performed.')
print('signals end',y)
title(30,495,'03    Fabrication and assembly')
y=para(30,512,535,'Order JLC04161H-7628, nominal 1.6 mm, 1 / 0.5 / 0.5 / 1 oz and ENIG. Specify filled, copper-capped vias in pad (POFV) for all 199 vias with 0.20 mm drills. Keep the four J1 shell slots and H1 open. Stack order is top signals, solid ground, split power with USB return region, bottom signals. KiCad uses 0.2104 / 1.065 / 0.2104 mm dielectrics.')
y=para(30,y+5,535,'Route the 110 x 28 mm profile on the Edge.Cuts centerline with R1.5 corners. The job bounding box includes the 0.05 mm stroke. Checked J2 peg diameters, 80 mm from card stop to H1, and all nine socket supply pins. Fit an M2 screw with a 2.5 mm spacer. Dry-fit the card and check component height, especially for double-sided drives.')
print('fab end',y)
rect(30,607,535,122,'#F9F2EC')
txt(41,627,'Before building a batch',12,accent,'Vera-Bold')
y=para(41,643,513,'Confirm the JMS583 order code, ROM revision, CC terminations, strap defaults and flash support with JMicron. Obtain a matching firmware image for U3. Firmware is not included. The connector and bridge 3D models are simplified fit guides.')
y=para(41,y+4,513,'Bench-check 5 V, 3.3 V and 1 V sequencing, the 25 MHz crystal and reset timing (about 245 ms nominal). Test a 3 A combined load, ripple, startup, thermal rise and SSD transients. Verify 10 Gb/s enumeration both ways and PCIe x2 under sustained transfers. No external ESD array is fitted. Test ESD and EMC before release.')
print('validation end',y)
title(30,753,'Design references')
for i,(t,url) in enumerate([('JMicron JMS583 rev. 2.1','https://snapeda.s3.amazonaws.com/datasheets/2115-PDS-17001_JMS583_Datasheet_%28Rev._2.1%29_20190716.pdf'),('TI TPS563201','https://www.ti.com/lit/ds/symlink/tps563201.pdf'),('TI TPS22975','https://www.ti.com/lit/ds/symlink/tps22975.pdf'),('JLC04161H-7628','https://jlcpcb.com/features/4-layer-pcb'),('TE C-2199230 B3','https://www.optimusdigital.ro/en/index.php?controller=attachment&id_attachment=4441'),('M.2 signal directions','https://www.delkin.com/wp-content/uploads/2020/05/401-0461-00-Rev-D-M.2-2280-PCIe-Industrial-TLC-Engineering-Specification.pdf')]):
 x=30+i%3*180;y=771+i//3*15
 txt(x,y,t,9,teal,'Vera-Bold');c.linkURL(url,(x,H-y-2,x+140,H-y+11))
rect(30,803,535,1,teal);txt(30,819,'A1     /     ENGINEERING SAMPLE',8,muted,'Vera-Bold');txt(565,819,'Layout checked     /     Hardware validation pending',8,muted,'Vera','right')
c.save()
W,H=842,705
c=Canvas('../Assembly/Placement.pdf',pagesize=(W,H));c.setTitle('Kestrel A1  |  Component map')
for side in (False,True):
 banner('Component placement','BOTTOM   /   02' if side else 'TOP   /   01')
 txt(26,99,'Viewed from the component side. Orange dots identify pad 1 or A1. The drawing covers the first 36 mm from the USB end.',10,muted)
 ox,oy,S=27,115,18.4
 rect(ox,oy,36*S,28*S,paper)
 def xpt(x):return ox+S*(36-x if side else x)
 def ypt(y):return oy+S*y
 for r,(v,m,key,names,ns,x,y,a,z) in parts.items():
  if z!=side or r=='H1':continue
  w,h={'U1':(8,8),'U2':(3.6,3),'U3':(6.75,4.9),'U4':(2.5,2),'J1':(9.2,8.47),'J2':(21.9,8.7),'Y1':(3.2,2.5)}.get(r,((4,4) if r[0]=='L' else (2.85,1.45) if '0805' in key else (2.38,.94) if '0603' in key else (1.44,.5)))
  if a%180:w,h=h,w
  X,Y=xpt(x),ypt(y)
  big=r[0] in 'UJLY'
  rect(X-w*S/2,Y-h*S/2,w*S,h*S,ink if big else (teal if r[0]=='C' else '#675888'))
  c.saveState();c.translate(X,H-Y);c.rotate(90 if h>w*1.4 else 0);c.setFont('Vera-Bold',12 if big else 6.7);c.setFillColor(HexColor(white));c.drawCentredString(0,-3.8 if big else -2.3,r);c.restoreState()
  if big:
   u,t,*_=pads[r+('.A1' if r=='J1' else '.1')]
   c.setFillColor(HexColor('#F49758'));c.circle(xpt(u),H-ypt(t),3,stroke=0,fill=1)
 for q in ['J2.','J2._']:
  x,y,z,n,w,h=pads[q];c.setFillColor(HexColor(white));c.circle(xpt(x),H-ypt(y),S*w/2,stroke=0,fill=1)
 txt(704,128,'Index',11,teal,'Vera-Bold')
 i=0
 for ref in sorted(parts,key=lambda r:(r[0],int(r[1:]))):
  v,*rest=parts[ref]
  if rest[-1]!=side or ref=='H1':continue
  txt(704,146+15*i,ref,8.2,ink,'Vera-Bold')
  txt(734,146+15*i,v,8.2,muted);i+=1
 txt(27,657,'Use BOM.csv for manufacturer part numbers. Verify placement rotations against the feeder and pad 1 before assembly.',10,ink)
 txt(27,676,'Fit H1 at the far end after reflow. Check the 2.5 mm spacer against the seated module before tightening.',9,muted)
 c.showPage()
c.save()
