"""5 Gb/s routing as pure geometry: returns tracks and vias. Units mm."""
import math,json,os,sys
from routes import *
W5,PITCH=0.20,0.32
T=[]; VI=[]; LEN={}
def trk(net,pts,w,l='F.Cu',lock=True):
    for a,b in zip(pts,pts[1:]):
        if math.dist(a,b)>1e-4: T.append((round(a[0],4),round(a[1],4),round(b[0],4),round(b[1],4),w,l,net))
def via(net,x,y,d=.45,h=.2): VI.append((round(x,4),round(y,4),d,h,net))
def plen(p): return sum(math.dist(a,b) for a,b in zip(p,p[1:]))
def offset(pts,o):
    """polyline offset with mitred corners; positive = left of travel in screen coordinates (y down -> visually right)"""
    n=len(pts); r=[]
    for i in range(n):
        ds=[]
        for a,b in((i-1,i),(i,i+1)):
            if a>=0 and b<n:
                dx,dy=pts[b][0]-pts[a][0],pts[b][1]-pts[a][1]; L=math.hypot(dx,dy); ds.append((dx/L,dy/L))
        if len(ds)==1: nx,ny=-ds[0][1],ds[0][0]; k=1
        else:
            a,b=ds; nx,ny=-(a[1]+b[1]),a[0]+b[0]; L=math.hypot(nx,ny); nx,ny=nx/L,ny/L; k=1/(nx*-a[1]+ny*a[0])
        r.append((pts[i][0]+nx*o*k,pts[i][1]+ny*o*k))
    return r
def fan(a,b,d):
    """from pad centre a to line start b, travel direction d: straight, then 45 degrees"""
    vx,vy=b[0]-a[0],b[1]-a[1]; lon=vx*d[0]+vy*d[1]; lx,ly=vx-lon*d[0],vy-lon*d[1]; lat=math.hypot(lx,ly)
    if lat<1e-3: return [a,b]
    if lon<lat+.02: return [a,b]
    k=lon-lat; return [a,(a[0]+d[0]*k,a[1]+d[1]*k),b]
def udir(a,b): L=math.dist(a,b); return ((b[0]-a[0])/L,(b[1]-a[1])/L)
def bumps(line,need,side,pitch_from=0,h=.30):
    """lengthen a polyline by bumps on its longest segments, away from the partner"""
    k=2*(math.sqrt(2)-1); n=max(1,math.ceil(need/(k*h))); h=need/(k*n)
    i=max(range(len(line)-1),key=lambda i:math.dist(line[i],line[i+1])); a,b=line[i],line[i+1]; L=math.dist(a,b); d=udir(a,b); nx,ny=-d[1]*side,d[0]*side
    per=2*h+.35+.35; tot=n*per
    if tot>L-.4: return line,False
    s=(L-tot)/2 if pitch_from==0 else min(.4,L-tot)
    out=line[:i+1]
    for j in range(n):
        q=s+j*per
        for t,o in((q,0),(q+h,h),(q+h+.35,h),(q+2*h+.35,0)): out.append((a[0]+d[0]*t+nx*o,a[1]+d[1]*t+ny*o))
    return out+line[i+1:],True
def pair(name,np,nn,sp,sn,ep,en,cl,l='F.Cu',w=W5,pitch=PITCH,match=True,carry=0):
    d0=udir(cl[0],cl[1]); d1=udir(cl[-1],cl[-2])
    side=lambda p,c,d: (-d[1])*(p[0]-c[0])+d[0]*(p[1]-c[1])
    s=1 if side(sp,cl[0],d0)>side(sn,cl[0],d0) else -1
    e=-1 if side(ep,cl[-1],d1)>side(en,cl[-1],d1) else 1
    assert s==e,f'{name}: polarity crosses'
    P=offset(cl,s*pitch/2); N=offset(cl,-s*pitch/2)
    def full(a,L,b): return fan(a,L[0],d0)[:-1]+L+fan(b,L[-1],d1)[:-1][::-1]
    A,B=full(sp,P,ep),full(sn,N,en); sk=plen(A)-plen(B)+carry; ok=True
    if match and abs(sk)>.08:
        if sk<0: A,ok=bumps(A,-sk,s)
        else: B,ok=bumps(B,sk,-s)
    trk(np,A,w,l); trk(nn,B,w,l)
    LEN[name]=(plen(A),plen(B),sk,ok); return plen(A)-plen(B)
def run(pads,nets):
    """pads: 'U20.22' -> (x,y); nets: same key -> net"""
    X=pads; Nn=lambda k:nets[k]
    for a in('8','9'): usba(X,Nn,a)
    acc={}
    NEXT={'PD2_TXc':'PD2_TX','PD1_TXc':'PD1_TX','A1_TXc':'A1_TX','A2_TXc':'A2_TX','LINK_UPc':'LINK_UP','LINK_DNc':'LINK_DN','CARD_RX2':'CARD_RX','CARD_TXc':'CARD_TX','HOST_TXc':'HOST_TX'}
    for q,k in(('A1','J800'),('A2','J900')):
        for m in('RX','TX'): z=LEN[f'{k}_{m}_raw']; acc[f'{q}_{m}']=z[0]-z[1]
    for name,s,e,cl in SS:
        assert Nn(s[0])==Nn(e[0]) and Nn(s[1])==Nn(e[1]),(name,[Nn(k) for k in s+e])
        pair(name,Nn(s[0]),Nn(s[1]),X(s[0]),X(s[1]),X(e[0]),X(e[1]),cl,match=name not in NEXT,carry=acc.get(name,0))
        if name in NEXT: acc[NEXT[name]]=acc.get(NEXT[name],0)+LEN[name][2]
    dpairs(X,Nn)
    for n,a,b in SDBUS:
        for q in(a,[a[-1],b[0]],b): trk('/CARD/'+n,q,.15)
    port(X,Nn,'J600','U606','U607','U605',X1,YC_(0),1); port(X,Nn,'J700','U706','U707','U705',X2,YC_(0),1); port(X,Nn,'J30','U33','U32','U31',HX,80-4.39,-1)
    return T,VI,LEN
def YC_(k): return 4.39
def seg45(a,b,ax,first):
    """a to b: straight along axis ax ('y'), one 45 degree jog; first=True puts the jog at the start"""
    dx,dy=b[0]-a[0],b[1]-a[1]; sy=1 if dy>0 else -1; m=abs(dx)
    if first: return [a,(b[0],a[1]+sy*m),b]
    return [a,(a[0],b[1]-sy*m),b]
def port(X,Nn,J,El,Er,M,x0,yc,s):
    """USB-C fan-out. Local frame: connector rotated so signals leave downwards; s=-1 mirrors for the bottom-edge port (180 degree turn)."""
    G=lambda x,y:(x0+s*x,yc+s*y)
    A,Bg,Bk,Rt=5.02,4.17,2.64,6.03        # A row, via row between the pad rows, via row behind B, return vias
    # lanes: (name, connector P/N pads, ESD connector-side pads, ESD chip-side pads, chip pads, x of via pairs)
    e=lambda E,p:X(f'{E}.{p}')
    if s>0: L=[('RX2','A11','A10',El,(10,9),(1,2),('19','18')),('TX2','B2','B3',El,(7,6),(4,5),('17','16')),('RX1','B11','B10',Er,(9,10),(2,1),('14','15')),('TX1','A2','A3',Er,(6,7),(5,4),('12','13'))]
    else:   L=[('RX2','A11','A10',El,None,None,('21','20')),('TX2','B2','B3',El,None,None,('19','18')),('RX1','B11','B10',Er,None,None,('16','17')),('TX1','A2','A3',Er,None,None,('14','15'))]
    for nm,cp,cn,E,up,dn,mp in L:
        np,nn=Nn(f'{J}.{cp}'),Nn(f'{J}.{cn}')
        if up is None:   # find ESD pads by net and row
            q=lambda net,near: sorted([k for k in X.all if k.startswith(E+'.') and Nn(k)==net],key=lambda k:abs(X(k)[1]-near))
            up=[q(np,yc)[0].split('.')[1],q(nn,yc)[0].split('.')[1]]; dn=[q(np,yc)[-1].split('.')[1],q(nn,yc)[-1].split('.')[1]]
        assert all(Nn(f'{E}.{k}')==n for k,n in((up[0],np),(up[1],nn),(dn[0],np),(dn[1],nn))),(J,nm)
        assert Nn(f'{M}.{mp[0]}')==np and Nn(f'{M}.{mp[1]}')==nn,(J,nm,'chip')
        tot=[0,0]
        for i,(net,c,uu,dd,mm) in enumerate(((np,cp,up[0],dn[0],mp[0]),(nn,cn,up[1],dn[1],mp[1]))):
            a=X(f'{J}.{c}'); u=e(E,uu); d=e(E,dd); m=X(f'{M}.{mm}'); 
            if c[0]=='A':
                p0=(a[0],a[1]+s*.29); pts=[a,p0]+seg45(p0,u,'y',True)[1:]; trk(net,pts,W5); tot[i]+=plen(pts)
            else:
                lx=s*(a[0]-x0); 
                g={-2.0:-2.05,-1.5:-1.45,2.0:1.90,2.5:2.48}[round(lx,2)]; r={-2.0:-1.85,-1.5:-1.25,2.0:1.25,2.5:1.85}[round(lx,2)]
                v1=G(g,Bg); v2=G(r,Rt)
                p=[a,(a[0],a[1]+s*.45),v1]; trk(net,p,W5); tot[i]+=plen(p); via(net,*v1)
                p=[v1,(v1[0],v2[1]-s*abs(v2[0]-v1[0])-s*.3),(v2[0],v2[1]-s*.3),v2]; trk(net,p,W5,'B.Cu'); tot[i]+=plen(p); via(net,*v2)
                p=[v2,(v2[0],v2[1]+s*.12)]+seg45((v2[0],v2[1]+s*.12),u,'y',True)[1:]; trk(net,p,W5); tot[i]+=plen(p)
            trk(net,[u,d],W5); tot[i]+=math.dist(u,d)
            if s>0:
                k=(d[0],d[1]+.62); p=[d,k]+seg45(k,m,'y',True)[1:]; 
                trk(net,p,W5); tot[i]+=plen(p)
            else: X.host.setdefault(nm,{})[i]=(net,d,m,tot)
        if s>0: LEN[f'{J}_{nm}']=(tot[0],tot[1],tot[0]-tot[1],None)
    if s<0:
        # computer port: chip pads to ESD as four parallel pairs
        for nm,cl in(('TX1',[(49.2,60.6),(48.95,60.6),(48.55,61.0),(48.55,66.5)]),('RX1',[(50.8,62.0),(50.8,62.4),(50.05,63.15),(50.05,66.5)]),('TX2',[(51.6,62.0),(51.6,62.8),(52.35,63.55),(52.35,66.5)]),('RX2',[(52.4,62.0),(52.4,62.3),(53.85,63.75),(53.85,66.5)])):
            (np,dp,mp,tot),(nn,dn_,mn,_)=X.host[nm][0],X.host[nm][1]
            pair(f'{J}_{nm}',np,nn,mp,mn,dp,dn_,cl,carry=tot[0]-tot[1]); a=LEN[f'{J}_{nm}']; LEN[f'{J}_{nm}']=(a[0]+tot[0],a[1]+tot[1],a[2],a[3])
    for E in(El,Er):
        xg=X(f'{E}.3')[0]; ys=sorted((X(f'{E}.3')[1],X(f'{E}.8')[1])); yu,yd=(ys if s>0 else ys[::-1])
        a=(xg,yc+s*6.80); b=(xg,yc+s*8.47); trk('GND',[a,(xg,yu),(xg,yd),b],.25); via('GND',*a); via('GND',*b)
    # GND, VBUS, CC, D+ D- inside the pad field
    g,vb='GND',Nn(f'{J}.A4'); dp,dn=Nn(f'{J}.A6'),Nn(f'{J}.A7'); c1,c2=Nn(f'{J}.A5'),Nn(f'{J}.B5')
    P=lambda n:X(f'{J}.{n}')
    trk(g,[P('B1'),G(-2.6,3.75),G(-2.70,Bg),G(-2.75,4.6),P('A12')],.2); via(g,*G(-2.70,Bg))
    trk(g,[P('B12'),G(2.95,3.8),G(2.95,4.65),P('A1')],.2); via(g,*G(3.0,Bk)); trk(g,[P('B12'),G(3.0,Bk)],.25)
    via(g,*G(-2.5,Bk)); trk(g,[P('B1'),G(-2.5,Bk)],.25)
    trk(vb,[P('B4'),G(-.98,3.75),G(-.98,4.3),G(-1.22,4.62),P('A9')],.2); trk(vb,[P('B9'),G(1.4,3.8),G(1.4,4.6),P('A4')],.2)
    # VBUS bars behind row B with three vias each
    for sx,x1,xs in((-1,-1.0,(-1.0,-1.5,-2.0)),(1,1.5,(1.5,2.0,2.5))):
        if sx>0: xs=(1.45,1.97)
        else: xs=(-1.05,-1.57,-2.05) if 0 else (-1.05,-1.57)
        trk(vb,[P('B4' if sx<0 else 'B9'),G(x1,Bk)],.3); trk(vb,[G(xs[0],Bk),G(xs[-1],Bk)],.42)
        for x in xs: via(vb,*G(x,Bk),.45,.2)
    trk(dp,[P('B6'),G(0,3.9),G(.25,4.4),P('A6')],.15)
    via(dn,*G(.5,Bk)); trk(dn,[P('B7'),G(.5,Bk)],.15); via(c2,*G(-.45,Bk)); trk(c2,[P('B5'),G(-.45,Bk)],.15)
    via(dn,*G(-.29,5.81)); trk(dn,[P('A7'),G(-.29,5.81)],.15); via(dp,*G(.29,5.81)); trk(dp,[P('A6'),G(.29,5.81)],.15)
    trk(dn,[G(.5,Bk),G(.5,4.4),G(-.29,5.2),G(-.29,5.81)],.15,'B.Cu')
    trk(c1,[P('A5'),G(.75,6.05),G(.45,6.35),G(.45,8.3),G(0,8.75)],.15); via(c1,*G(0,8.75))
def usba(X,Nn,a):
    J,E=f'J{a}00',f'U{a}01'; x0=X(f'{J}.7')[0]
    for (cp,cn),(up,un),(lp,ln),nm in ((('6','5'),('9','10'),('2','1'),'RX'),(('9','8'),('6','7'),('5','4'),'TX')):
        tot=[]
        for c,u,l in((cp,up,lp),(cn,un,ln)):
            net=Nn(f'{J}.{c}'); assert net==Nn(f'{E}.{u}')==Nn(f'{E}.{l}'),(J,c)
            p,q,r=X(f'{J}.{c}'),X(f'{E}.{u}'),X(f'{E}.{l}')
            tot.append([net,p,q,r])
        # inner contact: down, then across; outer contact: 45 degrees. The inner one gets a detour to match.
        ls=[]
        for i,(net,p,q,r) in enumerate(tot):
            m=abs(q[0]-p[0]); y1=q[1]-.35; k=y1-p[1]
            pts=[p]+([(p[0],y1-m),(q[0],y1)] if m<=k else [(p[0]+(m-k)*(1 if q[0]>p[0] else -1),p[1]+0),(q[0],y1)])+[q]
            ls.append(pts)
        ln_=[plen(z) for z in ls]; i=0 if ln_[0]<ln_[1] else 1; need=abs(ln_[0]-ln_[1])
        LEN[f'{J}_{nm}_raw']=(ln_[0],ln_[1],ln_[0]-ln_[1],None)
        for (net,p,q,r),z in zip(tot,ls): trk(net,z,W5); trk(net,[q,r],W5)
def dpairs(X,Nn):
    for name,s,e,vs,ve,cl in DP:
        np,nn=Nn(s[0]),Nn(s[1]); assert np==Nn(e[0]) and nn==Nn(e[1]),name
        for pad,v,net in((s[0],vs[0],np),(s[1],vs[1],nn),(e[0],ve[0],np),(e[1],ve[1],nn)):
            if pad and v and pad not in NOSTUB: 
                if (v,net) not in DONE: via(net,*v); DONE.add((v,net))
                q=X(pad); w=.15 if pad[0]!='J' else .25
                trk(net,[q,(v[0],q[1]+(v[1]-q[1])*.45) if abs(v[0]-q[0])<abs(v[1]-q[1]) else (q[0]+(v[0]-q[0])*.45,v[1]),v] if abs(v[0]-q[0])>.02 and abs(v[1]-q[1])>.02 else [q,v],w)
        pair(name,np,nn,vs[0],vs[1],ve[0],ve[1],cl,l='B.Cu',match=True)
    for u in('U802','U902'):
        trk(Nn(u+'.1'),[X(u+'.1'),X(u+'.6')],.2); trk(Nn(u+'.3'),[X(u+'.3'),X(u+'.4')],.2)
DONE=set()
class Pads(dict):
    def __init__(s,d): super().__init__(d); s.all=list(d); s.host={}
    def __call__(s,k): return s[k]
if __name__=='__main__':
    d=json.load(open(os.environ['TMPDIR']+'/b.json')); pads={};nets={}
    for p in d['pads']:
        k=p['r']+'.'+p['n']; pads.setdefault(k,p['c']); nets[k]=p['net']
    T_,V_,L_=run(Pads({k:tuple(v) for k,v in pads.items()}),nets)
    d['tracks']=T_; d['vias']=V_; json.dump(d,open(os.environ['TMPDIR']+'/b.json','w'))
    for k,v in L_.items(): print(k,*(('%.3f'%z if isinstance(z,float) else z) for z in v))
