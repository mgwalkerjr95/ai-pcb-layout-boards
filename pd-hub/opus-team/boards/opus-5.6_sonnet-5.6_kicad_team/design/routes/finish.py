"""Last step: silkscreen labels, automatic reference placement (1.0 mm text, 0.15 mm line; hidden where there is no room), GND stitching vias."""
import pcbnew,math
from build_board import V,mm,OX,OY,W,H,text
FS,BS=pcbnew.F_SilkS,pcbnew.B_SilkS
LABELS=[ # text,x,y,height,rot,bold,search radius: a label moves to the nearest free spot inside the radius
 ("ON",26.7,1.6,1.0,0,0,1),("FLT",26.9,3.8,1.0,0,0,1),("HOST",71.8,1.4,1.0,0,0,2),
 ("C1",5.4,79.1,1.0,0,0,1),("PD",11.2,77.4,1.0,0,0,1.5),("C2",28.2,79.1,1.0,0,0,1),("PD",34.1,77.4,1.0,0,0,1.5),
 ("A1",51.2,78.9,1.0,0,0,2),("A2",88.9,77.8,1.0,90,0,1),
 ("24V 6A",3.9,9.3,1.1,0,1,1),("DC IN",3.9,11.1,1.1,0,1,1),("CTR +",3.9,12.9,1.1,0,1,1),
 ("< COMPUTER",76.6,5.6,1.1,0,1,4),
 ("USB-C 1 PD 45W",18.0,57.0,1.2,0,1,6),("USB-C 2 PD 45W",40.9,57.0,1.2,0,1,6),
 ("USB-A 1",62.0,56.6,1.2,0,1,6),("USB-A 2",81.0,56.6,1.2,0,1,6),
 ("SD CARD",85.5,35.0,1.5,90,1,12),("SWD",71.6,8.9,1.0,0,1,3),
 ("TX",92.9,12.2,1.0,0,0,2.5),("GND",92.7,15.4,1.0,0,0,2.5)]
BACK=[("USB-C PD HUB  REV A",40,37.8,1.8,0,1),("24 V DC 6 A IN, CENTER +",40,40.6,1.1,0,0),("COMPUTER PORT: DATA ONLY",40,42.6,1.1,0,0),
 ("USB-C 1, 2: 5/9/15 V 3 A, 20 V 2.25 A",38,44.6,1.1,0,0),("USB-A 1, 2: 5 V 1.5 A CDP",40,46.6,1.1,0,0),
 ("24 V DC",13.6,17,1.2,0,1),("COMPUTER",60,14,1.2,0,1),("USB-C 1",18,66,1.2,0,1),("USB-C 2",40.9,66,1.2,0,1),("USB-A 1",62,61,1.2,0,1),("USB-A 2",81,61,1.2,0,1),("SD CARD",84,35,1.5,90,1)]
HIDE=tuple(f"D20{i}" for i in range(1,10))+("J101",)
def box(it):
    b=it.GetBoundingBox(); return (b.GetLeft()/1e6-OX,b.GetTop()/1e6-OY,b.GetRight()/1e6-OX,b.GetBottom()/1e6-OY)
def hit(a,b,g=0.0): return a[0]<b[2]+g and a[2]>b[0]-g and a[1]<b[3]+g and a[3]>b[1]-g
class Grid:
    def __init__(s): s.d={}
    def add(s,b,tag=None):
        for i in range(int(b[0]//3),int(b[2]//3)+1):
            for j in range(int(b[1]//3),int(b[3]//3)+1): s.d.setdefault((i,j),[]).append((b,tag))
    def free(s,b,g):
        for i in range(int((b[0]-1)//3),int((b[2]+1)//3)+1):
            for j in range(int((b[1]-1)//3),int((b[3]+1)//3)+1):
                for o,t in s.d.get((i,j),()):
                    if hit(b,o,g): return False
        return True
def silk(c,labels=(),back=(),skip=(),hide=()):
    b=c.b; G=Grid()
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(pcbnew.F_Mask) or p.GetDrillSizeX()>0: G.add(box(p))
        for g in f.GraphicalItems():
            if g.GetLayer()==FS:
                if g.GetClass()=="PCB_SHAPE" and g.GetShape()==pcbnew.SHAPE_T_SEGMENT:
                    s,e=g.GetStart(),g.GetEnd(); n=max(1,int(math.hypot(s.x-e.x,s.y-e.y)/5e5))
                    for k in range(n+1): x=(s.x+(e.x-s.x)*k/n)/1e6-OX; y=(s.y+(e.y-s.y)*k/n)/1e6-OY; G.add((x-.1,y-.1,x+.1,y+.1))
                elif g.GetClass()=="PCB_SHAPE" and g.GetShape() in (pcbnew.SHAPE_T_RECT,) and not g.IsSolidFill():
                    q=box(g); w=.1; G.add((q[0],q[1],q[2],q[1]+w)); G.add((q[0],q[3]-w,q[2],q[3])); G.add((q[0],q[1],q[0]+w,q[3])); G.add((q[2]-w,q[1],q[2],q[3]))
                elif g.GetClass()=="PCB_SHAPE" and g.GetShape()==pcbnew.SHAPE_T_ARC:
                    ce=g.GetCenter(); st=g.GetStart(); a0=math.atan2(st.y-ce.y,st.x-ce.x); an=math.radians(g.GetArcAngle().AsDegrees()); r=g.GetRadius()
                    for k in range(41): x=(ce.x+r*math.cos(a0+an*k/40))/1e6-OX; y=(ce.y+r*math.sin(a0+an*k/40))/1e6-OY; G.add((x-.1,y-.1,x+.1,y+.1))
                else: G.add(box(g))
    VG=Grid() # vias are tented: text stays off them where it can, and may cross them where it must
    for t in b.GetTracks():
        if t.GetClass()=="PCB_VIA": q=t.GetPosition(); r=t.GetDrillValue()/2e6+0.05; x,y=q.x/1e6-OX,q.y/1e6-OY; VG.add((x-r,y-r,x+r,y+r))
    for (t,x,y,h,rot,bold,R) in labels:
        q=text(b,t,x,y,h,FS,rot,bold); bb=box(q); cx,cy=(bb[0]+bb[2])/2,(bb[1]+bb[3])/2; hw,hh=(bb[2]-bb[0])/2,(bb[3]-bb[1])/2
        spots=sorted((math.hypot(i,j)*.2,i*.2,j*.2) for i in range(-int(R*5),int(R*5)+1) for j in range(-int(R*5),int(R*5)+1) if math.hypot(i,j)*.2<=R)
        for near,(d,dx,dy) in [(0,q_) for q_ in spots if q_[0]<=1.5]+[(1,q_) for q_ in spots]:
            k=(cx+dx-hw,cy+dy-hh,cx+dx+hw,cy+dy+hh)
            if k[0]>0.4 and k[1]>0.4 and k[2]<W-0.4 and k[3]<H-0.4 and G.free(k,0.12) and (near or VG.free(k,0)): break
        else: print("  no room for label",t); b.Remove(q); continue
        q.Move(pcbnew.VECTOR2I(mm(dx),mm(dy))); G.add(k)
        if d>1.5: print(f"  label {t} moved {d:.1f} mm to ({x+dx:.1f},{y+dy:.1f})")
    for (t,x,y,h,rot,bold) in back: text(b,t,x,y,h,BS,rot,bold)
    shown=0; hid=[]
    order=sorted(b.GetFootprints(),key=lambda f:(f.GetReference()[0] not in "JUQLYF",-f.GetBoundingBox(False).GetWidth()*f.GetBoundingBox(False).GetHeight() if False else f.GetReference()))
    for f in order:
        r=f.GetReference(); t=f.Reference(); t.SetLayer(FS); t.SetTextSize(pcbnew.VECTOR2I(mm(1.0),mm(1.0))); t.SetTextThickness(mm(0.15)); t.SetVisible(True); t.SetKeepUpright(True)
        if r[0]=="H" or r in hide: t.SetVisible(False); continue
        cb=f.GetCourtyard(pcbnew.F_CrtYd).BBox(); x0,y0,x1,y1=cb.GetLeft()/1e6-OX,cb.GetTop()/1e6-OY,cb.GetRight()/1e6-OX,cb.GetBottom()/1e6-OY
        w=len(r)*0.98-0.1; h=1.05; cx,cy=(x0+x1)/2,(y0+y1)/2; cand=[]
        for rot,(tw,th) in ((0,(w,h)),(90,(h,w))):
            for g in (0.05,0.3,0.6):
                for s in (0,-.5,.5,-1,1):
                    cand+=[(g+abs(s)*.3+(rot>0)*.05,cx+s*tw/2,y0-g-th/2,rot),(g+abs(s)*.3+(rot>0)*.05,cx+s*tw/2,y1+g+th/2,rot),(g+abs(s)*.3+(rot>0)*.05,x0-g-tw/2,cy+s*th/2,rot),(g+abs(s)*.3+(rot>0)*.05,x1+g+tw/2,cy+s*th/2,rot)]
            if (x1-x0)>tw+1 and (y1-y0)>th+1: cand.append((-1,cx,cy,rot))
        ok=False
        for near,(_,x,y,rot) in [(0,q_) for q_ in sorted(cand)]+[(1,q_) for q_ in sorted(cand)]:
            tw,th=(w,h) if rot==0 else (h,w); bb=(x-tw/2,y-th/2,x+tw/2,y+th/2)
            if bb[0]<0.5 or bb[1]<0.5 or bb[2]>W-0.5 or bb[3]>H-0.5 or not G.free(bb,0.12) or not (near or VG.free(bb,0)): continue
            t.SetTextAngle(pcbnew.EDA_ANGLE(rot,pcbnew.DEGREES_T)); t.SetPosition(V(x,y)); G.add(bb); ok=True; break
        if ok: shown+=1
        else: t.SetVisible(False); hid.append(r)
    print("  refs shown",shown,"hidden",len(hid))
def stitch(c,pitch=2.5,ANCHOR=("J1001",)):
    """GND vias at the ground pads in ANCHOR, then on a grid wherever they fit into GND copper on both outer layers without touching anything (pitch 0: anchors only)"""
    b=c.b; obs=[]
    G=Grid()
    for f in b.GetFootprints():
        for p in f.Pads(): bb=box(p); G.add(bb)
    for t in b.GetTracks():
        if t.GetClass()=="PCB_VIA": G.add(box(t))
        else:
            s,e=t.GetStart(),t.GetEnd(); n=max(1,int(math.hypot(s.x-e.x,s.y-e.y)/4e5)); r=t.GetWidth()/2e6
            for k in range(n+1): x=(s.x+(e.x-s.x)*k/n)/1e6-OX; y=(s.y+(e.y-s.y)*k/n)/1e6-OY; G.add((x-r,y-r,x+r,y+r))
    na=0
    for f in b.GetFootprints(): # ground pads that the control tracks cut off from the pour: own via, short L1 track
        if f.GetReference() not in ANCHOR: continue
        for p in f.Pads():
            if p.GetNetname()!="GND" or p.GetDrillSizeX()>0: continue
            px,py=p.GetPosition().x/1e6-OX,p.GetPosition().y/1e6-OY; own=box(p); best=None
            for i in range(-50,51):
                for j in range(-50,51):
                    x,y=px+i*.05,py+j*.05; d=math.hypot(i,j)*.05
                    if d>2.5 or best and d>=best[0] or own[0]-.25<x<own[2]+.25 and own[1]-.25<y<own[3]+.25 or not(1<x<W-1 and 1<y<H-1): continue
                    if not G.free((x-.225,y-.225,x+.225,y+.225),0.14): continue
                    n=int(d/.1)+1
                    if all((own[0]-.28<=px+(x-px)*k/n<=own[2]+.28 and own[1]-.28<=py+(y-py)*k/n<=own[3]+.28) or G.free((px+(x-px)*k/n-.125,py+(y-py)*k/n-.125,px+(x-px)*k/n+.125,py+(y-py)*k/n+.125),0.14) for k in range(n+1)): best=(d,x,y)
            if best: _,x,y=best; c.track("GND",[(px,py),(x,y)],0.25,"F"); c.via("GND",x,y,0.45,0.2); G.add((x-.225,y-.225,x+.225,y+.225)); na+=1
            else: print("  no ground via spot for",f.GetReference(),p.GetNumber())
    print("  anchor vias",na)
    if not pitch: return
    zs=[z for z in b.Zones() if (z.GetIsRuleArea() and z.GetDoNotAllowVias()) or (not z.GetIsRuleArea() and z.GetNetname()!="GND")]
    n=0; y=1.2
    while y<H-1:
        x=1.2
        while x<W-1:
            q=V(x,y)
            if G.free((x-.3,y-.3,x+.3,y+.3),0.25) and not any(z.Outline().Collide(q,mm(0.55)) for z in zs):
                c.via("GND",x,y,0.6,0.3); G.add((x-.3,y-.3,x+.3,y+.3)); n+=1
            x+=pitch
        y+=pitch
    print("  stitching vias",n)
def route(c):
    stitch(c); silk(c,LABELS,BACK,hide=HIDE)
