"""90 ohm differential pairs for Copper (KiCad python). See class Pairs docstrings."""
import ctypes,math,os,pcbnew
from build_board import OX,OY,W as BW,H as BH
from copper import Copper,LAY
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
L=ctypes.CDLL(ROOT+"/work/libastar.dylib"); F=ctypes.c_float
L.route.argtypes=[ctypes.c_int]*2+[ctypes.c_void_p]*2+[ctypes.c_int]*6+[F,ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
L.rast_poly.argtypes=[ctypes.c_int]*2+[F]*3+[ctypes.c_void_p]*2+[ctypes.c_int,F,ctypes.c_int]
S2=math.sqrt(.5); DIR=[(1,0),(S2,S2),(0,1),(-S2,S2),(-1,0),(-S2,-S2),(0,-1),(S2,-S2)]   # index = angle/45, y down, clockwise on screen
E_,SE,S_,SW,W_,NW,N_,NE=range(8)
WT,GAP=0.2,0.127
def dist(a,b): return math.hypot(a[0]-b[0],a[1]-b[1])
def plen(p): return sum(dist(a,b) for a,b in zip(p,p[1:]))
def isect(p,d,q,e):
    den=d[0]*e[1]-d[1]*e[0]
    if abs(den)<1e-9: return None
    t=((q[0]-p[0])*e[1]-(q[1]-p[1])*e[0])/den; return (p[0]+t*d[0],p[1]+t*d[1])
def unit(a,b):
    l=dist(a,b); return ((b[0]-a[0])/l,(b[1]-a[1])/l)
def offset(c,h):
    """polyline offset by h to the right of travel (y down: right = (-dy,dx))"""
    o=[]; n=len(c)
    for i in range(n):
        if i==0: d=unit(c[0],c[1]); o.append((c[0][0]-d[1]*h,c[0][1]+d[0]*h)); continue
        if i==n-1: d=unit(c[-2],c[-1]); o.append((c[-1][0]-d[1]*h,c[-1][1]+d[0]*h)); continue
        d=unit(c[i-1],c[i]); e=unit(c[i],c[i+1]); p=(c[i-1][0]-d[1]*h,c[i-1][1]+d[0]*h); q=(c[i][0]-e[1]*h,c[i][1]+e[0]*h)
        x=isect(p,d,q,e); o.append(x if x else (c[i][0]-d[1]*h,c[i][1]+d[0]*h))
    return o
def clean(c):
    o=[c[0]]
    for p in c[1:]:
        if dist(p,o[-1])>1e-4: o.append(p)
    i=1
    while i<len(o)-1:
        a=unit(o[i-1],o[i]); b=unit(o[i],o[i+1])
        if abs(a[0]*b[1]-a[1]*b[0])<1e-6 and a[0]*b[0]+a[1]*b[1]>0: o.pop(i)
        else: i+=1
    return o
class Pairs(Copper):
    """extends Copper. log: self.report = [(stem, layer, length_mm, skew_mm)]"""
    def __init__(c,b,owner=""):
        super().__init__(b,owner); c.report=[]
    def ends(c,ref,stem,d=None):
        """((P pad),(N pad), outward heading) of net pair <stem> at component ref. d overrides the heading (0..7, see DIR). The pads must be side by side."""
        P=N=None; ctr=c.fp[ref].GetPosition(); cx,cy=ctr.x/1e6-OX,ctr.y/1e6-OY; ps=[]
        for num,l in c.pads(ref).items():
            for x,y,w,h,net in l:
                if net==c.net(stem+"_P"): ps.append(("P",x,y,w,h))
                if net==c.net(stem+"_N"): ps.append(("N",x,y,w,h))
        best=None
        for a in ps:
            for b in ps:
                if a[0]=="P" and b[0]=="N":
                    q=dist(a[1:3],b[1:3])
                    if best is None or q<best[0]: best=(q,a,b)
        if best is None: raise KeyError(stem+" not on "+ref)
        _,a,b=best; m=((a[1]+b[1])/2,(a[2]+b[2])/2)
        if d is None:
            if abs(a[1]-b[1])<abs(a[2]-b[2]): d=0 if m[0]>cx else 4
            else: d=2 if m[1]>cy else 6
        return (a[1],a[2]),(b[1],b[2]),d
    def obstacles(c,nets,layer,win,res,r,extra=0.0,grid=None,ignore=()):
        x0,y0,x1,y1=win; w=int((x1-x0)/res)+1; h=int((y1-y0)/res)+1; g=grid or (ctypes.c_uint8*(w*h))(); lay=LAY[layer]
        def poly(pts,rr,v=2):
            a=(F*(2*len(pts)))(*[k for p in pts for k in p]); L.rast_poly(w,h,x0,y0,res,g,a,len(pts),rr,v)
        def cap(a,b,rad,soft):
            poly([a,b],rad+r); 
            if soft: poly([a,b],rad+r+soft,1)
        xy=lambda p:(p.x/1e6-OX,p.y/1e6-OY)
        for f in c.b.GetFootprints():
            bb=f.GetBoundingBox(); 
            if bb.GetRight()/1e6-OX<x0-2 or bb.GetLeft()/1e6-OX>x1+2 or bb.GetBottom()/1e6-OY<y0-2 or bb.GetTop()/1e6-OY>y1+2: continue
            for p in f.Pads():
                npth=p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH
                if p.GetNetname() in nets: continue
                if npth or p.GetDrillSizeX()>0 or p.IsOnLayer(lay):
                    if p.IsOnLayer(lay) or npth:
                        sp=p.GetEffectivePolygon(lay,pcbnew.ERROR_OUTSIDE) if not npth else None
                        if sp and sp.OutlineCount():
                            o=sp.Outline(0); poly([xy(o.CPoint(i)) for i in range(o.PointCount())],r)
                        else: q=xy(p.GetPosition()); cap(q,q,max(p.GetDrillSizeX(),p.GetSizeX())/2e6+0.075,0)
        for t in c.b.GetTracks():
            if t.GetNetname() in nets: continue
            isv=t.GetClass()=="PCB_VIA"
            if not isv and t.GetLayer()!=lay: continue
            ss=0.3 if t.GetNetname()[-2:] in("_P","_N") else 0.0
            if isv: q=xy(t.GetPosition()); cap(q,q,t.GetWidth(lay)/2e6 if t.GetNetname()!="GND" else t.GetWidth(lay)/2e6,0)
            else: cap(xy(t.GetStart()),xy(t.GetEnd()),t.GetWidth()/2e6,ss)
        for z in c.b.Zones():
            if z.GetIsRuleArea() and z.IsOnLayer(lay) and z.GetDoNotAllowTracks():
                o=z.Outline().Outline(0); poly([xy(o.CPoint(i)) for i in range(o.PointCount())],r-0.1)
        for a,b in (((0,0),(BW,0)),((BW,0),(BW,BH)),((BW,BH),(0,BH)),((0,BH),(0,0))): cap(a,b,0.2,0)
        return g,w,h
    def center(c,stem,layer,s,e,win=None,clear=0.15,res=0.05,margin=4,turn=3.0,minrun=4,block=(),w=WT,g=GAP):
        """A* centreline from point/heading s=(x,y,d) to e=(x,y,d). block: extra polygons to avoid."""
        nets={c.net(stem+"_P"),c.net(stem+"_N")}
        if win is None: win=(min(s[0],e[0])-margin,min(s[1],e[1])-margin,max(s[0],e[0])+margin,max(s[1],e[1])+margin)
        x0=s[0]-math.ceil((s[0]-win[0])/res)*res; y0=s[1]-math.ceil((s[1]-win[1])/res)*res; win=(x0,y0,win[2],win[3])
        G,wd,ht=c.obstacles(nets,layer,win,res,w+g/2+clear)
        for p in block: a=(F*(2*len(p)))(*[k for q in p for k in q]); L.rast_poly(wd,ht,x0,y0,res,G,a,len(p),w+g/2,2)
        cost=(F*(wd*ht))(*[0.8 if v==1 else 0.0 for v in G]); blk=(ctypes.c_uint8*(wd*ht))(*[1 if v==2 else 0 for v in G])
        gx,gy=round((e[0]-x0)/res),round((e[1]-y0)/res); sx,sy=round((s[0]-x0)/res),round((s[1]-y0)/res)
        for nm,(x,y) in(("start",(sx,sy)),("end",(gx,gy))):
            if blk[y*wd+x]: print(f"  {stem} {layer}: {nm} ({x0+x*res:.2f},{y0+y*res:.2f}) is blocked"); blk[y*wd+x]=0
        out=(ctypes.c_int*40000)(); tot=F()
        n=L.route(wd,ht,blk,cost,sx,sy,s[2],gx,gy,e[2],turn,minrun,20000,out,ctypes.byref(tot))
        if n<=0: raise RuntimeError(f"{stem} {layer}: no path {s}->{e}")
        P=clean([(x0+out[2*i]*res,y0+out[2*i+1]*res) for i in range(n)])
        # land exactly on e
        if len(P)==1: P=[s[:2],e[:2]]
        if len(P)==2: P=[P[0],e[:2]] if abs((e[0]-P[0][0])*DIR[e[2]][1]-(e[1]-P[0][1])*DIR[e[2]][0])<1e-4 else P
        if len(P)>2:
            d=unit(P[-3],P[-2]); x=isect(P[-3],d,e[:2],DIR[e[2]]); P[-2]=x; P[-1]=e[:2]
        return P
    def pair(c,stem,layer,a,z,pts=None,lead=(0.35,0.35),w=WT,g=GAP,stub=(0.0,0.0),tune=True,tol=0.05,bump=0.35,sprev=0.0,**k):
        """Route <stem>_P/_N from a to z. a=(P,N,heading leaving), z=(P,N,heading AWAY from the z part, i.e. outward) as given by ends()/via_pair().
        pts: optional explicit centreline waypoints between the gather points (else A*). lead: distance from pad centre line to where the pair is gathered.
        sprev: P-N length difference already accumulated on earlier segments (returned by a previous call), tuned out here. Returns P-N skew left."""
        h=(w+g)/2; da,dz=a[2],(z[2]+4)%8
        ma=((a[0][0]+a[1][0])/2,(a[0][1]+a[1][1])/2); mz=((z[0][0]+z[1][0])/2,(z[0][1]+z[1][1])/2)
        s=(ma[0]+DIR[da][0]*lead[0],ma[1]+DIR[da][1]*lead[0],da); e=(mz[0]-DIR[dz][0]*lead[1],mz[1]-DIR[dz][1]*lead[1],dz)
        C=clean([s[:2]]+list(pts)+[e[:2]]) if pts is not None else c.center(stem,layer,s,e,w=w,g=g,**k)
        side=lambda p,m,d:(-DIR[d][1]*(p[0]-m[0])+DIR[d][0]*(p[1]-m[1]))>0      # P on the right of travel?
        ra,rz=side(a[0],ma,da),side(z[0],mz,dz)
        if ra!=rz: raise RuntimeError(f"{stem} {layer}: P/N arrive mirrored: swap at a via or in the block file")
        R,Lf=offset(C,h),offset(C,-h); Pl,Nl=(R,Lf) if ra else (Lf,R)
        def full(o,p0,p1):
            q=[p0]
            if stub[0]: q.append((p0[0]+DIR[da][0]*stub[0],p0[1]+DIR[da][1]*stub[0]))
            q+=o
            if stub[1]: q.append((p1[0]-DIR[dz][0]*stub[1],p1[1]-DIR[dz][1]*stub[1]))
            return q+[p1]
        Pf,Nf=full(Pl,a[0],z[0]),full(Nl,a[1],z[1]); sk=sprev+plen(Pf)-plen(Nf)
        if tune and abs(sk)>tol:
            short,sgn=(Nf,1) if sk>0 else (Pf,-1); right=(short is Pf)==ra; need=abs(sk); short,got=c._bump(short,need,right,bump); 
            if short is None: print(f"  {stem}: no room to tune {need:.3f}")
            else:
                if sk>0: Nf=short
                else: Pf=short
                sk=sprev+plen(Pf)-plen(Nf)
        c.track(stem+"_P",Pf,w,layer); c.track(stem+"_N",Nf,w,layer)
        c.report.append((stem,layer,(plen(Pf)+plen(Nf))/2,sk)); return sk
    def _bump(c,p,need,right,amax):
        """lengthen polyline p by need with 45-degree trapezoid bumps to its outer side, on its longest straight"""
        k=2*(math.sqrt(2)-1); n=1
        while need/(n*k)>amax: n+=1
        a=need/(n*k); u=2*a+0.4+0.4; best=None
        for i in range(1,len(p)-2):
            l=dist(p[i],p[i+1])
            if l>=n*u+0.4 and (best is None or l>best[0]): best=(l,i)
        if not best: 
            return None,0
        l,i=best; d=unit(p[i],p[i+1]); q=(-d[1],d[0]) if right else (d[1],-d[0]); t0=(l-n*u)/2+0.2; o=[]
        at=lambda t,y:(p[i][0]+d[0]*t+q[0]*y,p[i][1]+d[1]*t+q[1]*y)
        for m in range(n):
            t=t0+m*u; o+=[at(t,0),at(t+a,a),at(t+a+0.4,a),at(t+2*a+0.4,0)]
        return p[:i+1]+o+p[i+1:],n*k*a
    def via_pair(c,stem,x,y,d,sp=0.7,dia=0.45,drill=0.2,gndv=True,p_right=True,gsp=0.75):
        """two signal vias side by side, perpendicular to heading d, spacing sp, plus a GND via outside each. p_right: P on the right of heading d.
        Returns an end tuple (P,N,d) usable as start of the next segment (heading d) ; for arriving use (P,N,(d+4)%8)."""
        r=(-DIR[d][1],DIR[d][0]); f=1 if p_right else -1; P=(x+r[0]*sp/2*f,y+r[1]*sp/2*f); N=(x-r[0]*sp/2*f,y-r[1]*sp/2*f)
        c.via(stem+"_P",*P,dia,drill); c.via(stem+"_N",*N,dia,drill)
        if gndv:
            for k in(1,-1): c.via("GND",x+r[0]*(sp/2+gsp)*k,y+r[1]*(sp/2+gsp)*k,dia,drill)
        return P,N,d
