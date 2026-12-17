"""Project high-speed centerlines onto the adjacent reference fill. This is a geometric screen only."""
import json,csv,re,sys
from shapely import Polygon,LineString,unary_union
data=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'dist/index/circuit.json'))
copper={}
def ring(r):return [(p['x'],p['y']) for p in r['vertices']]
for side,layer in [('top','inner1'),('bottom','inner2')]:
 polygons=[]
 for a in data:
  if a['type']=='pcb_copper_pour' and a['layer']==layer:
   b=a['brep_shape']
   polygons.append(Polygon(ring(b['outer_ring']),[ring(r) for r in b['inner_rings']]).buffer(0))
 copper[side]=unary_union(polygons)
names={a['source_net_id']:a['name'] for a in data if a['type']=='source_net'}
for a in data:
 if a['type']!='pcb_trace':continue
 n=names[a['connection_name']]
 if not re.fullmatch(r'((UT|TX|UR|PR|PT|PET)[012]|CLK)[NP]',n):continue
 for side,planes in copper.items():
  missed=total=0
  for u,v in zip(a['route'],a['route'][1:]):
   if u.get('layer')!=side or v.get('layer')!=side:continue
   l=LineString([(s['x'],s['y']) for s in (u,v)])
   total+=l.length;missed+=l.difference(planes).length
  if total>0:print(n,side,'projected centerline mm',round(total,3),'outside adjacent pour mm',round(missed,3))
