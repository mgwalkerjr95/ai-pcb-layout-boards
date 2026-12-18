from copper import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
import reportlab,reportlab.pdfbase.pdfmetrics as fonts
for name,font in [('Vera','Vera.ttf'),('VeraBold','VeraBd.ttf')]:
 fonts.registerFont(TTFont(name,os.path.join(os.path.dirname(reportlab.__file__),'fonts',font)))
path=sys.argv[1]
load(path+'/wires.json')
route=json.load(open(path+'/Hub.circuit.json'))
ring=lambda s:[(p['x'],p['y']) for p in s['vertices']]
for r in route:
 if r['type']=='pcb_copper_pour':
  b=r['brep_shape']
  zones.append((nets[r['source_net_id']]['name'],r['layer'],Polygon(ring(b['outer_ring']),[ring(h) for h in b['inner_rings']])))
pdf=Canvas(sys.argv[2],pagesize=(1400,1040));pdf.setTitle('Hub R0   /   Placement and copper')
def paint(color):pdf.setFillColor(HexColor(color))
def label(x,y,t,s,c='#142F46',bold=False,center=False):
 paint(c);pdf.setFont('VeraBold' if bold else 'Vera',s)
 if center:pdf.drawCentredString(x,y,t)
 else:pdf.drawString(x,y,t)
def poly(g,color):
 paint(color);p=pdf.beginPath()
 for b in [g.exterior,*g.interiors]:
  u=list(b.coords);p.moveTo(*u[0])
  for x,y in u[1:]:p.lineTo(x,y)
  p.close()
 pdf.drawPath(p,fill=1,stroke=0,fillMode=0)
def circ(x,y,d,c):
 paint(c);pdf.circle(x,y,d/2,stroke=0,fill=1)
def shade(n):
 if hs(n):return '#93EAF5'
 if n=='GND':return '#286355'
 if category(n) in ('feed','power'):return '#DB8750'
 return '#8AACA3'
ob=list(objects())
for j,l in enumerate(['map']+layers+['pairs']):
 paint('#007766');pdf.rect(0,1032,1400,8,stroke=0,fill=1)
 label(45,995,'USB-C PD HUB     /     R0       •       100 × 80 mm       •       TOP VIEW',14,'#007766',True)
 label(45,950,['Component locations','L1    /    Component side','L2    /    Ground and signals','L3    /    Power and signals','L4    /    Solder side','5 Gb/s interconnects    /    All layers'][j],30,bold=True)
 label(45,914,'Computer and supply at top    /    Card slot at left    /    USB-A and PD at bottom',14,'#547084')
 label(1110,951,'REVIEW ONLY',17,'#AF471D',True)
 label(1110,920,'SHEET    %02d   /   06'%(j+1),12,'#547084')
 legend=([('Connectors','#276D73'),('ICs and switches','#244A68'),('LEDs','#D75742'),('Other parts','#526A73')] if not j else [('Positive leg','#93EAF5'),('Negative leg','#F5986D'),('Transition','#FFDD92')] if l=='pairs' else [('Ground','#286355'),('Power','#DB8750'),('SuperSpeed','#93EAF5'),('Other nets','#8AACA3'),('Pads and vias','#FFDD92')])
 for k,(text,color) in enumerate(legend):
  y=820-36*k;paint(color);pdf.roundRect(1110,y,18,18,3,stroke=0,fill=1);label(1140,y+3,text,14)
 notes=['J1    24 V barrel','J2    Computer','J3    USB-A 1','J4    USB-A 2','J5    USB-C PD 1','J6    USB-C PD 2','J7    Full-size SD','J8    SWD','','D6    Power','D7    Fault','D8    Computer','D9    USB-A 1','D10  USB-A 2','D11  USB-C 1','D12  Contract 1','D13  USB-C 2','D14  Contract 2']
 for k,text in enumerate(notes):label(1110,574-25*k,text,14)
 label(45,36,'Reference origin at board centre    /    mm    /    3.2 mm mounting holes on a 92 × 72 mm pattern    /    Drawing for inspection only',13,'#547084')
 pdf.saveState();pdf.translate(550,480);pdf.scale(10,10)
 paint('#ECF2F4' if l=='map' else '#102B33');pdf.rect(-50,-40,100,80,stroke=0,fill=1)
 for k,n,ll,g in reversed(ob):
  if l=='map':
   if k in pads:poly(g,'#9BAEBA')
  elif l=='pairs':
   if hs(n):poly(g,'#FFDD92' if k.startswith('v') else '#93EAF5' if n.endswith('P') else '#F5986D')
  elif l in ll:poly(g,'#FFDD92' if k in pads or k.startswith('v') else shade(n))
 if l=='map':
  for m in parts:
   key=m['ref'];x=m['x'];y=m['y'];p=m['pins']
   a,b=[max(abs(i[t])+i[s]/2 for i in p) for t,s in [('x','w'),('y','h')]]
   if key in ('J3','J4'):b=7.7;y-=4.65
   if key=='J7':a=14.7
   if key=='J1':b=8.4
   color=legend[0 if key[0]=='J' else 1 if key[0] in 'UQ' else 2 if 'LED' in m['value'] else 3][1]
   paint(color);pdf.setStrokeColor(HexColor('#FFFFFF'));pdf.setLineWidth(.045);pdf.roundRect(x-a,y-b,2*a,2*b,.07,stroke=1,fill=1)
   pdf.saveState();pdf.translate(x,y)
   if a<b:pdf.rotate(90)
   size=min(min(a,b)*1.32,max(a,b)*2/(len(key)*.85),1.42)
   label(0,-size*.35,key,size,'#FFFFFF',True,True);pdf.restoreState()
   if len(p)>2:
    pin=next((t for t in p if t['num'] in ('1','A1')),p[0]);circ(m['x']+pin['x'],m['y']+pin['y'],.21,'#FFDF89')
 else:
  for n,x,y in vias:
   if l!='pairs' or hs(n):circ(x,y,.2,'#0E2133')
  for p in pads.values():
   if p['drill']:poly(pshape(dict(p,w=max(p['drill'],p['slot']) if p['w']>p['h'] else p['drill'],h=max(p['drill'],p['slot']) if p['w']<=p['h'] else p['drill'])),'#0E2133')
 for h in of('pcb_hole'):circ(h['x'],h['y'],h['hole_diameter'],'#FFFFFF')
 pdf.restoreState();pdf.showPage()
pdf.save()
