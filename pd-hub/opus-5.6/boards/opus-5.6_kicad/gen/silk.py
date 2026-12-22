"""Silkscreen: port and LED labels, then every reference that fits; the rest stay on F.Fab only."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import pcbnew
from mkboard import mm,V
G=20 # cells/mm
W,Ht=100*G,80*G
def run(b):
    occ=[bytearray(W) for _ in range(Ht)]
    def fill(x1,y1,x2,y2):
        a,c=max(0,int(x1*G)),min(W,int(x2*G)+1); 
        if c<=a: return
        for y in range(max(0,int(y1*G)),min(Ht,int(y2*G)+1)): occ[y][a:c]=b'\1'*(c-a)
    def free(x1,y1,x2,y2):
        if x1<.15 or y1<.15 or x2>99.85 or y2>79.85: return False
        a,c=int(x1*G),int(x2*G)+1
        return all(not any(occ[y][a:c]) for y in range(int(y1*G),int(y2*G)+1))
    def box(o,m=0): q=o.GetBoundingBox(); return q.GetLeft()/1e6-m,q.GetTop()/1e6-m,q.GetRight()/1e6+m,q.GetBottom()/1e6+m
    for d in list(b.GetDrawings()):
        if d.GetLayer()==pcbnew.F_SilkS and d.GetClass()=='PCB_TEXT': b.Remove(d)
    fps=[f for f in b.GetFootprints()]; GI={f.GetReference():[g for g in f.GraphicalItems()] for f in fps}
    pads=[]
    for f in fps:
        for p in f.Pads():
            if p.IsOnLayer(pcbnew.F_Cu) or p.GetDrillSize().x: fill(*box(p,.16)); pads.append(box(p,.1))
    # drop outline strokes that run off the board or over another part's pads
    n=0
    for f in fps:
        for g in GI[f.GetReference()]:
            if g.GetLayer()!=pcbnew.F_SilkS or g.GetClass() not in('PCB_SHAPE','FP_SHAPE','MGRAPHIC'): continue
            q=box(g)
            off=q[0]<.2 or q[1]<.2 or q[2]>99.8 or q[3]>79.8
            own={box(p,.1) for p in f.Pads()}; PO=[p for p in pads if p not in own]
            hit=g.GetShape()==pcbnew.SHAPE_T_SEGMENT and any(q[0]<p[2] and q[2]>p[0] and q[1]<p[3] and q[3]>p[1] for p in PO)
            if hit and not off:   # trim: keep the longest clear run of an axis-aligned stroke
                s,e=g.GetStart(),g.GetEnd(); hor=abs(s.y-e.y)<1000; ver=abs(s.x-e.x)<1000
                if hor or ver:
                    w=g.GetWidth()/2e6; k=0 if hor else 1; lo,hi=sorted(((s.x if hor else s.y)/1e6,(e.x if hor else e.y)/1e6)); cuts=sorted((p[k]-w,p[k+2]+w) for p in PO if q[1-k]<p[3-k] and q[3-k]>p[1-k] and p[k]<hi+w and p[k+2]>lo-w)
                    best=None; cur=lo
                    for a,c in cuts+[(hi,hi)]:
                        if a>cur and (best is None or min(a,hi)-cur>best[1]-best[0]): best=(cur,min(a,hi))
                        cur=max(cur,c)
                    if best and best[1]-best[0]>.2:
                        o=(s.y if hor else s.x)/1e6
                        g.SetStart(V(best[0],o) if hor else V(o,best[0])); g.SetEnd(V(best[1],o) if hor else V(o,best[1])); hit=False
            if off or hit: g.SetLayer(pcbnew.F_Fab); n+=1; continue   # moved to the assembly drawing
            if g.GetShape()==pcbnew.SHAPE_T_SEGMENT:
                s,e=g.GetStart(),g.GetEnd(); w=g.GetWidth()/2e6+.1; L=int(max(abs(s.x-e.x),abs(s.y-e.y))/5e4)+1
                for i in range(L+1):
                    x=(s.x+(e.x-s.x)*i/L)/1e6; y=(s.y+(e.y-s.y)*i/L)/1e6; fill(x-w,y-w,x+w,y+w)
            else: fill(*box(g,.1))
    # component bodies hide the silkscreen once parts are fitted
    BODY={}
    for f in fps:
        r=f.GetReference(); q=[box(g) for g in GI[r] if g.GetLayer()==pcbnew.F_Fab and g.GetClass()!='PCB_TEXT']
        if q: BODY[r]=(min(a[0] for a in q),min(a[1] for a in q),max(a[2] for a in q),max(a[3] for a in q))
        if r[0]=='H': x,y=f.GetPosition().x/1e6,f.GetPosition().y/1e6; fill(x-3.2,y-3.2,x+3.2,y+3.2)
    for r,q in BODY.items():
        if r[0]!='L' or 1: fill(*q)
    def text(s,x,y,h=1.0,th=.15,rot=0,just=0):
        t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(pcbnew.F_SilkS); t.SetTextSize(pcbnew.VECTOR2I(mm(h),mm(h))); t.SetTextThickness(mm(th)); t.SetPosition(V(x,y)); t.SetTextAngleDegrees(rot); b.Add(t); return t
    miss=[]
    def near(s,x,y,h=1.0,th=.15,rot=0,R=3,wf=1,fix=0):
        t=text(s,x,y,h,th,rot); t.SetTextSize(pcbnew.VECTOR2I(mm(h*wf),mm(h))); q=box(t); w,hh=(q[2]-q[0])/2,(q[3]-q[1])/2; ox=oy=0
        if rot: w=h/2+th/2
        else: hh=h/2+th/2
        if fix: fill(x-w-.1,y-hh-.1,x+w+.1,y+hh+.1); return 0,0   # checked by hand
        c=sorted(((dx*dx+dy*dy,dx,dy) for dx in[i*.05 for i in range(-R*20,R*20+1)] for dy in[i*.05 for i in range(-R*20,R*20+1)] if dx*dx+dy*dy<=R*R))
        for _,dx,dy in c:
            if free(x+dx-w,y+dy-hh,x+dx+w,y+dy+hh):
                t.SetPosition(V(x+dx-ox,y+dy-oy)); fill(x+dx-w-.1,y+dy-hh-.1,x+dx+w+.1,y+dy+hh+.1); return round(dx,1),round(dy,1)
        t.SetLayer(pcbnew.F_Fab); miss.append(s); return None
    import labels
    for s,x,y,h,just in labels.B:
        t=text(s,x,y,h,h*.15); t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True)
    for a in labels.L: r=near(*a[:3],**(a[3] if len(a)>3 else {})); print('label',a[0],r)
    for t in list(b.GetTracks()):
        if t.GetClass()=='PCB_VIA':     # tented, but keep text off the holes
            x,y=t.GetPosition().x/1e6,t.GetPosition().y/1e6; r=t.GetDrill()/2e6+.05; fill(x-r,y-r,x+r,y+r)
    pr=lambda f:({'U':0,'J':0,'D':1,'Q':1,'L':1,'F':1,'Y':1,'X':1}.get(f.GetReference()[0],2),-f.GetArea(0) if 0 else 0)
    hid=[]; vis=0
    for f in sorted(fps,key=pr):
        r=f.Reference(); 
        if f.GetReference()[0]=='H': continue
        r.SetTextSize(pcbnew.VECTOR2I(mm(1.0),mm(1.0))); r.SetTextThickness(mm(.15)); r.SetVisible(True); r.SetKeepUpright(True); r.SetLayer(pcbnew.F_SilkS)
        c=f.GetCourtyard(pcbnew.F_CrtYd).BBox(); X1,Y1,X2,Y2=c.GetLeft()/1e6,c.GetTop()/1e6,c.GetRight()/1e6,c.GetBottom()/1e6; ok=False
        for rot in(0,90):
            r.SetTextAngleDegrees(rot); r.SetPosition(V(50,40)); q=box(r); w,hh=(q[2]-q[0])/2,(q[3]-q[1])/2; ox=oy=0
            if rot: w=.62
            else: hh=.62
           
            cx,cy=(X1+X2)/2,(Y1+Y2)/2; C=[]
            for i in range(-12,13):
                for e in(-.05,.15,.35):
                    for s in(-1,1): C+= [(abs(i)*.1+e,cx+i*.1*max(1,(X2-X1)/2.4),(Y1 if s<0 else Y2)+s*(hh+e)),(abs(i)*.1+e+.02,(X1 if s<0 else X2)+s*(w+e),cy+i*.1*max(1,(Y2-Y1)/2.4))]
            for _,x,y in sorted(C):
                if free(x-w,y-hh,x+w,y+hh): r.SetPosition(V(x-ox,y-oy)); fill(x-w-.08,y-hh-.08,x+w+.08,y+hh+.08); ok=True; break
            if ok: break
        if ok: vis+=1
        else: r.SetVisible(False); hid.append(f.GetReference())
    print('strokes removed',n,'refs shown',vis,'refs not on silk',len(hid)); print('labels missing',miss)
    return hid
if __name__=='__main__':
    fn=H+'/../hub/usb_pd_hub.kicad_pcb'; b=pcbnew.LoadBoard(fn); h=run(b); import json; json.dump(h,open(H+'/hidden_refs.json','w')); pcbnew.SaveBoard(fn,b,True)
