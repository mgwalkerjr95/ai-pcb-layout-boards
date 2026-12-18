from design import *
from shapely.geometry import LineString
fi=open('fixed','w')
def line(name,pts,w=.22,z=0):
 for (x,y),(u,t) in zip(pts,pts[1:]):print(name,round(x,5),round(y,5),round(u,5),round(t,5),z,w,file=fi)
def pair(n,pts,sg=1,z=0):
 for a,k in enumerate(diff(n)):
  l=LineString(pts).offset_curve((1-2*a)*.2*sg,join_style=2)
  uv=list(l.coords)
  for i in (0,-1):
   pp=[p.pin(key) for p in parts for key,val in p.n.items() if val==k]
   val=min(pp,key=lambda q:math.dist(q,uv[i]))
   if math.dist(val,uv[i])<.81:uv[i]=val
  line(k,uv,z=z)
pair('C1T',[(42.5,29.2),(41.25,29.2),(35.15,35.3),(30.2,35.3),(21,44.5),(21,55.6),(15,61.6),(15,63.84)])
pair('C1R',[(42.5,30.4),(41.65,30.4),(35.65,36.4),(30.9,36.4),(22.4,44.9),(22.4,56.4),(17,61.8),(17,63.84)])
pair('C2T',[(45.2,31.5),(45.2,40),(46,40.8),(46,54.5),(41,59.5),(41,63.84)])
pair('C2R',[(46.4,31.5),(46.4,39.6),(47.2,40.4),(47.2,55.1),(43,59.3),(43,63.84)])
pair('XTC',[(48,34.5),(48,36),(56.4,44.4),(62.5,44.4)])
pair('XRC',[(49.5,30.4),(50.5,30.4),(51.5,31.4),(51.5,36.4),(58.3,43.2),(59.5,43.2)],-1)
for j,(x,y) in enumerate([(10,51),(35,48)]):
 for a,h in [(-1,'A'),(1,'B')]:
  name='SW'+h+str(j+1)
  line(name,[(x+a*.54,y),(x+a*.54,y-3.02)],.26)
  line(name,[(x+a*.54,y-3),(x+a*2.41,y-4.87),(x+a*2.41,y-6.9)],.72)
def via(n,x,y):
 print(n,x,y,x,y,4,.35,file=fi)
def pin(n,ref,pad=None):
 return next((x,y) for p in parts if p.r.startswith(ref) for k,x,y,*q,t in p.pins() if t==n and (not pad or k==pad))
for i,xx in enumerate([16,42,43]):
 pre=['C1','C2','H'][i]
 host=i==2
 for s in ('_P','_N'):
  pos=s=='_P'
  for k in ('T1C','T2C','R1','R2','T1','T2'):
   n=pre+k+s
   B=k in ('R1','T2C','T2')
   if k not in ('T1','T2'):
    j=pin(n,'J');ds=pin(n,'D')
    if B:via(n,*j)
    line(n,[j,ds],z=int(B))
   if 'T' in k:c=pin(n,'C')
   if k.endswith('C'):
    line(n,[ds,(ds[0],(ds[1]+c[1])*.5),c],z=int(B))
    continue
   u=pin(n,'U')
   dst=c if 'T' in k else ds
   if host:
    if k=='R1':
     a=(46.5 if pos else 45.9,u[1]);via(n,*a)
     line(n,[u,a]);line(n,[a,(a[0],10.8 if pos else 11.05),(dst[0],(10.8 if pos else 11.05)-abs(a[0]-dst[0])),dst],z=1)
    if k=='T1':line(n,[u,(u[0],12.85 if pos else 12.50),dst])
    if k=='R2':line(n,[u,(u[0],13.64 if pos else 13.43),(dst[0],(13.64 if pos else 13.43)-u[0]+dst[0]),dst])
    if k=='T2':
     a=(42.66 if pos else 43.2,14.27);via(n,*a);line(n,[u,a]);line(n,[a,dst],z=1)
   else:
    if B:
     a=(u[0]+(-.39 if k=='R1' else .39),67.34) if not pos else (u[0],66.68)
     via(n,*a);line(n,[u,(u[0],66.70),a] if not pos else [u,a])
     if k=='R1':
      tx=xx-2.2 if pos else xx-1.8
      line(n,[a,(tx,a[1]+abs(tx-a[0])),(tx,71.75),dst],z=1)
     else:
      line(n,[a,(a[0],66.86 if pos else 67.48),dst],z=1)
    elif k=='T1':line(n,[u,(u[0],67 if pos else 67.23),dst])
    else:
     tx=xx+2.45 if pos else xx+2.05
     h=67.12 if pos else 67.32
     line(n,[u,(u[0],h),(tx,h+tx-u[0]),(tx,70.3),dst])

for n,pts in [('A1TC',[(64.6,50.49),(64.6,51.35),(58.25,57.7),(58.25,61.15)]),('A2TC',[(67.4,50.49),(67.4,51.25),(75.5,59.35),(78.6,59.35),(79.25,60),(79.25,61.15)]),('A1R',[(65.75,48.2),(65.75,61.15)]),('A2R',[(69.95,49.35),(75.75,49.35),(86.75,60.35),(86.75,61.15)])]:
 for j,t in enumerate(diff(n)):
  u=pin(t,'C' if 'T' in n else 'U');a=pin(t,'D');b=pin(t,'J')
  ss=list(LineString(pts).offset_curve((1-2*j)*.2,join_style=2).coords)
  if 'T' in n:ss[0]=u
  elif n=='A1R':
   ss[0]=(65.35+.5*j,48.2)
   line(t,[u,ss[0]])
  else:
   ss[0]=(69.8+.45*j,49.55-.5*j)
   line(t,[u,(u[0],48.32-.22*j),ss[0]])
  via(t,*ss[0]);via(t,*a)
  if n=='A1R':ss.insert(1,(65.55+.4*j,49.5));ss.insert(2,(65.55+.4*j,60.4));ss[-1]=a
  if n=='A2R':ss[-1]=(a[0],a[1])
  if n=='A1TC' or n=='A2TC':ss[-1]=a
  line(t,ss,z=1)
  line(t,[a,(a[0],61.5),(b[0],61.5+abs(b[0]-a[0])),b])

pair('HR',[(44.6,17.2),(44.6,17.7),(45.6,18.7),(45.6,24.5)],-1)
for i,x in enumerate([16,42],1):
 for j,t in enumerate(diff('C'+str(i)+'D')):
  a=pin(t,'J','A'+str(6+j));b=pin(t,'J','B'+str(6+j));c=pin(t,'D')
  line(t,[c,(a[0],70.65),a])
  if j:line(t,[a,(b[0],73.21),b])
  else:via(t,*a);via(t,*b);line(t,[a,(b[0],73.21),b],z=1)
  via(t,*c)
  u=pin(t,'U')
  if i==1:
   v=(42.32+.48*j,u[1])
   pts=[(42.55,28.6),(42.55,30.9),(41.85,31.6),(39.6,31.6),(21.2,50),(21.2,56.6),(16,61.8),(16,69.6)]
  else:
   v=(u[0],31.32+.4*j)
   pts=[(44.4,31.5),(44.4,54),(42,56.4),(42,69.6)]
  line(t,[u,v]);via(t,*v)
  vv=list(LineString(pts).offset_curve(.2*(1-2*j),join_style=2).coords);vv[0]=v
  line(t,vv+[c],z=1)
