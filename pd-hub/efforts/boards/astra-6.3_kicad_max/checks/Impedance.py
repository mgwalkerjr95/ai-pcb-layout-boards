"""Odd-mode estimate for a uniform outer-layer pair. Run with Python, numpy and scipy.
Geometry is in micrometers. The printed columns give line width, gap, board Dk,
differential ohms and effective relative permittivity. No vias or connector models.
The antisymmetric center is held at 0 V. One volt is applied to one line.
Calculate the capacitance with vacuum and with dielectrics, then use twice Zodd.
"""
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
def calc(w,gap,step=5,h=210,er=4.6,mask=3.8):
 # half section dimensions in um
 x=np.arange(0,1620+step,step); y=np.arange(0,1450+step,step)
 X,Y=np.meshgrid(x,y)
 def cap(vac):
  e=np.ones(X.shape)
  if not vac:
   e[Y<h]=er
   e[(Y>=h)&(Y<h+20)]=mask
   e[(X>=gap/2-10)&(X<gap/2+w+10)&(Y>=h)&(Y<h+45)]=mask
  c=(X>=gap/2)&(X<=gap/2+w)&(Y>=h)&(Y<=h+35)
  f=(~c)&(X>0)&(Y>0); ids=np.arange(X.size).reshape(X.shape)
  a,b,d=zip(*[(ids[:-1,:-1],ii,e[:-1,:-1]*.5) for ii in [ids[:-1,1:],ids[1:,:-1]]],*[(ids[1:,1:],ii,e[:-1,:-1]*.5) for ii in [ids[:-1,1:],ids[1:,:-1]]])
  a,b,d=[np.array(t).ravel() for t in [a,b,d]]
  A=sp.coo_matrix((np.r_[d,d,-d,-d],(np.r_[a,b,a,b],np.r_[a,b,b,a])),(X.size,X.size)).tocsr()
  V=c.astype(float).ravel(); ix=f.ravel(); V[ix]=spsolve(A[ix][:,ix],-(A@V)[ix]);return (V@(A@V))*8.8541878128e-12
 a,b=cap(1),cap(0);print(w,gap,er,round(2/299792458/(a*b)**.5,3),round(b/a,3),flush=True)

for w in (240,245,250):calc(w,400-w,step=2.5,er=4.6)
