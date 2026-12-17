"""Publish a pin-complete vector drawing directly from tscircuit source ports and nets."""
import json,sys,csv
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from collections import defaultdict
import reportlab,pathlib
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for name in ['Vera','VeraBd']:
 pdfmetrics.registerFont(TTFont(name,str(pathlib.Path(reportlab.__file__).parent/'fonts'/(name+'.ttf'))))
d=json.load(open(sys.argv[1] if len(sys.argv)>1 else "dist/index/circuit.json"))
def entries(t):return [a for a in d if a['type']==t]
sc={a['source_component_id']:a['name'] for a in entries('source_component')}
comp={a['name']:a for a in entries('source_component')}
nets={a['source_net_id']:a['name'] for a in entries('source_net')}
links={a['connected_source_port_ids'][0]:nets[a['connected_source_net_ids'][0]] for a in entries('source_trace')}
pins=defaultdict(dict)
for p in entries('source_port'):
 pins[sc[p['source_component_id']]][p['pin_number']]=(p['name'],links.get(p['source_port_id'],'NC'))
with open('release/pins.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['Ref','Pin','Function','Net'])
 for r,pp in pins.items():
  for i,(a,n) in sorted(pp.items()):w.writerow([r,i,a,n])
c=canvas.Canvas('release/schematic.pdf',pagesize=(1190,842))
c.setTitle('NVMe 2280   /   A0   /   Schematic')
ink='#122E47';grey='#51677A';teal='#007468';blue='#16588D';rust='#B0461F';pale='#F1F6F9'
def txt(x,y,t,size=10,col=ink,b=False,align=0):
 c.setFillColor(HexColor(col)); c.setFont('VeraBd' if b else 'Vera',size)
 [c.drawString,c.drawCentredString,c.drawRightString][align](x,y,str(t))
def line(x,y,a,b,color=teal,w=1):
 c.setStrokeColor(HexColor(color));c.setLineWidth(w);c.line(x,y,a,b)
def box(x,y,w,h,fill=pale):
 c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor(ink));c.setLineWidth(.85);c.rect(x,y,w,h,fill=1,stroke=1)
def header(n,head,sub):
 txt(36,799,'NVMe   /   2280',14,teal,True);txt(228,797,head,22,ink,True);txt(1152,799,'A0     /     %02d    of    02'%n,12,grey,True,2)
 line(36,778,1153,778,ink,1.6);txt(36,757,sub,11,grey)
 line(36,42,1153,42,ink);txt(36,22,'USB-C    /    PCIe x2     +     M-key socket                          Engineering review     •     Firmware and electrical validation required',10,grey)
 txt(1153,22,'Generated from tscircuit    /    45 components    /    50 nets',10,teal,True,2)
def title(x,y,text):
 txt(x,y,text,13,ink,True)
def color(n):
 return grey if n in ['NC','GND'] else rust if n in ['VBUS','V1V0','V3V3','LDO33','LX','SW'] else teal
def label(x,y,n,side):
 col=color(n);end=x+side*20
 line(x,y,end,y,col)
 if n=='NC':
  line(end-3,y+3,end+3,y-3,grey);line(end+3,y+3,end-3,y-3,grey)
 else:
  line(end,y,end-side*4,y-3,col);line(end,y,end-side*4,y+3,col)
  txt(end+side*5,y-3.3,n,10,col,True,0 if side>0 else 2)
def chip(ref,x,y,order,step=16,w=144):
 a,b=order;h=max(len(a),len(b))*step+10
 title(x-w/2,y+16,ref+'    /    '+comp[ref]['manufacturer_part_number'])
 box(x-w/2,y-h,w,h)
 for side,nums in [(-1,a),(1,b)]:
  for k,i in enumerate(nums):
   u=x+side*w/2;v=y-5-step*(k+.5)
   alias,n=pins[ref][i]
   if ref=='J2':
    alias='TAB' if i>75 else ('-' if n=='NC' else '3V3' if n=='V3V3' else n.replace('PR','PER'))
   if ref=='J1':alias=['GND','TX1+','TX1-','VBUS','CC1','D+','D-','SBU1','VBUS','RX2-','RX2+','GND','GND','TX2+','TX2-','VBUS','CC2','D+','D-','SBU2','VBUS','RX1-','RX1+','GND','CASE','CASE','CASE','CASE'][i-1]
   txt(u-side*5,v-3,pins[ref][i][0] if ref=='J1' else i,9,grey,False,0 if side<0 else 2)
   txt(u-side*29,v-3,alias,9,ink,True,0 if side<0 else 2)
   label(u,v,n,side)
def passive(ref,x,y):
 q=comp[ref];v=next(q[k] for k in q if k.startswith('display_')).replace('Ω',' ohm')
 txt(x,y+11,ref+'    '+v,10,ink,True,1);label(x-28,y,pins[ref][1][1],-1);label(x+28,y,pins[ref][2][1],1)
 if ref[0]=='C':
  for s in (-1,1):line(x+3*s,y-8,x+3*s,y+8,blue,1.9);line(x+3*s,y,x+s*28,y)
 if ref[0]=='R':
  line(x-28,y,x-15,y);line(x+15,y,x+28,y);box(x-15,y-4,30,8,'#FFFFFF')
 if ref[0]=='L':
  line(x-28,y,x-18,y);line(x+18,y,x+28,y)
  c.setStrokeColor(HexColor(blue))
  for k in range(4):c.arc(x-18+k*9,y-5,x-9+k*9,y+5,0,180)
header(1,'Bridge and interfaces','Identical net names connect across both sheets. Arrows denote net labels. Crosses mark unused contacts. Signal direction follows the bridge.')
chip('J1',200,702,[list(range(1,13))+[25,26],list(range(13,25))+[27,28]],17,160)
chip('U1',582,702,[list(range(1,34)),list(range(34,66))],17,180)
chip('J2',977,702,[[i for i in sorted(pins['J2']) if i%2],[i for i in sorted(pins['J2']) if not i%2]],16,166)
title(48,404,'AC coupling    /    bridge transmitters')
for i in range(8):passive('C'+str(i+1),199,368-i*39)
txt(460,87,'U1    /    exposed pad 65 to GND',10,grey)
txt(460,68,'LDO33 is local to pin 19.',10,grey)
txt(823,87,'J2    /    positions 59 through 66 form the key.',10,grey)
txt(823,68,'76 and 77 designate the two metal anchors.',10,grey)
c.showPage()
header(2,'Power, clock and configuration','V3V3 is shared by the socket, I/O and flash. The JMS583 supplies V1V0 through L2. All capacitances are nominal.')
title(48,706,'01   /   Shared 3.3 V rail')
title(435,706,'02   /   Core and decoupling')
title(823,706,'03   /   Boot and timing')
chip('U2',198,650,[[1,2,3],[6,5,4]],21,158)
chip('U3',979,650,[[1,2,3,4],[8,7,6,5]],21,160)
chip('Y1',979,410,[[1,2],[3,4]],22,160)
for x,ystart,step,names in [(198,537,39,'C14 C13 L1 C15 C16 R9 R10'),(585,653,39,'L2 C17 C20 C21 C22 C23 C18 C19 C24 C25 C26 C27'),(979,519,40,'R8 C10'),(979,320,39,'C11 C12 R6 C9 R3 R7')]:
 for k,n in enumerate(names.split()):passive(n,x,ystart-k*step)
title(48,241,'04   /   Type-C and VBUS detect')
for k,n in enumerate(['R1','R2','R4','R5']):passive(n,198,207-39*k)
txt(440,159,'Bring-up checks',12,ink,True)
for k,v in enumerate(['Use a 5 V source advertising 3 A for full load.','Verify U1 reset timing and crystal load on hardware.','Program U3 with a compatible JMS583 image.']):txt(440,132-k*19,v,10,grey)
c.showPage();c.save()
