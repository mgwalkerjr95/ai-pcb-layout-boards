"""Width screening of merged copper. Via barrels and PTHs act as ideal junctions."""
from copper import *
folder=sys.argv[1];load(folder+'/wires.json')
ring=lambda s:[(p['x'],p['y']) for p in s['vertices']]
for r in json.load(open(folder+'/Hub.circuit.json')):
 if r['type']=='pcb_copper_pour':
  b=r['brep_shape']
  zones.append((nets[r['source_net_id']]['name'],r['layer'],Polygon(ring(b['outer_ring']),[ring(h) for h in b['inner_rings']])))
ob=list(objects())
with open(folder+'/power.csv','w') as f:
 w=csv.writer(f);w.writerow(['Net','Reference pad','Destination pad','Widest passing erosion test mm','Test is geometric only. Ignores via resistance, thermals and current sharing'])
 for n in sorted(term):
  if category(n) not in ('power','feed'):continue
  items=[(k,ll,g) for k,nn,ll,g in ob if nn==n]
  conductor={l:sh.union_all([g for k,ll,g in items if l in ll]) for l in layers}
  inputs=[p for p in term[n] if p.split('-')[0].startswith(('J','L','Q','U','R','F'))]
  inputs=[k for k in inputs if not (k.startswith('R') and not re.match('R(37|56|69|73)-',k))]
  if n in ("C1SRC","C2SRC"):inputs.sort(key=lambda p:not p.startswith("R"))
  if len(inputs)<2:continue
  good={k:0 for k in inputs[1:]}
  for d in [.09,.1,.15,.2,.25,.3,.4,.5,.6,.8,1,1.2,1.5,1.8]:
   groups={k:{k} for k,ll,g in items}
   for l,g in conductor.items():
    for p in sh.get_parts(g.buffer(-d*.499,quad_segs=6)):
     hits=[k for k,ll,q in items if l in ll and (k in pads or k.startswith('v')) and p.intersects(q)]
     group=set().union(*(groups[k] for k in hits))
     for k in group:groups[k]=group
   for k in good:
    if k in groups[inputs[0]]:good[k]=d
  print(n,inputs[0],good)
  for k,d in good.items():w.writerow([n,inputs[0],k,d])
