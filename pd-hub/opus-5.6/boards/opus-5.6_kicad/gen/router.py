"""Grid maze router (two signal layers, negotiated congestion). Routes whatever the scripted copper leaves open.
Reads $TMPDIR/b0.json (board dump without autorouted copper) and routes.json, writes routed.json."""
import json,os,sys,time,math,collections
import numpy as np, numba as nb
from shapely.geometry import Polygon,LineString,Point
from shapely.strtree import STRtree
H=os.path.dirname(os.path.abspath(__file__)); T=os.environ['TMPDIR']
d=json.load(open(T+'/b0.json')); RJ=json.load(open(H+'/routes.json'))
g=.05; NX,NY=2001,1601; TW,CL,VD,VH=.15,.1275,.45,.2
LAY={'F.Cu':0,'B.Cu':1}
nets=sorted({p['net'] for p in d['pads'] if p['net']}|{t[6] for t in d['tracks']}|{z['net'] for z in d['zones'] if z['net']}); NI={n:i+1 for i,n in enumerate(nets)}
own=np.zeros((2,NY,NX),np.int16); vown=np.zeros((NY,NX),np.int16); soft=np.zeros((2,NY,NX),np.float32)
@nb.njit(cache=True)
def dist2(px,py,P,closed):
    n=len(P); best=1e18; ins=False
    m=n if closed else n-1
    if n==1: return (px-P[0,0])**2+(py-P[0,1])**2
    for i in range(m):
        ax,ay=P[i]; bx,by=P[(i+1)%n]; dx=bx-ax; dy=by-ay; L=dx*dx+dy*dy
        t=0. if L==0 else max(0.,min(1.,((px-ax)*dx+(py-ay)*dy)/L)); q=(px-ax-t*dx)**2+(py-ay-t*dy)**2
        if q<best: best=q
        if closed and (ay>py)!=(by>py) and px<(bx-ax)*(py-ay)/(by-ay)+ax: ins=not ins
    return 0. if ins else best
@nb.njit(cache=True)
def stamp(M,P,closed,r,net,mode,sv):
    """mode 0: ownership, 1: soft cost max"""
    x0=max(0,int((P[:,0].min()-r)/g)); x1=min(M.shape[1]-1,int((P[:,0].max()+r)/g)+1); y0=max(0,int((P[:,1].min()-r)/g)); y1=min(M.shape[0]-1,int((P[:,1].max()+r)/g)+1)
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if mode==0 and (M[y,x]==-1 or M[y,x]==net): continue
            if dist2(x*g,y*g,P,closed)<r*r-1e-9:
                if mode==1: M[y,x]=max(M[y,x],sv)
                elif M[y,x]==0: M[y,x]=net
                else: M[y,x]=-1
@nb.njit(cache=True)
def cells(P,closed,r,inside):
    o=[]
    x0=max(0,int((P[:,0].min()-r)/g)); x1=min(NX-1,int((P[:,0].max()+r)/g)+1); y0=max(0,int((P[:,1].min()-r)/g)); y1=min(NY-1,int((P[:,1].max()+r)/g)+1)
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if inside>0:
                q=dist2(x*g,y*g,P,True)
                if q==0 and dist2b(x*g,y*g,P)>=inside*inside: o.append(y*NX+x)
            elif dist2(x*g,y*g,P,closed)<=r*r: o.append(y*NX+x)
    return np.array(o,dtype=np.int64)
@nb.njit(cache=True)
def dist2b(px,py,P):
    n=len(P); best=1e18
    for i in range(n):
        ax,ay=P[i]; bx,by=P[(i+1)%n]; dx=bx-ax; dy=by-ay; L=dx*dx+dy*dy
        t=0. if L==0 else max(0.,min(1.,((px-ax)*dx+(py-ay)*dy)/L)); q=(px-ax-t*dx)**2+(py-ay-t*dy)**2
        if q<best: best=q
    return best
A=lambda p: np.array(p,dtype=np.float64).reshape(-1,2)
SS=lambda n: any(k in n for k in('RX','TX','SS_','LINK_','_SSRX','_SSTX')) 
ssn={t[6] for t in d['tracks'] if abs(t[4]-.2)<.001 and SS(t[6])}
def block(l,P,closed,hw,net,via=True):
    n=NI.get(net,-1) if net else -1
    stamp(own[l],P,closed,hw+TW/2+CL,n,0,0.); 
    if via: stamp(vown,P,closed,hw+VD/2+CL,n,0,0.)
def hole(x,y,r,npth):
    if npth:
        for l in(0,1): stamp(own[l],A([(x,y)]),False,r+.21+TW/2,-1,0,0.)
        stamp(vown,A([(x,y)]),False,r+.21+VD/2,-1,0,0.)
    stamp(vown,A([(x,y)]),False,r+.26+VH/2,-1,0,0.)
class Item: pass
items=[]
def item(kind,net,l,poly,P,closed,hw,**k):
    o=Item(); o.kind,o.net,o.l,o.poly,o.P,o.closed,o.hw=kind,net,l,poly,P,closed,hw; o.__dict__.update(k); items.append(o)
for p in d['pads']:
    l=LAY[p['l']]; P=A(p['p']); block(l,P,True,0,p['net']); stamp(vown,P,True,VD/2+.02,-1,0,0.)
    item('pad',p['net'],l,Polygon(p['p']),P,True,0,ref=p['r']+'.'+p['n'],pth=p['t'])
    if p['h'][0]: hw,hh=p['h']; r=min(hw,hh)/2; e=abs(hw-hh)/2; [hole(p['c'][0]+(s*e if hw>hh else 0),p['c'][1]+(s*e if hh>hw else 0),r,not p['t']) for s in(-1,0,1)]
for x,y,w,h in d['npth']: hole(x,y,min(w,h)/2,True)
for t in d['tracks']:
    P=A([t[0:2],t[2:4]]); l=LAY[t[5]]; block(l,P,False,t[4]/2,t[6]); item('trk',t[6],l,LineString([t[0:2],t[2:4]]).buffer(t[4]/2),P,False,t[4]/2)
    if t[6] in ssn: stamp(soft[l],P,False,t[4]/2+.33,0,1,4.)
for x,y,w,h,n in d['vias']:
    P=A([(x,y)]); hole(x,y,h/2,False)
    for l in(0,1): block(l,P,False,w/2,n,l==0); item('via',n,l,Point(x,y).buffer(w/2),P,False,w/2)
p6=[Polygon(z[3]) for z in RJ['zones'] if z[0]=='GND' and z[2]==6]; PLANE={}
for z in d['zones']:
    if not z['net']: continue
    pg=Polygon(z['p'],z['h']).buffer(0)
    if z['l'] in LAY:
        l=LAY[z['l']]
        if z['net']=='GND':
            c=pg.representative_point()
            if l==0 and any(q.contains(c) and pg.area<q.area*1.05 for q in p6): stamp(soft[0],A(z['p']),True,.0001,0,1,3.); item('pour','GND',0,pg,A(z['p']),True,0)
            continue
        block(l,A(z['p']),True,.02,z['net']); item('pour',z['net'],l,pg,A(z['p']),True,0)
    elif z['net']!='GND' or z['l']=='In1.Cu': PLANE.setdefault(z['net'],[]).append(pg)
# board edge, shell keep-outs, corner rounding
for M,r in((own[0],.3+TW/2),(own[1],.3+TW/2),(vown,.3+VD/2)):
    k=int(math.ceil(r/g)); M[:k]=-1; M[-k:]=-1; M[:,:k]=-1; M[:,-k:]=-1
    for cx,cy in((0,0),(100,0),(0,80),(100,80)): stamp(M,A([(cx,cy)]),False,1.4,-1,0,0.)
for x in(14.5,41.0,51.2):
    y1,y2=(0,6.80) if x<50 else (73.20,80); P=A([(x-3.75,y1),(x+3.75,y1),(x+3.75,y2),(x-3.75,y2)]); stamp(own[0],P,True,TW/2+.02,-1,0,0.); stamp(vown,P,True,VD/2+.02,-1,0,0.)
soft[1]+=.0
pmask={}
for n,L in PLANE.items():
    m=np.zeros((NY,NX),np.int16)
    for pg in L: stamp(m,A(pg.exterior.coords),True,.0001,1,0,0.)
    # keep the via and its annulus inside the island
    k=np.ones_like(m,bool); s=6
    for dx,dy in((s,0),(-s,0),(0,s),(0,-s),(4,4),(-4,4),(4,-4),(-4,-4)): k&=np.roll(np.roll(m==1,dy,0),dx,1)
    pmask[n]=k&(m==1)
# ---- components per net
by=collections.defaultdict(list)
for o in items:
    if o.net: by[o.net].append(o)
def ccells(o):
    if o.kind=='via': c=cells(o.P,False,.06,0.)
    elif o.kind=='trk': c=cells(o.P,False,.03,0.)
    elif o.kind=='pour': c=cells(o.P,True,0.,.12)
    else:
        w=o.poly.bounds; m=min(w[2]-w[0],w[3]-w[1]); c=cells(o.P,True,0.,min(.45*m-.02,.2) if m>.12 else .03)
        if len(c)==0: c=cells(A([o.poly.centroid.coords[0]]),False,.036,0.)
    return c+o.l*NX*NY
JOB={}
for n,L in by.items():
    if n.startswith('unconnected'): continue
    tr=STRtree([o.poly for o in L]); par=list(range(len(L)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for i,o in enumerate(L):
        for j in tr.query(o.poly,predicate='intersects'):
            if j<=i: continue
            q=L[j]; same=o.l==q.l or (o.kind==q.kind=='via' and o.poly.centroid.distance(q.poly.centroid)<.01) or (o.kind==q.kind=='pad' and o.ref==q.ref and (o.pth or q.pth))
            if same and (o.kind=='via' and q.kind=='pour' or q.kind=='via' and o.kind=='pour' or o.poly.intersection(q.poly).area>.002): par[f(i)]=f(j)
    C=collections.defaultdict(list); [C[f(i)].append(o) for i,o in enumerate(L)]
    P=PLANE.get(n); comps=[]; onp=[]
    for c in C.values():
        if not any(o.kind=='pad' for o in c) and not(P): 
            if all(o.kind=='trk' or o.kind=='via' for o in c) and len(C)>1: comps.append(c); continue
            continue
        if P and any((o.kind=='via' or o.kind=='pad' and o.pth) and any(p.contains(o.poly.centroid) for p in P) for o in c): onp+=c
        elif any(o.kind=='pad' for o in c): comps.append(c)
    if P: J=([],[c for c in comps],True)
    else: J=(None,comps,False)
    if len(comps)>(0 if P else 1): JOB[n]=(comps,bool(P),onp)
print(len(JOB),'nets to route,',sum(len(c)-(0 if p else 1) for c,p,_ in JOB.values()),'connections')
CC={n:[np.unique(np.concatenate([ccells(o) for o in c])) for c in comps] for n,(comps,_,_) in JOB.items()}
N2=NX*NY; N=2*N2
occ=np.zeros((2,NY,NX),np.int16); vocc=np.zeros((NY,NX),np.int16); hist=np.zeros((2,NY,NX),np.float32); vhist=np.zeros((NY,NX),np.float32)
cost=np.zeros(N+1,np.float32); seen=np.zeros(N+1,np.int32); prev=np.zeros(N+1,np.int64); goal=np.zeros(N,np.int32); HK=np.zeros(12_000_000,np.float32); HV=np.zeros(12_000_000,np.int64)
@nb.njit(cache=True)
def search(src,goal,gid,gx0,gy0,gx1,gy1,net,own,vown,soft,occ,vocc,hist,vhist,pv,useplane,pres,vc,cost,seen,prev,sid,HK,HV):
    n=0; N2=own.shape[1]*own.shape[2]; NX=own.shape[2]; NY=own.shape[1]; TERM=2*N2
    def h(i):
        if useplane: return 0.
        c=i%N2; x=c%NX; y=c//NX
        dx=max(gx0-x,0,x-gx1); dy=max(gy0-y,0,y-gy1); return max(dx,dy)+.4142*min(dx,dy)
    def push(k,v,n):
        i=n; n+=1
        while i>0:
            p=(i-1)>>1
            if HK[p]<=k: break
            HK[i]=HK[p]; HV[i]=HV[p]; i=p
        HK[i]=k; HV[i]=v; return n
    for s in src:
        cost[s]=0; seen[s]=sid; prev[s]=-1; n=push(h(s),s,n)
    DX=(1,-1,0,0,1,1,-1,-1); DY=(0,0,1,-1,1,-1,1,-1)
    while n>0:
        k=HK[0]; i=HV[0]; n-=1
        kk=HK[n]; vv=HV[n]; q=0
        while True:
            c=2*q+1
            if c>=n: break
            if c+1<n and HK[c+1]<HK[c]: c+=1
            if HK[c]>=kk: break
            HK[q]=HK[c]; HV[q]=HV[c]; q=c
        HK[q]=kk; HV[q]=vv
        if i==TERM: return prev[TERM]*1+TERM*0+(1<<40)
        ci=cost[i]
        if k>ci+h(i)+1e-2: continue
        if goal[i]==gid: return i
        l=i//N2; c=i%N2; y=c//NX; x=c%NX
        for m in range(8):
            u=x+DX[m]; v=y+DY[m]
            if u<0 or v<0 or u>=NX or v>=NY: continue
            ow=own[l,v,u]
            if ow!=0 and ow!=net: continue
            st=1. if m<4 else 1.4142
            nc=ci+st*(1+soft[l,v,u]+hist[l,v,u]+pres*occ[l,v,u]); j=l*N2+v*NX+u
            if seen[j]!=sid or nc<cost[j]-1e-3: cost[j]=nc; seen[j]=sid; prev[j]=i; n=push(nc+h(j),j,n)
        vo=vown[y,x]
        if vo==0 or vo==net:
            nc=ci+vc+vhist[y,x]*4+pres*6*vocc[y,x]
            if useplane and pv[y,x]:
                if seen[TERM]!=sid or nc<cost[TERM]: cost[TERM]=nc; seen[TERM]=sid; prev[TERM]=i; n=push(nc,TERM,n)
            o2=own[1-l,y,x]
            if o2==0 or o2==net:
                j=(1-l)*N2+c
                if seen[j]!=sid or nc<cost[j]-1e-3: cost[j]=nc; seen[j]=sid; prev[j]=i; n=push(nc+h(j),j,n)
    return -1
def disc(r):
    k=int(r/g)+1; return [(y,x) for y in range(-k,k+1) for x in range(-k,k+1) if (x*x+y*y)*g*g<r*r-1e-9]
DT,DTV,DVV=[np.array(disc(r)) for r in(TW+CL,TW/2+VD/2+CL,VD+CL)]
def cover(tr,vi):
    """cells where another net's track / via centre would be too close"""
    out=[]
    for l in(0,1):
        c=np.array([i for i in tr if i//N2==l],np.int64)%N2; S=[]
        if len(c): S.append(((c//NX)[:,None]+DT[:,0])*NX+(c%NX)[:,None]+DT[:,1])
        if len(vi): v=np.array(vi,np.int64); S.append(((v//NX)[:,None]+DTV[:,0])*NX+(v%NX)[:,None]+DTV[:,1])
        out.append(np.unique(np.concatenate([s.ravel() for s in S])) if S else np.zeros(0,np.int64))
    S=[]; c=np.array(tr,np.int64)%N2
    if len(c): S.append(((c//NX)[:,None]+DTV[:,0])*NX+(c%NX)[:,None]+DTV[:,1])
    if len(vi): v=np.array(vi,np.int64); S.append(((v//NX)[:,None]+DVV[:,0])*NX+(v%NX)[:,None]+DVV[:,1])
    out.append(np.unique(np.concatenate([s.ravel() for s in S])) if S else np.zeros(0,np.int64)); return out
def put(cv,s):
    for M,c in zip((occ[0],occ[1],vocc),cv):
        c=c[(c>=0)&(c<N2)]; M.reshape(-1)[c]+=s
FL={}; import re; QUIET=re.compile(r'XTAL|-X[12]\)|FB\)|RBIAS|RTERM|FSW|ILIM|ILM|COMP|DITH')
sid=0; gid=0; nopv=np.zeros((NY,NX),bool)
def route(n,pres,vc):
    global sid,gid
    if QUIET.search(n): vc*=8   # crystals, bias and feedback nodes stay on one layer where they can
    comps,plane,_=JOB[n]; cc=CC[n]; paths=[]; vias=[]; fail=0
    def back(e):
        p=[]; 
        while e!=-1: p.append(int(e)); e=prev[e]
        return p[::-1]
    def add(p):
        for a,b in zip(p,p[1:]):
            if a//N2!=b//N2: vias.append(a%N2)
        paths.append(p)
    ni=NI[n]
    if plane:
        tree=[]
        for c in sorted(cc,key=len):
            gid+=1; sid+=1
            # an earlier route of the same net that already reached the plane is as good as the plane
            for t in tree: goal[t]=gid
            e=search(c,goal,gid,0,0,0,0,ni,own,vown,soft,occ,vocc,hist,vhist,pmask[n],True,pres,vc,cost,seen,prev,sid,HK,HV)
            if e<0: fail+=1; FL[(n,comps[[x is c for x in cc].index(True)][0].__dict__.get('ref',comps[[x is c for x in cc].index(True)][0].kind))]=1; continue
            if e>=1<<40: e-=1<<40; p=back(e); vias.append(p[-1]%N2)
            else: p=back(e)
            add(p); tree.append(np.array(p,np.int64)); tree.append(c)
    else:
        rem=list(range(len(cc))); k0=max(rem,key=lambda i:len(cc[i])); rem.remove(k0); tree=[cc[k0]]
        while rem:
            gid+=1; sid+=1; xs=[];ys=[]
            for i in rem: goal[cc[i]]=gid; q=cc[i]%N2; xs+=[(q%NX).min(),(q%NX).max()]; ys+=[(q//NX).min(),(q//NX).max()]
            e=search(np.concatenate(tree),goal,gid,min(xs),min(ys),max(xs),max(ys),ni,own,vown,soft,occ,vocc,hist,vhist,nopv,False,pres,vc,cost,seen,prev,sid,HK,HV)
            if e<0: fail+=len(rem); FL[(n,'tree',tuple(o.__dict__.get('ref') for o in comps[k0])[:4],'rem',tuple(tuple(o.__dict__.get('ref') for o in comps[i])[:4] for i in rem))]=1; break
            p=back(e); add(p); tree.append(np.array(p,np.int64)); k=[i for i in rem if e in cc[i]][0]; tree.append(cc[k]); rem.remove(k)
    return paths,vias,fail
if __name__=='__main__':
    t0=time.time(); IT=int(sys.argv[1]) if len(sys.argv)>1 else 40; vc=28.
    def span(n): 
        q=np.concatenate(CC[n])%N2; return (q%NX).max()-(q%NX).min()+(q//NX).max()-(q//NX).min()
    order=sorted(JOB,key=lambda n:(0 if QUIET.search(n) else 1,span(n))); RES={}; COV={}
    pres=.5; todo=order
    for it in range(IT):
        for n in todo:
            if n in COV: put(COV[n],-1)
            p,v,f=route(n,pres,vc); RES[n]=(p,v,f); COV[n]=cover([i for q in p for i in q],v); put(COV[n],1)
        bad=[]
        for n in order:
            p,v,f=RES[n]; tr=np.array([i for q in p for i in q],np.int64); 
            a=tr[occ.reshape(-1)[tr]>1] if len(tr) else tr; vv=np.array(v,np.int64); b=vv[vocc.reshape(-1)[vv]>1] if len(v) else vv
            if len(a) or len(b): bad.append(n); hist.reshape(-1)[a]+=.6+.1*it; vhist.reshape(-1)[b]+=1
        fl=[(n,r[2]) for n,r in RES.items() if r[2]]
        print(f'{it} {time.time()-t0:.0f}s conflicts {len(bad)} failed {sum(q[1] for q in fl)}',flush=True)
        if not bad: break
        todo=bad if it%6 else order; pres=min(pres*1.3,60)
        if len(bad)<14 and it%3==0:   # stuck: also lift the neighbours of the conflict
            m=np.zeros(N2,bool); RR=30+(it*7)%90
            for n in bad:
                tr=np.array([i for q in RES[n][0] for i in q],np.int64); a=tr[occ.reshape(-1)[tr]>1]%N2
                for i in a[::8]: y,x=divmod(int(i),NX); m.reshape(NY,NX)[max(0,y-RR):y+RR+1,max(0,x-RR):x+RR+1]=True
            todo=[n for n in order if n in bad or any(m[np.array(q,np.int64)%N2].any() for q in RES[n][0])]
            todo.sort(key=lambda n:n not in bad)
            for n in todo: put(COV.pop(n),-1)
    print('unroutable',*FL,sep='\n  ')
    for n in bad:
        tr=np.array([i for q in RES[n][0] for i in q],np.int64); a=tr[occ.reshape(-1)[tr]>1]; q=a%N2; print('conf',n,[('FB'[l],round(x*g,1),round(y*g,1)) for l,x,y in sorted({(int(i//N2),int(j%NX)//20*20,int(j//NX)//20*20) for i,j in zip(a,q)})][:5])
    if bad: print('still conflicting',bad)
    # ---- straighten: replace jogs by one diagonal plus one straight run where that is free and no dearer
    O=occ.reshape(2,-1)
    def seg(x0,y0,x1,y1):
        k=max(abs(x1-x0),abs(y1-y0)); sx=(x1>x0)-(x1<x0); sy=(y1>y0)-(y1<y0); return [(x0+sx*i,y0+sy*i) for i in range(1,k+1)]
    def ell(a,b,diag):
        (x0,y0),(x1,y1)=a,b; dx,dy=x1-x0,y1-y0; m=min(abs(dx),abs(dy)); sx=(dx>0)-(dx<0); sy=(dy>0)-(dy<0)
        mid=(x0+sx*m,y0+sy*m) if diag else (x1-sx*m,y1-sy*m); return seg(x0,y0,*mid)+seg(*mid,x1,y1)
    def cst(L,l,p): return sum((1.414 if a[0]!=b[0] and a[1]!=b[1] else 1)*(1+soft[l,b[1],b[0]]) for a,b in zip([p]+L,L))
    def bends(L,p):
        q=[p]+L; ds=[(b[0]-a[0],b[1]-a[1]) for a,b in zip(q,q[1:])]; return sum(a!=b for a,b in zip(ds,ds[1:]))
    for n in order:
        P,V,f=RES[n]; ni=NI[n]; put(COV[n],-1); newP=[]
        for p in P:
            runs=[]; cur=[p[0]]
            for a,b in zip(p,p[1:]):
                if a//N2!=b//N2: runs.append(cur); cur=[b]
                else: cur.append(b)
            runs.append(cur); out=[]
            pin={e for q in P for e in(q[0],q[-1])}; rr=[]
            for r in runs:
                a=0
                for z in range(1,len(r)-1):
                    if r[z] in pin: rr.append(r[a:z+1]); a=z
                rr.append(r[a:])
            for r in rr:
                l=r[0]//N2; q=[(i%N2%NX,i%N2//NX) for i in r]; ch=True; it2=0
                while ch and it2<6:
                    ch=False; it2+=1; i=0; o=[q[0]]
                    while i<len(q)-1:
                        best=None
                        for j in range(len(q)-1,i+1,-1 if len(q)<60 else -max(1,(len(q)-i)//40)):
                            old=q[i+1:j+1]; co=cst(old,l,q[i]); bo=bends(old,q[i])
                            for dg in(True,False):
                                c=ell(q[i],q[j],dg)
                                if bends(c,q[i])>=bo or cst(c,l,q[i])>co+.01: continue
                                if all((own[l,y,x]==0 or own[l,y,x]==ni) and O[l][y*NX+x]==0 for x,y in c): best=(j,c); break
                            if best: break
                        if best: o+=best[1]; i=best[0]; ch=True
                        else: o.append(q[i+1]); i+=1
                    q=o
                out+=[l*N2+y*NX+x for x,y in q]
            out=[c for z,c in enumerate(out) if z==0 or c!=out[z-1]]; newP.append(out)
        RES[n]=(newP,V,f); COV[n]=cover([i for q in newP for i in q],V); put(COV[n],1)
    # ---- ground stitching: 0.5/0.3 vias on a grid wherever both outer layers are clear
    ST=[]; gi=NI['GND']; big=np.array(disc(.25+.1275+TW/2)); 
    dv=lambda r: np.array(disc(r)); K1=dv(.5+.1275); hs=dv(.026)
    ok=((vown==0)|(vown==gi))&(vocc==0)&(soft.max(0)<3.5); k=ok.copy()
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)): k&=np.roll(np.roll(ok,dy,0),dx,1)
    ex=np.zeros((NY,NX),bool)
    for x,y,w,h,n in d['vias']+[(v%NX*g,v//NX*g,VD,VH,n) for n,r in RES.items() for v in r[1]]:
        if n=='GND': stamp2=int(round(y/g)),int(round(x/g)); s=20; ex[max(0,stamp2[0]-s):stamp2[0]+s+1,max(0,stamp2[1]-s):stamp2[1]+s+1]=True
    from scipy.ndimage import label
    for x,y,w,h,n in d['vias']: pass
    allv=[(x,y) for x,y,w,h,n in d['vias'] if n=='GND']+[(v%NX*g,v//NX*g) for v in RES.get('GND',([],[]))[1]]
    for pitch in(90,):
        for y in range(12,NY-11,pitch):
            for x in range(12,NX-11,pitch):
                best=None
                for dy in range(-20,21,2):
                    for dx in range(-20,21,2):
                        u,v=x+dx,y+dy
                        if 0<=u<NX and 0<=v<NY and k[v,u] and not ex[v,u] and (best is None or dx*dx+dy*dy<best[0]): best=(dx*dx+dy*dy,u,v)
                if best:
                    _,u,v=best; ST.append((round(u*g,3),round(v*g,3),.5,.3,'GND')); s=28; allv.append((u*g,v*g)); ex[max(0,v-s):v+s+1,max(0,u-s):u+s+1]=True
    n0=len(ST)
    for l in(0,1):            # one via in every ground island that has none
        fl=((own[l]==0)|(own[l]==gi))&(occ[l]==0); lab,m=label(fl); has={lab[int(round(y/g)),int(round(x/g))] for x,y in allv}
        area=np.bincount(lab.ravel()); ky,kx=np.nonzero(k); lk=lab[ky,kx]
        for i in range(1,m+1):
            if area[i]*g*g<1.0 or i in has: continue
            j=np.nonzero(lk==i)[0]
            if len(j): c=j[len(j)//2]; ST.append((round(kx[c]*g,3),round(ky[c]*g,3),.5,.3,'GND')); allv.append((kx[c]*g,ky[c]*g))
    print(n0,'+',len(ST)-n0,'stitching vias')
    # ---- paths to segments
    TR=[];VI=[]
    for n,(P,V,f) in RES.items():
        for v in set(V): VI.append((round(v%NX*g,3),round(v//NX*g,3),VD,VH,n))
        for p in P:
            q=[(i//N2,i%N2%NX,i%N2//NX) for i in p]; s=0
            while s<len(q)-1:
                if q[s+1][0]!=q[s][0]: s+=1; continue
                dx,dy=q[s+1][1]-q[s][1],q[s+1][2]-q[s][2]; e=s+1
                while e<len(q)-1 and q[e+1][0]==q[e][0] and (q[e+1][1]-q[e][1],q[e+1][2]-q[e][2])==(dx,dy): e+=1
                TR.append((round(q[s][1]*g,3),round(q[s][2]*g,3),round(q[e][1]*g,3),round(q[e][2]*g,3),TW,['F.Cu','B.Cu'][q[s][0]],n)); s=e
    VI+=ST
    # ---- widen power runs as far as the neighbours allow
    G=[[],[]]
    for o in items:
        if o.kind!='pour' or o.net!='GND': G[o.l].append((o.poly,o.net or '-'))
    for x,y,w,h,n in VI: G[0].append((Point(x,y).buffer(w/2),n)); G[1].append(G[0][-1])
    for x,y,w,h in d['npth']: [q.append((Point(x,y).buffer(max(w,h)/2+.08),'-')) for q in G]
    for t in TR: G[LAY[t[5]]].append((LineString([t[:2],t[2:4]]).buffer(t[4]/2),t[6]))
    for x in(14.5,41.0,51.2):
        y1,y2=(0,6.80) if x<50 else (73.20,80); G[0].append((Polygon([(x-3.63,y1),(x+3.63,y1),(x+3.63,y2),(x-3.63,y2)]),'-'))
    for t in d['tracks']:     # widened copper stays 0.25 mm from the 5 Gb/s pairs
        if t[6] in ssn and t[:2]!=t[2:4]: G[LAY[t[5]]].append((LineString([t[:2],t[2:4]]).buffer(t[4]/2+.1225),'-'))
    TT=[STRtree([o for o,_ in q]) for q in G]; NW=[[],[]]; import re
    sig=re.compile(r'^/(HUB|LED|MUX|DISCH|EFUSE|VCONN\d_EN|I2C|BUCK|PROT|PRTCTL|VBUS_SNS|VIN_SNS|VBUS_DET)|SMB|SW(DIO|CLK)|NRST|SD_|XTAL|XI|XO|_D_|ILIM|ILM|FB|COMP|CDC|FSW|RT|LED|EN|SEL|SNS|PG_|REXT|RBIAS'); wd=collections.Counter()
    for i,t in enumerate(TR):
        n=t[6]
        if sig.search(n) and not n.startswith(('+','GND')): continue
        L=LineString([t[:2],t[2:4]]) if t[:2]!=t[2:4] else Point(t[:2]); l=LAY[t[5]]
        for w in(.6,.5,.4,.3,.25,.2):
            q=L.buffer(w/2+.1275)
            if any(G[l][j][1]!=n for j in TT[l].query(q,predicate='intersects')) or any(m!=n and o.intersects(q) for o,m in NW[l]): continue
            x0,y0,x1,y1=L.bounds
            if x0-w/2<.3 or y0-w/2<.3 or x1+w/2>99.7 or y1+w/2>79.7: continue
            TR[i]=t[:4]+(w,)+t[5:]; G[l].append((L.buffer(w/2),n)); NW[l].append(G[l][-1]); break
        wd[TR[i][4]]+=1
        if i%300==0: TT=[STRtree([o for o,_ in q]) for q in G]; NW=[[],[]]
    print('power widths',dict(wd))
    json.dump(dict(tracks=TR,vias=VI),open(H+'/routed.json','w')); print(len(TR),'tracks',len(VI),'vias',f'{time.time()-t0:.0f}s')
