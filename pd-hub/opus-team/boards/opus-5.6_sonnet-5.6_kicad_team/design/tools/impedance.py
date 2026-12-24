"""2-D finite-difference field solver for (edge-coupled, optionally coplanar) microstrip with trapezoid-free copper and solder mask.
JLC04161H-7628 outer layer: 7628 prepreg 0.2104 mm Er 4.4, 0.035 mm copper, mask ~0.0152-0.0305 mm Er 3.8."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, sys
E0=8.8541878128e-12; C0=299792458.
def axis(pts,fine,L):
    """graded mesh: fine near the listed points"""
    xs=[0.0]
    pts=sorted(pts)
    x=0.0; out=[0.0]
    P=np.array(pts)
    while x<L:
        d=np.min(np.abs(P-x)); h=min(max(fine,0.12*d),L/25)
        nx=[p for p in pts if x+1e-9<p<=x+h*1.3]
        x=nx[0] if nx else x+h
        out.append(min(x,L))
    return np.array(out)
def solve(w,s,h=0.2104,er=4.4,t=0.035,mask=True,ersm=3.8,c1=0.0305,c2=0.0152,mode="odd",gcpw=None,fine=0.004):
    """half structure, symmetry at x=0. s=None single-ended (trace centred at 0)"""
    L=4.0; H=h+t+3.0
    x1,x2=(0,w/2) if s is None else (s/2,s/2+w)
    px=[0,x1,x2]+([x2+gcpw] if gcpw else [])+([x1-c2,x2+c2] if mask else [])
    X=axis([p for p in px if p>=0],fine,L); Y=axis([0,h,h+t]+([h+c1,h+t+c2] if mask else []),fine,H)
    nx,ny=len(X),len(Y); xc=(X[1:]+X[:-1])/2; yc=(Y[1:]+Y[:-1])/2
    def cap(diel):
        e=np.ones((nx-1,ny-1))
        if diel:
            XX,YY=np.meshgrid(xc,yc,indexing="ij"); e[YY<h]=er
            if mask:
                e[(YY>h)&(YY<h+c1)]=ersm
                e[(XX>x1-c2)&(XX<x2+c2)&(YY>h)&(YY<h+t+c2)]=ersm
        fix=np.zeros((nx,ny),bool); V=np.zeros((nx,ny))
        fix[:,0]=True; fix[:,-1]=True; fix[-1,:]=True
        XN,YN=np.meshgrid(X,Y,indexing="ij"); c=(XN>=x1-1e-9)&(XN<=x2+1e-9)&(YN>=h-1e-9)&(YN<=h+t+1e-9)
        if s is not None and mode=="odd": fix[0,:]=True
        fix|=c; V[c]=1
        if gcpw: fix|=(XN>=x2+gcpw-1e-9)&(YN>=h-1e-9)&(YN<=h+t+1e-9)
        dx=np.diff(X); dy=np.diff(Y)
        # finite volume edge conductances
        ep=np.zeros((nx-1,ny)); ep[:,:-1]+=e*dy/2; ep[:,1:]+=e*dy/2; gx=ep/dx[:,None]
        eq=np.zeros((nx,ny-1)); eq[:-1,:]+=e*dx[:,None]/2; eq[1:,:]+=e*dx[:,None]/2; gy=eq/dy[None,:]
        id=np.arange(nx*ny).reshape(nx,ny)
        I=np.concatenate([id[:-1,:].ravel(),id[:,:-1].ravel()]); J=np.concatenate([id[1:,:].ravel(),id[:,1:].ravel()]); g=np.concatenate([gx.ravel(),gy.ravel()])
        A=sp.coo_matrix((np.concatenate([-g,-g]),(np.concatenate([I,J]),np.concatenate([J,I]))),shape=(nx*ny,)*2).tocsr()
        D=-np.asarray(A.sum(1)).ravel(); A=A+sp.diags(D); f=fix.ravel(); v=V.ravel().copy(); fr=~f
        v[fr]=sl.spsolve(A[fr][:,fr].tocsc(),-A[fr][:,f]@v[f])
        W=0.5*v@(A@v); C=2*W*E0
        return C*2 if s is None else C
    C=cap(True); Ca=cap(False); Z=1/(C0*np.sqrt(C*Ca)); return Z,C/Ca
def zdiff(w,s,**k): z,e=solve(w,s,mode="odd",**k); return 2*z,e
if __name__=="__main__":
    print("SE 0.2933 (JLC table 50 ohm = 11.55 mil):",solve(0.2933,None)[0])
    for s in (0.127,0.15,0.1778,0.2032):
        lo,hi=0.1,0.4
        for _ in range(14):
            m=(lo+hi)/2
            if zdiff(m,s)[0]>90: lo=m
            else: hi=m
        print(f"gap {s}: w={m:.4f} mm for 90 ohm")
    for w,s in ((0.2,0.127),(0.2,0.15),(0.22,0.15),(0.15,0.15),(0.127,0.127),(0.15,0.25)):
        print(w,s,"-> %.1f ohm eeff %.2f"%zdiff(w,s),"with coplanar gnd 0.2/0.3: %.1f / %.1f"%(zdiff(w,s,gcpw=.2)[0],zdiff(w,s,gcpw=.3)[0]))
