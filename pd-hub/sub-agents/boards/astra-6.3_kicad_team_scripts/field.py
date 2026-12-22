import numpy as np, math
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def solve(w,g,h=.2104,t=.035,etch=.012):
    # 2D odd-mode electrostatic half section. SI capacitance per metre.
    def grid(ranges):
        return np.unique(np.concatenate([np.linspace(a,b,n+1) for a,b,n in ranges]))
    a=g/2;b=a+w
    xs=grid([(0,a,25),(a,b,65),(b,b+.22,45),(b+.22,1.5,40),(1.5,4,30)])
    ys=grid([(0,h,58),(h,h+t,12),(h+t,h+t+.0152,5),(h+t+.0152,.5,42),(.5,1.5,35),(1.5,4,26)])
    X,Y=np.meshgrid(xs,ys)
    inset=np.clip((Y-h)/t,0,1)*etch
    strip=(X>=a+inset)&(X<=b-inset)&(Y>=h)&(Y<=h+t)
    known=strip|(X==0)|(Y==0)|(X==4)|(Y==4)
    eps=np.where(Y<h,4.4,np.where(Y<h+np.where((X>a-.012)&(X<b+.012),t+.0152,.03048),3.8,1))
    ix=np.arange(X.size).reshape(X.shape)
    def cap(air):
        rows=[];cols=[];values=[]
        for axis in (0,1):
            def orient(a):return a.T if axis==0 else a
            dr=orient(Y if axis==0 else X)
            dt=orient(X if axis==0 else Y)
            t=orient(ix)
            er=orient(eps)
            er=er[:,:-1] if axis==0 else (er[:,1:]+er[:,:-1])/2
            if air:er=1.
            element=np.diff(dt,axis=0)[:,:-1]*er if air else np.diff(dt,axis=0)[:,:-1]*er[:-1,:]
            c=np.zeros_like(dr[:,:-1])
            c[1:]+=element/2;c[:-1]+=element/2
            c/=np.diff(dr,axis=1)
            for u,v in [(t[:,:-1],t[:,1:]),(t[:,1:],t[:,:-1])]:
                rows+=[u.ravel(),u.ravel()];cols+=[u.ravel(),v.ravel()];values+=[c.ravel(),-c.ravel()]
        L=coo_matrix((np.concatenate(values),(np.concatenate(rows),np.concatenate(cols))),shape=(X.size,X.size)).tocsr()
        free=~known.ravel()
        V=strip.ravel().astype(float)
        V[free]=spsolve(L[free,:][:,free],-(L@V)[free])
        return V@(L@V)*8.8541878128e-12
    return 2/(299792458*math.sqrt(cap(1)*cap(0)))
if __name__=='__main__':
    for w in [.21,.22,.23,.24,.25,.26]:
        for pitch in [.4,.42426]:
            print(w,round(pitch-w,4),round(solve(w,pitch-w),2),flush=True)
