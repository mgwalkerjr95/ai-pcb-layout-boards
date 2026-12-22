import engine as e
from engine import *
import shapely as sh
import numpy as np
from collections import Counter,defaultdict
def isss(n):return bool(re.search('_[PN]$',n))
def diff(n):return isss(n) or bool(re.search('_D[PM]$',n))
def pwr(n):
    return n in ('+5V','SW5','+1V2','+3V3','SW33','SW12','DC_RAW','DC_IN','VIN') or n.endswith(('_SW1','_SW2','_PRE','_SRC','_RAW','_OUT','_VBUS'))
def target(n):
    if n=='H_VBUS':return .12
    if diff(n):return .26
    if n in ['+3V3','+1V2','SW33','SW12']:return .50
    if pwr(n):return 1.6 if n in ['VIN','+5V','SW5','DC_RAW','DC_IN'] else 1.1
    if n=='GND':return .48
    return .15
def padgeom(b):
    r=min(b.w,b.h)/2 if b.shape in ('oval','circle') else 0
    if r:
        dx,dy=b.w/2-r,b.h/2-r
        return sh.LineString([(b.x-dx,b.y-dy),(b.x+dx,b.y+dy)]).buffer(r,quad_segs=16)
    return sh.box(b.x-b.w/2,b.y-b.h/2,b.x+b.w/2,b.y+b.h/2)
def rawpaths(fname='route.txt'):
    for line in open(fname):
        n,*path=line.strip().split()
        if n not in e.nets:continue
        yield n,[tuple(map(int,t.split(','))) for t in path]
def parsepaths():
    vias={(b.net,b.x,round(b.y,1)) for b in pads if b.key in ['J400.A7','J500.A7','J510.A7','J400.A5','J500.A5','J510.A5']}
    segs=[]
    for n,seq in rawpaths():
        key=None
        prev=None
        for a,b in zip(seq,seq[1:]):
            x,y,z,w=a;u,v,l,r=b
            if z!=l:
                assert (x,y)==(u,v)
                vias.add((n,x/10,y/10))
                key=None
                continue
            if (x,y)==(u,v):continue
            w=min(r,w)
            k=(u-x,v-y,z,w)
            if k==key:
                segs[-1][3:5]=[u/10,v/10]
            else:
                segs.append([n,x/10,y/10,u/10,v/10,z,w])
            key=k
    return sorted(vias),segs
def fit(vias,segs):
    obs=[];layers=[];names=[];radii=[]
    def add(geom,n,z,r):
        obs.append(geom);names.append(n);layers.append(z);radii.append(r)
    for b in pads:add(padgeom(b),b.net,b.z,(.15 if b.drill and b.num else .25 if b.drill else .1))
    for n,x,y in vias:add(sh.Point(x,y),n,2,.325)
    start=len(obs)
    for n,x,y,u,v,z,w in segs:
        add(sh.LineString([(x,y),(u,v)]),n,z,[.15,.215,.325][w])
    a=np.array(obs,dtype=object)
    tree=sh.STRtree(a)
    names=np.array(names);layers=np.array(layers);radii=np.array(radii)
    i,j=tree.query(a[start:],predicate='dwithin',distance=1.5)
    i+=start
    valid=(names[i]!=names[j])&((layers[i]==layers[j])|(layers[j]==2))
    i,j=i[valid],j[valid]
    ds=sh.distance(a[i],a[j])
    # Grow first differential signals, then high-current nets, then general signals
    for category in range(3):
        m=np.array([(0 if diff(n) else 1 if pwr(n) or n=='GND' else 2)==category for n,*rest in segs])
        closest=np.full(len(obs),10.)
        np.minimum.at(closest,i,ds-radii[j])
        for ii in np.flatnonzero(m):
            k=ii+start;n=names[k]
            available=2*closest[k]
            options=[target(n),.25 if diff(n) else 1.6,1.4,1.2,1,.8,.65,.5,.45,.4,.35,.3,.26,.23,.2,.18,.15,.12,.1]
            width=next((o for o in options if o<=target(n) and o<available+.00001),.1)
            segs[ii][6]=width
            radii[k]=width/2+.1
        # settle simultaneous growth
        closest[:]=10.
        np.minimum.at(closest,i,ds-radii[j])
        for ii in np.flatnonzero(m):
            k=ii+start
            if radii[k]>.1+closest[k]+.00001:
                w=max(.1,math.floor((closest[k]+radii[k]-.1)*1000+.00001)/1000)
                segs[ii][6]=w;radii[k]=w/2+.1
    return segs
def finish():
    vs,ss=parsepaths()
    for n,(x,y),(u,v) in cross:vs.append((n,u,v))
    fit(vs,ss)
    for n,(x,y),(u,v) in cross:
        off=.7 if v<10 else -.7
        ss += [[n,x,y,x,y+off,2,.12],[n,x,y+off,u,v+off,2,.12],[n,u,v+off,u,v,2,.12]]
    combined=[]
    for k in ss:
        n,x,y,u,v,z,w=k
        if combined:
            m,a,b,c,d,l,t=combined[-1]
            if (m,c,d,l,t)==(n,x,y,z,w) and abs((c-a)*(v-y)-(d-b)*(u-x))<.00001 and (c-a)*(u-x)+(d-b)*(v-y)>0:
                combined[-1][3:5]=[u,v];continue
        combined.append(k)
    import tuning
    tuning.tune(vs,combined)
    import distribute
    distribute.extra(vs,combined)
    print(len(vs),'vias,',len(combined),'segments')
    Path('paths.json').write_text(json.dumps([vs,combined]))
    def drill(n,x,y):
        if n=='C1_VBUS' and x==11.3 and y==69.5:return via(n,11.24,69.5,.60,.30)
        if n=='C2_VBUS' and x==90.1 and y==69.6:return via(n,x,y,.60,.30)
        return via(n,x,y)
    for t in combined:
        if t[0]=='C1_VBUS':
            if t[1:3]==[11.3,69.5]:t[1]=11.24;t[6]=min(t[6],.68)
            if t[3:5]==[11.3,69.5]:t[3]=11.24
    routes=''.join(drill(*v) for v in vs)+''.join(track(*s) for s in combined)
    import silk
    board(routes,distribute.planes(),silk.legend())
if __name__=='__main__':
    load(sys.argv[1:] or ['usb','mcu','rails','pd','hubs'])
    finish()
