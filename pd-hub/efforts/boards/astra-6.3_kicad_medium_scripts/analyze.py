import math,collections
M=1001*801
def pt(p):return p%1001/10,p%M//1001/10,p//M
def analyze(fn):
 a=collections.defaultdict(list)
 for l in open(fn):
  n,*t=l.split()
  if t[0]!='v':a[n].append([*map(int,t)])
 for n in a:
  if not n.endswith('_P'):continue
  print(n[:-2],end=' ')
  for k in (n,n[:-1]+'N'):
   lengths=[];via=0;total=0;layer=0
   for path in a[k]:
    sl=0
    for i,j in zip(path,path[1:]):
     if i//M!=j//M:
      via+=1;d=1.5 if i//M+j//M==1 else 1.3 if i//M+j//M==2 else .2
     else:
      d=math.dist(pt(i),pt(j))
      if i//M==2:layer+=d
     sl+=d
    lengths.append(round(sl,1));total+=sl
   print(lengths,round(total,1),via,round(layer,1),end='    ')
  print()
if __name__=='__main__':analyze('routed')
