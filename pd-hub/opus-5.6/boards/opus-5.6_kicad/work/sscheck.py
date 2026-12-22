import json,os,re,collections,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open(os.environ['TMPDIR']+'/b.json'))
G={l:unary_union([Polygon(z['p'],z['h']).buffer(0) for z in d['zones'] if z['l']==l and z['net']=='GND']) for l in('In1.Cu','In2.Cu')}
ss=collections.defaultdict(list)
for t in d['tracks']:
    if abs(t[4]-.2)<1e-3 and re.search(r'(TX|RX|LINK_(UP|DN)|TXP|TXN|TXD|RXD)',t[6]) and not re.search(r'_D_',t[6]): ss[t[6]].append(t)
print(len(ss),'5G nets')
tot=0;bad=0
for n,L in sorted(ss.items()):
    for ly,ref in(('F.Cu','In1.Cu'),('B.Cu','In2.Cu')):
        S=[LineString([t[:2],t[2:4]]) for t in L if t[5]==ly and t[:2]!=t[2:4]]
        if not S: continue
        u=unary_union([s.buffer(.1) for s in S]); m=u.difference(G[ref]); ln=sum(s.length for s in S); tot+=ln
        vias=[Point(v[0],v[1]) for v in d['vias'] if v[4]==n]
        m=m.difference(unary_union([v.buffer(.6) for v in vias])) if vias else m
        if m.area>.002: bad+=1; print(n,ly,'length %.2f'%ln,'area without plane %.3f mm2 of %.2f'%(m.area,u.area),[round(v,2) for v in m.bounds])
print('total trace mm',round(tot,1),'flagged',bad)
# clearance of foreign copper to 5G pairs away from pads
from shapely.strtree import STRtree
oth=[(LineString([t[:2],t[2:4]]).buffer(t[4]/2),t[6]) for t in d['tracks'] if t[5]=='F.Cu' and t[6] not in ss and t[6]!='GND' and t[:2]!=t[2:4]]; T=STRtree([o for o,_ in oth]); near=collections.Counter()
for n,L in ss.items():
    for t in L:
        if t[5]!='F.Cu' or t[:2]==t[2:4]: continue
        s=LineString([t[:2],t[2:4]]).buffer(.1+.25)
        for j in T.query(s,predicate='intersects'): near[(n,oth[j][1])]+=oth[j][0].intersection(s).length/2
print('foreign tracks closer than 0.25 mm:',[(k,round(v,1)) for k,v in near.items() if v>1.0])
