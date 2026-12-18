"""Export the remaining disconnected copper groups as SimpleRouteJson inputs for tscircuit KRT."""
from copper import *
folder=sys.argv[1]
load(folder+'/wires.json')
d=json.load(open('work/krt.json'))
groups=json.load(open(folder+'/breaks.json'))
def endpoints(k):
 if k in pads:
  p=pads[k];return [(p['x'],p['y'],l) for l in (layers if p['drill'] else ['top'])]
 if k.startswith('v'):
  n,x,y=vias[int(k[1:])]
  return [(x,y,l) for l in layers]
 if k.startswith('t'):
  n,l,w,p=tracks[int(k[1:])];return [(x,y,l) for x,y in p]
 return []
d['connections']=[]
for n,grps in groups.items():
 units=[set(itertools.chain.from_iterable(endpoints(o) for o in g)) for g in grps]
 for u in sorted(units,key=len)[:-1]:
  v=set.union(*(k for k in units if k!=u and len(k)>=len(u)))
  a,b=min(itertools.product(u,v),key=lambda q:math.dist(q[0][:2],q[1][:2])+(q[0][2]!=q[1][2])*1.5)
  d['connections'].append(dict(name=n,nominalTraceWidth=.1,width=.1,pointsToConnect=[dict(x=x,y=y,layer=l) for x,y,l in (a,b)]))
json.dump(dict(srj=d,tracks=tracks,vias=vias),open(folder+'/repair.json','w'))
