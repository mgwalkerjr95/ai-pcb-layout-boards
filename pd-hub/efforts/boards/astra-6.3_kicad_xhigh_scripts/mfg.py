from pcb import *
loadtracks('solution')
from tweaks import rework;rework()
def hole(p):
 a,b=p.d if type(p.d)==tuple else (p.d,p.d)
 u,v=(a-b)/2,0
 if u<0:u,v=0,-u
 return LineString([(p.x-u,p.y-v),(p.x+u,p.y+v)]).buffer(min(a,b)/2,quad_segs=24)
th=[p for p in pads if p.d]
smd=[p for p in pads if p.i and not p.d]
viaholes=[Point(x,y).buffer(.1) for n,x,y,d in vfix];tr=sh.STRtree(viaholes)
print('smd min',set((p.r,min(p.w,p.h)) for p in smd if min(p.w,p.h)<.25))
from collections import Counter
print('smd pair',Counter((p.r,q.r,round(d,3)) for i,p in enumerate(smd) for q in smd[i+1:] if p.z==q.z and p.n!=q.n and hypot(p.x-q.x,p.y-q.y)<7 and (d:=padshape(p).distance(padshape(q)))<.14999))
print('drill to drill',Counter((p.r,q.r,round(d,3)) for i,p in enumerate(th) for q in th[i+1:] if hypot(p.x-q.x,p.y-q.y)<6 and (d:=hole(p).distance(hole(q)))<.44999))
print('via to hole',Counter((p.r,round(d,3)) for p in th if (d:=hole(p).distance(viaholes[tr.nearest(hole(p))]))<.44999))
geo=[(n,z,LineString([(x,y),(X,Y)]).buffer(w/2,quad_segs=16)) for n,z,w,x,y,X,Y in fix]+[(n,3,Point(x,y).buffer(w/2)) for n,x,y,w in vfix]
tree=sh.STRtree([p[2] for p in geo])
for p in th:
 h=hole(p)
 for i in tree.query(h,predicate='dwithin',distance=.301):
  n,z,poly=geo[i]
  if p.n!=n and (d:=h.distance(poly))<(.2 if not p.i else (.3 if z>1 else .28))-.0001:print('drop',p.r,p.i,n,z,round(d,4),poly.bounds)
for r in ['R11','J2','U4','U5','U11']:
 print(r,set((p.w,p.h) for p in parts[r].ps))
for r in ['R11','J2']:
 for p in parts[r].ps[:2]:print(vars(p))
