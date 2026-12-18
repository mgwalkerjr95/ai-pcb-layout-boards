from pcb import *
loadtracks('solution')
from tweaks import rework;rework()
print('B facing')
for n in sorted(set(t[0] for t in fix if t[1]==1 and t[0].endswith(('_N','_P')) and not t[0].endswith(('D_P','D_N')))):
 ss=sh.union_all([LineString([(x,y),(X,Y)]) for m,z,w,x,y,X,Y in fix if m==n and z==1])
 a=set(m for m,z,w,x,y,X,Y in fix if z==3 and LineString([(x,y),(X,Y)]).distance(ss)<w/2+.12)
 if a:print(n,a)
for n in ['C1D_P','C1D_N','C2D_P','C2D_N','H2RESET','A1D_P','A1D_N','A2D_P','A2D_N','CASD_P','CASD_N','SDD_P','SDD_N','PCD_P','PCD_N']:
 ll=sum(hypot(x-X,y-Y) for m,z,w,x,y,X,Y in fix if m==n);vv=sum(1 for a in vfix if a[0]==n)
 print(n,round(ll,2),vv)
