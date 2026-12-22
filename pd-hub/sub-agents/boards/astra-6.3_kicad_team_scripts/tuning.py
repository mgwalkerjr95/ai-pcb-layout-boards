import math,re,csv
from collections import defaultdict
import numpy as np, shapely as sh
from engine import pads
from finish import isss,padgeom
def length(s):
    return math.hypot(s[1]-s[3],s[2]-s[4])
def tune(vs,ss):
    def reshape(n,z,points,width):
        start=next(i for i,s in enumerate(ss) if s[0]==n and s[-2]==z and tuple(s[1:3])==points[0])
        end=next(i for i,s in enumerate(ss) if i>=start and s[0]==n and s[-2]==z and tuple(s[3:5])==points[-1])
        ss[start:end+1]=[[n,x,y,u,v,z,width] for (x,y),(u,v) in zip(points,points[1:])]
    reshape('H_RX1_P',1,[(47.8,9.6),(47.48,9.28),(46.87,9.28),(46.64,9.05),(46.64,8.88),(46.89,8.63),(48.17,8.63),(48.4,8.4),(48.4,8.3)],.26)
    def lengths():
        ls=defaultdict(float)
        for n,x,y in vs:
            if isss(n):ls[n]+=1.55
        for s in ss:
            if isss(s[0]):ls[s[0]]+=length(s)
        return ls
    def pairvalues(ls):
        for n in sorted(ls):
            if '_AC_' in n or not n.endswith('_P'):continue
            base=n[:-2]
            a,b=base+'_AC_P',base+'_AC_N'
            if base=='CAS_RX':a,b=b,a
            m=base+'_N'
            yield n,m,ls[n]+ls.get(a,0),ls[m]+ls.get(b,0)
    ls=lengths()
    for n,m,lp,ln in pairvalues(ls):
        shorter=n if lp<ln else m;diff=abs(lp-ln)
        if diff<.16:continue
        candidates=sorted([s for s in ss if s[0]==shorter and length(s)>.66 and s[-1]>.11],key=lambda s:-length(s))
        for s in candidates:
            if diff<.16:break
            _,x,y,u,v,z,w=s
            d=length(s);ux=(u-x)/d;uy=(v-y)/d
            def point(a,b):return round(x+ux*a-uy*b,5),round(y+uy*a+ux*b,5)
            bounds=sh.LineString([(x,y),(u,v)]).buffer(2.8).bounds
            def local(x,y):return bounds[0]<x<bounds[2] and bounds[1]<y<bounds[3]
            avoid=[padgeom(b).buffer(.155 if b.drill else .103) for b in pads if b.z in (z,2) and local(b.x,b.y)]
            avoid.extend(sh.Point(a,b).buffer(.33) for k,a,b in vs if local(a,b))
            for t in ss:
                k,a,b,c,e,h,f=t
                if h!=z or t is s:continue
                if k==shorter and ((a,b) in [(x,y),(u,v)] or (c,e) in [(x,y),(u,v)]):continue
                if max(a,c)<bounds[0] or min(a,c)>bounds[2] or max(b,e)<bounds[1] or min(b,e)>bounds[3]:continue
                avoid.append(sh.LineString([(a,b),(c,e)]).buffer(.100001+f/2))
            obstacle=sh.STRtree(avoid)
            # Chamfered U-shaped delay cell. Use both flanks as clearance permits.
            found=None
            for add in [diff,min(diff,1.2),min(diff,.82),min(diff,.53),min(diff,.32),.17]:
                if add>diff+.02:continue
                for corner in [.30,.20,.13]:
                    rise=add/2+(4-2*math.sqrt(2))*corner
                    if rise<corner*2:corner=add/(4*math.sqrt(2)-4);rise=corner*2
                    span=4*corner+.39
                    if span>d-.01:continue
                    center=[.5,.25,.75,.1,.9,0,1]+[t/20 for t in range(1,20)]
                    for side in (1,-1):
                        for ratio in center:
                            start=(d-span)*ratio
                            def p(a,b):return point(start+a,side*b)
                            path=[p(0,0),p(corner,corner),p(corner,rise-corner),p(2*corner,rise),p(span-2*corner,rise),p(span-corner,rise-corner),p(span-corner,corner),p(span,0)]
                            if len(obstacle.query(sh.LineString(path),predicate='dwithin',distance=w/2)):continue
                            found=[(x,y)]+path+[(u,v)];break
                        if found:break
                    if found:break
                if found:break
            if found:
                new=[[shorter,a,b,c,e,z,w] for (a,b),(c,e) in zip(found,found[1:]) if (a,b)!=(c,e)]
                ss.remove(s);ss.extend(new)
                diff-=sum(map(length,new))-d
    ls=lengths()
    with open('Pairs.csv','w') as f:
        out=csv.writer(f);out.writerow(['Pair','P mm','N mm','Absolute skew mm','P vias','N vias','P/N length at nominal width %'])
        for n,m,a,b in pairvalues(ls):
            lengthsAB=[s for s in ss if s[0] in (n,m)]
            perc=sum(length(s) for s in lengthsAB if s[-1]>=.2499)/sum(map(length,lengthsAB))*100
            out.writerow([n[:-2],round(a,3),round(b,3),round(abs(a-b),3),*[sum(i[0]==k for i in vs) for k in [n,m]],round(perc,1)])
