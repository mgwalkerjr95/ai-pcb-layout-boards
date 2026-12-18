import collections,math,sys
D=collections.defaultdict(lambda:[0,0,0,0])
for i in open(sys.argv[1]):
 t,*a=i.split();x,y,u,v,z,w=map(float,a)
 if z==4:D[t][2]+=1
 else:
  D[t][0]+=math.hypot(x-u,y-v)
  if w==.22:D[t][1]+=math.hypot(x-u,y-v)
  if z==2:D[t][3]+=math.hypot(x-u,y-v)
for t in sorted(list(D)):
 if t.endswith('_P'):
  a,b=D[t],D[t[:-1]+'N']
  print('%8s  %4.1f %4.1f  %4.1f %4.1f   %d %d    %.2f'%(t,*a[:2],*b[:2],a[2],b[2],a[0]-b[0]))
print('In2',sum(v[-1] for v in D.values()))
