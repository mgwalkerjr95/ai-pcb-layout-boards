from copper import *
load('work/b2/wires.json')
path=[(-2,24.8),(-2,24.49),(-2.05,24.44),(-2.05,22.9988)]
g=LineString(path).buffer(.047)
for k,n,ll,h in objects():
 if 'top' in ll and g.distance(h)<.19:print(k,n,g.distance(h),h.bounds)
tracks.append(('V33','top',.094,path))
json.dump(dict(tracks=tracks,vias=vias),open('work/bridged.json','w'))
for v,dx in [(137,.012),(162,-.012)]:
 n,x,y=vias[v];vias[v][1]+=dx
 for m,l,d,pp in tracks:
  if m==n:
   for p in pp:
    if p==[x,y]:p[0]+=dx
tracks[-1]=('V33','top',.1,path)
json.dump(dict(tracks=tracks,vias=vias),open('work/shifted.json','w'))
import copper
copper.fills=lambda:None
save('work/full')
