import re,json,uuid,csv,math,collections,shutil
from pathlib import Path
root=str(uuid.uuid5(uuid.NAMESPACE_URL,'hub-revA'))
d=json.load(open('parts.json'))
s=open('base.kicad_pcb').read().replace('ESD5V0D5B-TP TBD','WE05D5UC').replace('ESDA25P35-1U1M','ESD1LIN24').replace('(net "H1")','')
stack='(stackup (layer "F.SilkS" (type "Top Silk Screen"))(layer "F.Paste" (type "Top Solder Paste"))(layer "F.Mask" (type "Top Solder Mask")(thickness 0.01))'
for i,n in enumerate(['F.Cu','In1.Cu','In2.Cu','B.Cu']):
 stack+=f'(layer "{n}"(type "copper")(thickness {0.035 if i in (0,3) else 0.0152}))'
 if i<3:stack+=f'(layer "dielectric {i+1}"(type "{"core" if i==1 else "prepreg"}")(thickness {1.065 if i==1 else .2104})(material "FR4")(epsilon_r 4.5)(loss_tangent 0.02))'
stack+='(layer "B.Mask"(type "Bottom Solder Mask")(thickness 0.01))(layer "B.Paste"(type "Bottom Solder Paste"))(layer "B.SilkS"(type "Bottom Silk Screen"))(copper_finish "ENIG")(dielectric_constraints yes))'
s=s.replace("(capping no)","(capping yes)").replace("(filling no)","(filling yes)").replace('(setup','(setup '+stack,1)
import xml.etree.ElementTree as et
notused={(j.get('ref'),j.get('pin')):n.get('name') for n in et.parse('Hub/net.xml').iter('net') if n.get('name').startswith('unconnected-') for j in n.findall('node')}
s=s.replace('exclude_from_pos_files exclude_from_bom','exclude_from_pos_files')
def trim(m):
 text=m[0]
 if '(layer "F.SilkS")' not in text:return text
 def coord(a):
  x,y=float(a[2]),float(a[3])
  if ref=='J5':y=min(y,14.51)
  elif ref=='J1':y=min(y,11.4)
  elif ref in ('J6','J7'):y=min(y,6.9)
  return f'({a[1]} {x} {y})'
 return re.sub(r'\((start|end) ([-.0-9]+) ([-.0-9]+)\)',coord,text)

def insert(f,ref):
 def pad(m):
  n=notused.get((ref,m[1]))
  if not n:return m[0]
  return m[0].replace('(uuid ',f'(net "{n}")(uuid ',1)
 return re.sub(r'\(pad "([^"]+)"[\s\S]*?\n\t\t\)',pad,f)

a=s.split('\n\t(footprint ');s=a[0]
for f in a[1:]:
 ref=f.split('(property "Reference" "')[1].split('"')[0]
 f=insert(f,ref)
 if ref in ['J1','J5','J6','J7']:f=re.sub(r'\(fp_line[\s\S]*?\n\t\t\)',trim,f)
 s+='\n\t(footprint '+f.replace('(property "Reference"',f'(path "/{d[ref][4]}")(sheetname "Root")(sheetfile "Hub.kicad_sch")(property "Reference"',1)
s=s.rstrip()[:-1]
def zone(n,l,x,y,u,v,prio=0):
 return f'(zone(net "{n}")(layer "{l}")(hatch edge 0.5)(priority {prio})(connect_pads yes(clearance 0.18))(min_thickness 0.15)(fill yes(thermal_gap 0.3)(thermal_bridge_width 0.3))(polygon(pts(xy {x} {y})(xy {u} {y})(xy {u} {v})(xy {x} {v}))))\n'
s+=zone('GND','In1.Cu',.45,.45,99.55,79.55)+zone('VIN24','In2.Cu',.45,.45,99.55,79.55)
for l in ['F.Cu','B.Cu']:
 s+=zone('V5',l,.6,48,20,58,1)+zone('RAW',l,79,10,84,18,2)
 for x,k in [(66,'P'),(89,'Q')]:
  for j,(n,y,h) in enumerate([('VO',38,11),('REG',49,4),('SRC',55,5),('IS',62,4),('BUS',66,9)]):
   s+=zone(k+n,l,x-(10 if j==4 else 4),y,x+8.2,y+h,j+1)
s+=zone('SW','F.Cu',5.9,47.9,12.05,52.2,10)
for k,x in [('P',66),('Q',89)]:
 s+=zone(k+'S1','F.Cu',x-3.2,39.1,x-.22,47.8,11)
 s+=zone(k+'S2','F.Cu',x+.22,39.1,x+2.9,47.8,12)
 s+=zone(k+'VO','F.Cu',x+3.35,47.9,x+5.23,52.05,13)
for l in ['F.Cu','B.Cu']:
 s+=zone('AOUT',l,14.5,53.45,24.6,60.75,6)
 s+=zone('ABUS',l,10,59.25,21,65.8,7)
 s+=zone('BOUT',l,22.5,54.8,32,58.95,8)
 s+=zone('BBUS',l,30.05,56.4,35.75,65.7,9)

for x,y,v,z in [(49,18,'HOST   /   DATA',1),(81,26,'24 V   6 A',1),(17,33,'SD',2),(17,38,'FORGE   /   A',1.4),(17,41,'105 W     USB 3.2',.9),(93,30,'SWD',.82),(15,73,'A1',1),(35,73,'A2',1),(57,78,'PD1',.82),(80,78,'PD2',.82)]:
 s+=f'(gr_text "{v}"(at {x} {y} 0)(layer "B.SilkS")(effects(font(size {z} {z})(thickness {z*.16}))(justify mirror)))\n'
def xy(i):return (i%2000/20,i%3200000//2000/20)
length=collections.Counter();vias=collections.Counter();seen=set()
for line in open('lines'):
 n,i,j,w=line.split();i=int(i);j=int(j);w=float(w)
 if (n,min(i,j),max(i,j)) in seen:continue
 seen.add((n,min(i,j),max(i,j)))
 x,y=xy(i);u,v=xy(j)
 if w:
  s+=f'(segment(start {x} {y})(end {u} {v})(width {w})(layer "{"F.Cu" if i<3200000 else "B.Cu"}")(net "{n}"))\n'
  length[n]+=math.hypot(x-u,y-v)
 else:
  s+=f'(via(at {x} {y})(size 0.4)(drill 0.2)(layers "F.Cu" "B.Cu")(net "{n}"))\n';vias[n]+=1
obstacles=[]
for line in open('pads'):
 n,x,y,w,h,t,r,pin=line.split();x,y,w,h=map(float,[x,y,w,h])
 obstacles.append((n if t!='1' else '#',x,y,x,y,w/2,h/2))
for line in open('lines'):
 n,i,j,w=line.split();i=int(i);j=int(j);w=float(w);x,y=xy(i);u,v=xy(j)
 obstacles.append((n if w else '#',x,y,u,v,w/2 if w else .205,-1))
def via(n,x,y):
 global s
 if (n=='QIS' and x>87 and y>66) or (n in ['QVO','PVO'] and y>50):return
 for a,u,v,j,k,w,h in obstacles:
  if a==n:continue
  if h>=0:
   if math.hypot(max(0,abs(x-u)-w),max(0,abs(y-v)-h))<.32:return
  else:
   if x<min(u,j)-w-.32 or x>max(u,j)+w+.32 or y<min(v,k)-w-.32 or y>max(v,k)+w+.32:continue
   t=min(1,max(0,((x-u)*(j-u)+(y-v)*(k-v))/max(1e-9,(j-u)**2+(k-v)**2)))
   if math.hypot(x-u-t*(j-u),y-v-t*(k-v))<w+.32:return
 s+=f'(via(at {x} {y})(size 0.4)(drill 0.2)(layers "F.Cu" "B.Cu")(net "{n}"))\n'
 obstacles.append(('#',x,y,x,y,.205,-1))
for l in open('pads'):
 n,x,y,w,h,t,r,pin=l.split();x,y,w,h=map(float,[x,y,w,h])
 if t!='0':continue
 if n in ['AOUT','BOUT','ABUS','BBUS'] and r[0] in 'JR' or (r=='U7' and n in ['AOUT','BOUT']):via(n,x,y)
 if n=='GND' and w>=1 and h>=1 and r.startswith('U'):
  for i in range(-int(w*.41),int(w*.41)+1):
   for j in range(-int(h*.41),int(h*.41)+1):via(n,x+i,y+j)
 if n in ['QREG','PREG','QIS','PIS','PSRC','QSRC','V5','RAW','VIN24','QVO','PVO'] and (r.startswith(('F','Q','R','L')) or n=='V5' and x<20 or n in ('QVO','PVO') and r.startswith('C')) and h>=.3:
  via(n,x,y)
  if h>1.2:
   for a in [-.59,.59]:via(n,x,y+a)
for x in [66,89]:
 for y in [36.9,39.1]:
  via('VIN24',x-1,y);via('GND',x,y)

path=[(78.5,4.8),(78.5,3.5),(80.7,1.3),(85.3,1.3),(87.5,3.5),(87.5,4.8)]
def legend(x,y,s,z=.85):
 return f'(gr_text "{s}"(at {x} {y} 0)(layer "F.SilkS")(effects(font(size {z} {z})(thickness {round(z*.17,3)}))))\n'
s+=legend(60.5,1.65,'HOST   /   DATA')+legend(69,1.2,'PWR')+legend(74,1.2,'FLT')
s+=legend(65.7,8.9,'24V DC   /   6A',1.2)+legend(65.7,11.2,'CENTER POSITIVE')
s+=legend(82.4,26.1,'FORGE',1.85)+legend(82.4,29,'USB  5G    /    A',.9)+legend(82.4,31.3,'ENGINEERING SAMPLE',.8)
for j,t in enumerate(('3V3','DIO','CLK','RST','GND')):s+=legend(92,21+j*2.54,t)
for x,t in [(26,'A1'),(46,'A2'),(50,'C1'),(64,'PD'),(73,'C2'),(87,'PD')]:s+=legend(x,78.75,t)
for (x,y),(u,v) in zip(path,path[1:]):s+=f'(segment(start {x} {y})(end {u} {v})(width 0.3)(layer "B.Cu")(net "unconnected-(J1-TAB-PadMP)"))'
open('Hub/Hub.kicad_pcb' ,'w').write(s+')\n')
shutil.copy('base.kicad_pro','Hub/Hub.kicad_pro')
out=csv.writer(open('Hub/Pair-review.csv','w'));out.writerow(['Pair','P copper mm','N copper mm','Absolute difference mm','Vias P','Vias N'])
for n in sorted(length):
 if n.endswith('_P') and n[:-1]+'N' in length:
  m=n[:-1]+'N';out.writerow([n[:-2],round(length[n],3),round(length[m],3),round(abs(length[n]-length[m]),3),vias[n],vias[m]])
