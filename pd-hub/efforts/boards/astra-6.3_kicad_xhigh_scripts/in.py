from power import *
import itertools
# Represent each connected piece by contact points, including rail junctions
def dump():
 f=open('input','w')
 shapes=list(allgeo());tree=sh.STRtree([k[2] for k in shapes]);parents=list(range(len(shapes)))
 def root(i):
  while parents[i]!=i:i=parents[i]
  return i
 locs=[];nn=defaultdict(lambda:defaultdict(set))
 for i,(n,z,s,p) in enumerate(shapes):
  if p:
   extra=.31 if p.d and not p.i else .0
   print('p',n,z,p.x,p.y,p.w+extra,p.h+extra,int(bool(p.d and p.w==p.h)),file=f)
   locs.append([(p.x,p.y,z)])
  elif i<len(pads)+len(fix):
   n,z,w,x,y,X,Y=fix[i-len(pads)]
   print('t',n,z,x,y,X,Y,w,file=f)
   steps=max(1,int(hypot(x-X,y-Y)/.5))
   locs.append([(x+(X-x)*j/steps,y+(Y-y)*j/steps,z) for j in range(steps+1)])
  else:
   n,x,y,w=vfix[i-len(pads)-len(fix)]
   print('v',n,2,x,y,w,file=f)
   locs.append([(x,y,2)])
  for j in tree.query(s,predicate='intersects'):
   if j>=i:continue
   N,Z,_,_=shapes[j]
   if n==N and (z==Z or 2 in (z,Z)):parents[root(i)]=root(j)
 for i,(n,z,s,p) in enumerate(shapes):
  if n=='-':continue
  for x,y,z in locs[i]:
   nn[n][root(i)].add((round(x*10),round(y*10),z))
 def pr(n):
  if n.endswith(('_N','_P')) and not n.endswith(('D_N','D_P')):return 1
  if n.startswith(('B0','B1','SW','BOOT','FB','DC_IN','FUSED','PGATE')) or (n.startswith('C') and n[2:] in ['FS','VC','RAW','OUT','BT1','BT2','SW1','SW2','SRC','IS','COMP','RC','_BUS']):return 2
  if n in ['GND']:return 3
  if n in ['V5','VIN24','V1V2','A1_5V','A2_5V']:return 4
  if n.endswith(('XO','XI','BIAS','TERM')):return 5
  if n.endswith(('_P','_N')):return 6
  if n in ['V3V3','GL5','GL33','GL12']:return 7
  return 8
 for n,d in sorted(nn.items(),key=lambda kv:(pr(kv[0]),kv[0].replace('_N','_Q'))):
  if len(d)<2:continue
  print('n',n,len(d),pr(n),file=f)
  for l in sorted(d.values(),key=lambda t:-len(t)):
   print(len(l),*itertools.chain(*sorted(l)),file=f)
if __name__=='__main__':dump()
