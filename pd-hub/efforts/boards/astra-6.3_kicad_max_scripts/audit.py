from board import *
readrouting('work/result')
exec(open('work/patch.py').read())
for n in sorted(npads):
 l=[t for t in tracks if t[0]==n]
 if not l:continue
 ll=[sum(hypot(x-X,y-Y) for _,m,w,x,y,X,Y in l if m==b) for b in [0,1,3]]
 via_ct=sum(a[0]==n for a in vias)
 print('%-13s%6.2f %5.2f %5.2f %5.2f  %5.3f  %2d'%(n,sum(ll),*ll,min(t[2] for t in l),via_ct))
