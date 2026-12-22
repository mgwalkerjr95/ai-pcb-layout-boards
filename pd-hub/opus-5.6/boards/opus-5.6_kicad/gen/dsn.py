import sys,os; H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,H)
import pcbnew
b=pcbnew.LoadBoard(H+'/../hub/usb_pd_hub.kicad_pcb')
# cover the power pours with fixed copper so the router treats them as solid
from mkboard import mm,V
COV=[]
def thin(r,e=40000):
    # drop points that move the outline by less than 0.04 mm
    ch=True
    while ch and len(r)>4:
        ch=False; i=0
        while i<len(r) and len(r)>4:
            a,p,q=r[i-1],r[i],r[(i+1)%len(r)]; L=((q[0]-a[0])**2+(q[1]-a[1])**2)**.5
            d=abs((q[0]-a[0])*(a[1]-p[1])-(a[0]-p[0])*(q[1]-a[1]))/L if L else 0
            if d<e and L<1.5e6 or d<2000: r.pop(i); ch=True; i+=1
            else: i+=1
        e*=.5
    return r
def cover(z,ly):
    ps=pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(ly)); n=0
    ps.Deflate(mm(.2),pcbnew.CORNER_STRATEGY_ALLOW_ACUTE_CORNERS,5000)
    def seg(x1,y1,x2,y2,w):
        t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(int(x1),int(y1))); t.SetEnd(pcbnew.VECTOR2I(int(x2),int(y2))); t.SetWidth(mm(w)); t.SetLayer(ly); t.SetNet(z.GetNet()); t.SetLocked(True); b.Add(t); COV.append([round(v/1e6,2) for v in(int(x1),int(y1),int(x2),int(y2))])
    for i in range(ps.OutlineCount()):
        rings=[ps.Outline(i)]+[ps.Hole(i,k) for k in range(ps.HoleCount(i))]; R=[[(r.CPoint(j).x,r.CPoint(j).y) for j in range(r.PointCount())] for r in rings]
        for r in R:
            r=thin(r)
            for p,q in zip(r,r[1:]+r[:1]): seg(*p,*q,.38); n+=1
    ps.Deflate(mm(.45),pcbnew.CORNER_STRATEGY_ALLOW_ACUTE_CORNERS,20000)
    for i in range(ps.OutlineCount()):
        rings=[ps.Outline(i)]+[ps.Hole(i,k) for k in range(ps.HoleCount(i))]; R=[[(r.CPoint(j).x,r.CPoint(j).y) for j in range(r.PointCount())] for r in rings]
        ys=[p[1] for p in R[0]]; y=min(ys)+mm(.02)
        while y<max(ys):
            xs=sorted(p[0]+(y-p[1])*(q[0]-p[0])/(q[1]-p[1]) for r in R for p,q in zip(r,r[1:]+r[:1]) if (p[1]<=y)!=(q[1]<=y))
            for a,c in zip(xs[::2],xs[1::2]):
                if c-a>mm(.05): seg(a,y,c,y,.9); n+=1
            y+=mm(.85)
    return n
tot=0
for z in list(b.Zones()):
    if z.GetIsRuleArea() or z.GetAssignedPriority()==0 or z.GetLayerName()not in('F.Cu','B.Cu'): continue
    tot+=cover(z,z.GetLayer())
print('cover segments',tot)
import json; json.dump(COV,open(os.environ['TMPDIR']+'/cover.json','w'))
for z in list(b.Zones()):
    if z.GetIsRuleArea(): continue
    if z.GetAssignedPriority()>0 and z.GetLayerName() in('F.Cu','B.Cu'): b.Remove(z); continue
    if z.GetNetname()=='GND' and z.GetLayerName() in('F.Cu','B.Cu') : b.Remove(z)
r=(pcbnew.ExportSpecctraDSN(b,os.environ['TMPDIR']+'/r.dsn'))
t=open(os.environ['TMPDIR']+'/r.dsn').read()
for l in('In1.Cu','In2.Cu'): t=t.replace('(layer %s\n      (type signal)'%l,'(layer %s\n      (type power)'%l)
open(os.environ['TMPDIR']+'/r.dsn','w').write(t); print(r,t.count('(type power)'))
