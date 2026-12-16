from layout import *
def pos(k):
 if type(k)==str:return pads[k][:2]
 return tuple(round(u,5) for u in k)
def wire(n,z,w,*path):
 for a,c in zip(path,path[1:]):
  x,y=pos(a);X,Y=pos(c)
  if hypot(x-X,y-Y)<.00001:continue
  lines.append((n,z,w,x,y,X,Y));obs.append((n,z,x,y,X,Y,w,w,1))
def link(k,w,*path):
 x,y,z,n,*_=pads[k]
 for q in path:
  if type(q)==str:assert pads[q][3]==n,(k,q,n)
 wire(n,z,w,k,*path)
def via(n,x,y,w=.45,dr=.2):
 vias.append((n,x,y,w,dr));obs.append((n,2,x,y,x,y,w,w,2))
def dog(k,x,y,w=.18):
 link(k,w,(x,y));via(pads[k][3],x,y)
# Exposed ground pad
for x in (13.1,14.5,15.9):
 for y in (11.7,13.1,14.5):via(G,x,y)
# PCIe and reference clock, top
for p,j in [(48,55),(47,53),(42,43),(41,41),(35,31),(34,29)]:
 k='U1.'+str(p);m='J2.'+str(j);x,y=pos(k);X,Y=pos(m)
 t=19.65 if p in [48,47] else 20.4
 if p in [47,41,34]:t+=-.22 if Y>y else .22
 link(k,.21 if p in [47,48] else .27,(t,y),(t+abs(Y-y),Y))
 wire(pads[k][3],0,.25 if p in [47,48] else .31,(t+abs(Y-y),Y),m)
for i,(p,j) in enumerate([(45,49),(44,47),(38,37),(37,35)]):
 k='U1.'+str(p);m='J2.'+str(j);c='C'+str(i+6)
 x,y=pos(k);X,Y=pos(m);u,v=pos(c+'.1')
 link(k,.25,(19.18,y),(19.18+abs(y-v),v),c+'.1')
 link(c+'.2',.31,(21.56,v),(21.56+abs(Y-v),Y),m)
dog('U1.39',19.15,13.58,.16);link('R3.1',.15,(19.15,13.58))
# USB super speed
link('J1.A2',.29,(8.08,19.1),(8.56,18.62),(8.71,18.62),(9.53,19.44),'C10.1')
link('J1.A3',.29,(8.4,19.6),(9,20.2),'C11.1')
link('U1.21',.21,(13.1,17.62))
wire('TX1C_P',0,.29,(13.1,17.62),(12.72,18),(12.25,18),(12.03,18.22),(12.03,18.98),(11.57,19.44),'C10.2')
link('U1.22',.21,(13.5,17.62))
wire('TX1C_N',0,.26,(13.5,17.62),(13.5,18.08),(11.38,20.2),'C11.2')
dog('U1.23',13.96,17.83,.18)
dog('U1.24',14.52,17.83,.18)
for i,(pin,y) in enumerate([('B3',23.35),('B2',23.85),('B11',19.35),('B10',19.85)]):
 dog('J1.'+pin,6.34 if pin in ['B3','B10'] else 6.04,y,.22)
link('C12.2',.29,(6.34,23.35))
link('C13.2',.29,(7.33,24.1),(7.08,23.85),(6.04,23.85))
link('C12.1',.29,(11.78,23.35),(13.96,21.17),(13.96,20.8),(13.45,20.29),(13.19,20.29),(12.83,19.93),(12.83,19.74),(13.19,19.42),(13.63,19.42),(13.96,19.05),(13.96,17.83))
link('C13.1',.29,(11.65,24.1),(14.52,21.23),(14.52,17.83))
# receipt side
for i,(k,x,y,a,h) in enumerate([('U1.26',15.03,21.16,12.05,19.35),('U1.27',15.53,21.74,12.15,19.85)]):
 n=pads[k][3];xx=pos(k)[0]
 link(k,.2,(xx,17.6),(x,17.6+abs(x-xx)))
 wire(n,0,.29,(x,17.6+abs(x-xx)),(x,y-(x-a)),(a,y),(10.55,y))
 via(n,10.55,y)
 wire(n,1,.29,(6.04+.3*i,h),*([(6.72,h),(7.14,18.82),(7.37,18.82),(7.79,h)] if not i else []),(7.85-.25*i,h),(7.85-.25*i+(y-h),y),(10.55,y))
for i,(p,x,y,tx) in enumerate([(28,16.04,23.6,12.95),(29,16.54,24.1,13.16)]):
 k='U1.'+str(p);xx=pos(k)[0]
 link(k,.20,(xx,17.74-.21*i),(x,17.74-.21*i+x-xx))
 wire(pads[k][3],0,.29,(x,17.74-.21*i+x-xx),(x,y-(x-tx)),(tx,y),*([(12.89,23.6),(12.35,23.06),(12.35,22.98),(12.05,22.68),(11.92,22.68),(11.59,23.01),(11.59,23.08),(11.07,23.6)] if not i else []),'J1.A'+str(10+i))
for x,y in [(6.14,18.5),(6.14,24.7),(11.12,20.68),(13.37,18.9),(9.02,22.88)]:via(G,x,y)
# USB 2.0
link('J1.A6',.19,(6.8,21.84),'J1.B6')
dog('J1.B7',6.25,21.35)
dog('J1.A7',7.58,22.1)
wire('USB_N',1,.19,(6.25,21.35),(6.83,21.35),(7.58,22.1),(9.3,22.1),(9.45,22.25),(10.9,22.25),(11.56,21.59),(11.56,17.6),(11.42,17.46))
dog('U1.17',11.42,17.46)
link('J1.A6',.19,(8.2,21.1),(9.9,22.8),(10.39,22.74))
via('USB_P',10.39,22.74)
wire('USB_P',1,.19,(10.39,22.74),(11.09,22.74),(11.92,21.91),(11.88,16.41))
dog('U1.18',11.88,16.41)
# power path
for a,c,y in [('A4','B9',20.45),('A9','B4',22.75)]:
 link('J1.'+a,.28,(6.96,pos('J1.'+a)[1]),(6.71,pos('J1.'+c)[1]),'J1.'+c)
 via("VBUS",6.04,20.35 if c=='B9' else 22.85)
 via("VBUS",6.64,20.35 if c=='B9' else 22.85)
wire('VBUS',1,.55,(2.85,4.75),(2.85,6.25),(1.23,6.25))
wire(U,1,.32,(4.75,5.75),(4.75,6.25))
wire(U,1,.62,(4.75,6.06),(5.65,6.06),(5.65,6.97))
for x in [2.14,2.86,4.75,5.45]:
 for y in [5.85,6.52]:
  via('VBUS' if x<3 else U,x,y)
wire('VBUS',1,.74,(2.1,5.92),(2.86,5.92))
wire('VBUS',1,.72,(2.1,6.4),(2.86,6.4))
wire(U,1,.68,(4.75,6.47),(5.45,6.47))
link('C38.1',.16,(5.75,5.445),(5.555,5.25),'U4.6')
link('C38.2',.18,(5.005,4.495),'U4.5')
via(G,1.23,4.75);via(G,3.8,5.05);via(G,3.8,5.95)
link('U2.3',.55,'C1.1')
link('U2.1',.55,'C1.2')
link('U2.2',.55,(25.0,5.1));wire('SW',1,.63,(25.0,5.1),(26.035,6.135),'L1.1')
link('U2.6',.22,(19.4625,3.55),(20.1325,2.88),'C3.2')
link('C3.1',.22,(21.075,3.45),(20.8,3.725),(20.8,4.73),(21.17,5.1),'U2.2')
link('U2.4',.2,(18.375,6.05),'R1.2')
link('R2.1',.18,(17.48,6.345),(18.375,6.05))
link('C2.1',.26,(21.125,6.05))
for x in (21.1,21.72):
 via(U,x,6.05)
for x in (21.8,22.6,23.35):via(G,x,4.15)
via(U,21.65,6.63);wire(U,1,.43,(21.65,6.63),(21.72,6.05))
for y in [9.12,9.57]:
 wire(V,1,.68,(28.405,y),(32.8,y))
 for x in (28.41,29.2,31.655,32.8):
  if y==9.12:via(V,x,y)
wire(G,1,.58,(30.7,7.45),(32.8,7.45))
for x in (31.7,32.35,32.95):via(G,x,7.54)
link('U1.64',.2,(11.5,8.5));wire('LX1',0,.46,(11.5,8.5),(9.965,6.965),'L2.1')
link('L2.2',.65,(12.335,6.1),'C15.1')
via(T,12.34,6.35);via(T,14.65,6.1)
link('U1.1',.2,(10.05,10.1),(9.285,9.335),'C14.1')
for j in [2,20,25,30,31,33,36,40,43,46,49,53]:
 k='U1.'+str(j);x,y=pos(k)
 if x==18.35:x=17.6
 elif y==16.95:y=16.15 if j!=31 else 16.85; x-=.08 if j==31 else 0
 elif y==9.25:y=10.08
 else:x=11.5
 dog(k,x,y,.18)
# socket +3V3
for j in [2,4,12,14,16,18,70,72,74]:
 k='J2.'+str(j);x,y=pos(k)
 dog(k,31.42 if j%4==2 else 30.62,y,.27)
for y,y2 in [(22.5,23),(19,20.5),(5,6)]:
 wire(V,0,.65,(31.62,y),(31.62,y2))
# inspect
def check():
 from shapely.geometry import box,LineString,Point
 from shapely.strtree import STRtree
 geo=[]
 for i,(n,z,x,y,X,Y,w,h,t) in enumerate(obs):
  if t:q=(Point(x,y) if (x,y)==(X,Y) else LineString([(x,y),(X,Y)])).buffer(w/2)
  else:q=box(x-w/2,y-h/2,x+w/2,y+h/2)
  geo.append(q)
 tree=STRtree(geo)
 for i,q in enumerate(geo):
  for j in tree.query(q.buffer(.105)):
   if j>=i:continue
   a,c=obs[i],obs[j]
   if a[1]+c[1]==1:continue
   if a[0]==c[0] and (a[-1]!=2 or c[-1]!=2):continue
   if q.distance(geo[j])<.09999:print('conflict',round(q.distance(geo[j]),3),a[:6],c[:6])
obs.append(('KO',0,2.815,21.6,2.815,21.6,5.63,7,0))
if __name__=='__main__':check()
