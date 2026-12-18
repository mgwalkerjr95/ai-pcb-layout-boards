from design import *
import itertools,ctypes
import numpy as np
from PIL import Image,ImageDraw
import shapely as sh
from shapely.geometry import LineString, Point,box as rect
from pathlib import Path
route=ctypes.CDLL('./pair.so').route
W=1001;H=801;S=W*H
def xy(p):return (p.x,p.y)
def path(n,z,w,pts):
 pts=[(round(float(x),5),round(float(y),5)) for x,y in pts]
 for a,b in zip(pts,pts[1:]):
  if a!=b:fix.append((n,z,w,*a,*b))
def via(n,x,y,d=.45):vfix.append((n,round(x,5),round(y,5),d))
def sg(p):return np.array(xy(p))
def padshape(p):
 if p.d and p.w==p.h:return Point(p.x,p.y).buffer(p.w/2)
 return rect(p.x-p.w/2,p.y-p.h/2,p.x+p.w/2,p.y+p.h/2)
def allgeo():
 for p in pads:yield (p.n,p.z,padshape(p),p)
 for n,z,w,x,y,X,Y in fix:yield (n,z,LineString([(x,y),(X,Y)]).buffer(w/2),None)
 for n,x,y,w in vfix:yield (n,2,Point(x,y).buffer(w/2),None)
def raster(ignore,clear=.465):
 imgs=[Image.new('L',(W,H)) for i in range(3)]
 dr=[ImageDraw.Draw(i) for i in imgs]
 for d in dr:d.rectangle((0,0,W-1,H-1),outline=1,width=9)
 for n,z,shape,p in allgeo():
  if n in ignore:continue
  for r,layers in [(clear,([0,1] if z==2 else [z])),(.755,[2])]:
   a=shape.buffer(r,quad_segs=3)
   pts=[(int(u*10+.5),int(v*10+.5)) for u,v in a.exterior.coords]
   for layer in layers:dr[layer].polygon(pts,fill=1)
 return np.stack([np.array(img) for img in imgs])
def terminal(p,q,n):
 # pad, centerline start, direction, layer
 dx,dy=normal(p);z=0
 d=.96
 if p.r[0]=='C':
  dx,dy=rot(1,0,parts[p.r].a);d=.82
 if p.r in ['J3','J4']:d=2.1
 if p.r in ['J5','J6','J2'] and p.i.startswith('B'):z=1;d=1.05
 if n=='PCR1' and p.r=='U4':dx,dy=1,0
 if p.r=='U4' and n=='PCT1':d=.84
 if p.r in ['U11','U14']:d=.8
 if n=="CASRX" and p.r.startswith("C"):d=.63
 pos=np.round((sg(p)+sg(q))*.5+np.array([dx,dy])*d,1)
 di=round(atan2(dy,dx)*4/pi)%8
 return pos,di,z,int(round(pos[0]*10)+round(pos[1]*10)*W+S*z)
def ss(n):
 P,Q=bynet[n+'_P'][:2];N,M=bynet[n+'_N'][:2]
 if n in ['C2RX','A2TX','CASRX']:P,Q,N,M=Q,P,M,N
 if n.endswith('D') and len(bynet[n+'_P'])==3:
  Q=bynet[n+'_P'][-1];M=bynet[n+'_N'][-1]
  if P.r==Q.r:Q=bynet[n+'_P'][1];M=bynet[n+'_N'][1]
  if Q.r.startswith('J') and Q.i=='B6':Q=bynet[n+'_P'][1];M=bynet[n+'_N'][1]
 st,di,z,a=terminal(P,N,n);ed,dj,Z,b=terminal(Q,M,n)
 res=np.zeros(40000,dtype='i')
 for cl in [.49,.447,.405,.357]:
  oc=raster({n+'_P',n+'_N'},cl)
  if oc.flat[a] or oc.flat[b]:continue
  size=route(ctypes.c_void_p(oc.ctypes.data),a,b,di,(dj+4)%8,ctypes.c_void_p(res.ctypes.data))
  if size:break
 else:
  print('Failed pair',n,st,ed,oc.flat[a],oc.flat[b]);return
 def unit(di):return np.round([cos(di*pi/4),sin(di*pi/4)],6)
 def perp(d):return np.array([-d[1],d[0]])
 def side(p,q,d):return 1 if np.dot(sg(p)-sg(q),perp(d))>0 else -1
 end=(dj+4)%8; sign=side(P,N,unit(di));inv=sign!=side(Q,M,unit(end))
 if inv:
  if n.endswith('D'):
   print('Dswap',n);return
  # Invert at an IC port, keeping the connector names. USB SS receivers recover sign in TS1/TS2.
  if Q.r.startswith('U'):
   Q.n,M.n=M.n,Q.n;Q,M=M,Q
  elif P.r.startswith('U'):
   P.n,N.n=N.n,P.n;P,N=N,P;sign=-sign
  else:print('cannot swap',n);return
  swaps.append(n)
 pts=res[:size][::-1].tolist()
 pts=[u for i,u in enumerate(pts) if i==0 or i==len(pts)-1 or pts[i-1]+pts[i+1]!=2*u]
 print(n,'swap' if inv else '',round(cl,3), ' '.join(f'{p%W/10},{p%S//W/10}/{p//S}' for p in pts))
 pieces=[]
 for k,it in itertools.groupby(pts,lambda u:u//S):pieces.append((k,np.array([(p%W/10,p%S//W/10) for p in it])))
 for k,(p,q) in enumerate([(P,Q),(N,M)]):
  sn=sign*(1-2*k);last=unit(di);nn=n+('_N' if k else '_P')
  for i,(la,line) in enumerate(pieces):
   ds=np.diff(line,axis=0);ds=ds/np.linalg.norm(ds,axis=1)[:,None]
   ls=[]
   for j,o in enumerate(line):
    before=last if j==0 else ds[j-1]
    after=ds[j] if j<len(ds) else unit(end) if i==len(pieces)-1 else before
    vv=perp(before+after)/(1+np.dot(before,after))
    if j==0 and i>0:
     ls+=[o+sn*.35*perp(last)]
     if len(line)>1 and np.linalg.norm(line[1]-o)>.75:ls+=[o+sn*.2*vv+after*.42]
    elif j==len(line)-1 and i!=len(pieces)-1:
     if np.linalg.norm(line[j-1]-o)>.75:ls+=[o+sn*.2*vv-before*.42]
     ls+=[o+sn*.35*perp(before)]; via(nn,*ls[-1]);last=before
    else:ls+=[o+sn*.2*vv]
   path(nn,la,.246,ls)
   if not i:path(nn,la,.19 if p.r.startswith('U') else .23,[sg(p),ls[0]])
   if i==len(pieces)-1:path(nn,la,.19 if q.r.startswith('U') else .23,[ls[-1],sg(q)])
swaps=[]
for n in ['PCTX','CASTX','CASRX','SDTX','SDRX','A1TX','A2TX','C1TX','C2TX']:
 for suf in ['_P','_N']:
  a,b=bynet[n+'C'+suf];o=sg(a);d=np.array(normal(a));path(a.n,0,.19,[o,o+d*.66,sg(b)-d*.36,sg(b)])
def manual(n,plus,minus,swap='',viaat=-1):
 for j,line in enumerate([plus,minus]):
  net=n+('_N' if j else '_P')
  if viaat==-1:path(net,0,.246,line)
  else:
   path(net,0,.246,line[:viaat+1]);via(net,*line[viaat]);path(net,1,.246,line[viaat:])
 if swap:
  a,b=ends(n) if bynet[n+'_P'][0].r==swap else [bynet[n+k][-1] for k in ('_P','_N')]
  assert a.r==swap
  a.n,b.n=b.n,a.n;swaps.append(n)
def pre():
 for j,x in enumerate([54,78]):
  p='C'+str(j+1);mux='U'+str(11+3*j)
  for n,dr in [(p+'R1',-1),(p+'T2',1)]:
   lines=[]
   for i in [1,-1]:
    k=dr*i
    X=x+dr*2
    lines.append([(x+dr*.5+k*.25,65.15),(x+dr*.5+k*.25,65.9),(x+dr*.72+k*.35,66.5),(x+dr*.72+k*.35,67.1),(x+dr*.85+k*.2,67.7-i*.17),(X+k*.2,68.85-i*.17),(X+k*.2,71.7),(X+k*.4,72.54)])
   manual(n,*lines,mux if dr==-1 else '',3)
 # USB host bifurcation
 manual('PCR1',[(52.227,15),(53.05,15),(54.6,13.6),(54.6,12.5),(54.1,12.1),(52.2,10.3),(52.2,8.3),(52.4,7.46)],[(52.227,14.6),(52.91,14.6),(53.8,13.71),(53.8,12.5),(53.33,12.0),(51.8,10.47),(51.8,8.3),(51.6,7.46)],'U4',3)
 manual('PCT2',[(49.8,14.173),(49.8,13.6),(49.35,13.15),(49.35,12.38),(49.12,11.8),(47.8,10.48),(47.8,8.3),(47.6,7.46)],[(50.2,14.173),(50.2,13.45),(50.02,13.27),(50.02,12.38),(49.52,11.63),(48.2,10.31),(48.2,8.3),(48.4,7.46)],'',3)
 manual('PCR2',[(50.6,14.173),(50.6,11.8),(49.4,10.6),(48.15,10.6),(47.75,10.2),(47.75,9.47)],[(51,14.173),(51,11.6),(49.6,10.2),(48.4,10.2),(48.25,10.05),(48.25,9.47)])
 for i in [0,1]:
  nn='PCRX'+('_P' if i else '_N')
  p=51.4+i*.4;q=49.4+i*.4
  path(nn,0,.23,[(p,16.627),(p,17.75),(p+i*.25,18.25)])
  via(nn,p+i*.25,18.25)
  path(nn,1,.246,[(p+i*.25,18.25),(p,18.9+i*.16),(q,20.9+i*.16),(q,22.75),(q-(1-i)*.25,23.3)])
  via(nn,q-(1-i)*.25,23.3)
  path(nn,0,.23,[(q-(1-i)*.25,23.3),(q,24.45),(q,25.6)])
 a,b=ends('PCRX');a.n,b.n=b.n,a.n;swaps.append('PCRX')

def generate():
 pre()
 for n in ['PCT1','C1T1','C2T1','C1R2','C2R2','CASTX','SDTX','SDRX','PCTX','CASRX','A2TX','A1TX','A1RX','A2RX','C2RX','C2TX','C1RX','C1TX']:ss(n)
 json.dump([fix,vfix,swaps,[p.n for p in pads]],open('pairs.json','w'))
if __name__=='__main__':generate()
else:
 fix[:],vfix[:],swaps,ns=json.load(open('pairs.json'))
 for p,n in zip(pads,ns):p.n=n
