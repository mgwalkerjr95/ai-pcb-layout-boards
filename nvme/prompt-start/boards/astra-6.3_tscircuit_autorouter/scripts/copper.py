"""Independent net connectivity audit, using Circuit JSON geometry (mm) and Shapely 2."""
from shapely import Point,LineString,Polygon,box,STRtree,unary_union
import json,sys,collections
d=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'dist/index/circuit.json'))
def rows(t):return [a for a in d if a['type']==t]
nets={a['source_net_id']:a['name'] for a in rows('source_net')}
src={a['connected_source_port_ids'][0]:nets[a['connected_source_net_ids'][0]] for a in rows('source_trace')}
ports={a['pcb_port_id']:src.get(a['source_port_id'],a['pcb_port_id']) for a in rows('pcb_port')}
routes={a['pcb_trace_id']:nets[a['connection_name']] for a in rows('pcb_trace')}
bylayer=collections.defaultdict(list)
parent=[];lands=collections.defaultdict(list)
def add(n,ls,g,pad=False):
 k=len(parent);parent.append(k)
 for l in ls:bylayer[l].append((n,g,k))
 if pad:lands[n].append(k)
def find(i):
 while parent[i]!=i:
  parent[i]=parent[parent[i]];i=parent[i]
 return i
for a in rows('pcb_smtpad'):
 x,y=a['x'],a['y'];w,h=a['width']/2,a['height']/2
 add(ports[a['pcb_port_id']],[a['layer']],box(x-w,y-h,x+w,y+h),True)
for a in rows('pcb_plated_hole'):
 x,y=a['x'],a['y'];r=a['outer_height']/2;s=a['outer_width']/2-r
 add(ports[a['pcb_port_id']],a['layers'],LineString([(x-s,y),(x+s,y)]).buffer(r),True)
for a in rows('pcb_via'):
 add(routes[a['pcb_trace_id']],a['layers'],Point(a['x'],a['y']).buffer(a['outer_diameter']/2))
for a in rows('pcb_trace'):
 for p,q in zip(a['route'],a['route'][1:]):
  if p['route_type']!=q['route_type'] or p['route_type']!='wire':continue
  assert p['layer']==q['layer']
  add(routes[a['pcb_trace_id']],[p['layer']],LineString([(p['x'],p['y']),(q['x'],q['y'])]).buffer(min(p['width'],q['width'])/2))
for a in rows('pcb_copper_pour'):
 b=a['brep_shape']
 def ring(r):return [(p['x'],p['y']) for p in r['vertices']]
 g=Polygon(ring(b['outer_ring']),[ring(r) for r in b['inner_rings']]).buffer(0)
 for part in getattr(g,'geoms',[g]):add(nets[a['source_net_id']],[a['layer']],part)
 print('Pour',a['layer'],nets[a['source_net_id']],round(g.area,1),'mm2')
for layer,items in bylayer.items():
 tree=STRtree([g for n,g,i in items]);near=collections.defaultdict(lambda:1000)
 for i,(n,g,k) in enumerate(items):
  for j in tree.query(g,predicate='dwithin',distance=.125):
   if j<=i:continue
   m,v,l=items[j]
   if m==n:
    if g.intersects(v):parent[find(k)]=find(l)
   else:
    key=tuple(sorted([m,n]));near[key]=min(near[key],g.distance(v))
 print(layer,'closest different nets',sorted([(round(v,5),k) for k,v in near.items()])[:3],'below 0.100 mm',sum(v<.1-1e-8 for v in near.values()))
bad={n:len(set(map(find,ids))) for n,ids in lands.items() if len(set(map(find,ids)))!=1}
print('Opens',bad,'out of',len(nets),'nets')
