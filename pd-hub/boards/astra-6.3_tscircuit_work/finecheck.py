from copper import *
load('work/plus/wires.json')
tracks[1229][2]=.1;tracks[1229][-1][1]=[-19.410,13.67]
for i,dx in [(1667,.022),(1651,-.025)]:
 adjust=[p.copy() for p in tracks[i][-1]]
 for n,l,d,pp in tracks:
  if tracks[i][0]==n:
   for p in pp:
    if p in adjust:p[0]=round(p[0]+dx,5)
ob=list(objects());tree=sh.STRtree([i[-1] for i in ob])
err=[]
for i,(k,n,ll,g) in enumerate(ob):
 for j in tree.query(g,predicate='dwithin',distance=.09995):
  if j>=i:continue
  kk,m,mm,h=ob[j]
  if n!=m and set(ll)&set(mm):err.append((round(h.distance(g),5),k,kk,n,m))
print(len(err),sorted(err)[:12])
json.dump(dict(tracks=tracks,vias=vias),open('work/polished.json','w'))
