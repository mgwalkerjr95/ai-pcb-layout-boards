from engine import *
import shapely as sh
load(['mcu','rails','usb','hubs','pd'])
boxes={}
for p in parts.values():
    import fpmod
    a=readfp(p);fpmod.courtyard(a)
    pts=[xy(p,*v[1:3]) for b in a if type(b)==list and str(get(b,'layer',['',''])[1]).endswith('CrtYd') for v in b if type(v)==list and str(v[0]) in ('start','end')]
    if not pts:continue
    box=sh.MultiPoint(pts).envelope
    for k,b in boxes.items():
        inter=box.intersection(b)
        if inter.area>1e-5 and parts[k].side==p.side:
            a1,b1,a2,b2=inter.bounds;print(k,p.ref,round(a2-a1,3),round(b2-b1,3),b.bounds,box.bounds)
    boxes[p.ref]=box
