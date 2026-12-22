"""2-D finite-difference odd-mode solver: edge-coupled microstrip on JLC04161H-7628 (outer layer)."""
import numpy as np, sys
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
H=0.2104; T=0.035; ER=4.4; MASK=0.0152; ERM=3.8
def cap(w,s,er=ER,h=0.0076,gnd=None,mask=True,single=False):
    # half-domain; x=0 symmetry plane (PEC for odd mode, or magnetic wall for single with s<0)
    X=max(3.0,(s or 0)/2+w+2.5); Y=H+1.6
    def grid(marks,L,fine,coarse):
        pts=[0.0]; 
        while pts[-1]<L:
            d=min(abs(pts[-1]-m) for m in marks); step=min(coarse,max(fine,fine+0.18*d)); 
            nx=pts[-1]+step
            for m in marks:
                if pts[-1]<m-1e-9<nx+fine*0.4 : nx=m; break
            pts.append(nx)
        return np.array(pts)
    x0=(0 if single else s/2); x1=x0+(w/2 if single else w)
    mk=[x0,x1]+([x1+gnd] if gnd else [])
    x=grid(mk,X,h,0.15); y=grid([H,H+T,H+T+MASK],Y,h,0.15)
    nx,ny=len(x),len(y)
    xc=(x[1:]+x[:-1])/2; yc=(y[1:]+y[:-1])/2
    eps=np.ones((nx-1,ny-1))
    eps[:,yc<H]=er
    if mask:
        for i,xx in enumerate(xc):
            on = x0<=xx<=x1 or (gnd and xx>=x1+gnd)
            near = (x0-MASK<=xx<=x1+MASK)
            for j,yy in enumerate(yc):
                if yy>H:
                    if on and yy<H+T+MASK: eps[i,j]=ERM
                    elif near and yy<H+T: eps[i,j]=ERM
                    elif yy<H+MASK: eps[i,j]=ERM
    def solve(eps):
        idx=lambda i,j:i*ny+j
        V=np.full(nx*ny,np.nan)
        for i in range(nx):
            for j in range(ny):
                if j==0 or j==ny-1 or i==nx-1: V[idx(i,j)]=0
                if i==0 and not single: V[idx(i,j)]=0
                if H-1e-9<=y[j]<=H+T+1e-9:
                    if x0-1e-9<=x[i]<=x1+1e-9: V[idx(i,j)]=1
                    elif gnd and x[i]>=x1+gnd-1e-9: V[idx(i,j)]=0
        dx=np.diff(x);dy=np.diff(y)
        I=[];J=[];W=[]
        for i in range(nx-1):
            for j in range(ny-1):
                e=eps[i,j]; 
                gx=e*dy[j]/dx[i]/2; gy=e*dx[i]/dy[j]/2
                for a,b,g in((idx(i,j),idx(i+1,j),gx),(idx(i,j+1),idx(i+1,j+1),gx),(idx(i,j),idx(i,j+1),gy),(idx(i+1,j),idx(i+1,j+1),gy)):
                    I+=[a,b,a,b];J+=[b,a,a,b];W+=[-g,-g,g,g]
        A=coo_matrix((W,(I,J)),shape=(nx*ny,)*2).tocsr()
        k=~np.isnan(V);u=~k
        Vv=np.where(k,V,0)
        sol=spsolve(A[u][:,u],-A[u][:,k]@Vv[k]); Vv[u]=sol
        return float(Vv@(A@Vv))
    e0=8.854e-12
    return solve(eps)*e0, solve(np.ones_like(eps))*e0
def z(w,s,**k):
    C,C0=cap(w,s,**k); c=2.998e8
    if k.get('single'): C*=2; C0*=2   # half structure -> full
    # energy: V^T A V = C*V^2 (per half)
    z=1/(c*np.sqrt(C*C0)); return (z if k.get('single') else 2*z, C/C0)
if __name__=="__main__":
    print("SE 50 check w=0.35:",z(0.35,0,single=True))
    for w,s in((0.2,0.127),(0.22,0.15),(0.23,0.15),(0.25,0.18),(0.25,0.2),(0.26,0.2),(0.28,0.2),(0.2,0.1)):
        a=z(w,s); b=z(w,s,gnd=0.3); print(w,s,"diff %.1f er %.2f"%a," coplanar gnd .3: %.1f"%b[0])
