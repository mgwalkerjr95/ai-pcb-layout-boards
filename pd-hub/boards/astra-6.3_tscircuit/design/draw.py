"""Vector drawing of the verified tscircuit pin table. Dimensions in points."""
from layout import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfbase.ttfonts import TTFont
import reportlab,reportlab.pdfbase.pdfmetrics as fonts
for name,font in [('Vera','Vera.ttf'),('VeraBold','VeraBd.ttf')]:
 fonts.registerFont(TTFont(name,os.path.join(os.path.dirname(reportlab.__file__),'fonts',font)))
W,H=1400,990
navy='#142F46';teal='#007766';dark='#12283C';grey='#577184';orange='#AF471D';line='#C6D5DE';white='#FFFFFF';blue='#1B5380';pale='#F2F7F9'
c=Canvas('output/Schematic.pdf',pagesize=(W,H))
c.setTitle('Four-port USB hub   /   Pin-level schematic')
def txt(x,y,s,size=11,color=dark,b=False,align='l',maxw=None):
 font='VeraBold' if b else 'Vera';s=str(s)
 if maxw:size=min(size,maxw/max(.01,stringWidth(s,font,1)))
 c.setFillColor(HexColor(color));c.setFont(font,size)
 {'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[align](x,H-y,s)
def ln(x,y,x1,y1,color=line,width=1):
 c.setStrokeColor(HexColor(color));c.setLineWidth(width);c.line(x,H-y,x1,H-y1)
def box(x,y,w,h,fill=white,edge=line,r=4):
 c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor(edge));c.setLineWidth(.8);c.roundRect(x,H-y-h,w,h,r,stroke=1,fill=1)
def head(no,title,note):
 box(0,0,W,9,teal,teal,0)
 txt(42,42,'USB   /   5 Gb/s     +     PD   /   2 × 45 W',13,teal,True)
 txt(W-42,42,'ENGINEERING REVIEW     /     R0     /     100 × 80 mm',12,orange,True,'r')
 txt(42,82,title,29,navy,True);txt(42,107,note,13,grey)
 ln(42,125,W-42,125)
 ln(42,931,W-42,931);txt(42,959,'R0    /    Review only     •     Shared net names connect across all sheets.    ×  indicates an intentionally open terminal.',12,grey)
 txt(W-42,959,f'USB-C PD HUB     /     {no:02d}   of   14',12,navy,True,'r')
def pill(x,y,t,w=60):
 color=grey if t=='GND' else orange if t in ['V33','V12','V5','VIN','JACK','FUSED'] or t.endswith('BUS') else teal
 txt(x,y+3,t,11,color,True,'c',w)
def block(m,x,y,width,dy):
 ref=m['ref'];p=m['pins'];n=(len(p)+1)//2;ht=n*dy+12;gx=x+90;gw=width-180
 txt(x+4,y+12,ref,14,navy,True)
 txt(x+width-5,y+12,m['value'],12,blue,True,'r',width-66)
 box(gx,y+23,gw,ht,pale,'#86A9BC',2)
 for j,u in enumerate(p):
  right=j>=n;sgn=1 if right else -1
  yy=y+29+(.5+(len(p)-1-j if right else j))*dy
  xx=gx+gw if right else gx
  label=u['label'];num=u['num']
  if m['ref'].startswith('J') and label==num:label={'J1':{'1':'CENTER','2':'RETURN'},'J7':dict(zip(map(str,range(1,17)),'D3 CMD VSS VDD CLK VSS D0 D1 D2 WP COM CD SH SH SH SH'.split()))}.get(ref,{}).get(num,label)
  txt(xx-sgn*6,yy+3.4,label,10,navy,False,'r' if right else 'l',gw*.48-6)
  if u['net']=='-':
   for s in [-1,1]:ln(xx+sgn*5,yy+s*3,xx+sgn*11,yy-s*3,orange)
  else:
   ln(xx,yy,xx+sgn*23,yy,teal,.9)
   pill(xx+sgn*55,yy,u['net'],60)
  txt(xx+sgn*11,yy-2.2,num,7.6,grey,False,'c')
 return ht+45
def passive(m,x,y,w):
 r=m['ref'];a,b=[p['net'] for p in m['pins']];v=m['value'];mid=x+w/2
 txt(mid,y-11,r+'    '+v,11.4,navy,True,'c',w-6)
 pill(mid-68,y,a,78);pill(mid+68,y,b,78)
 ln(mid-28,y,mid-12,y,teal);ln(mid+12,y,mid+28,y,teal)
 if r.startswith('C'):
  for i in (-3,3):
   ln(mid+i,y-7,mid+i,y+7,blue,1.7);ln(mid+i,y,mid+i*4,y,teal)
 elif r.startswith('D'):
  ln(mid-12,y,mid-6,y,teal);ln(mid+6,y,mid+12,y,teal)
  ln(mid+6,y-7,mid+6,y+7,blue,1.6)
  ln(mid-6,y-7,mid-6,y+7,blue,1.4)
  for s in [-1,1]:ln(mid-6,y+s*7,mid+6,y,blue,1.4)
  txt(mid+9,y+12,'K',8,grey,True)
  if 'LED' in v:
   for i in [-4,1]:
    ln(mid+i,y+7,mid+i-5,y+12,teal);ln(mid+i-5,y+12,mid+i-2,y+12,teal)
 elif r.startswith('L'):
  c.setStrokeColor(HexColor(blue))
  for j in range(4):c.arc(mid-12+6*j,H-y-3,mid-6+6*j,H-y+3,0,180)
 else:
  box(mid-12,y-4,24,8,white,blue,0)
  if r.startswith('F'):ln(mid-12,y,mid+12,y,blue)
 if m['pkg']=='E63':txt(mid-12,y+12,'+',10,orange,True)
 txt(mid,y+24,m['pkg'],8.4,grey,False,'c')
def node(x,y,w,t,v):
 box(x,y,w,77,pale,'#9BB8C6',6);txt(x+16,y+29,t,15,navy,True,'l',w-32);txt(x+16,y+54,v,12,grey,False,'l',w-32)
head(1,'System interconnect','Self-powered hub    /    Upstream VBUS sense only    /    Host, cascade and reader carry both USB generations')
for x,y,w,t,v in [(45,228,220,'J2   /   COMPUTER','U13   HD3SS3220   •   UFP'),(337,228,200,'U1    USB5744','Primary hub'),(640,178,210,'U14    HD3SS3212','C1   /   CC1 or CC2'),(640,292,210,'U15    HD3SS3212','C2   /   CC1 or CC2'),(337,451,200,'U2    USB5744','Secondary hub'),(640,418,210,'U26    TPS2546','A1   /   CDP and current limit'),(640,524,210,'U27    TPS2546','A2   /   CDP and current limit'),(640,630,210,'U3    GL3224-OIY04','SD   /   25 MHz'),(961,178,348,'J5    USB-C PD 1','U21 + U24    /    5, 9, 15, 20 V'),(961,292,348,'J6    USB-C PD 2','U22 + U25    /    5, 9, 15, 20 V'),(961,418,348,'J3    USB-A 1','5 V    /    1.5 A'),(961,524,348,'J4    USB-A 2','5 V    /    1.5 A'),(961,630,348,'J7    SD card','Full-size socket with detect and WP'),(45,451,220,'U4    STM32G0B1','PD control   /   LED drivers'),(45,604,220,'J8    SWD','VTREF   IO   GND   CLK   RST')]:node(x,y,w,t,v)
ln(265,266,337,266,teal,2);txt(301,257,'PC',11,teal,True,'c')
ln(438,305,438,451,teal,2);txt(450,385,'P1   CAS',12,teal,True)
ln(155,528,155,604,blue,1.5)
for y,h,k,i in [(216,249,3,571),(330,282,4,587),(456,471,3,585),(562,492,4,602),(668,513,1,562)]:
 ln(537,h,i,h,teal,1.8);ln(i,h,i,y,teal,1.8);ln(i,y,640,y,teal,1.8);ln(850,y,961,y,teal,1.8);txt(545,h-6,'P'+str(k),10,teal,True)
ln(42,744,W-42,744);txt(45,778,'POWER DISTRIBUTION',13,teal,True)
for i,(t,v) in enumerate([('J1   /   24 V DC','6 A input   •   F1, Q1, D2'),('U5   /   V5','USB-A, reader, VCONN, bias'),('U6, U7   /   V33, V12','Logic and hub cores'),('U21, U22   /   PD','Independent buck-boost stages')]):node(45+i*332,807,307,t,v)
c.showPage()
notes=['V5 and V33 use independent LMR51450 stages. V12 is the 1.2 V core rail. J1 is centre positive.','Port 1 feeds U2. Port 2 is strapped off. Ports 3 and 4 feed the two PD muxes.','Port 1 feeds U3. Port 2 is strapped off. Ports 3 and 4 connect to the charging downstream ports.','GL33, GL12 and UHS are local to the reader. CARD is its switched SD supply.','J2 VBUS feeds R11, R26 and D3 only. PORT is strapped to GND for UFP mode.','Use the inactive CC path for VCONN only. The attach and contract indicators have separate MCU outputs.','Address 0x74. Set the voltage and current limits before enabling U24. C1DIS controls Q2.','Use the inactive CC path for VCONN only. The attach and contract indicators have separate MCU outputs.','Address 0x75. Set the voltage and current limits before enabling U25. C2DIS controls Q3.','CDP mode uses all four configuration inputs high. A1STAT and A1I feed the MCU.','CDP mode uses all four configuration inputs high. A2STAT and A2I feed the MCU.','UCPD1 uses PA8 and PB15. UCPD2 uses PD0 and PD2. SWDIO and SWCLK share the target reference.','LED drive is active low. PD1 and PD2 indicate explicit contracts. K denotes cathode.']
for j,title in enumerate(db['pages']):
 head(j+2,title,notes[j])
 group=[m for m in parts if m['section']==j+1];ics=[m for m in group if len(m['pins'])>2];sm=[m for m in group if m not in ics]
 count=2 if len(ics)>1 else 1
 if not ics:count=0
 wi=338 if len(sm)>18 else 430
 if len(ics)<3 and len(sm)<26:wi=455
 y=[159]*count
 for m in sorted(ics,key=lambda m:-len(m['pins'])):
  i=y.index(min(y));y[i]+=block(m,42+i*wi,y[i],wi-14,16.5)
 assert max(y or [0])<=945,(j,y)
 start=42+wi*count+8
 if ics:ln(start-9,149,start-9,908)
 nc=int((W-start-40)/208)
 width=(W-start-40)/nc
 nr=math.ceil(len(sm)/nc);gap=min(89,740/nr)
 for i,m in enumerate(sm):passive(m,start+width*(i%nc),181+(i//nc)*gap,width)
 assert gap>=46,(j,gap,nc)
 c.showPage()
c.save()
