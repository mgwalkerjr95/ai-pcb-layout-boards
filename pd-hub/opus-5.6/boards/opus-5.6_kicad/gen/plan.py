"""Combines pair routing, power copper and automatic via drops into routes.json."""
import json,os,sys,math
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import ss,power
from shapely.geometry import Point,LineString,Polygon,box
from shapely.strtree import STRtree
d=json.load(open(os.environ['TMPDIR']+'/b.json')); pads={};nets={}
for p in d['pads']: k=p['r']+'.'+p['n']; pads.setdefault(k,tuple(p['c'])); nets[k]=p['net']
T,V,LEN=ss.run(ss.Pads(pads),nets)
json.dump(LEN,open(H+'/ss_lengths.json','w'),indent=1)
CL=.13
from collections import defaultdict
GR={'F.Cu':defaultdict(list),'B.Cu':defaultdict(list)}
class OB(list):
    def __init__(s,l): s.l=l
    def append(s,it):
        list.append(s,it); b=it[0].bounds
        for i in range(int(b[0]//2),int(b[2]//2)+1):
            for j in range(int(b[1]//2),int(b[3]//2)+1): GR[s.l][i,j].append((b,it))
def near(l,x1,y1,x2,y2):
    seen=set()
    for i in range(int(x1//2),int(x2//2)+1):
        for j in range(int(y1//2),int(y2//2)+1):
            for b,it in GR[l].get((i,j),()):
                if id(it) not in seen and b[0]<=x2 and b[2]>=x1 and b[1]<=y2 and b[3]>=y1: seen.add(id(it)); yield it
ob={'F.Cu':OB('F.Cu'),'B.Cu':OB('B.Cu')}; holes=[]
for p in d['pads']:
    g=Polygon(p['p']); ob[p['l']].append((g,p['net'],'pad',p['r']+'.'+p['n']))
    if p['t']: holes.append((g,p['net']))
for x,y,w,h in d['npth']:
    a=max(w,h)/2+.08; g=Point(x,y).buffer(a); ob['F.Cu'].append((g,'','npth','')); ob['B.Cu'].append((g,'','npth',''))
def addt(t): ob[t[5]].append((LineString([t[0:2],t[2:4]]).buffer(t[4]/2),t[6],'trk',''))
def addv(v):
    g=Point(v[0],v[1]).buffer(v[2]/2)
    for l in ob: ob[l].append((g,v[4],'via',''))
for t in T: addt(t)
for v in V: addv(v)
ZP=[(n,l,pr,Polygon(p).buffer(0)) for n,l,pr,p in power.Z]
IS={}
for n,l,pr,g in ZP:
    if l=='In2.Cu' and n!='GND': IS.setdefault(n,[]).append(g.buffer(-.32))
soft=[(g,n,l) for n,l,pr,g in ZP if l in('F.Cu','B.Cu') and pr>0]
KO=[box(x-3.75,0,x+3.75,6.82) for x in(14.5,41.0)]+[box(51.2-3.75,80-6.82,51.2+3.75,80)]
def ok_via(x,y,net,dia,cl=CL,skip=None):
    g=Point(x,y).buffer(dia/2)
    if not(.5<x<99.5 and .5<y<79.5): return False
    r=dia/2+.35
    for l in ob:
        for o,n,k,nm in near(l,x-r,y-r,x+r,y+r):
            dd=o.distance(g)
            if k in('via',) :
                if n==net and dd<.06: return False
                if n!=net and dd<cl: return False
            elif k=='npth':
                if dd<.2: return False
            elif n!=net and dd<cl: return False
            elif n==net and k=='pad' and l=='F.Cu' and dd<.05 and skip!='ep': return False
    return True
def ok_trk(a,b,w,net,l='F.Cu',cl=CL):
    g=LineString([a,b]).buffer(w/2)
    bb=g.bounds
    for o,n,k,nm in near(l,bb[0]-.3,bb[1]-.3,bb[2]+.3,bb[3]+.3):
        if n!=net and o.distance(g)<(cl if k!='npth' else .2): return False
    return True
drop=[]; pv=[]
for n,l,w,pts in power.TR:
    for a,b in zip(pts,pts[1:]): t=(*a,*b,w,l,n); T.append(t); addt(t)
for n,x,y,dd,h in power.PV:
    if ok_via(x,y,n,dd,skip='ep'): v=(x,y,dd,h,n); V.append(v); addv(v); pv.append(v)
    else: drop.append((n,x,y))
rects={r:c for r,c in json.load(open(H+'/placed.json')).items()}
for r,pts in power.EP.items():
    cx,cy=rects[r][:2]
    for x,y in pts:
        dd,h=(.5,.3) if r not in('U605','U705','U31','D600','D700','U604','U704') else (.45,.2)
        if ok_via(cx+x,cy+y,'GND',dd,skip='ep'): v=(round(cx+x,3),round(cy+y,3),dd,h,'GND'); V.append(v); addv(v)
        else: drop.append((r,x,y))
print('dropped power vias',drop)
v=(68.15,45.1,.45,.2,'GND'); V.append(v); addv(v)
v=(59.99,44.355,.45,.2,'/CARD/RD_1V2'); V.append(v); addv(v); t=(59.99,44.355,60.66,44.355,.2,'F.Cu','/CARD/RD_1V2'); T.append(t); addt(t)
# ---- automatic drops
PN={'GND','+24V','+5V','+3V3','+1V2'}
def inside(net,x,y):
    return any(n==net and l=='F.Cu' and g.contains(Point(x,y)) for n,l,pr,g in ZP if pr>0)
todo=[]
for p in d['pads']:
    if p['r'] in('U1','U50','U31','U51','U52','U601','U701','U604','U704','U605','U705'): continue   # left to the maze router
    if p['net'] in PN and p['l']=='F.Cu' and not p['t'] and p['n']:
        a=Polygon(p['p']); 
        if a.area>4.5 and p['r'][0] in 'UD': continue     # exposed pads
        if inside(p['net'],*p['c']) and not(p['net']=='GND'): continue
        todo.append((-1 if p['net']=='+3V3' and p['r'] in('U10','U20') else 0 if p['r'][0]=='U' else 1,a.area,p,a))
todo.sort(key=lambda t:(t[0],t[1])); miss=[]
for _,_,p,a in todo:
    net=p['net']; c=p['c']
    # already tied by a via on own copper touching the pad
    if any(k=='via' and n==net and o.distance(a)<.02 for o,n,k,nm in ob['F.Cu']): continue
    x1,y1,x2,y2=a.bounds; w=min(.4,min(x2-x1,y2-y1)); w=max(.2,round(w,2)) if p['r'][0]=='U' else .4
    best=None
    for dia,hh in((.5,.3),(.45,.2)):
        for i in range(1,45):
            R=.25+i*.05
            for j in range(24):
                an=2*math.pi*j/24; x=round(c[0]+(R+(x2-x1)/2*abs(math.cos(an)))*math.cos(an),2); y=round(c[1]+(R+(y2-y1)/2*abs(math.sin(an)))*math.sin(an),2)
                if net!='GND' and not(net=='+3V3' and p['r'] in('U10','U20') and p['n'] in('16','31','44','55')) and not any(g.contains(Point(x,y)) for g in IS.get(net,[])): continue
                cost=math.dist((x,y),c)+(0 if abs(math.sin(2*an))<.01 else .15)
                if any(g.contains(Point(x,y)) and n!=net for g,n,l in soft): cost+=1.5
                if any(k.intersects(Point(x,y).buffer(dia/2)) for k in KO): continue
                if best and cost>=best[0]: continue
                if not ok_via(x,y,net,dia): continue
                if not ok_trk(c,(x,y),w,net):
                    if w>.2 and ok_trk(c,(x,y),.2,net): best=(cost+.05,x,y,dia,hh,.2)
                    continue
                best=(cost,x,y,dia,hh,w)
            if best and best[0]<R: break
        if best and best[0]<1.4: break
    if not best: miss.append(p['r']+'.'+p['n']+':'+net); continue
    v=(best[1],best[2],best[3],best[4],net); V.append(v); addv(v); t=(c[0],c[1],best[1],best[2],best[5],'F.Cu',net); T.append(t); addt(t)
print('no via found for',miss)
json.dump(dict(tracks=T,vias=V,zones=power.Z),open(H+'/routes.json','w'))
