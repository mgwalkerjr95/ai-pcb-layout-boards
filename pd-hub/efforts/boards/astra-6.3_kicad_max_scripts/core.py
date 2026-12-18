from libread import *
import math,sys,json,os,csv,re,uuid,collections
from math import sin,cos,radians,hypot
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_DNS,'quay.01.'+str(k)))
def fmt(x):return str(round(x,5))
def xy(x,y):return fmt(x)+' '+fmt(y)
def rot(x,y,r):
 c=round(cos(radians(r)),6);s=round(sin(radians(r)),6)
 return (x*c+y*s,y*c-x*s)
parts={}; pa={}; npads=collections.defaultdict(list); counts=collections.Counter()
tracks=[];vias=[];texts=[];zones=[];ssid=[];hits=[];stage=1
def pg(i):global stage;stage=i
G='GND';V='V3V3';K='V1V2';B='V5';M='VIN24'
def row(n,l,p,w,h,ep=None,top=0,y=0):
 pts=[(-l,(i-(n-1)/2)*p,w,h) for i in range(n)]
 pts+=[((i-(top-1)/2)*p,y,h,w) for i in range(top)]
 pts+=[(-x,-y,w,h) for x,y,w,h in pts]
 if ep:pts+=[(0,0,*ep)]
 return pts
def lib(q,offset=(0,0)):
 pads=[]
 for p in libpads(q):
  if type(p)!=list or str(p[0])!='pad':continue
  x,y,*r=get(p,'at');w,h=get(p,'size');d=get(p,'drill')
  if d and str(d[0])=='oval':d=d[1:]
  if len(d)==1:d=d*2
  if r and r[0]%180:w,h=h,w;d=d[::-1]
  pads.append((x+offset[0],y+offset[1],w,h,str(p[1]),d,str(p[3])))
 return pads
def put(ref,val,fp,pads,nets,x,y,r=0,b=0,names=None,lid='',body=None,mpn='',note=''):
 if len(ref)==1:counts[ref]+=1;ref=ref+str(counts[ref])
 assert ref not in parts,ref
 if type(nets)==str:nets=nets.split()
 if type(names)==str:names=names.split()
 if type(nets)==list:
  assert len(pads)==len(nets),(ref,len(pads),nets)
  nets={str(i+1):v for i,v in enumerate(nets)}
 if type(names)==list:
  assert len(names)==len(nets),(ref,len(names),names,len(nets))
  names={str(i+1):v for i,v in enumerate(names)}
 a=parts[ref]=dict(ref=ref,val=val,fp=fp,x=x,y=y,r=r,b=b,body=body,lid=lid,mpn=mpn or val,note=note,stage=stage,pads=[])
 for i,p in enumerate(pads):
  X,Y,w,h,*opts=p
  num,d,shape=opts or (str(i+1),[],'rect')
  net=nets[num] if num else '-'
  if b:Y=-Y
  dx,dy=rot(X,Y,r);xx,yy=x+dx,y+dy
  W,H=(h,w) if r%180 else (w,h)
  D=d[::-1] if r%180 else d
  name=(names or {}).get(num,'') or (num if ref[0]=='J' else '~')
  pad=dict(num=num,x=X,y=Y,w=w,h=h,d=d,s=shape,n=net,name=name,X=round(xx,6),Y=round(yy,6),W=W,H=H,D=D,b=b,ref=ref)
  a['pads'].append(pad)
  pa[ref+'.'+str(num)]=pad
  if net!='-':npads[net].append(pad)
 return ref
def pos(p):
 if isinstance(p,str):
  a=pa[p];return (a['X'],a['Y'])
 return p
def tr(net,w,*pts,b=0):
 for p,q in zip(pts,pts[1:]):
  x,y=pos(p);xx,yy=pos(q)
  if hypot(xx-x,yy-y)>.00001:tracks.append((net,b,w,x,y,xx,yy))
def via(n,x,y,w=.42,d=.2):vias.append((n,x,y,w,d))
def array(n,x,y,nx,ny,step=.9):
 for i in range(nx):
  for j in range(ny):via(n,x+(i-(nx-1)/2)*step,y+(j-(ny-1)/2)*step)
def zn(n,b,prio,*points):zones.append((n,b,prio,points))
def box(n,b,prio,x,y,X,Y):zn(n,b,prio,(x,y),(X,y),(X,Y),(x,Y))
def txt(t,x,y,sz=.8,r=0,b=0):texts.append((t,x,y,sz,r,b))
sizes={'0402':(.5,.55,.5),'0603':(.85,.9,.8),'0805':(1,1.35,1),'1206':(1.45,1.8,1.25),'1210':(1.5,2.7,1.3),'2512':(2.95,3.4,1.9),'1812':(2.1,3.45,1.6),'ESD':(.35,.50,.3),'0603L':(.8,1,.8),'DPA':(1.55,1.35,1.1),'SMA':(2.05,1.9,1.5),'SMB':(2.3,2.45,1.8),'SOD323':(1.15,.65,.65),'L7':(2.65,3.4,2.25),'L4':(1.55,1.95,1.55)}
cats={}
def two(t,v,n1,n2,x,y,r=0,b=0,size='0402',lid='',mpn='',note=''):
 d,h,w=sizes[size]
 key=(t,v,size); lid=lid or cats.get(key,'')
 return put(t,v,('DPY-2' if size=='ESD' else size if size[0].isalpha() else t+'_'+size),[(-d,0,w,h),(d,0,w,h)],[n1,n2],x,y,r,b,('K A' if t=='D' else '1 2' if t=='F' else None),lid,(2*d+w,h),mpn,note)
def cap(n,x,y,r=0,b=0,v='100n 16V',sz='0402',lo=G,**kw):return two('C',v,n,lo,x,y,r,b,sz,**kw)
def res(v,n,m,x,y,r=0,b=0,**kw):return two('R',v,n,m,x,y,r,b,**kw)
def esd(n,x,y,r=0,b=0):
 dx,dy=rot(.35,0,r)
 return two('D','TPD1E05U06',n,G,x+dx,y+dy,r,b,'ESD','C436349','TPD1E05U06DPYR')
def tv(n,x,y,r=0,b=0,hv=False):
 return two('D','SMF24A' if hv else 'SMF5.0A',n,G,x,y,r,b,'DPA',mpn=('SMF24A' if hv else 'SMF5.0A')+'-TP')
def mos(ref,net,x,y,r=0,b=0):
 return put(ref,'AO3400A','SOT-23',[(-1,-.95,.95,.65),(-1,.95,.95,.65),(1,0,.95,.65)],net,x,y,r,b,'G S D','C20917',(3,2.9))
def paircaps(n,x,y,r=0,span=.8):
 # direction of data along x rotated by r. P pin is local -Y
 for i,j in zip([-1,1],'PN'):
  dx,dy=rot(0,i*span/2,r);two('C','100n 16V',n+'0_'+j,n+'_'+j,x+dx,y+dy,r)
def padat(n,idx=0):
 p=npads[n][idx];return (p['X'],p['Y'])
def segpair(n,pts,flip=False,b=0,w=.25,sep=.4):
 # P to left in drawing coordinates (-normal); miter constant offset spacing
 pts=list(map(pos,pts)); d=[]
 for (x,y),(X,Y) in zip(pts,pts[1:]):
  l=hypot(X-x,Y-y)
  d.append(((Y-y)/l,(x-X)/l))
 d=[d[0]]+d+[d[-1]];ret=[]
 for j,c in enumerate('PN'):
  off=sep/2*(1 if j==flip else -1); pp=[]
  for (x,y),(i,k),(u,v) in zip(pts,d,d[1:]):
   p=1+i*u+k*v;pp.append((x+(i+u)*off/p,y+(v+k)*off/p))
  tr(n+'_'+c,w,*pp,b=b);ret.append((pp[0],pp[-1]))
 return ret
