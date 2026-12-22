"""DC drop on the final copper: 0.1 mm resistive grid over F.Cu, In2.Cu, B.Cu joined by vias."""
import json,os,numpy as np, scipy.sparse as sp, scipy.sparse.linalg as la
from PIL import Image,ImageDraw
d=json.load(open(os.environ['TMPDIR']+'/b.json')); S=10; W,H=1001,801; LY=['F.Cu','In2.Cu','B.Cu']; RS=[.0172/35*1.15,.0172/15.2*1.15,.0172/35*1.15]  # ohm/sq at ~60 C
def run(net,src,loads):
    M=[]
    for l in LY:
        im=Image.new('1',(W,H)); D=ImageDraw.Draw(im); q=lambda P:[(x*S,y*S) for x,y in P]
        for z in d['zones']:
            if z['net']==net and z['l']==l:
                m=Image.new('1',(W,H)); mm=ImageDraw.Draw(m); mm.polygon(q(z['p']),fill=1)
                for h in z['h']: mm.polygon(q(h),fill=0)
                im.paste(1,(0,0),m)
        for p in d['pads']:
            if p['net']==net and p['l']==l: D.polygon(q(p['p']),fill=1)
        for t in d['tracks']:
            if t[6]==net and t[5]==l: D.line(q([t[:2],t[2:4]]),fill=1,width=max(2,int(round(t[4]*S))))
        for x,y,w,h,nn in d['vias']:
            if nn==net: D.ellipse([(x-w/2)*S,(y-w/2)*S,(x+w/2)*S,(y+w/2)*S],fill=1)
        M.append(np.array(im))
    M=np.array(M); idx=-np.ones(M.shape,int); idx[M]=np.arange(M.sum()); n=M.sum(); I=[];J=[];G=[]
    for l in range(3):
        for a,b in((idx[l][:,:-1],idx[l][:,1:]),(idx[l][:-1],idx[l][1:])):
            k=(a>=0)&(b>=0); I+=[a[k]];J+=[b[k]];G+=[np.full(k.sum(),1/RS[l])]
    vi=[]
    for x,y,w,h,nn in d['vias']:
        if nn!=net: continue
        c=[idx[l][int(round(y*S)),int(round(x*S))] for l in range(3)]; c=[k for k in c if k>=0]
        for a,b in zip(c,c[1:]): I.append(np.array([a]));J.append(np.array([b])); r=1.72e-5*1.15*(1.3 if b==c[1] and len(c)==3 or len(c)==2 else .3)/(np.pi*h*.018); G.append(np.array([1/r])); vi.append((a,b,1/r,x,y))
    for p in d['pads']:   # plated pads join layers
        if p['net']==net and p['t'] and p['l']=='F.Cu':
            x,y=[int(round(v*S)) for v in p['c']]
            for a in range(2):
                A=idx[a][y-12:y+13,x-12:x+13]; B=idx[a+1][y-12:y+13,x-12:x+13]; k=(A>=0)&(B>=0); I+=[A[k]];J+=[B[k]];G+=[np.full(k.sum(),1e2)]
    I=np.concatenate(I);J=np.concatenate(J);G=np.concatenate(G)
    def pad(rn):
        r,nn=rn.split('.'); o=[]
        for p in d['pads']:
            if p['r']==r and p['n']==nn and p['net']==net:
                m=Image.new('1',(W,H)); ImageDraw.Draw(m).polygon([(x*S,y*S) for x,y in p['p']],fill=1); l=LY.index(p['l']); k=idx[l][np.array(m)]; o.append(k[k>=0])
        return np.concatenate(o)
    b=np.zeros(n); diag=np.zeros(n)
    for r,i in loads.items(): k=pad(r); b[k]-=i/len(k)
    k=pad(src); diag[k]+=1e6
    A=sp.coo_matrix((np.concatenate([-G,-G,G,G]),(np.concatenate([I,J,I,J]),np.concatenate([J,I,I,J]))),shape=(n,n)).tocsr()+sp.diags(diag+1e-9)
    v=la.spsolve(A.tocsc(),b); tot=sum(loads.values())
    P=float((G*(v[I]-v[J])**2).sum()); iv=max((abs(v[a]-v[c])*g,x,y) for a,c,g,x,y in vi) if vi else (0,0,0)
    if '-v' in os.sys.argv and 'VBUS' in net: print(sorted([(round(abs(v[a]-v[c])*g,2),x,y) for a,c,g,x,y in vi],reverse=True)[:12])
    # worst sheet current density, A per mm width, averaged over 0.5 mm to ignore corner cells
    V=np.full(M.shape,np.nan); V[M]=v; worst=[]
    from scipy.ndimage import uniform_filter
    for l in range(3):
        gx=np.zeros((H,W)); gy=np.zeros((H,W)); k=M[l][:,:-1]&M[l][:,1:]; gx[:,:-1][k]=np.diff(V[l],axis=1)[k]; k=M[l][:-1]&M[l][1:]; gy[:-1][k]=np.diff(V[l],axis=0)[k]
        K=np.hypot(uniform_filter(gx,5),uniform_filter(gy,5))/RS[l]*S; j=np.unravel_index(K.argmax(),K.shape); worst.append(f'{LY[l]} {K.max():.1f} A/mm @({j[1]/S:.1f},{j[0]/S:.1f})')
    print(f"{net}: {tot:.2f} A, drops mV "+', '.join(f"{r} {-v[pad(r)].mean()*1e3:.1f}" for r in loads)+f"; loss {P*1e3:.0f} mW; busiest via {iv[0]:.2f} A @({iv[1]},{iv[2]}); peak "+'; '.join(worst))
run('Net-(J1-PIN_(+))','J1.5',{'F1.1':5.05}); run('/POWER/VIN_FUSED','F1.2',{'Q1.2':5.05})
run('+24V','Q1.3',{'U600.7':2.0,'U700.7':2.0,'U1.10':.34,'U1.11':.34,'U1.12':.34})
run('/POWER/SW_5V','L1.1',{'U1.1':1.5,'U1.2':1.5,'U1.3':1.5})
run('+5V','L1.2',{'U800.1':1.5,'U900.1':1.5,'U2.4':.7,'U3.4':.4,'U602.1':.3,'U702.1':.3,'U50.%s'%[p['n'] for p in d['pads'] if p['r']=='U50' and p['net']=='+5V'][0]:.3})
for k,r in((1,600),(2,700)):
    n=f'/PD{k}/'; run(n+'SW1',f'L{r}.1',{f'U{r}.8':4.5}); run(n+'SW2',f'L{r}.2',{f'U{r}.10':4.5})
    run(n+'VPD_RAW',f'U{r}.11',{f'R{r+1}.1':3}); run(n+'VPD',f'R{r+1}.2',{f'U{r+1}.5':3}); run(n+'VBUS',f'U{r+1}.6',{f'J{r}.{p}':.75 for p in('A4','A9','B4','B9')})
for r in(800,900): run(f'/USBA{r//100-7}/VBUS',f'U{r}.6',{f'J{r}.1':1.5})
run('+1V2','L2.2',dict([(f'U10.{p}',.09) for p in(5,12,15,21,28,33,43,49)]+[(f'U20.{p}',.11) for p in(5,12,15,21,28,33,43,49)]))
run('+3V3','L3.2',dict([(f'U10.{p}',.05) for p in(16,31,44,55)]+[(f'U20.{p}',.08) for p in(16,31,44,55)]+[('U70.6',.05)]))
