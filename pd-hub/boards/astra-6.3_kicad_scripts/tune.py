exec(open('improve.py').read().split('# VIP current')[0].replace("else 'r9'","else 'r13'"))
def amp(n,idx,desired,way,cycles=1):
 for i,r in enumerate(R):
  k,x,y,u,h,z,w=r
  le=math.hypot(x-u,y-h)
  if k!=n or le<idx or z==4:continue
  ax=(u-x)/le;ay=(h-y)/le
  for a in range(int(desired*1000),170,-20):
   d=a/1000
   run=cycles*(2*d+.66)+(cycles-1)*.72
   if run+.15>le:continue
   for mid in sorted([t*.1 for t in range(2,int((le-run)*10))],key=lambda q:abs(q-(le-run)/2)):
    def pt(s,t):return (round(x+ax*s-ay*t*way,4),round(y+ay*s+ax*t*way,4))
    pts=[(x,y)]
    for b in range(cycles):
     l=mid+b*(2*d+1.38);pts.extend([pt(l,0),pt(l+d,d),pt(l+d+.66,d),pt(l+2*d+.66,0)])
    pts.append((u,h))
    if gap(k,z,LineString(pts),.3)<.123:continue
    R[i]=[n,*pts[0],*pts[1],z,.245]
    R.extend([[n,*a,*b,z,.245] for a,b in zip(pts[1:],pts[2:])])
    print(n,'added',d*.8284*cycles);return
amp('C1T_N',10,.4,-1,2)
amp('C1R_N',10,.795,-1)
amp('HR1_N',3.3,1.2,-1)
amp('XTC_N',9,.79,-1)
with open('tuned','w') as o:
 for p in R:print(*p,file=o)
