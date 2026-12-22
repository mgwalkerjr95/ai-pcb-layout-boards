from finish import *
load(['usb','mcu','rails','pd','hubs'])
v,s=json.load(open('paths.json'))
for b in pads:
    if b.drill:
        p=padgeom(b)
        ann=(min(b.w,b.h)-b.drill)/2 if b.shape=='circle' else 0.
        for n,x,y in v:
            d=p.distance(sh.Point(x,y))-.1+ann
            if d<.45:print('via to drill or slot',n,x,y,b.key,d)
for i,b in enumerate(pads):
    if b.z==2:continue
    g=padgeom(b)
    for t in pads[:i]:
        if t.z!=b.z or b.net and t.net==b.net:continue
        if max(abs(b.x-t.x)-(b.w+t.w)/2,abs(b.y-t.y)-(b.h+t.h)/2)>.15:continue
        d=g.distance(padgeom(t))
        if d<.14999:print('SMD gap',b.key,t.key,round(d,4))
print('min width',min(t[-1] for t in s),'min via spacing',min(math.hypot(x-a,y-b) for i,(n,x,y) in enumerate(v) for k,a,b in v[:i]))
