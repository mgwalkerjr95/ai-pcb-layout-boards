from inspectbrd import *
from itertools import combinations
import subprocess,os
def generate():
 f=open('work/data','w')
 ids={n:j+1 for j,n in enumerate(npads)}
 ids['-']=-1
 data=collections.defaultdict(list)
 def add(n,l,geo,ends,fixed=False):data[n].append((l,geo,ends,fixed))
 for a in parts.values():
  for p in a['pads']:
   n=p['n']; xx,yy=ip(p); h=p['H']; w=p['W']; d=p['D'];shape=p['s']
   l=p['b'] if not d else -1
   if shape not in ['circle','oval']:shape='box'
   print('pad',ids[n],l,xx,yy,w,h,*((d or [0,0])),int(shape!='box'),file=f)
   if n!='-':add(n,l,geom(p),[(xx,yy)],True)
 for n,l,w,x,y,X,Y in tracks:
  print('tr',ids[n],l,x,y,X,Y,w,int(n.endswith(('_P','_N'))),file=f)
  pts=[(x,y),(X,Y)]
  if n in [K,V,B,G,M] or any(z in n for z in ['_RAW','_SW','_SRC','VB']):
   steps=int(hypot(x-X,y-Y)/.65)
   if steps>1:pts.extend((x+(X-x)*i/steps,y+(Y-y)*i/steps) for i in range(1,steps))
  add(n,l,LineString([(x,y),(X,Y)]).buffer(w/2),pts)
 for n,x,y,w,d in vias:
  print('pad',ids[n],-1,x,y,w,w,d,d,1,file=f)
  add(n,-1,Point(x,y).buffer(w/2),[(x,y)])
 for x,y in [(4,4),(4,76),(96,4),(96,76)]:print('pad',-1,-1,x,y,6.25,6.25,3.2,3.2,1,file=f)
 # edges in each physically disjoint group
 edges=[]
 for n,gs in data.items():
  parent=list(range(len(gs)))
  def getroot(i):
   while parent[i]!=i:i=parent[i]
   return i
  def union(i,j):
   parent[getroot(i)]=getroot(j)
  ground=-1
  for i,(li,a,ai,p) in enumerate(gs):
   if n==G and li==-1:
    if ground!=-1:union(i,ground)
    ground=i
  tree=STRtree([i[1]for i in gs])
  for i,(li,a,ai,p) in enumerate(gs):
   for j in tree.query(a.buffer(.0001)):
    if j>=i:continue
    lj,b,bj,p=gs[j]
    if (li==lj or min(li,lj)==-1) and a.distance(b)<.00001:union(i,j)
  groups=collections.defaultdict(list)
  for i,(li,a,ai,p) in enumerate(gs):
   for x,y in ai:groups[getroot(i)].append((x,y,li))
  groups={k:sorted(set(v)) for k,v in groups.items()}
  if n[:-2] in ssid and len(groups)!=1:print('CHECK SS',n,groups)
  if n==G:
   for i,pts in groups.items():
    if i!=getroot(ground):edges.append((1.25,n,pts,[]))
   continue
  if len(groups)<2:continue
  mst=[]
  for u,v in combinations(groups,2):
   a,b=groups[u],groups[v]
   dist=min(hypot(x-X,y-Y)+(.5 if l!=m and min(l,m)!=-1 else 0)for x,y,l in a for X,Y,m in b)
   mst.append((dist,u,v))
  for d,i,j in sorted(mst):
   if getroot(i)==getroot(j):continue
   union(i,j)
   edges.append((d,n,groups[i],groups[j]))
 def cfg(n,d):
  if n.endswith(('_P','_N')):return (0,.232)
  if n.startswith('H2DIS') or n in ['C1_CC2','C1CC2','A1_CTL','A2_CTL','C1_IA','C2_IA','C1_ARM','SCL','SDA','C2_DUMP','C2_INTn']:return (1,.15)
  if n.endswith(('XI','XO','RB','REF')):return (1,.16)
  if n in ['JACK','FUSED',M,'SW5',B,V,K] or n.endswith(('_RAW','_SRC','_SH','_MID','_SW1','_SW2','VB')):return ((2 if d<4.5 else 5),.80 if n not in [V,K,'PCVB'] else .42 if n==K else .27)
  if n==G:return (3,.285)
  if n.startswith('SD_') and n!='SD_CTL':return (4,.18)
  if n in ['GL5','GL12','GL33','SD_PWR'] or n.endswith(('_LDO','_G','_CB')):return (3,.26)
  if n.endswith(('CC1','CC2')):return (7,.18)
  return (6 if d<4 else 8,.156)
 print(len(edges),'connections')
 priority=json.load(open('work/prio.json')) if os.path.exists('work/prio.json') else {}
 for d,n,a,b in sorted(edges,key=lambda ab:(cfg(ab[1],ab[0])[0]-priority.get(ab[1],0),ab[0])):
  rank,width=cfg(n,d)
  print('route',ids[n],n,rank,round(width*100),len(a),len(b),file=f)
  for x,y,l in a+b:print(fmt(x),fmt(y),l,file=f)
 f.close()
def readrouting(path):
 for line in open(path):
  op,n,*v=line.split()
  if op=='V':via(n,*map(float,v))
  if op=='T':
   l,w,x,y,X,Y=map(float,v);tr(n,w,(x,y),(X,Y),b=int(l))
if __name__=='__main__':generate()
