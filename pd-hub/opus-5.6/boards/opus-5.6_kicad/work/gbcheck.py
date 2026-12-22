# independent read-back of the plotted files (no KiCad): apertures, extents, drills, hole spacing, annular ring
import re,glob,math,collections,numpy as np
from scipy.spatial import cKDTree
G='../output/gerber/usb_pd_hub-'
def drl(f):
    t={};c=None;H=[];S=[]
    for l in open(f):
        m=re.match(r'T(\d+)C([\d.]+)',l)
        if m: t[m[1]]=float(m[2]); continue
        m=re.match(r'T(\d+)$',l.strip())
        if m: c=t.get(m[1]); continue
        m=re.match(r'X([-\d.]+)Y([-\d.]+)(?:G85X([-\d.]+)Y([-\d.]+))?',l)
        if m:
            if m[3]: S.append((float(m[1]),float(m[2]),float(m[3]),float(m[4]),c))
            else: H.append((float(m[1]),float(m[2]),c))
    return H,S
P_,S_=drl(G+'PTH.drl'); N_,NS=drl(G+'NPTH.drl')
print('PTH round',collections.Counter(h[2] for h in P_),'slots',len(S_),collections.Counter(s[4] for s in S_)); print('NPTH',[(h) for h in N_],NS)
A=np.array([h[:2] for h in P_+N_]); D=np.array([h[2] for h in P_+N_]); k=cKDTree(A); worst=[]
for i,j in k.query_pairs(1.2): worst.append((math.dist(A[i],A[j])-(D[i]+D[j])/2,tuple(A[i]),tuple(A[j])))
worst.sort(); print('hole edge-edge min',[ (round(w[0],3),w[1],w[2]) for w in worst[:4]])
def ger(f):
    ap={};cur=None;x=y=0;fl=[];tr=[];reg=0;ext=[1e9,1e9,-1e9,-1e9]
    s=None
    for l in open(f):
        l=l.strip()
        if l.startswith('%FS'): d=10**int(re.search(r'X\d(\d)',l)[1])
        m=re.match(r'%ADD(\d+)([^,*]+),?([^*]*)\*%',l)
        if m: ap[m[1]]=(m[2],[float(v) for v in m[3].split('X')] if m[3] else []); continue
        if l=='G36*': reg=1
        if l=='G37*': reg=0
        m=re.match(r'D(\d+)\*',l)
        if m and int(m[1])>=10: cur=m[1]; continue
        m=re.match(r'(?:G0?[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?D0([123])\*',l)
        if m:
            nx=int(m[1])/d if m[1] else x; ny=int(m[2])/d if m[2] else y
            if m[3]!='2' or reg:
                ext=[min(ext[0],nx),min(ext[1],ny),max(ext[2],nx),max(ext[3],ny)]
            if m[3]=='1' and not reg: tr.append((ap[cur][1][0] if ap[cur][1] else 0,x,y,nx,ny))
            if m[3]=='3': fl.append((ap[cur],nx,ny))
            x,y=nx,ny
    return ap,fl,tr,ext
for f in sorted(glob.glob(G+'*.g*')):
    if 'map' in f or 'job' in f: continue
    ap,fl,tr,e=ger(f); w=collections.Counter(round(t[0],3) for t in tr if t[1:3]!=t[3:])
    print(f.split('hub-')[1],'flashes',len(fl),'strokes',len(tr),'extent',[round(v,2) for v in e],'widths',sorted(w)[:6])
    if f.endswith(('Cu.gtl','Cu.gbl','Cu.g1','Cu.g2')):
        C={}
        for a,x,y in fl:
            if a[0]=='C': C[(round(x,3),round(y,3))]=max(C.get((round(x,3),round(y,3)),0),a[1][0])
        r=collections.Counter(); miss=0
        for x,y,q in P_:
            c=C.get((round(x,3),round(y,3)))
            if c: r[round((c-q)/2,3)]+=1
            else: miss+=1
        print('   ring',dict(r),'holes without pad on this layer',miss)
