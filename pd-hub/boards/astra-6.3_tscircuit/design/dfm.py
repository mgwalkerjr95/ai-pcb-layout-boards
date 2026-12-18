from copper import *
folder=sys.argv[1]
load(folder+'/wires.json')
holes=[]
for i,(n,x,y) in enumerate(vias):
 holes.append(('v'+str(i),n,Point(x,y).buffer(.1)))
for k,p in pads.items():
 if p['drill']:
  d=p['drill'];s=max(p['slot'],d)
  holes.append((k,p['net'],pshape(dict(p,w=s if p['w']>p['h'] else d,h=s if p['w']<p['h'] else d))))
for i,p in enumerate(of('pcb_hole')):
 holes.append(('h'+str(i),'NPTH',Point(p['x'],p['y']).buffer(p['hole_diameter']/2)))
tree=sh.STRtree([i[-1] for i in holes])
violate=[]
for i,(k,n,h) in enumerate(holes):
 for j in tree.query(h,predicate='dwithin',distance=.2499):
  if j>=i:continue
  l,m,g=holes[j]
  violate.append([k,n,l,m,round(h.distance(g),4)])
print('hole edge spacing under .25',len(violate),violate[:8])
hits=[];inpad=[];edge=box(-50,-40,50,40).exterior
toedge=[]
for k,n,ll,g in objects():
 toedge.append((round(edge.distance(g),4),k))
 for j in tree.query(g,predicate='dwithin',distance=.19995):
  l,m,h=holes[j]
  if n!=m:hits.append([k,n,l,m,round(g.distance(h),4)])
  elif k in pads and l.startswith('v') and g.intersects(h):inpad.append([k,l])
print('hole to other net under .2',len(hits),hits[:5],'drill in pad',len(inpad),'edge',sorted(toedge)[:3])
out=dict(holeGapBelow250um=violate,otherNetToDrillBelow200um=hits,viaDrillIntersectsLand=inpad,minPadOrTrackEdge_mm=min(toedge)[0])
json.dump(out,open(folder+'/drills.json','w'),indent=1)
