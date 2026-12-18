from pairs import *
def diff():
 shapes=list(allgeo());tree=sh.STRtree([p[2] for p in shapes]);errs={}
 for i,(n,z,s,p) in enumerate(shapes):
  for j in tree.query(s,predicate='dwithin',distance=.09999):
   if j<=i:continue
   N,Z,t,q=shapes[j]
   if n==N or z!=Z and max(z,Z)!=2:continue
   d=round(s.distance(t),4)
   key=(n,N)
   if key in errs and errs[key][0]<d:continue
   errs[key]=(d, '%s-%s %s %s %s %s'%(n,N,p.r if p else '',q.r if q else '',np.round(s.centroid.coords[0],2),np.round(t.centroid.coords[0],2)))
 for d,e in errs.values():print(d,e)
if __name__=='__main__':diff()
