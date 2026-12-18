from pairs import *
from detailed import diff
section('12   Data line ESD')
# select X1SON sites directly on pair
def esdsites():
 data=list(allgeo())
 for pre,j in zip(['C1','C2','PC','A1','A2'],['J5','J6','J2','J3','J4']):
  for e in (['R1','T2','R2','T1'] if pre[0]!='A' else ['TX','RX']):
   for sy in ['_P','_N']:
    n=pre+e+sy; pad=next(p for p in bynet[n] if p.r==j);options=[]
    for nn,z,w,x,y,X,Y in fix:
     if n!=nn:continue
     for f in np.linspace(.04,.96,int(hypot(x-X,y-Y)*6)+2):
      cx=x+f*(X-x);cy=y+f*(Y-y)
      for a in (0,180,90,-90):
       dx,dy=rot(1,0,a)
       for offset in [0,.075,.11]:
        options.append((hypot(cx-pad.x,cy-pad.y)+10*offset,cx+dx*(.35+offset),cy+dy*(.35+offset),a,z,cx,cy))
    tree=sh.STRtree([i[2] for i in data])
    for _,x,y,a,z,X,Y in sorted(options):
     b=(x,y,1.04,.52) if not a%180 else (x,y,.52,1.04)
     if any(dist(box(o),b)<.15 for o in parts.values() if o.z==z):continue
     dx,dy=rot(.35,0,a)
     w,h=(.15,.25) if not a%180 else (.25,.15)
     def free(x,y,n):
      o=rect(x-w,y-h,x+w,y+h)
      return all((data[i][0]==n and data[i][3] is None) or data[i][1] not in [z,2] for i in tree.query(o,predicate='dwithin',distance=.109))
     if not free(x-dx,y-dy,n) or not free(x+dx,y+dy,G):continue
     o=pas('D','0.18p',n,G,round(x,4),round(y,4),a,z,'ESD','TPD1E01B04DPYR')
     for p in o.ps:data.append((p.n,z,padshape(p),p))
     if hypot(x-dx-X,y-dy-Y)>.125:path(n,z,.15,[(X,Y),(x-dx,y-dy)])
     break
    else:print("NO ESD",n);pas("D","0.18p",n,G,50.5 if n=='PCR2_N' else 51.45,10.22 if n=='PCR2_N' else 10.89,0 if n=='PCR2_N' else 180,0,"ESD","TPD1E01B04DPYR")
 json.dump([[o.ps[0].n,o.x,o.y,o.a,o.z] for o in groups[groupname]],open('sites','w'))
groupname=list(groups)[-1]
if __name__=='__main__' and 'sites' in __import__('sys').argv:esdsites()
else:
 for n,x,y,a,z in json.load(open('sites')):pas('D','0.18p',n,G,x,y,a,z,'ESD','TPD1E01B04DPYR')
for pre,x,y in [('PC',50,6.0),('C1',54,69),('C2',78,69),('A1',15,71),('A2',35,71)]:
 for i in [0,1]:
  d=1 if pre[0]!='C' else -1
  pas('D','0.18p',pre+('D_P' if i==0 else 'D_N'),G,x+d*(1.2 if pre[0]=='A' else .61)*(1-2*i),y,0 if (i==0)==(d>0) else 180,1,'ESD','TPD1E01B04DPYR')
if __name__=='__main__':check();diff()
