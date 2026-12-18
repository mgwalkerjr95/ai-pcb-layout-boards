from planes import *
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components
import os
step=float(os.getenv('PITCH','.05'));rho=1.724e-5
def solve(n,src,loads,sns=''):
 if len(sys.argv)>1 and n not in sys.argv[1:]:return
 met=[[]for _ in range(4)]
 for (net,l),pl in planes.items():
  if net==n:met[l].append(pl)
 for p in npads[n]:
  for b in range(4):
   if p['d'] or p['b']==b:met[b].append(geom(p))
 for net,b,w,x,y,X,Y in tracks:
  if n==net:met[b].append(LineString([(x,y),(X,Y)]).buffer(w/2))
 vi=[(x,y,w,d)for net,x,y,w,d in vias if net==n]
 for x,y,w,d in vi:
  for b in range(4):met[b].append(Point(x,y).buffer(w/2))
 for p in npads[n]:
  if p['d']:vi.append((p['X'],p['Y'],p['W'],min(p['d'])))
 eo=[];index=[];ct=0
 for l in range(4):
  cells=np.full((round(80/step)+3,round(100/step)+3),-1,dtype=np.int32)
  index.append(cells)
  if not met[l]:continue
  g=sh.union_all(met[l]);sh.prepare(g)
  x,y,X,Y=g.bounds
  ix=np.arange(round(max(x,0)/step),round(X/step)+1);iy=np.arange(round(max(0,y)/step),round(Y/step)+1)
  ck=sh.intersects_xy(g,ix[None,:]*step,iy[:,None]*step)
  sub=cells[iy[0]:iy[-1]+1,ix[0]:ix[-1]+1]
  sub[ck]=np.arange(ct,ct+ck.sum());ct+=ck.sum()
  for a,b in [(sub[:-1],sub[1:]),(sub[:,:-1],sub[:,1:])]:
   mask=(a>=0)&(b>=0);eo.append((a[mask],b[mask],np.full(mask.sum(),(.035 if l<2 else .0152)/rho)))
 for x,y,w,d in vi:
  for a,b,t in [(0,2,.24),(2,3,1.08),(3,1,.24)]:
   j=round(y/step);i=round(x/step)
   eo.append(([index[a][j,i]],[index[b][j,i]],[math.pi*d*.020/(rho*t)]))
 a,b,g=(np.concatenate(i)for i in zip(*eo));assert min(a.min(),b.min())>=0
 mat=coo_matrix((np.r_[g,g,-g,-g],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(ct,ct)).tocsc()
 def atp(name):
  p=pa[name];assert p['n']==n
  u=index[p['b']][round(p['Y']/step),round(p['X']/step)]
  assert u>=0
  return u
 nc,cc=connected_components(mat);m=cc==cc[atp(src.split()[0])]
 relevant=[atp(k) for k in src.split()+list(loads)+sns.split()]
 if not all(m[i]for i in relevant):print(n,'open grid',nc,[x for x in relevant if not m[x]],flush=True);return
 rhs=np.zeros(ct);out=np.zeros(ct)
 for k,v in loads.items():rhs[atp(k)]=v
 for k in src.split():m[atp(k)]=False
 out[m]=spsolve(mat[m,:][:,m],rhs[m])
 print(n,'I',round(rhs.sum(),3),'L',round(out@rhs*1000,1),'mW','mV',*(k+'='+str(round(out[atp(k)]*1e3,2))for k in list(loads)+sns.split()),flush=True)
for i in range(2):
 p='C'+str(1+i);u='U'+str(i+13);t='U'+str(15+i);j='J'+str(5+i);q='Q'+str(2+i*3);w='Q'+str(3+i*3);r='R'+str(30+i*12);s='R'+str(35+i*12)
 for d in [1,2]:solve(p+'_SW'+str(d),u+'.'+str(6+2*d),{'L'+str(4+i)+'.'+str(d):3})
 solve(p+'_RAW',u+'.11',{r+'.1':3},u+'.12')
 solve(p+'_SRC',r+'.2',{q+'.3':3},u+'.13')
 solve(p+'_MID',q+'.2',{w+'.2':3})
 solve(p+'_SH',w+'.3',{s+'.1':3},t+'.9')
 solve(p+'VB',s+'.2',{j+'.'+b:.75 for b in ['A4','A9','B4','B9']},t+'.8')
 solve('A'+str(i+1)+'VB','U7.'+str(9-i),{'J'+str(i+3)+'.1':1.5})
solve('JACK','J1.1',{'F1.1':5.6});solve('FUSED','F1.2',{'Q1.2':5.6})
solve('SW5','U10.1 U10.2 U10.3',{'L1.1':4})
solve(B,'L1.2',{'U7.2':1.5,'U7.3':1.5,'U3.30':.08,'U6.5':.5,'U15.3':.21,'U16.3':.21},'R23.1 R25.1')
solve(K,'L2.2',{p['ref']+'.'+p['num']:.086 for p in npads[K] if p['ref'][0]=='U'},'R26.1')
solve(V,'L3.2',{p['ref']+'.'+p['num']:.04 for p in npads[V] if p['ref'][0]=='U'})
solve(M,'Q1.3',{'U10.10':.33,'U10.11':.33,'U10.12':.34,'U11.3':.08,'U12.3':.16,'U13.7':2.18,'U14.7':2.18})
