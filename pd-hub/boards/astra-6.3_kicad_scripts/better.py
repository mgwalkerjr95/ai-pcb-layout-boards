s=open('des9').read().replace("R(*hub.pin(m),hub.n[str(m)],g,val)","R(*((42,22.35) if not j and m==56 else hub.pin(m)),hub.n[str(m)],g,val)").replace("C(44,18.5,v)","C(43,18.9,v)")
open('design.py','w').write(s)
s=open('fixed9').read().replace("a=(u[0],67.08 if k==\"R1\" and not pos else 66.98)","a=(u[0]+(-.39 if k=='R1' else .39),67.34 if k=='R1' and not pos else 67.14)").replace('line(n,[u,a])\n     if k==','line(n,[u,(u[0],66.70),a])\n     if k==').replace("67.08 if pos else 67.37","67.23 if pos else 67.48")
s+="""
pair('HR',[(44.6,17.2),(44.6,17.7),(45.6,18.7),(45.6,24.5)],-1)
for i,x in enumerate([16,42],1):
 for j,t in enumerate(diff('C'+str(i)+'D')):
  a=pin(t,'J','A'+str(6+j));b=pin(t,'J','B'+str(6+j));c=pin(t,'D')
  line(t,[c,(a[0],70.65),a])
  if j:line(t,[a,(b[0],73.21),b])
  else:via(t,*a);via(t,*b);line(t,[a,(b[0],73.21),b],z=1)
  via(t,*c)
  u=pin(t,'U')
  if i==1:
   v=(42.32+.48*j,u[1])
   pts=[(42.55,28.6),(42.55,30.9),(41.85,31.6),(39.6,31.6),(21.2,50),(21.2,56.6),(16,61.8),(16,69.6)]
  else:
   v=(u[0],31.32+.4*j)
   pts=[(44.4,31.5),(44.4,54),(42,56.4),(42,69.6)]
  line(t,[u,v]);via(t,*v)
  vv=list(LineString(pts).offset_curve(.2*(1-2*j),join_style=2).coords);vv[0]=v
  line(t,vv+[c],z=1)
"""
open('fixed.py','w').write(s)
