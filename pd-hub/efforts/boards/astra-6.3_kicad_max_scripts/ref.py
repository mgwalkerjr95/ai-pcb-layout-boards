from board import *
from shapely.geometry import Polygon
import shapely as sh
readrouting('work/result')
exec(open('work/patch.py').read())
print(swaps)
for L in [0,1]:
 o=[(LineString([(x,y),(X,Y)]).buffer(w/2+.13),n+str((x,y,X,Y)))for n,b,w,x,y,X,Y in tracks if b==L+2 and n!=G]
 o.extend((Polygon(pts).buffer(.13),n) for n,b,pri,pts in zones if b==L+2 and n!=G)
 for n in ssid:
  for s0 in ['_P','_N']:
   name=n+s0
   z=sh.union_all([LineString([(x,y),(X,Y)]) for m,b,w,x,y,X,Y in tracks if m==name and b==L])
   if z.is_empty:continue
   for a,m in o:
    if a.distance(z)<.15:print('REF',name,m,round(a.distance(z),3),round(a.intersection(z).length,2))
   for m,x,y,w,d in vias:
    if m!=G and m[:len(n)+1]!=n+'_' and z.distance(Point(x,y))<.13+w/2:print('OTHER VIA',name,m,x,y)
