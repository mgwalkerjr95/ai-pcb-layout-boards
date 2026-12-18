"""Read a Specctra session back into tscircuit. Measure actual contacts on all layers."""
from layout import *
import sys,sexpdata as sx,csv,itertools
from shapely.geometry import Point,LineString,box,Polygon
from shapely.geometry.polygon import orient
import shapely as sh
from collections import defaultdict,Counter
def children(e,t):return [q for q in e if isinstance(q,list) and str(q[0])==t]
def first(e,t):return next(iter(children(e,t)),None)
tracks=[];vias=[];zones=[]
def session(path):
 a=sx.loads(open(path).read().replace('(string_quote ")','(string_quote quote)'))
 routes=first(a,'routes')
 scale=int(first(routes,'resolution')[2])*1000
 for group in children(first(routes,'network_out'),'net'):
  n=str(group[1]);assert n in term,n
  for w in children(group,'wire'):
   p=first(w,'path')
   if not p:print('missing path',w[:2]);continue
   tracks.append((n,str(p[1]),float(p[2])/scale,[(x/scale,y/scale) for x,y in zip(p[3::2],p[4::2])]))
  for v in children(group,'via'):vias.append((n,v[2]/scale,v[3]/scale))
 if not path.endswith('tri.ses'):
  fixed=sx.loads('('+open('design/fixed.dsn').read()+')')
  for w in children(fixed,'wire'):
   p=first(w,'path');n=str(first(w,'net')[1]);pts=[(x/1000,y/1000) for x,y in zip(p[3::2],p[4::2])]
   if not any(k==n and l=='bottom' and abs(a-.19)<.001 and len(q)>=len(pts) for k,l,a,q in tracks):tracks.append((n,'bottom',.19,pts))
  for v in children(fixed,'via'):
   item=(str(first(v,'net')[1]),v[2]/1000,v[3]/1000)
   if not item in vias:vias.append(item)
def load(path):
 if path.endswith('.ses'):session(path)
 else:
  a=json.load(open(path));tracks.extend(a['tracks']);vias.extend(a['vias'])
def pshape(p):
 x,y,w,h=p['x'],p['y'],p['w'],p['h']
 if not p['drill']:return box(x-w/2,y-h/2,x+w/2,y+h/2)
 if w==h:return Point(x,y).buffer(w/2)
 dx,dy=max(0,(w-h)/2),max(0,(h-w)/2)
 return LineString([(x-dx,y-dy),(x+dx,y+dy)]).buffer(min(w,h)/2)
def objects():
 for key,p in pads.items():yield key,p['net'] if p['net']!='-' else key,layers if p['drill'] else ['top'],pshape(p)
 for i,(n,l,w,pp) in enumerate(tracks):yield 't'+str(i),n,[l],LineString(pp).buffer(w/2)
 for i,(n,x,y) in enumerate(vias):yield 'v'+str(i),n,layers,Point(x,y).buffer(.2)
 for i,(n,l,g) in enumerate(zones):yield 'z'+str(i),n,[l],g
def fills():
 obs=list(objects())
 def region(n,l,shape,margin=.175):
  same=[g for k,nn,ll,g in obs if nn==n and l in ll]
  if not same:return
  nearby=shape.buffer(.5);sh.prepare(nearby)
  cut=[g.buffer(margin,quad_segs=6) for k,nn,ll,g in obs if nn!=n and l in ll and nearby.intersects(g)]
  cut.extend(Point(i['x'],i['y']).buffer(3.25 if i['hole_diameter']>3 else i['hole_diameter']/2+.3) for i in of('pcb_hole'))
  cut.extend(g.buffer(margin) for nn,ll,g in zones if ll==l and nn!=n)
  area=shape.difference(sh.union_all(cut)).buffer(-.12,quad_segs=4).buffer(.12,quad_segs=4)
  t=sh.STRtree(same)
  for g in sh.get_parts(area):
   if g.area>.3 and len(t.query(g,predicate='intersects')):zones.append((n,l,g.simplify(.006,preserve_topology=True)))
 full=box(-49.55,-39.55,49.55,39.55)
 region('GND','inner1',full)
 # Supplemental shunt-to-switch copper and port distribution.
 for x,n in [(0,'C1'),(23,'C2')]:
  region(n+'BUS','inner2',box(x+7.5,-36,x+22.4,-10.22),.135)
  region(n+'SRC','inner2',box(x+12,-10.19,x+26,-1 if x==0 else 3.38),.135)
  region(n+'OUT','bottom',box(x+14.9,-6.8,x+26,6),.135)
  region(n+'BUS','bottom',box(x+8,-35,x+22.4,-10.2),.15)
  region(n+'BUS','top',box(x+9,-34.9,x+22,-10.3),.14)
  region(n+'SRC','top',box(x+12,-10.1,x+20.1,-6.1),.135)
 region('A1BUS','bottom',box(-46,-29,-34,-12.5))
 region('A2BUS','inner2',box(-25.5,-29,-13,-14.1))
 region('A2OUT','bottom',box(-25,-17.5,-11,-13.5))
 region('VIN','inner2',box(7.9,-5.95,49.55,39.55))
 region('BUCK1','top',box(18.9,18.2,28.95,22.3))
 region('VIN','top',box(6.8,5.5,13.6,16.3))
 region('VIN','top',box(32.2,5.5,36.9,16.3))
 region('V5','inner2',full)
 # Dedicated local copper over power nodes, clipped against all unrelated conductors
 for i,x in enumerate([15,38]):
  n='C'+str(i+1)
  region(n+'SW1','top',box(x-4.4,-5,x-.21,1.55))
  region(n+'SW2','top',box(x+.21,-5,x+4.4,1.55))
  region(n+'OUT','top',box(x+.45,-1.8,x+9,10))
  region(n+'SRC','top',box(x+1,-10,x+8,.5))
  region(n+'BUS','top',box(x-8,-37,x+7,-9.8))
 for i,x in enumerate([-33,-12]):
  region('A'+str(i+1)+'BUS','top',box(x-11,-29,x+1,-16.3))
 for i,x in enumerate([7,30]):
  region('BUCK'+str(i),'top',box(x-5.6,18,x-1.1,22.5))
  region(['V5','V33'][i],'top',box(x-11,13,x,23))
 region('VIN','top',box(6.8,19,46,31))
 region('V12','top',box(-9,16,-5,26))

 # Widen existing feeds with overlapping, clearance-limited copper.
 for nn in ['VIN','V5','V33','V12','A1OUT','A2OUT','A1BUS','A2BUS','C1BUS','C2BUS','C1SRC','C2SRC','C1OUT','C2OUT','C1SW1','C1SW2','C2SW1','C2SW2','BUCK0','BUCK1','CORE_SW']:
  for ll in layers:
   if (ll=='inner1' or ll=='inner2' and nn in ('VIN','V5')):continue
   legs=[LineString(pp) for n,l,w,pp in tracks if n==nn and l==ll]
   if legs:
    radius=.48 if nn in ('V12','V33','CORE_SW') else 1.1 if nn=='VIN' else .78
    region(nn,ll,sh.union_all(legs).buffer(radius,quad_segs=5).intersection(full),.14)
 # Heat spreading for exposed ground pads and input return.
 region('GND','top',full,.24)
 region('GND','bottom',full,.45)

def check(folder):
 ob=list(objects());shapes=[i[3] for i in ob];tree=sh.STRtree(shapes)
 father={key:key for key,*_ in ob}
 def root(k):
  while father[k]!=k:father[k]=father[father[k]];k=father[k]
  return k
 shorts=[];gaps=[];via_pad=[]
 for i,(key,n,ll,g) in enumerate(ob):
  for j in tree.query(g,predicate='dwithin',distance=.105):
   if j>=i:continue
   kk,nn,mm,f=ob[j]
   if not any(l in mm for l in ll):continue
   gap=g.distance(f)
   if gap<.00005:
    if n!=nn:shorts.append((key,n,kk,nn))
    else:father[root(key)]=root(kk)
   if gap<.08999 and n!=nn:gaps.append((key,n,kk,nn,round(gap,5)))
   if key.startswith('v') and kk in pads and gap<.00001:via_pad.append((key,kk))
 islands={};left=0;groups=defaultdict(list)
 for k,n,ll,g in ob:groups[root(k)].append(k)
 for n,ps in term.items():
  rows=defaultdict(list)
  for k in ps:rows[root(k)].append(k)
  if len(rows)>1:
   islands[n]=list(rows.values());left+=len(rows)-1
 orphans=[g for g in groups.values() if not any(k in pads for k in g)]
 print('Tracks',len(tracks),'vias',len(vias),'zones',len(zones),'shorts',len(shorts),'under 90um',len(gaps),'via touching pad',len(via_pad),'nets split',len(islands),'links open',left,'orphans',len(orphans))
 print('Shorts',shorts[:4],'gaps',gaps[:4],'via touch',via_pad[:5])
 json.dump(dict(shorts=shorts,clearance=gaps,viaPad=via_pad,open=islands,orphan=orphans,openLinks=left),open(folder+'/audit.json','w'),indent=1)
 json.dump({n:[groups[root(k[0])] for k in grp] for n,grp in islands.items()},open(folder+'/breaks.json','w'))
 with open(folder+'/pairs.csv','w') as f:
  w=csv.writer(f);w.writerow(['Segment','P planar mm','N planar mm','P vias','N vias','abs planar delta mm','widths mm','layers','fixed coupled length per leg mm','continuous 90 ohm verified'])
  for n in sorted(k[:-1] for k in term if hs(k) and k.endswith('P')):
   lens=[sum(LineString(q).length for k,l,d,q in tracks if k==n+p) for p in 'PN']
   vc=[sum(k==n+p for k,x,y in vias) for p in 'PN']
   sub=[(l,d,LineString(q).length) for k,l,d,q in tracks if k[:-1]==n]
   w.writerow([n,*[round(i,3) for i in lens],*vc,round(abs(lens[0]-lens[1]),3),' '.join(sorted(set(str(d) for l,d,length in sub))),' '.join(sorted(set(l for l,d,length in sub))),round(sum(length for l,d,length in sub if l=='bottom' and d==.19)/2,2),'NO'])
 return shorts
def circuit(path):
 out=list(cj)
 idnet={i['name']:k for k,i in nets.items()}
 ids={netname(t):t['source_trace_id'] for t in traces.values()}
 for i,(n,x,y) in enumerate(vias):
  out.append(dict(type='pcb_via',pcb_via_id='pcb_via_'+str(i),x=x,y=y,layers=layers,from_layer='top',to_layer='bottom',outer_diameter=.4,hole_diameter=.2,through_hole=True,source_trace_id=ids[n],source_net_id=idnet[n],tented_on_top=True,tented_on_bottom=True,subcircuit_id='subcircuit_source_group_0'))
 for i,(n,l,w,pp) in enumerate(tracks):
  out.append(dict(type='pcb_trace',pcb_trace_id='pcb_trace_'+str(i),source_trace_id=ids[n],subcircuit_id='subcircuit_source_group_0',route=[dict(route_type='wire',layer=l,width=w,x=x,y=y) for x,y in pp]))
 def ring(b):return dict(vertices=[dict(x=round(x,5),y=round(y,5)) for x,y in list(b.coords)[:-1]])
 for i,(n,l,g) in enumerate(zones):
  p=orient(g,-1)
  out.append(dict(type='pcb_copper_pour',pcb_copper_pour_id='pcb_copper_pour_'+str(i),source_net_id=idnet[n],layer=l,covered_with_solder_mask=True,shape='brep',brep_shape=dict(outer_ring=ring(p.exterior),inner_rings=[ring(b) for b in p.interiors])))
 legends=[(-30,38,'1    SWD    5',1),(-30,31.9,'3V3   IO   G   CK   RST',.86),(-31,28,'USB  5G   /   PD  2x45W     R0',1.25),(-15.8,37,'HOST',1.2),(22,38.25,'24V  6A',1.08),(46,31.4,'PWR',.9),(46,29,'FLT',.9),(-43.8,-27,'A1',1.05),(-22.6,-37,'A2',1.05),(0,-38,'C1',1.05),(0,-33.8,'PD',.94),(23,-38,'C2',1.05),(23,-33.8,'PD',.94),(-44,24.7,'SD',1.05)]
 for j,(x,y,t,h) in enumerate(legends):
  out.append(dict(type='pcb_silkscreen_text',pcb_silkscreen_text_id='st_'+str(j),font='tscircuit2024',text=t,layer='top',anchor_position=dict(x=x,y=y),anchor_alignment='center',font_size=h,ccw_rotation=0))
 of('pcb_board')[0]['min_via_pad_diameter']=.4
 json.dump(out,open(path,'w'),ensure_ascii=False)
def save(folder):
 tracks[:]=[(n,l,max(.094 if n=='CARD' else .1,w),p) for n,l,w,p in tracks]
 os.makedirs(folder,exist_ok=True)
 json.dump(dict(tracks=tracks,vias=vias),open(folder+'/wires.json','w'))
 fills()
 shorts=check(folder)
 circuit(folder+'/Hub.circuit.json')
if __name__=='__main__':
 load(sys.argv[1]);save(sys.argv[2])
