# finite-volume Laplace on one half of an odd-mode symmetric pair
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def C(w,g,air=False,step=.005):
 # mm, h rounded to 210um
 x,y=np.meshgrid(np.arange(0,1.501,step),np.arange(0,1.201,step))
 tr=(x>=g/2-1e-6)&(x<=g/2+w+1e-6)&(y>=.209999)&(y<=.245001)
 mask=(y<.210001)|((y<.255001)&(x>g/2-.015001)&(x<g/2+w+.015001))
 er=np.where(y<.21,4.6,np.where(mask,3.5,1.))
 if air:er[:]=1
 ind=np.arange(x.size).reshape(x.shape);ids=np.r_[ind[:,:-1].ravel(),ind[:-1].ravel()];js=np.r_[ind[:,1:].ravel(),ind[1:].ravel()]
 # cell dielectric, edge capacitance
 xx=x[1:,1:]-step/2;yy=y[1:,1:]-step/2
 e=np.where(yy<.210,4.6,np.where((yy<.230)|((yy<.255)&(xx>g/2-.015)&(xx<g/2+w+.015)),3.5,1.))
 if air:e[:]=1
 val=np.r_[(np.pad(e,((0,1),(0,0)))+np.pad(e,((1,0),(0,0)))).ravel(),(np.pad(e,((0,0),(1,0)))+np.pad(e,((0,0),(0,1)))).ravel()]/2
 A=coo_matrix((np.r_[val,val,-val,-val],(np.r_[ids,js,ids,js],np.r_[ids,js,js,ids])),shape=(x.size,)*2).tocsr()
 known=((x==0)|(y==0)|tr).ravel()
 v=tr.ravel().astype(float)
 v[~known]=spsolve(A[~known][:,~known],-(A@v)[~known])
 return (v@(A@v))*8.854e-12
for w,g in [(.22,.18),(.21,.19),(.24,.26),(.23,.27),(.31,.19),(.30,.20),(.25,.25)]:
 c=C(w,g);c0=C(w,g,True)
 print(w,g,round(2/299792458/(c*c0)**.5,1),flush=True)
