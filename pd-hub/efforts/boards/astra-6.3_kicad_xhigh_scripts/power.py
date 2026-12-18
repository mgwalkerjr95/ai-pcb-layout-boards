from layout import *
def line(n,w,*pts,z=0):path(n,z,w,pts)
def bank(n,x,y,count=3,d=.55):
 for i in range(count):via(n,x+(i-(count-1)/2)*.73,y,d)
line('DC_IN',2.1,(84,11.3),(85.5,11.3),(88,13.8),(88,15))
line('FUSED',2,(83,15),(78,15))
line(T,1.6,(70.75,18.23),(70.75,19.3))
bank(T,70.75,18.4,4);bank(T,70.75,19.2,4)
# wide distribution on L3
line(T,3,(70.75,18.9),(95,18.9),(95,25.5),(86.7,33.8),(86.7,34.45),z=3)
line(T,2,(70.75,18.9),(62.7,26.95),(62.7,34.45),z=3)
line(T,1.8,(70.75,18.9),(62.7,18.9),(57,13.2),(57,4.25),(24,4.25),(21.6,5.4),(21.6,8.2),z=3)
line(T,1.4,(76.5,6),(76.5,18.9),z=3);bank(T,76.5,6)
bank(T,21.6,8.1)
line(T,1.2,(21.65,9.8),(21.65,7.7))
line(T,.58,(20.4,7.75),(20.4,9.15),(21.65,9.15));line(T,.78,(20.45,8.3),(21.65,8.3))
line('SW5',.58,(17.61,8.72),(17.61,7.75));line('SW5',1.03,(17.45,8.17),(14,8.17))
line(F,1.75,(9.05,9),(9.05,12.7))
line(F,1.28,(6.6,13.55),(11,13.55));bank(F,9,12.9,4);bank(F,9,13.65,4)
line(F,2.55,(9,13.3),(9,49),(5.5,52.5),(5.5,60.95),z=3)
line(F,1.25,(9,49),(18.5,58.5),(23.3,58.5),(25.75,60.95),z=3)
line(F,1.1,(9,13.3),(17,13.3),(20,16.3),(33.6,16.3),(33.6,12.2),z=3)
for x in [5.5,25.75]:
 bank(F,x,60.95,2,.46)
 line(F,.58,(x-.6,60.95),(x+.6,60.95))
for i,x in enumerate([66,90]):
 p='C'+str(i+1)
 def L(n,w,*pts,z=0):line(p+n if n!='V' else T,w,*[(x+u,y) for u,y in pts],z=z)
 L('V',1.32,(-4.45,34.45),(-2.25,34.45))
 bank(T,x-3.3,34.45,4)
 L('V',1.1,(-2.25,34.45),(-1.1,35.6),(-1.1,39.8),z=3)
 for yy in [37.85,38.65,39.45]:
  via(T,x-1.085,yy,.4);via(p+'RAW',x+1.085,yy,.4)
 L('RAW',1.38,(.5,34.45),(6.95,34.45))

 for k,sgn in enumerate([-1,1]):
  n='SW'+str(k+1)
  L(n,.31,(sgn*.54,36.55),(sgn*.54,40.78),(sgn*1.28,41.52))
  L(n,.88,(sgn*1.22,41.46),(sgn*2.55,42.79),(sgn*2.55,45.25))
  L(n,1.58,(sgn*2.55,43.7),(sgn*2.55,45.25))
 for yy in [37.65,38.45,39.25,40.05,40.85]:via(G,x,yy,.4)
 L('RAW',.29,(1.04,40),(1.04,40.4),(1.54,40.4))
 # parallel load paths to current shunt
 L('RAW',1.25,(1.1,34.45),(1.1,39.7),(1.95,40.55),(5,40.55),z=1)
 bank(p+'RAW',x+1.2,34.45,3)
 bank(p+'RAW',x+5,40.55,2)
 L('OUT',1.32,(5,43.45),(5,49.6),(3,51.6),(3,52.4))
 L('OUT',.95,(1.095,52.25),(4.905,52.25))
 L('SRC',1.3,(1.095,58.3),(3.635,58.3),(3.635,60),(4.905,60))
 L('SRC',1.42,(2.45,58.3),(3.05,59.9))
 L('IS',1.15,(1.095,66.05),(4.905,66.05));L('IS',1.3,(3,66.05),(3,67.75))
 bank(p+'_BUS',x+3,70.65,2)
 L('_BUS',1.25,(3,70.65),(3,74.6),(1,76.6),(-2.55,76.6),z=1)
 L('_BUS',.32,(-13.25,70.53),(-13.2,71.84));L('_BUS',.32,(-10.75,70.53),(-10.8,71.84))
 L('_BUS',.4,(-13.2,71.84),(-13.2,69.65),(-12,69.65),z=3)
 L('_BUS',.4,(-10.8,71.84),(-10.8,69.65),(-12,69.65),z=3)
 L('_BUS',.97,(-12,69.65),(-10.8,69.65),(-10.15,70.1),(2.45,70.1),(3,70.65),z=3)
 bank(p+'_BUS',x-2.55,76.3,2)
for ref in ['U5','U6','U7','U4','U1','U11','U12','U14','U15']:
 o=parts[ref]
 for dx in ([-1.45,0,1.45] if ref in ('U5','U6') else [0]):
  for dy in ([-1.45,0,1.45] if ref in ('U5','U6') else [-.8,.8] if ref in ('U7','U11','U14') else [0]):
   u,v=rot(dx,dy,o.a);via(G,o.x+u,o.y+v)
if __name__=='__main__':diff()
for p,x,y,t in [('PC',50,9.47,-1),('C1',54,70.53,1),('C2',78,70.53,1)]:
 for sg in [1,-1]:
  n=p+'D_'+('P' if sg==1 else 'N')
  u=x-t*sg*.25
  via(n,u,y-t*.05,.4)
  line(n,.16,(u,y-t*.05),(u,y+t*.35),(x+t*sg*.4,y+t*1.31),z=1 if sg==1 else 3)
 if p=='PC':
  via('PCCC1',50.75,9.08,.4)
  line('PC_VBUS',.16,(48.75,9.47),(48.8,8.16));line('PC_VBUS',.16,(51.25,9.47),(51.2,8.16))
if __name__=='__main__':diff()
# Core supply split
line('V1V2',1.65,(26.6,9),(26.6,12.55))
line('V1V2',1.1,(26.1,12.55),(28.5,12.55))
bank('V1V2',26.6,11.9,3)
line('V1V2',1.7,(26.6,11.9),(23.8,14.7),(23.8,24.6),(26.6,27.4),z=1)
bank('V1V2',26.6,27.4,3)
line('V1V2',1.42,(26.6,27.4),(40,27.4),(44.4,31.8),(46.7,31.8),z=3)
line('V1V2',1.24,(29.6,27.4),(29.6,42),(33.5,45.9),(33.5,48.2),z=3)
# Match the longer SS routes
def tune():
 for n in ['A1RX_N','A1TX_N','A2RX_N','A2TX_N','C2RX_N','CASTX_N','CASRX_P','PCR1_N','PCR1_N','PCR1_N']:
  def length(k):return sum(hypot(x-X,y-Y) for m,z,w,x,y,X,Y in fix if m==k)
  delta=length(n[:-1]+('N' if n.endswith('P') else 'P'))-length(n)
  geom=list(allgeo());tree=sh.STRtree([i[2] for i in geom])
  options=[]
  for i,(m,z,w,x,y,X,Y) in enumerate(fix):
   if m!=n:continue
   a,b=np.array([x,y]),np.array([X,Y]);ll=hypot(x-X,y-Y);t=(b-a)/ll
   for sign in [-1,1]:
    d=np.array([-t[1],t[0]])*sign
    for height in [delta/(2*sqrt(2)-2),.67,.61,.56,.5,.45,.4]:
     if height>delta/(2*sqrt(2)-2)+.01:continue
     L=2*height+.53
     if L+.42>ll:continue
     for off in np.linspace(.21,ll-L-.21,13):
      p=a+t*off;q=p+t*L
      pts=[a,p,p+height*(d+t),q+height*(d-t),q,b]
      s=LineString(pts).buffer(w/2)
      if any(geom[j][0]!=m and geom[j][1] in (z,2) for j in tree.query(s,predicate='dwithin',distance=.115)):continue
      options.append((height-.002*abs(off+L/2-ll/2),i,z,w,pts))
  if options:
   _,i,z,w,pts=max(options,key=lambda r:r[0]);fix.pop(i);path(n,z,w,pts)
tune()
if __name__=='__main__':diff()
# Matching front detour on inner side of first host bend
for i,t in enumerate(fix.copy()):
 if t[0]=='PCR1_N' and t[1]==0 and t[-2:]==[53.8,13.71]:
  fix.remove(t)
  path('PCR1_N',0,.246,[(52.91,14.6),(52.99,14.52),(52.99,13.79),(53.07,13.71),(53.8,13.71)])
if __name__=='__main__':diff()
def stitch():
 geom=list(allgeo());tree=sh.STRtree([v[2] for v in geom])
 for n,x,y,w in vfix.copy():
  if not n.endswith(('_P','_N')):continue
  if any(m==G and hypot(u-x,v-y)<1.1 for m,u,v,_ in vfix):continue
  for R in [.95,1.05,1.15,1.25,1.35,1.45,1.65]:
   for a in range(0,360,30):
    i,j=rot(R,0,a);u=round(x+i,2);v=round(y+j,2)
    if any(hypot(X-u,Y-v)<.6 for _,X,Y,_ in vfix):continue
    if any(geom[k][0]!=G or (geom[k][3] and geom[k][3].d) for k in tree.query(Point(u,v),predicate='dwithin',distance=.41)):continue
    via(G,u,v,.4);break
   else:continue
   break
stitch()
vfix[:]=[v for v in vfix if not(v[0]==G and v[2]==67.72)]
