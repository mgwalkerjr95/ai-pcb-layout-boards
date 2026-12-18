from design import *
from pathlib import Path
def value(p):
 if p.id in ['C105362','C350012','C2833309','C99548','C3911753','C3911513','C96890','C2286','C12624','C2288','C9006','C134092','C5355286','C53055675','C436349','C1974707']:
  return dict(zip('C105362 C350012 C2833309 C99548 C3911753 C3911513 C96890 C2286 C12624 C2288 C9006 C134092 C5355286 C53055675 C436349 C1974707'.split(),['10mΩ 1W','100u 35V','220u 10V','7A','6.8uH','4.7uH','1uH','RED','GREEN','BLUE','25MHz','USB-C 105450','USB-A 692122','SWD 1x5','TPD1E05U06','ESDA25P35']))[p.id]
 if p.r[0]=='R':return re.search(r'[0-9.]+[kM]?Ω',stock[p.id]['description']).group()
 if p.r[0]=='C':
  des=stock[p.id]['description'];return re.search(r'[0-9.]+[nup]F',des).group()+' '+re.search(r'[0-9]+V',des).group()
 return p.val

base=Path('..');lib=base/'Strait.pretty';lib.mkdir(exist_ok=True)
def name(p):
 return re.sub('[^a-zA-Z0-9_.+-]','_',p.val)+'_'+str((p.a%4)*90)+('B' if p.z else '')
def foot(p,board):
 z='BF'[1-p.z]; x,y=p.x,p.y
 def layer(l):return z+'.'+l
 a=f'(footprint "{("Strait:" if board else "")+name(p)}" '
 if not board:a+='(version 20240108)(generator "pcbnew")'
 a+=f'(layer "{z}.Cu")'
 if board:a+=f'(at {x} {y})(uuid "{uid("pcb"+p.r)}")(path "/{uid(p.group)}/{uid(p.r)}")'
 for key,val in [('Reference',p.r if board else 'REF**'),('Value',value(p)),('MPN',p.val),('LCSC',p.id)]:
  a+=f'(property "{key}" "{val}" (at 0 0)(layer "{z}.Fab")(hide yes)(effects(font(size 0.7 0.7)(thickness 0.12))))'
 ar,br,W,H,_,_=p.box();W-=p.mar;H-=p.mar
 if p.r[0]!='H':
  for l,w,co in [('Fab',.08,0),('CrtYd',.05,.08)]:
   a+=f'(fp_rect(start {-W/2-co} {br-y-H/2-co})(end {W/2+co} {br-y+H/2+co})(stroke(width {w})(type solid))(fill none)(layer "{z}.{l}"))'
  mir="(justify mirror)" if p.z else "";a+=f'(fp_text user "${{REFERENCE}}"(at 0 0)(layer "{z}.Fab")(effects(font(size {min(.7,W/5)} {min(.7,W/5)})(thickness 0.08)){mir}))'
  if p.r[0] in 'QUJCDY':
   pin=next((i for i in p.pins() if i[0]),None)
   u,vv=pin[1]-x,pin[2]-y
   a+=f'(fp_circle(center {u} {vv})(end {u+.1} {vv})(stroke(width .05)(type solid))(fill solid)(layer "{z}.Fab"))'
 for k,xx,yy,w,h,j,m,o,t in p.pins():
  kind='smd' if not j else ('thru_hole' if k else 'np_thru_hole')
  shp='rect' if not o else 'circle' if w==h else 'oval'
  dd='' if not j else f'(drill {j})' if j==m else f'(drill oval {j} {m})'
  ly='"*.Cu" "*.Mask"' if j else f'"{z}.Cu" "{z}.Paste" "{z}.Mask"'
  if not j and p.r[0] in 'UQ' and w*h>2 and w>=1 and h>=1:
   nx,ny=math.ceil(w/1.55),math.ceil(h/1.55)
   ly=f'"{z}.Cu" "{z}.Mask"'
   for i in range(nx):
    for jj in range(ny):
     ax=xx-x+((i+.5)/nx-.5)*w;ay=yy-y+((jj+.5)/ny-.5)*h
     a+=f'(pad "" smd rect (at {ax:.5f} {ay:.5f})(size {w*.8/nx:.5f} {h*.8/ny:.5f})(layers "{z}.Paste"))'
  if k and t==N:t=nc(p,k)
  nn='' if t==N or not board else f'(net {nets[t]} "{t}")'
  a+=f'(pad "{k}" {kind} {shp}(at {xx-x:.5f} {yy-y:.5f})(size {w} {h}){dd}(layers {ly}){nn})\n'
 return a+')\n'
nets={t:i+1 for i,t in enumerate(net)}
def nc(p,k):
 pn=p.names[k].replace('USB3DN_','SS').replace('USB2DN_','HS').split('/PRT_DIS')[0].replace('USB2UP_','UP_').replace('USB3UP_','UP_').replace('/','{slash}')
 return 'unconnected-('+p.r+'-'+pn+'-Pad'+k+')'
for p in parts:
 for k,t in p.n.items():
  if t==N:nets[nc(p,k)]=len(nets)+1
out=open('../Strait.kicad_pcb','w')
def pr(s):print(s,file=out)
pr('''(kicad_pcb (version 20240108)(generator "pcbnew")
(general (thickness 1.6))(paper "A4")
(title_block (title "STRAIT    /    PD45 x 2     •     USB 3.2 Gen 1")(rev "A0")(date "2026-12-17"))
(layers (0 "F.Cu" signal)(1 "In1.Cu" power "GND")(2 "In2.Cu" power "Rails")(31 "B.Cu" signal)
 (34 "B.Paste" user)(35 "F.Paste" user)(36 "B.SilkS" user "B.Silkscreen")(37 "F.SilkS" user "F.Silkscreen")(38 "B.Mask" user)(39 "F.Mask" user)(40 "Dwgs.User" user "User.Drawings")(44 "Edge.Cuts" user)(46 "B.CrtYd" user "B.Courtyard")(47 "F.CrtYd" user "F.Courtyard")(48 "B.Fab" user)(49 "F.Fab" user))
(setup (stackup
(layer "F.SilkS"(type "Top Silk Screen"))
(layer "F.Paste"(type "Top Solder Paste"))
(layer "F.Mask"(type "Top Solder Mask")(thickness 0.01524))
(layer "F.Cu"(type "copper")(thickness 0.035))
(layer "dielectric 1"(type "prepreg")(thickness 0.2104)(material "FR4 7628")(epsilon_r 4.4)(loss_tangent 0.02))
(layer "In1.Cu"(type "copper")(thickness 0.0152))
(layer "dielectric 2"(type "core")(thickness 1.065)(material "FR4")(epsilon_r 4.6)(loss_tangent 0.02))
(layer "In2.Cu"(type "copper")(thickness 0.0152))
(layer "dielectric 3"(type "prepreg")(thickness 0.2104)(material "FR4 7628")(epsilon_r 4.4)(loss_tangent 0.02))
(layer "B.Cu"(type "copper")(thickness 0.035))
(layer "B.Mask"(type "Bottom Solder Mask")(thickness 0.01524))
(layer "B.Paste"(type "Bottom Solder Paste"))
(layer "B.SilkS"(type "Bottom Silk Screen"))
(copper_finish "ENIG")(dielectric_constraints yes))
(pad_to_mask_clearance 0))
(gr_rect(start 0 0)(end 100 80)(stroke(width .05)(type solid))(fill none)(layer "Edge.Cuts"))''')
for k,num in nets.items():pr(f'(net {num} "{k}")')
for p in parts:
 pr(foot(p,True))
 (lib/(name(p)+'.kicad_mod')).write_text(foot(p,False))
def txt(x,y,s,h,z='F',ang=0):
 pr(f'(gr_text "{s}"(at {x} {y} {ang})(layer "{z}.SilkS")(effects(font(size {h} {h})(thickness {round(max(.12,h*.15),3)}))'+('(justify mirror)' if z=='B' else '')+'))')
for x,y,t,h in labels:txt(x,y,t,h)
for args in [(18,3.25,'STRAIT',2),(18,6.2,'5 Gb/s   /   PD 45',.86),(30,3.5,'HOST',.9),(73,2,'24V',.95),(88.7,5,'6A',.82),(3.1,13,'SD',1,'B'),(24,71,'C1',1.25),(50,71,'C2',1.25),(52,76,'A1',1.1),(72,76,'A2',1.1),(50,76,'STRAIT    /    01     +     A0',1.3,'B'),(12,11,'SD   /   UHS-I',.95,'B'),(80,8,'24 V DC    6 A   +TIP',1,'B'),(17,56,'C1  /  45 W',1.1,'B'),(42,56,'C2  /  45 W',1.1,'B'),(62,72,'A1   CDP',1.1,'B'),(83,72,'A2   CDP',1.1,'B'),(43,10,'HOST   /   DATA',.9,'B')]:txt(*args)
from shapely.geometry import box,Point
from shapely import STRtree
def silk_marks():
 masks=[];obst=[]
 for p in parts:
  x,y,w,h,z,r=p.box()
  if z!=1:obst.append(box(x-w/2,y-h/2,x+w/2,y+h/2))
  for k,u,t,w,h,j,m,o,n in p.pins():
   if p.z and not j:continue
   masks.append(box(u-w/2,t-h/2,u+w/2,t+h/2))
 for x,y,t,h in labels:obst.append(box(x-len(t)*h*.6-.3,y-h*.65-.3,x+len(t)*h*.6+.3,y+h*.65+.3))
 for (x,y,u,t) in [(0,0,36,8),(48,0,74,9),(86,0,100,12),(21.3,69,27,73),(47,69,53,73),(50,74,94,79)]:obst.append(box(x,y,u,t))
 for ref in ['U4','U6','U7','U8','U1','U2','U3','U5','U9','U10','U11','U12','U13','U14','U15','U16','U17','U18','U19','Q1','Q2','Q3','Q4','D1','D2','D3','D17','D28','D29','D41','D42','D50','D58','C1','C130','C133','J2']:
  p=next(p for p in parts if p.r==ref)
  x,y=p.pin(1);xx,yy=p.x,p.y
  opts=[]
  for a in range(36):
   for rad in (.6,.8,1,1.2,1.4,1.6,1.8):
    u=round(x+math.cos(math.pi*a/18)*rad,3);t=round(y+math.sin(math.pi*a/18)*rad,3)
    if .7<u<99.3 and .7<t<79.3:opts.append((rad-math.dist((u,t),(xx,yy))*.5,u,t))
  arr=STRtree(obst+masks)
  for _,u,t in sorted(opts):
   if len(arr.query(Point(u,t),predicate='dwithin',distance=.34)):continue
   pr(f'(gr_circle(center {u} {t})(end {u+.15} {t})(stroke(width .12)(type solid))(fill yes)(layer "F.SilkS"))')
   obst.append(Point(u,t).buffer(.3));break
 for p in parts:
  if p.r[0] not in 'UQLFY' and p.r not in ('C1','C130','C133'):continue
  x,y,w,h,z,r=p.box();a=.74;b=(len(r)*.83+.25)/2
  arr=STRtree(obst+masks)
  opts=[]
  for i in range(4):
   for j in [0,.75,-.75,1.5,-1.5,2.25,-2.25]:
    for k in [-1,1]:
     opts.extend([(i+abs(j),x+j,y+k*(h/2+a+.42*i)),(i+.25+abs(j),x+k*(w/2+b+.42*i+.22),y+j)])
  for _,u,t in sorted(opts):
   if not (b+.5<u<99.5-b and 1.2<t<78.8):continue
   rect1=box(u-b,t-.55,u+b,t+.55)
   if len(arr.query(rect1,predicate='dwithin',distance=.16)):continue
   txt(round(u,3),round(t,3),r,a);obst.append(rect1);break
silk_marks()

for line in open(sys.argv[1] if len(sys.argv)>1 else 'routes'):
 t,x,y,u,l,z,w=line.split();i=nets[t]
 if z=='4':pr(f'(via(at {x} {y})(size {w})(drill 0.15)(layers "F.Cu" "B.Cu")(net {i}))')
 else:pr(f'(segment(start {x} {y})(end {u} {l})(width {w})(layer "{["F.Cu","B.Cu","In2.Cu"][int(z)]}")(net {i}))')
def zone(t,z,pts,pri=1,clr=.16):
 pr(f'(zone(net {nets[t]})(net_name "{t}")(layer "{z}.Cu")(hatch edge 0.5)(priority {pri})(connect_pads yes(clearance {clr}))(min_thickness 0.15)(fill yes(thermal_gap .25)(thermal_bridge_width .3))(polygon(pts'+''.join(f'(xy {x} {y})' for x,y in pts)+')))')
def rect(x,y,u,t):return [(x,y),(u,y),(u,t),(x,t)]
zone('GND','In1',rect(0,0,100,80))
zone('V5','In2',rect(0,0,100,80),1,.12)
zone('VIN24','In2',[(0,0),(100,0),(100,25),(76,25),(76,17),(40,17),(40,60),(0,60)],2)
zone('V12','In2',[(40,26),(52,26),(52,29),(85,29),(85,48),(40,48)],3,.11)
zone('V33','B',rect(20,10,99.6,53),1,.4)
zone('V5','F',rect(65.5,17,74.2,26.5),2,.2)
zone('VIN24','F',rect(76,13,80.2,16.5),2,.2)
zone('VIN24','F',rect(83,19.5,91.5,23.5),2,.2)
zone('SW5','F',rect(76.8,20.9,80.85,22.95),2,.15)
zone('V12','F',rect(79,34.95,84.5,38.9),2,.17)
zone('V33','F',rect(93,34.95,98,38.9),2,.17)
for i in [1,2]:
 x=10 if i==1 else 35;y=51 if i==1 else 48
 zone('VIN24','F',rect(x-5.5,y+1.85,x-.6,y+3.68),2,.17)
 zone('RAW'+str(i),'F',rect(x+.55,y+1.85,x+7.4,y+3.68),2,.17)
 zone('REG'+str(i),'F',rect(x-8,y+6.7,x+2.5,y+9),2,.17)
 x=16 if i==1 else 42
 zone('VBUS'+str(i),'F',[(x-5.5,64.8),(x-3.32,64.8),(x-3.32,71.25),(x+1.65,71.8),(x+1.65,76),(x-5.5,76)],2,.15)
 x=3.2 if i==1 else 31
 zone('SRC'+str(i),'F',rect(x-1.34,59.6,x+1.34,61.99),3,.16)
 zone('IS'+str(i),'F',rect(x-1.34,62.1,x+1.34,65.2),3,.16)

pr(')')
Path('../fp-lib-table').write_text('(fp_lib_table\n (version 7)\n (lib (name "Strait")(type "KiCad")(uri "${KIPRJMOD}/Strait.pretty")(options "")(descr "Strait project footprints")))')
pro=json.load(open(os.environ['K']+'/template/kicad.kicad_pro'))
settings=pro['board']['design_settings']
settings['rules']={'min_clearance':.1,'min_track_width':.1,'min_via_diameter':.35,'min_through_hole_diameter':.15,'min_via_annular_width':.099,'min_hole_clearance':.15,'min_hole_to_hole':.2,'min_copper_edge_clearance':.3,'min_silk_clearance':.1,'min_text_height':.7,'min_text_thickness':.1}
pro['net_settings']={'meta':{'version':3},'classes':[dict(name=k,clearance=.10,track_width=w,via_diameter=.35,via_drill=.15,diff_pair_width=.245,diff_pair_gap=.155,diff_pair_via_gap=.25) for k,w in [('Default',.15),('USB90',.245),('Supply',.75)]],'netclass_patterns':[{'netclass':'USB90','pattern':'*_P'},{'netclass':'USB90','pattern':'*_N'}]+[{'netclass':'Supply','pattern':k} for k in [g,'V12','V5','V33','VIN24','VBUS1','VBUS2']]}
pro['meta']['filename']='Strait.kicad_pro'
Path('../Strait.kicad_pro').write_text(json.dumps(pro,indent=2))
