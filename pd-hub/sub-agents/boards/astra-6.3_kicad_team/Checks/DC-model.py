"""Screening estimates for positive copper drop on a KiCad 10 board.
Run with cwd containing a refilled Orbit.kicad_pcb and matching Checks/pads.txt:
DENSITY=20 DENSITY=20 python3 Checks/DC-model.py
Dependency versions installed locally in rails_work for evaluation.
"""
import re,os,sys,math,collections,sexpdata, numpy as np
from PIL import Image,ImageDraw
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components

# Current loads in A, split equally if several pads requested.
cases={
 '+5V':{'source':['L101.2'],'loads':{'U104.6':1.50,'U105.6':1.50,'U102.3':.40,'U103.3':.32,'U301.5':.50,'U400.30':.02,'U600.18':.10,'U700.18':.10,'U601.3':.05,'U701.3':.05},'sense':'R107.1'},
 'VIN':{'source':['U100.17','U100.18'],'loads':{'U600.7':2.15,'U700.7':2.15,'U101':1.12}},
 '+1V2':{'source':['L102.2'],'loads':{'U200':.69,'U250':.69},'sense':'R110.1'},
 '+3V3':{'source':['L103.2'],'loads':{'U200':.093,'U250':.093,'U800':.16},'sense':'R112.1'},
 'A1_VBUS':{'source':['U104.1'],'loads':{'J520.1':1.50}},
 'A2_VBUS':{'source':['U105.1'],'loads':{'J530.1':1.50}},
 'C1_VBUS':{'source':['R604.2'],'loads':{'J500':3.0}},
 'C2_VBUS':{'source':['R704.2'],'loads':{'J510':3.0}},
}
for j in (1,2):
    n=500+100*j
    cases[f'C{j}_RAW']={'source':[f'U{n}.11'],'loads':{f'R{n+2}.1':3.0}}
    cases[f'C{j}_PRE']={'source':[f'R{n+2}.2'],'loads':{f'Q{n}.5':1.5,f'Q{n}.6':1.5}}
    cases[f'C{j}_SRC']={'source':[f'Q{n}.3'],'loads':{f'Q{n}.1':3.0}}
    cases[f'C{j}_OUT']={'source':[f'Q{n}.7',f'Q{n}.8'],'loads':{f'R{n+4}.1':3.0}}
def get(s,k):
    return next((x for x in s if type(x)==list and str(x[0])==k),None)
def val(s,k):return get(s,k)[1]
def many(s,k):return [x for x in s if type(x)==list and str(x[0])==k]
D=collections.defaultdict(list)
for text in re.findall(r'^\t(\((?:segment|via|zone)\n.*?^\t\))',open('Orbit.kicad_pcb').read(),re.M|re.S):
    m=re.search('\\(net "([^"]+)"',text)
    if m and m[1] in (sys.argv[1:] or cases):
        D[m[1]].append(sexpdata.loads(text))
S=float(os.environ.get('DENSITY',20))
H,W=round(80*S),round(100*S)
layers=['F.Cu','In1.Cu','In2.Cu','B.Cu']
def estimate(net,source,loads,sense=None):
    print(net,flush=True)
    if net not in D:return
    pads=[]
    for line in open('Checks/pads.txt'):
        k,n,x,y,w,h,z,m,dr=line.strip().split()
        if n!=net:continue
        pads.append((k,float(x),float(y),float(w),float(h),[0,3,0][int(z)],float(dr)))
    zmap={n:i for i,n in enumerate(layers)}
    active=set([z for *_,z,d in pads])
    for p in D[net]:
        if str(p[0])=='via':continue
        active.add(zmap[val(p,'layer')])
    order=sorted(active)
    elev=[0,.22,1.38,1.6]
    f=3; unit=S*f
    mat=np.full((len(order),H,W),-1,dtype=np.int32)
    num=0
    vias=[]
    def point(x,y):return (round(x*unit-.5),round(y*unit-.5))
    def idx(z,x,y):return int(mat[order.index(z),min(H-1,int(y*S)),min(W-1,int(x*S))])
    for l,z in enumerate(order):
        im=Image.new('L',(W*f,H*f),0);pen=ImageDraw.Draw(im)
        def circle(x,y,w,h):
            pen.ellipse((*point(x-w/2,y-h/2),*point(x+w/2,y+h/2)),255)
        for p in D[net]:
            t=str(p[0])
            if t=='via':
                _,x,y=get(p,'at')[:3]
                if l==0:vias.append((x,y,val(p,'drill')))
                circle(x,y,val(p,'size'),val(p,'size'));continue
            if val(p,'layer')!=layers[z]:continue
            if t=='zone':
                for dl in many(p,'filled_polygon'):
                    ps=[point(a,b) for _,a,b in many(get(dl,'pts'),'xy')]
                    if len(ps)>2:pen.polygon(ps,255)
            if t=='segment':
                _,x,y=get(p,'start');_,u,v=get(p,'end')
                w=val(p,'width')
                pen.line((point(x,y),point(u,v)),fill=255,width=round(unit*w))
                circle(x,y,w,w);circle(u,v,w,w)
        for k,x,y,w,h,zz,dr in pads:
            if zz==z or dr:
                pen.rectangle((*point(x-w/2,y-h/2),*point(x+w/2,y+h/2)),255)
                if dr and l==0:vias.append((x,y,dr))
        mask=np.asarray(im.resize((W,H),Image.Resampling.BOX))>=128
        mat[l][mask]=np.arange(num,num+int(mask.sum()),dtype=np.int32)
        num+=int(mask.sum())
    # sheet conductances S/square based on 35um or 15.2um copper and T=60 C
    rho=1.724e-5*(1+.00393*(60-20))
    u=[];v=[];weights=[]
    for l,z in enumerate(order):
        m=mat[l]
        for a,b in ((m[:,:-1],m[:,1:]),(m[:-1,:],m[1:,:])):
            use=(a>=0)&(b>=0)
            u.extend(a[use]);v.extend(b[use])
            weights.extend([(.035 if z in (0,3) else .0152)/rho]*int(use.sum()))
    for x,y,d in vias:
        for z,t in zip(order,order[1:]):
            i,j=idx(z,x,y),idx(t,x,y)
            if min(i,j)<0:continue
            u.append(i);v.append(j);weights.append(math.pi*(d+.02)*.02/((elev[t]-elev[z])*rho))
    u=np.array(u);v=np.array(v);weights=np.array(weights)
    A=sparse.csr_matrix((np.r_[weights,weights,-weights,-weights],(np.r_[u,v,u,v],np.r_[u,v,v,u])),shape=(num,num))
    count,c=connected_components(A,directed=False)
    pins={k:idx(z,x,y) for k,x,y,w,h,z,d in pads}
    src=[pins[k] for k in source]
    keep=np.isin(c,c[src]);keep[src]=False
    I=np.zeros(num)
    groups={}
    for k,w in loads.items():
        keys=[p for p in pins if p==k or p.startswith(k+'.')]
        if not keys:print('Missing',k);continue
        groups[k]=keys
        for p in keys:
            i=pins[p]
            if i<0 or not keep[i]:print('Detached',p,'check mesh density or route')
            else:I[i]+=w/len(keys)
    V=np.zeros(num)
    V[keep]=spsolve(A[keep,:][:,keep],I[keep])
    ref=V[pins[sense]] if sense else 0
    print('mesh',num,'cells, sense drop',round(ref*1000,1),'mV, heat',round(float(V@I),3),'W')
    for k,keys in groups.items():
        loss=np.mean([V[pins[key]] for key in keys])-ref
        print(' ',k,round(loss*1000,1),'mV')
    peaks=[]
    for x,y,d in vias:
        for z,t in zip(order,order[1:]):
            i,j=idx(z,x,y),idx(t,x,y)
            current=abs(V[i]-V[j])*math.pi*(d+.02)*.02/((elev[t]-elev[z])*rho)
            peaks.append((round(float(current),2),x,y))
    print(' vias (A, x, y)',sorted(peaks,reverse=True)[:5])
for net in (sys.argv[1:] or cases):
    try:estimate(net,**cases[net])
    except Exception as e:print('Failed',repr(e))
