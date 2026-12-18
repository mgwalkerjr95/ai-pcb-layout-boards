import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def solve(w,pitch,h=.2104,mask=.03048,shrink=.0):
 def axis(arr):
  a=np.unique(np.r_[np.arange(0,.45,.005),np.arange(.45,1,.02),np.arange(1,3,.055),arr])
  return np.unique(np.round(a,7))
 X=axis([(pitch-w)/2,(pitch+w)/2]);Y=axis([h,h+.035,h+.035+mask/2,h+mask])
 x,y=np.meshgrid(X,Y)
 pad=(np.abs(x-pitch/2)<=(w+1e-7)/2)&(y>=h-1e-8)&(y<=h+.035+1e-8)
 fixed=(y==0)|(x==0)|pad
 n=np.arange(x.size).reshape(x.shape)
 edges=[]
 for H in [0,1]:
  sl0=(slice(None),slice(None,-1)) if H else (slice(None,-1),slice(None))
  sl1=(slice(None),slice(1,None)) if H else (slice(1,None),slice(None))
  a=n[sl0].ravel();b=n[sl1].ravel()
  Xc=(x[sl0]+x[sl1]).ravel()*.5;Yc=(y[sl0]+y[sl1]).ravel()*.5
  den=np.diff(x,axis=1).ravel() if H else np.diff(y,axis=0).ravel()
  for sign in [-1,1]:
   dy=np.diff(np.r_[Y[0],Y,Y[-1]])[int(sign>0):][:len(Y)]
   dx=np.diff(np.r_[X[0],X,X[-1]])[int(sign>0):][:len(X)]
   length=np.broadcast_to(dy[:,None] if H else dx,n[sl0].shape).ravel()*.5
   Xe=Xc+sign*(not H)*length*.5;Ye=Yc+sign*H*length*.5
   er=np.where(Ye<h,4.4,np.where(Ye<h+np.where(abs(Xe-pitch/2)<w/2,.035+mask/2,mask),3.8,1.0))
   edges.append((a,b,length/den,er))
 a,b,geo,er=map(np.concatenate,zip(*edges))
 def cap(weight):
  c=geo*weight
  L=coo_matrix((np.r_[c,c,-c,-c],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(x.size,x.size)).tocsr()
  f=~fixed.ravel()
  V=pad.ravel().astype(float)
  V[f]=spsolve(L[f,:][:,f],(-L@V)[f])
  return (c*(V[a]-V[b])**2).sum()*8.8541878128e-12
 c=cap(er);c0=cap(1);return 2/(299792458*np.sqrt(c*c0))
if __name__=='__main__':
 for w in [.22,.23,.235,.24,.245,.25,.255]:
  print(w,solve(w,.4),flush=True)
