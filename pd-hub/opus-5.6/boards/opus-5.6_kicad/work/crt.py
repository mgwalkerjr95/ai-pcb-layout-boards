import json,os
from shapely.geometry import Polygon,Point,box
d=json.load(open(os.environ['TMPDIR']+'/b.json')); P=[(r,Polygon(p)) for r,ps in d['crt'].items() for p in ps]
import itertools
ok=True
for (a,p),(b,q) in itertools.combinations(P,2):
    if a!=b and p.intersects(q):
        A=p.intersection(q).area
        if A>.01: print(a,b,'overlap %.2f'%A,[round(v,2) for v in p.intersection(q).bounds])
for r,p in P:
    if not box(0,0,100,80).contains(p) and r[0]!='J' and r[0]!='H': print(r,'outside',p.bounds)
