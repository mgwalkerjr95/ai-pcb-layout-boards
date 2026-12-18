from design import *
from shapely import box,LineString,Point,STRtree
import shapely,numpy as np
base='Delta'
root=uid('root')
a=json.load(open(os.environ['K']+'/template/kicad.kicad_pro'))
a['meta']['filename']=base+'.kicad_pro'
a['board']['design_settings']['rules']=dict(min_clearance=.1,min_track_width=.1,min_via_diameter=.45,min_through_hole_diameter=.2,min_via_annular_width=.125,min_hole_clearance=.2,min_hole_to_hole=.25,min_copper_edge_clearance=.25)
a['net_settings']=dict(meta=dict(version=3),classes=[dict(name=n,clearance=.1,track_width=w,via_diameter=.45,via_drill=.2,diff_pair_width=.26,diff_pair_gap=.16,diff_pair_via_gap=.3) for n,w in [('Default',.15),('USB',.25),('Supply',.8)]],netclass_patterns=[{'netclass':'USB','pattern':'*_'+z} for z in 'PN']+[{'netclass':'Supply','pattern':z} for z in [P,V,W,F,'VBUS1','VBUS2']])
json.dump(a,open(base+'.kicad_pro','w'),indent=2)
out=open(base+'.kicad_pcb','w')
def put(s):print(s,file=out)
put('''(kicad_pcb(version 20240108)(generator "pcbnew")(general(thickness 1.6))(paper "A4")
(layers(0 "F.Cu" signal)(1 "In1.Cu" power)(2 "In2.Cu" power)(31 "B.Cu" signal)(34 "B.Paste" user)(35 "F.Paste" user)(36 "B.SilkS" user "b.silkscreen")(37 "F.SilkS" user "f.silkscreen")(38 "B.Mask" user)(39 "F.Mask" user)(44 "Edge.Cuts" user)(46 "B.CrtYd" user)(47 "F.CrtYd" user)(48 "B.Fab" user)(49 "F.Fab" user))
(setup(stackup
(layer "F.SilkS"(type "Top Silk Screen"))(layer "F.Paste"(type "Top Solder Paste"))(layer "F.Mask"(type "Top Solder Mask")(thickness 0.01))
(layer "F.Cu"(type "copper")(thickness 0.035))
(layer "dielectric 1"(type "prepreg")(thickness 0.2104)(material "7628")(epsilon_r 4.6)(loss_tangent 0.02))
(layer "In1.Cu"(type "copper")(thickness 0.0175))
(layer "dielectric 2"(type "core")(thickness 1.065)(material "FR4")(epsilon_r 4.6)(loss_tangent 0.02))
(layer "In2.Cu"(type "copper")(thickness 0.0175))
(layer "dielectric 3"(type "prepreg")(thickness 0.2104)(material "7628")(epsilon_r 4.6)(loss_tangent 0.02))
(layer "B.Cu"(type "copper")(thickness 0.035))
(layer "B.Mask"(type "Bottom Solder Mask")(thickness 0.01))(layer "B.Paste"(type "Bottom Solder Paste"))(layer "B.SilkS"(type "Bottom Silk Screen"))(copper_finish "ENIG")(dielectric_constraints yes))(pad_to_mask_clearance 0))
(gr_rect(start 0 0)(end 100 80)(stroke(width 0.05)(type default))(fill none)(layer "Edge.Cuts"))''')
ids={s:i+1 for i,s in enumerate(nets)}
import xml.etree.ElementTree as ET
nc={(node.get('ref'),node.get('pin')):nt.get('name').replace('/','{slash}') for nt in ET.parse('test.xml').findall('.//nets/net') if nt.get('name').startswith('unconnected-') for node in nt}
for name in sorted(set(nc.values())):ids[name]=len(ids)+1
for s,i in ids.items():put(f'(net {i} "{s}")')
def txt(s,x,y,h=1,l='F.SilkS',a=0):
 put(f'(gr_text "{s}"(at {x} {y} {a})(layer "{l}")(effects(font(size {h} {h})(thickness {round(.16*h,3)}))'+('(justify mirror)' if l.startswith('B') else '')+'))')
for s,x,y in [('HOST',55,1.3),('PWR',68,1.2),('FLT',61,1.2),('24V  6A',90,10),('A1',8,68),('A2',48,68),('C1',52,73),('C2',75,73),('PD',68,73),('PD',92,68.5),('SWD',6,46)]:txt(s,x,y,.85)
txt('DELTA   /   45 + 45',51,46,1.3)
txt('USB 3.2 GEN 1     +     SD',51,48,.83)
txt('ENGINEERING SAMPLE    /    D01',50,40,1.45,'B.SilkS')
txt('24 V   CENTER POSITIVE',80,14,1,'B.SilkS')
txt('SD',5,26,1.6,'B.SilkS',90)
objs=[];layers=['F.Cu','B.Cu','In2.Cu']
for group,ref,val,fn,f,n,nm,ps,x,y,a,b,c in parts:
 put(f'(footprint "Delta:{fn}"(layer "F.Cu")(uuid "{uid(ref+"pcb")}")(at {x} {y} {a})(path "/{uid(ref)}")')
 for k,z,dy in [('Reference',ref,0),('Value',val,1)]:
  put(f'(property "{k}" "{z}" (at 0 {dy} {a})(layer "F.Fab")'+('(hide yes)' if dy else '')+'(effects(font(size 0.65 0.65)(thickness 0.11))))')
 if type(f)==str:
  m=loads(open(glob.glob(os.environ['F']+'/*.pretty/'+f+'.kicad_mod')[0]).read())
  for t in m:
   if type(t)==list and str(t[0]) in ('fp_line','fp_arc','fp_circle','fp_rect','fp_poly','model') and (str(t[0])=='model' or g(t,'layer')[1] in ('F.Fab','F.CrtYd','F.SilkS')):
    if g(t,'layer',['',''])[1]=='F.SilkS' and ref in ('J1','J5','J6','J7'):continue
    put(dumps([u for u in t if type(u)!=list or str(u[0])!='uuid']))
 else:
  u,v=(c,b) if a%180 else (b,c)
  put(f'(fp_rect(start {-u} {-v})(end {u} {v})(stroke(width 0.1)(type default))(fill none)(layer "F.Fab"))')
  p=next(p for p in ps if p[1]=='1');dx,dy=rot(p[3],p[4],-a)
  xx=dx+math.copysign(.7,dx) if abs(dx)>abs(dy) else dx;yy=dy+math.copysign(.7,dy) if abs(dx)<=abs(dy) else dy
  put(f'(fp_circle(center {dx} {dy})(end {dx+.11} {dy})(stroke(width .08)(type default))(fill solid)(layer "F.Fab"))')
  if f not in (90627,192764,2847904):put(f'(fp_circle(center {xx} {yy})(end {xx+.13} {yy})(stroke(width .1)(type default))(fill solid)(layer "F.SilkS"))')
 for pad,k,net,dx,dy,w,h,ang in ps:
  q=[u for u in pad if type(u)!=list or str(u[0]) not in ('uuid','at','tenting','teardrops')];q.append([S('at'),*g(pad,'at')[1:3],ang])
  if k and net=='-':net=nc[ref,k]
  if net!='-':q.append([S('net'),ids[net],net])
  put(dumps(q));cx=x+dx;cy=y+dy
  objs.append((net,0 if str(pad[2])=='smd' else -1,box(cx-w/2-(0 if k else .2),cy-h/2-(0 if k else .2),cx+w/2+(0 if k else .2),cy+h/2+(0 if k else .2)),0))
 put(')')
M=1001*801
def xy(p):return (p%1001/10,p%M//1001/10)
def loc(p):return '%g %g'%xy(p)
segs=[];length=collections.Counter();vias=collections.Counter()
splits=set()
for line in open('routed'):
 s,*z=line.split();splits.add(int(z[-1]))
 if z[0]!='v':splits.add(int(z[0]))
for line in open('routed'):
 s,*z=line.split()
 if z[0]=='v':
  p=int(z[1]);put(f'(via(at {loc(p)})(size .45)(drill .2)(layers "F.Cu" "B.Cu")(net {ids[s]}))')
  objs.append((s,-1,Point(xy(p)),.225));vias[s]+=1;continue
 path=list(map(int,z));i=0
 while i<len(path)-1:
  j=i+1;d=path[j]-path[i]
  if abs(d)>=M:i+=1;continue
  while j+1<len(path) and j-i<12 and path[j] not in splits and path[j+1]-path[j]==d:j+=1
  p,q=path[i],path[j];i=j;geom=LineString([xy(p),xy(q)]);length[s]+=geom.length
  segs.append((s,p//M,geom,.05))
objs.extend(segs)
geom=np.array([p[2] for p in objs]);tree=STRtree(geom)
names=np.array([p[0] for p in objs]);lay=np.array([p[1] for p in objs]);rad=np.array([p[3] for p in objs])
ii,jj=tree.query(geom,predicate='dwithin',distance=1.6)
mask=(names[ii]!=names[jj])&((lay[ii]==lay[jj])|(lay[jj]==-1))&(lay[ii]>=0)&(rad[ii]>0)
ii=ii[mask];jj=jj[mask];ds=shapely.distance(geom[ii],geom[jj])-.10001
nb=collections.defaultdict(list)
for i,j,d in zip(ii,jj,ds):nb[i].append((j,d))
def target(s):
 if s.endswith(('_P','_N')):return .25
 if s in [P,F,'JACK','SW']:return 1.6
 if s in [W,V,G,'B0','B1','A1SW','A2SW','A1V','A2V','SDV']:return .55
 if re.fullmatch('VBUS[12]|P[12](DC|OUT|MON|SRC|S1|S2)',s):return 1.1
 return .13
def impedance_width(i,s):
 mate=s[:-1]+('P' if s[-1]=='N' else 'N')
 ctr=min([d+.10001 for j,d in nb[i] if names[j]==mate and lay[j]==lay[i]]+[1.5])
 # First-order edge-coupled microstrip approximation
 lo,hi=.1,.4
 for _ in range(14):
  mid=(lo+hi)/2
  z=174/math.sqrt(4.6+1.41)*math.log(5.98*.2104/(.8*mid+.035))*(1-.48*math.exp(-.96*max(.10,ctr-mid)/.2104))
  if z>90:lo=mid
  else:hi=mid
 return round(hi,2)
for i in sorted(range(len(objs)-len(segs),len(objs)),key=lambda i:-target(objs[i][0])):
 s,l,gm,_=objs[i];w=impedance_width(i,s) if s.endswith(("_P","_N")) else target(s)
 for j,d in nb[i]:
  if rad[j]==.05 and target(objs[j][0])==target(s):w=min(w,d)
  w=min(w,2*(d-rad[j]))
 w=max(.1,math.floor(w*100+.00001)/100);rad[i]=w/2
 (x,y),(xx,yy)=gm.coords
 put(f'(segment(start {x} {y})(end {xx} {yy})(width {w})(layer "{layers[l]}")(net {ids[s]}))')
def zone(s,l,x,y,u,v,pr=0,cl=.2):
 put(f'(zone(net {ids[s]})(net_name "{s}")(layer "{l}")(hatch edge .5)(priority {pr})(connect_pads yes(clearance {cl}))(min_thickness .15)(fill yes(thermal_gap .3)(thermal_bridge_width .3))(polygon(pts(xy {x} {y})(xy {u} {y})(xy {u} {v})(xy {x} {v}))))')
for l in ['F.Cu','In1.Cu','In2.Cu','B.Cu']:zone(G,l,.4,.4,99.6,79.6,0,.24 if l in layers[:2] else .15)
for l in ['B.Cu','F.Cu']:
 zone(P,l,63,7,98,19,1);zone(P,l,79,18,90,37,2)
 zone(F,l,10,1,59,9,1);zone(F,l,50,8,58,22,2)
 for j,x in enumerate([73,94],1):
  zone(f'P{j}OUT',l,x-2,24 if j==1 else 32,x+4,48,3)
  zone('VBUS'+str(j),l,x-8,59,x-2,72,4)
for j,x in enumerate([70,93],1):
 zone(f'P{j}SRC','F.Cu',x-4,43,x-1,54,6,.15)
 zone(f'P{j}MON','F.Cu',x+1,49.2,x+4,62,7,.15)
 zone(f'P{j}OUT','F.Cu',x+1,42,x+4,48.6,8,.15)
 zone(f'VBUS{j}','F.Cu',x-11,65,x-1,73,9,.16)
for j,x in enumerate([11,33],1):
 zone(f'A{j}SW','F.Cu',x-3,55,x+1,64.9,4,.15)
 zone(f'A{j}V','F.Cu',x-1.5,60,x+4,69,5,.15)
zone(W,'B.Cu',22,3,35,56,5,.22)
zone(W,'B.Cu',34,23,54,40,6,.22)
zone(F,'In2.Cu',6,3,59,65,1)
# Pad reinforcement for resin filled and capped fabrication
viaPts=[]
def stitch(s,x,y):
 pt=Point(x,y)
 if any(pt.distance(o)<.58 for o in viaPts):return
 for j in tree.query(pt.buffer(1.6)):
  if names[j]!=s and pt.distance(geom[j])<.335+rad[j]:return
  if lay[j]==-1 and pt.distance(geom[j])<.59:return
 viaPts.append(pt)
 put(f'(via(at {x} {y})(size .45)(drill .2)(layers "F.Cu" "B.Cu")(net {ids[s]}))')
for row in open('pads'):
 s,x,y,w,h,th,r,k=row.split();x,y,w,h=map(float,(x,y,w,h))
 if int(th):continue
 if s==G and r[0]=='U' and min(w,h)>=1:
  for i in range(-int(w/2-.3),int(w/2-.3)+1):
   for j in range(-int(h/2-.3),int(h/2-.3)+1):stitch(s,x+i,y+j)
 elif (s,r) in [(F,'L1'),(W,'L2'),(P,'F1'),(P,'C107'),(P,'C6'),(P,'C23'),(F,'C109'),(F,'C110'),(F,'C111')]:
  for a in [-.45,.45]:stitch(s,x,y+a)
 elif r in ['U25','U29'] and k in ('1','6'):stitch(s,x,y)
 elif s in ['P1OUT','P2OUT','P1MON','P2MON','VBUS1','VBUS2','A1V','A2V','A1SW','A2SW'] and r[0] in 'QRC' and min(w,h)>.55:
  stitch(s,x,y)
  if w>1.7 and r!="C105":stitch(s,x+.61,y)
 elif s==G and r[0]=='C' and w>=1 and h>=1:stitch(s,x,y)
for j,x in enumerate([70,93],1):
 zone(f'P{j}OUT','In2.Cu',x+1,23 if j==1 else 32,x+7,48,11,.17)
 zone(f'P{j}MON','B.Cu',x-2.8,49,x+5,64.4,11,.17)
 zone(f'VBUS{j}','In2.Cu',x-13,59.4,x+.5,74,12,.17)
for j,x in enumerate([11,34],1):
 zone(f'A{j}SW','B.Cu',x-3,55,x+1.6,64.9,10,.16)
 zone(f'A{j}V','B.Cu',x-1,60,x+7,69,11,.16)
zone('A1V','B.Cu',13,48,17.5,63,12,.16)
zone(P,'In2.Cu',60,6,97,23,6,.16)
zone(P,'In2.Cu',61,22,69,31,7,.16)
zone(P,'In2.Cu',83,22,91,40,8,.16)
zone('SW','F.Cu',57.2,6.6,62,12,14,.14)
for j,x,y in [(1,69.2,21),(2,91,30)]:
 zone(f'P{j}S1','F.Cu',x-3.2,y-6.5,x-.37,y-1.5,15,.13)
 zone(f'P{j}S2','F.Cu',x+.37,y-6.5,x+3.2,y-1.5,15,.13)
 zone(f'P{j}DC','F.Cu',x+.73,y+1.6,x+2.6,y+10.6,16,.13)
 zone(P,'F.Cu',x-5.5,y+1.6,x-.84,y+9.8,17,.13)
put(')')
out.close()
os.makedirs('Delta.pretty',exist_ok=True)
with open('widths.csv','w') as o:
 wr=csv.writer(o)
 wr.writerow(['Net','Layer','Start X','Start Y','End X','End Y','Width mm','Length mm'])
 for i in range(len(objs)-len(segs),len(objs)):
  s,l,gm,_=objs[i]
  wr.writerow([s,layers[l],*gm.coords[0],*gm.coords[1],round(2*rad[i],3),round(gm.length,4)])
for raw in open(base+'.kicad_pcb').read().split('(footprint "Delta:')[1:]:
 raw=raw.split('\n)\n')[0]
 a=loads('(footprint "'+raw+')')
 angle=g(a,'at')[3];fn=a[1]
 a=[u for u in a if type(u)!=list or str(u[0]) not in ('uuid','at','path','property')]
 for pad in sub(a,'pad'):
  if g(pad,'net'):pad.remove(g(pad,'net'))
  g(pad,'at')[3]-=angle
 open('Delta.pretty/'+fn+'.kicad_mod','w').write(dumps(a))
with open('pairs.csv','w') as o:
 wr=csv.writer(o);wr.writerow(['Segment','P copper mm','N copper mm','abs delta mm','P vias','N vias'])
 for s in nets:
  if s.endswith('_P'):
   m=s[:-1]+'N';wr.writerow([s[:-2],round(length[s],2),round(length[m],2),round(abs(length[s]-length[m]),2),vias[s],vias[m]])
