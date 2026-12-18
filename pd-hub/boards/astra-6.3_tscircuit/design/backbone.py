"""Dimensioned B.Cu pair centre lines. No path search. Fanouts to ICs and passives left to Specctra."""
from layout import *
from shapely.geometry import LineString,Point,box
import shapely as sh
routes=[]
def trunk(net,sign,*points):
 a=LineString(points)
 for pol,side in [('P',sign),('N',-sign)]:
  p=list(a.offset_curve(side*.16,join_style=2).coords)
  for i,j in [(0,1),(-1,-2)]:
   x,y=p[i]; xx,yy=p[j];dx=round(xx-x);dy=round(yy-y)
   dx,dy=dx/max(abs(dx),abs(dy)),dy/max(abs(dx),abs(dy))
   assert not dx*dy
   p[i:i+1 if i>=0 else None]=[(x-dy*.15*side,y+dx*.15*side),(x+dx*.15,y+dy*.15)] if not i else [(x+dx*.15,y+dy*.15),(x+dy*.15*side,y-dx*.15*side)]
  if net=="PCRX":p=[(-5.35,4.6-side*.31),(p[1][0],4.6-side*.31+abs(p[1][0]+5.35))]+p[2:]
  routes.append((net+pol,[(round(x,3),round(y,3)) for x,y in p]))
trunk('PCTX',1,(-8.5,6),(-8.5,11.7),(-2.7,17.5),(-2.7,24))
trunk('PCRX',1,(-5.8,4.6),(-5.8,10.4),(-1.4,14.8),(-1.4,24))
trunk('C1TX',1,(6.2,3.4),(6.2,-9.4),(10,-13.2),(10,-24.16))
trunk('C1RX',1,(3.36,5.4),(6.4,5.4),(7.2,4.6),(7.2,-8),(12,-12.8),(12,-24.16))
trunk('C2TX',1,(5.85,6.7),(11.1,6.7),(33,-15.2),(33,-24.16))
trunk('C2RX',1,(1.4,9.3),(1.4,11),(2.4,12),(13,12),(35,-10),(35,-24.16))
trunk('CASRX',-1,(-1.4,-.81),(-1.4,-2),(-3.4,-4),(-13.3,-4))
trunk('CASTX',-1,(-4.1,-2.1),(-6,-2.1),(-6.7,-2.8),(-15.8,-2.8),(-16.8,-3.8),(-16.8,-6))
trunk('SDRX',-1,(-14,2.3),(-14,1.2),(-15,0.2),(-18,.2),(-20,-1.8),(-20,-6),(-21,-7),(-21,-10.5))
trunk('SDTX',-1,(-12.5,4.4),(-12.5,1.5),(-15,-1),(-17.5,-1),(-19,-2.5),(-19,-7))
trunk('A1TX',1,(-18.3,-19),(-20,-19),(-24,-23),(-35,-23))
trunk('A1RX',1,(-15,-15.25),(-15,-18),(-21,-24),(-29,-24))
trunk('A2TX',1,(-13.86,-16.54),(-13.86,-19.36),(-15,-20.5),(-15,-24))
trunk('A2RX',1,(-8.6,-13.4),(-7.8,-13.4),(-7,-14.2),(-7,-24))
obs=[];desc=[]
for k,p in pads.items():
 x,y=p['x'],p['y']
 obs.append(box(x-p['w']/2,y-p['h']/2,x+p['w']/2,y+p['h']/2));desc.append(k)
for h in of('pcb_hole'):obs.append(Point(h['x'],h['y']).buffer(h['hole_diameter']/2));desc.append('hole')
t=sh.STRtree(obs)
f=open('design/fixed.dsn','w')
geometry=[]
for n,p in routes:
 ll=LineString(p)
 print('(wire (path bottom 190',' '.join('%d %d'%(round(x*1000),round(y*1000)) for x,y in p),') (net',n,') (type protect))',file=f)
 geo=ll.buffer(.095)
 for x,y in (p[0],p[-1]):
  print('(via VIA450 %d %d (net %s) (type protect))'%(round(x*1000),round(y*1000),n),file=f)
  d=Point(x,y);hits=t.query(d,predicate='dwithin',distance=.309)
  if len(hits):print(n,x,y,*[desc[k] for k in hits])
  geo=geo.union(d.buffer(.2))
 for m,g in geometry:
  if geo.distance(g)<.1:print('conflict',n,m,round(geo.distance(g),3))
 geometry.append((n,geo))
