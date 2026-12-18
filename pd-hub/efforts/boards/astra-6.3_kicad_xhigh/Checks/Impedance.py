"""Atlas A0 uniform microstrip estimate. Requires NumPy and SciPy.

Coordinates in mm. The symmetry plane x=0 and reference conductor y=0
are at 0 V. Solve the positive half at 1 V with open outer boundaries.
Compute modal capacitance per metre from field energy with the modeled
dielectrics and in vacuum. The differential impedance is twice the
odd-mode impedance. This does not model vias, pads or discontinuities.
"""
import numpy as np,scipy.sparse as sp, scipy.sparse.linalg as sl
def z(w,g):
 d=.002
 x,y=np.meshgrid(np.arange(0,1.501,d),np.arange(0,1.001,d))
 cu=(x>=g/2-.0001)&(x<=g/2+w+.0001)&(y>=.210-.0001)&(y<.247)
 free=~(cu|(x==0)|(y==0))
 def c(vac):
  er=np.where(y<.21,4.5,np.where((y<.235)|((y<.26)&(x>g/2-.01)&(x<g/2+w+.01)),3.8,1))
  if vac: er[:]=1
  er=er.ravel()
  ix=np.arange(cu.size).reshape(cu.shape)
  a=np.r_[ix[:,:-1].ravel(),ix[:-1].ravel()];b=np.r_[ix[:,1:].ravel(),ix[1:].ravel()]
  e=2/(1/er[a]+1/er[b])
  M=sp.coo_matrix((np.r_[e,e,-e,-e],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(cu.size,cu.size)).tocsr()
  v=cu.ravel().astype(float);F=free.ravel()
  v[F]=sl.spsolve(M[F][:,F],(-M@v)[F])
  return v@(M@v)*8.854e-12
 return 2/299792458/np.sqrt(c(True)*c(False))
for w in (.246,):
 print(w,.4-w,z(w,.4-w))
