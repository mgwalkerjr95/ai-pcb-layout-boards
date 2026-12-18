from design import *
from shapely.geometry import Point,LineString,box
from shapely import STRtree
src=sys.argv[1] if len(sys.argv)>1 else 'r9'
R=[];sh=[];info=[];via=[]
def add(n,z,s,w=0):
 sh.append(s);info.append((n,z,w))
def track(l):
 n,x,y,u,h,z,w=l;geom=Point(x,y) if z==4 else LineString([(x,y),(u,h)])
 if z==4:via.append((n,x,y))
 R.append(l);add(n,z,geom,w/2)
for p in parts:
 for k,x,y,w,h,j,m,o,t in p.pins():
  if not k:w+=.36;h+=.36
  if p.r[0]=='H':w=h=6.55
  if o and w==h:add(t,4 if j else p.z,Point(x,y),w/2)
  else:add(t,4 if j else p.z,box(x-w/2,y-h/2,x+w/2,y+h/2))
npad=len(sh)
for l in dict.fromkeys(open(src)):
 n,*ds=l.split();x,y,u,h,z,w=map(float,ds)
 if z!=4 and (x,y)==(u,h):continue
 if False and (u,h)==(44.2,24.1):u,h=44.19,24.22
 if False and (x,y)==(44.2,24.1):x,y=44.19,24.22
 track([n,x,y,u,h,int(z),w])

tree=STRtree(sh);init=len(sh)
def gap(n,z,G,mm):
 val=mm
 for i in tree.query(G,predicate='dwithin',distance=mm+1.3):
  nn,zz,r=info[i]
  if n==nn or (z!=zz and zz!=4 and z!=4):continue
  val=min(val,G.distance(sh[i])-r-.101)
  if val<=.05:break
 return val
for idx in sorted(range(len(R)),key=lambda q:0 if R[q][0].endswith(('_P','_N')) else 1):
 n,x,y,u,h,z,w=R[idx]
 if z==4:continue
 high=n.endswith(('_P','_N'))
 if high:target=.245
 elif n in ('V33','GL33','GL12','SD5','SD_VDD','V12','GND','V5','VIN24','SWV12','SWV33'):target=.55 if n not in ('SWV12','SWV33') else 1
 else:continue
 i=idx+npad;lim=gap(n,z,sh[i],target/2)
 wid=max([w]+[s for s in ([.16,.2,.22,.235,.245] if high else [.15,.20,.28,.4,.55,.75,1]) if s<=lim*2])
 R[idx][-1]=wid;info[i]=(n,z,wid/2)
def insert(n,x,y,z=4,w=.35):
 x=round(x,4);y=round(y,4)
 if x<.75 or y<.75 or x>99.25 or y>79.25:return False
 for nn,a,b in via:
  if abs(a-x)+abs(b-y)>1:continue
  if math.hypot(x-a,y-b)<.46:return False
 if gap(n,z,Point(x,y),w/2)<w/2:return False
 track([n,x,y,x,y,z,w]);return True
# VIP current sharing
for n,x,y in list(via):
 if n not in ['V12','VIN24','V5','A1SW','A2SW','IS1','IS2','REG1','REG2','RAW1','RAW2','GND']:continue
 if n=='GND':continue
 if n=='V12' and x<75:continue
 if n=='V5' and x<51:continue
 count=0
 for dx,dy in [(a,b) for a,b in [(0,.6),(0,-.6),(.6,0),(-.6,0),(.6,.6),(-.6,.6),(-.6,-.6),(.6,-.6),(0,1.1),(0,-1.1),(1.1,0),(-1.1,0)]]:
  if count>=(7 if n=='VIN24' and abs(x-78.7)<.5 else 4 if (n=='V5' and abs(x-73)<.5) else 2):break
  P0=Point(x+dx,y+dy);side=set()
  for j in tree.query(P0,predicate='dwithin',distance=1.3):
   nn,z,r=info[j]
   if nn==n and z!=4 and P0.distance(sh[j])-r<.04:side.add(z)
  if 0 not in side or (1 not in side and n not in ('V12','V5','VIN24')):continue
  if insert(n,x+dx,y+dy):count+=1
# ground paddle vias
for p in parts:
 for k,x,y,w,h,j,m,o,t in p.pins():
  if t==g and p.r[0]=='U' and w*h>1:
   for dx in (0,.65,-.65,1.35,-1.35):
    for dy in (0,.65,-.65,1.35,-1.35):
     if abs(dx)<w/2-.1 and abs(dy)<h/2-.1:insert(g,x+dx,y+dy)
print('extra',len(sh)-init)
with open('improved','w') as out:
 for r in R:print(*r,file=out)
