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
a=s.split('\n\t(footprint ');s=a[0]
for f in a[1:]:
 ref=f.split('(property "Reference" "')[1].split('"')[0]
 s+='\n\t(footprint '+f.replace('(property "Reference"',f'(path "/{d[ref][4]}")(sheetname "Root")(sheetfile "Hub.kicad_sch")(property "Reference"',1)
s=s.rstrip()[:-1]
def zone(n,l,x,y,u,v,prio=0):
 return f'(zone(net "{n}")(layer "{l}")(hatch edge 0.5)(priority {prio})(connect_pads yes(clearance 0.18))(min_thickness 0.15)(fill yes(thermal_gap 0.3)(thermal_bridge_width 0.3))(polygon(pts(xy {x} {y})(xy {u} {y})(xy {u} {v})(xy {x} {v}))))\n'
s+=zone('GND','In1.Cu',.45,.45,99.55,79.55)+zone('VIN24','In2.Cu',.45,.45,99.55,79.55)
for l in ['F.Cu','B.Cu']:
 s+=zone('V5',l,.6,48,20,58,1)+zone('RAW',l,79,10,84,18,2)
 for x,k in [(66,'P'),(89,'Q')]:
  for j,(n,y,h) in enumerate([('VO',38,11),('REG',49,4),('SRC',55,5),('IS',62,4),('BUS',66,9)]):
   s+=zone(k+n,l,x-(10 if j==4 else 4),y,x+7,y+h,j+1)
for x,y,v,z in [(49,18,'HOST   /   DATA',1),(81,26,'24 V   6 A',1),(17,33,'SD',2),(17,38,'FORGE   /   A',1.4),(17,41,'105 W     USB 3.2',.9),(93,30,'SWD',.7),(15,73,'A1',1),(35,73,'A2',1),(57,78,'PD1',.7),(80,78,'PD2',.7)]:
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
open('Hub/Hub.kicad_pcb','w').write(s+')\n')
shutil.copy('base.kicad_pro','Hub/Hub.kicad_pro')
out=csv.writer(open('Hub/Pair-review.csv','w'));out.writerow(['Pair','P copper mm','N copper mm','Absolute difference mm','Vias P','Vias N'])
for n in sorted(length):
 if n.endswith('_P') and n[:-1]+'N' in length:
  m=n[:-1]+'N';out.writerow([n[:-2],round(length[n],3),round(length[m],3),round(abs(length[n]-length[m]),3),vias[n],vias[m]])
