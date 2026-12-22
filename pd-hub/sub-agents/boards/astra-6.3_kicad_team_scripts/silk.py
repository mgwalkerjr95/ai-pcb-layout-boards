from engine import *
def legend():
    out=[]
    def label(x,y,s,h=1,r=0,side='F',stroke=.16):
        out.append(f'(gr_text "{s}" (at {x} {y} {r}) (layer "{side}.SilkS") (effects (font (size {h} {h}) (thickness {stroke})) {"(justify mirror)" if side=="B" else ""}))\n')
    def line(x,y,u,v,w=.16):
        out.append(f'(gr_line (start {x} {y}) (end {u} {v}) (stroke (width {w}) (type solid)) (layer "F.SilkS"))\n')
    def dot(x,y,r=.22,side='F'):
        out.append(f'(gr_circle (center {x} {y}) (end {rnd(x+r)} {y}) (stroke (width 0.15) (type solid)) (fill yes) (layer "{side}.SilkS"))\n')
    # identity panel
    label(38.5,47.5,'ORBIT',2.3,stroke=.4)
    label(38.5,51,'USB  5G    /    105 W',1)
    line(29,53,48,53,.22)
    label(38.5,55,'PD HUB     REV A0',1)
    label(77,3.2,'SD   /   UHS-I',1.3,stroke=.23)
    line(69.5,5,89.7,5);line(89.7,5,88,3.3);line(89.7,5,88,6.7)
    label(8.2,4.5,'24V',1,90)
    label(25,1.8,'24 V  6 A',1,0,'B')
    label(25,4.1,'TIP +',1,0,'B')
    label(35.1,4.5,'HOST',1,90)
    label(32.9,5.6,'DATA ONLY',1,90)
    label(53.6,7,'P  F')
    label(59,6,'SWD',1,0)
    dot(61.45,1.22)
    for x,y,a in [(26.5,78,'C1'),(73.5,78,'C2'),(30,70.8,'A1'),(70,70.8,'A2')]:label(x,y,a,1.2,stroke=.2)
    label(50,75,'5V 1.5A',1)
    label(50,77.3,'CDP',1)
    for x in (26.5,73.5):
        label(x,73,'45 W',1)
        label(x,75.4,'PD',1)
    label(50,7,'HOST    /    DATA',1,0,'B') if False else None
    label(50,78,'DUAL  CDP',1,0,'B')
    label(50,74.9,'ORBIT',1.2,0,'B',.23)
    label(50,72,'JLC04161H-7628',1,0,'B')
    for ref in ['U200','U250','U300','U400','U500','U510','U600','U601','U700','U701','U800','U100','U101']:
        p=parts[ref]
        b=next(b for b in pads if b.p is p and b.num=='1')
        x,y=b.x,b.y
        dx,dy=x-p.x,y-p.y
        if abs(dx)>abs(dy):x+=math.copysign(b.w/2+.48,dx)
        else:y+=math.copysign(b.h/2+.48,dy)
        if not any(t.z!=1 and math.hypot(max(abs(t.x-x)-t.w/2,0),max(abs(t.y-y)-t.h/2,0))<.47 for t in pads):dot(rnd(x),rnd(y),.19)
    return ''.join(out)
