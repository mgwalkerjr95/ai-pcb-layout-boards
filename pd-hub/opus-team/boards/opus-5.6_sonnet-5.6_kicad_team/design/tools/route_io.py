#!/usr/bin/env python3
"""KiCad python: route_io.py board.kicad_pcb [iters] -> runs work/router on every incomplete net, writes design/routes/auto.json (consumed by design/routes/auto.py)
   options: --skip net,net   --only net,net   --out file"""
import sys,os,json,subprocess,math,pcbnew,re
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); sys.path[:0]=[HERE]
from build_board import OX,OY,W,H
A=lambda n,d=None: sys.argv[sys.argv.index(n)+1] if n in sys.argv else d
xy=lambda p:(p.x/1e6-OX,p.y/1e6-OY)
PLANES=["GND","+5V","+3V3","+1V2","+24V"]; FC,BC,L3=pcbnew.F_Cu,pcbnew.B_Cu,pcbnew.In2_Cu
SM="--smooth" in sys.argv; WM="--warm" in sys.argv; AF=sorted(__import__("glob").glob(ROOT+"/design/routes/auto*.json")); AR=[r for f in AF for r in json.load(open(f))] if SM or WM else []; AN={r["net"] for r in AR}
def main():
    b=pcbnew.LoadBoard(sys.argv[1]); b.BuildConnectivity(); con=b.GetConnectivity(); it=sys.argv[2] if len(sys.argv)>2 and sys.argv[2].isdigit() else "40"
    skip=set((A("--skip","") or "").split(",")); only=set((A("--only","") or "").split(","))-{""}
    items={}
    for f in b.GetFootprints():
        for p in f.Pads(): items.setdefault(p.GetNetname(),[]).append(p)
    for t in b.GetTracks(): items.setdefault(t.GetNetname(),[]).append(t)
    zs=[z for z in b.Zones() if not z.GetIsRuleArea()]
    for z in zs: items.setdefault(z.GetNetname(),[]).append(z)
    pre=con.GetRatsnestForNet if False else None
    out=[f"{W} {H}"]; nets=[]; comps=[]
    def layers(i):
        if i.GetClass()=="PCB_VIA": return [0,1,2]
        return [k for k,l in enumerate((FC,BC,L3)) if i.IsOnLayer(l)]
    for n,L in items.items():
        if not n: continue
        pads=[i for i in L if i.GetClass()=="PAD"]
        if len(pads)<2 or n in skip or (only and n not in only): continue
        key=lambda i:i.m_Uuid.AsString(); D={key(i):i for i in L}; seen=set(); cs=[]
        for i in pads+[i for i in L if i.GetClass()!="PAD"]:
            if key(i) in seen: continue
            st=[i]; seen.add(key(i)); c=[]
            while st:
                q=st.pop(); c.append(q)
                for r in con.GetConnectedItems(q):
                    if r.GetNetname()==n and key(r) in D and key(r) not in seen: seen.add(key(r)); st.append(D[key(r)])
            if any(q.GetClass()=="PAD" for q in c): cs.append(c)
        if SM:
            if n in AN: nets.append(n); comps.append((1 if any(r["net"]==n and r.get("w",0)>0.2 for r in AR) else 0,-1,[(0,c) for c in cs]))
            continue
        if "--islands" in sys.argv and any(i.GetClass()=="ZONE" for i in L): # connectivity through real filled islands, not whole zone objects
            I=[i for i in L if i.GetClass()!="ZONE"]; ids={key(i):k for k,i in enumerate(I)}; U=list(range(len(I)))
            def fd(a):
                while U[a]!=a: U[a]=U[U[a]]; a=U[a]
                return a
            for k,i in enumerate(I):
                for r in con.GetConnectedItems(i):
                    if key(r) in ids: U[fd(k)]=fd(ids[key(r)])
            for z in L:
                if z.GetClass()!="ZONE": continue
                for l in z.GetLayerSet().Seq():
                    sp=z.GetFilledPolysList(l)
                    for o in range(sp.OutlineCount()):
                        q=pcbnew.SHAPE_POLY_SET(); q.AddOutline(sp.Outline(o)); first=None
                        for k,i in enumerate(I):
                            if i.GetClass()!="PCB_VIA" and not i.IsOnLayer(l): continue
                            P=[i.GetPosition()] if i.GetClass()!="PCB_TRACK" else [i.GetStart(),i.GetEnd()]
                            if any(q.Collide(x,150000) for x in P):
                                if first is None: first=k
                                U[fd(k)]=fd(first)
            D2={}
            for k,i in enumerate(I): D2.setdefault(fd(k),[]).append(i)
            cs=[c for c in D2.values() if any(q.GetClass()=="PAD" for q in c)]
            if len(cs)>1: print(n,"pieces:",[[q.GetParentFootprint().GetReference()+"."+q.GetNumber() for q in c if q.GetClass()=="PAD"][:6] for c in cs]); nets.append(n); comps.append((0 if "--thin" in sys.argv else 1,-1,[(0,c) for c in cs]))
            continue
        pl=PLANES.index(n) if n in PLANES else -1
        def isplane(c): return any(q.GetClass()=="ZONE" and any(q.IsOnLayer(l) for l in (pcbnew.In1_Cu,pcbnew.In2_Cu)) for q in c)
        if len(cs)<2: continue
        if pl>=0:
            if all(isplane(c) for c in cs): pl=-1 # separate pieces of the same pour: join them with a track
        elif len(cs)<2: continue
        nets.append(n); cl=1 if n in PLANES or re.match(r".*(VBUS|VPD|VCONN_SW|V5)",n) else 0
        comps.append((cl,pl,[(1 if pl>=0 and isplane(c) else 0,c) for c in cs]))
    idx={n:i+1 for i,n in enumerate(nets)}
    for n,(cl,pl,cs) in zip(nets,comps): out.append(f"NET {n} {cl} {pl}")
    nid=lambda n: idx.get(n,65535)
    fmt=lambda P:" ".join(f"{v:.4f}" for p in P for v in p)
    def cu(net,lay,r,P): out.append(f"CU {nid(net)} {lay} {r:.4f} {len(P)} {fmt(P)}")
    for f in b.GetFootprints():
        for p in f.Pads():
            n=p.GetNetname(); npth=p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH; ls=layers(p)
            if not npth:
                for k in ls:
                    sp=p.GetEffectivePolygon((FC,BC,L3)[k],pcbnew.ERROR_OUTSIDE)
                    for o in range(sp.OutlineCount()):
                        q=sp.Outline(o); cu(n if n else "?",k,0,[xy(q.CPoint(i)) for i in range(q.PointCount())])
            if p.GetDrillSizeX()>0:
                a=max(p.GetDrillSizeX(),p.GetDrillSizeY())/2e6; x,y=xy(p.GetPosition())
                if abs(p.GetDrillSizeX()-p.GetDrillSizeY())<1000: out.append(f"HOLE {65535 if npth else nid(n)} {a:.3f} {x:.4f} {y:.4f}")
                else:
                    s=p.GetEffectiveHoleShape(); q=s.GetSeg() if hasattr(s,'GetSeg') else None
                    if q:
                        for t in range(0,11): u=(q.A.x+(q.B.x-q.A.x)*t/10,q.A.y+(q.B.y-q.A.y)*t/10); out.append(f"HOLE {65535 if npth else nid(n)} {s.GetWidth()/2e6:.3f} {u[0]/1e6-OX:.4f} {u[1]/1e6-OY:.4f}")
                    else: out.append(f"HOLE {65535 if npth else nid(n)} {a:.3f} {x:.4f} {y:.4f}")
    for f in b.GetFootprints(): # no via in a soldered pad
        for p in f.Pads():
            if p.GetDrillSizeX()==0 and p.IsOnLayer(FC):
                q=p.GetBoundingBox(); g=.2; x1,y1,x2,y2=q.GetLeft()/1e6-OX-g,q.GetTop()/1e6-OY-g,q.GetRight()/1e6-OX+g,q.GetBottom()/1e6-OY+g; out.append(f"NOVIA 4 {x1:.3f} {y1:.3f} {x2:.3f} {y1:.3f} {x2:.3f} {y2:.3f} {x1:.3f} {y2:.3f}")
    for t in b.GetTracks():
        n=t.GetNetname()
        if t.GetClass()=="PCB_VIA":
            q=xy(t.GetPosition()); cu(n,9,t.GetWidth(FC)/2e6,[q]); out.append(f"HOLE {nid(n)} {t.GetDrillValue()/2e6:.3f} {q[0]:.4f} {q[1]:.4f}")
        elif t.GetLayer() in(FC,BC,L3):
            k=(FC,BC,L3).index(t.GetLayer()); s,e=xy(t.GetStart()),xy(t.GetEnd()); cu(n,k,t.GetWidth()/2e6,[s,e])
            if n[-2:] in("_P","_N"):
                L=math.dist(s,e) if hasattr(math,'dist') else math.hypot(s[0]-e[0],s[1]-e[1])
                if L>0.5:
                    ux,uy=(e[0]-s[0])/L,(e[1]-s[1])/L; r=0.6; P=[(s[0]-uy*r,s[1]+ux*r),(e[0]-uy*r,e[1]+ux*r),(e[0]+uy*r,e[1]-ux*r),(s[0]+uy*r,s[1]-ux*r)]; out.append(f"COST {k} 4 4 {fmt(P)}"); (out.append(f"NOTRACK 2 4 {fmt(P)}") if re.search("SS|TX|RX",n) else out.append(f"COST 2 6 4 {fmt(P)}")) if k==1 else None
    for z in b.Zones():
        if z.GetIsRuleArea():
            o=z.Outline().Outline(0); P=[xy(o.CPoint(i)) for i in range(o.PointCount())]
            for k,l in enumerate((FC,BC,L3)):
                if z.IsOnLayer(l) and z.GetDoNotAllowTracks(): out.append(f"NOTRACK {k} {len(P)} {fmt(P)}")
            if z.GetDoNotAllowVias(): out.append(f"NOVIA {len(P)} {fmt(P)}")
            continue
        n=z.GetNetname()
        for l in z.GetLayerSet().Seq():
            sp=z.GetFilledPolysList(l)
            for o in range(sp.OutlineCount()):
                q=sp.Outline(o); P=[xy(q.CPoint(i)) for i in range(q.PointCount())]
                if n in PLANES and l in(pcbnew.In1_Cu,pcbnew.In2_Cu) and (n!="GND" or l==pcbnew.In1_Cu):
                    s2=pcbnew.SHAPE_POLY_SET(sp); 
                    s2.Deflate(250000,pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS,10000) if n!="GND" else None
                    if o==0:
                        for u in range(s2.OutlineCount()): q2=s2.Outline(u); P2=[xy(q2.CPoint(i)) for i in range(q2.PointCount())]; out.append(f"POUR {PLANES.index(n)} 0 {len(P2)} {fmt(P2)}")
                if l==L3: # signals may cut wide pours a little, never the core supply or the output power
                    if n in("GND","+5V","+3V3"): out.append(f"COST 2 {dict([('GND',0.5),('+5V',3),('+3V3',5)])[n]} {len(P)} {fmt(P)}")
                    elif n=="+1V2": # one 3 mm strip along the current may carry signal hops under the +24V pour; the rest stays whole
                        s3=pcbnew.SHAPE_POLY_SET(sp.Outline(o)); w=pcbnew.SHAPE_POLY_SET(); w.NewOutline()
                        for u,v in ((36,7.9),(48,7.9),(48,11.2),(36,11.2)): w.Append(int((u+OX)*1e6),int((v+OY)*1e6))
                        s3.BooleanSubtract(w); out.append(f"COST 2 4 4 36 7.9 48 7.9 48 11.2 36 11.2")
                        for u in range(s3.OutlineCount()): q2=s3.Outline(u); P2=[xy(q2.CPoint(i)) for i in range(q2.PointCount())]; out.append((f"COST 2 12 " if "--l3core" in sys.argv else "NOTRACK 2 ")+f"{len(P2)} {fmt(P2)}") # l3core: last resort for short hops
                    else: out.append(f"NOTRACK 2 {len(P)} {fmt(P)}")
                if n!="GND" and l in(FC,BC):
                    if l==FC and re.search("SW[125]|BST|SW$",n): # keep slow signals off the switch nodes
                        s4=pcbnew.SHAPE_POLY_SET(sp.Outline(o)); s4.Inflate(500000,pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS,10000); q4=s4.Outline(0); P4=[xy(q4.CPoint(i)) for i in range(q4.PointCount())]; out.append(f"COST 0 12 {len(P4)} {fmt(P4)}"); out.append(f"COST 1 3 {len(P4)} {fmt(P4)}")
                    if l==FC: cu(n,0,0.02,P)
                    elif re.match(r"(\+24V|\+1V2|VPD\d|.*VFUSED|.*QSRC)$",n): out.append(f"NOTRACK 1 {len(P)} {fmt(P)}") # never slot the high-current pours
                    elif "VBUS" in n and "HOST" not in n: out.append(f"NOTRACK 1 {len(P)} {fmt(P)}") # port supplies stay whole too
                    else: out.append(f"COST 1 {A('--bpour','5')} {len(P)} {fmt(P)}")
    for lay,x1,y1,x2,y2 in ((2,30,3.9,56,8.3),(2,62.6,12,69.3,24.6),(2,46.4,15.6,53.3,26.2)): out.append(f"NOTRACK {lay} 4 {x1} {y1} {x2} {y1} {x2} {y2} {x1} {y2}") # L3 stays whole: +3V3 trunk, +3V3 feed to the hubs, +1V2 feed to the hubs
    ns=0
    for n,(cl,pl,cs) in zip(nets,comps):
        for ispl,c in cs:
            st=[]
            for q in c:
                k=q.GetClass()
                if k=="PAD": 
                    x,y=xy(q.GetPosition()); st+=[(l,x,y) for l in layers(q)]
                elif k=="PCB_VIA": x,y=xy(q.GetPosition()); st+=[(0,x,y),(1,x,y),(2,x,y)]
                elif k!="ZONE" and q.GetLayer() in(FC,BC,L3):
                    s,e=xy(q.GetStart()),xy(q.GetEnd()); m=max(1,int(math.hypot(s[0]-e[0],s[1]-e[1])/0.1)); l=(FC,BC,L3).index(q.GetLayer())
                    st+=[(l,s[0]+(e[0]-s[0])*i/m,s[1]+(e[1]-s[1])*i/m) for i in range(m+1)]
            if st: out.append(f"COMP {idx[n]} {ispl} {len(st)} "+" ".join(f"{l} {x:.3f} {y:.3f}" for l,x,y in st)); ns+=1
    d=os.path.dirname(os.path.abspath(sys.argv[1])); open(d+"/route.in","w").write("\n".join(out)+"\n"); print(len(nets),"nets to route,",ns,"components")
    if "--prep" in sys.argv and not WM: return
    if SM or WM: # straighten the finished tracks: same vias, same nets, new corner points (board given must not contain the auto tracks)
        seen=set()
        with open(d+"/paths.in","w") as f:
            for r in AR:
                if r["net"] not in nets: continue
                k=idx[r["net"]]-1
                if "via" in r: f.write(f"{k} 1 0 {r['via'][0]} {r['via'][1]}\n"); continue
                l="FBX".index(r["layer"]) if r["layer"]!="L3" else 2; c=[tuple(round(v/.05) for v in r["pts"][0])]
                for q in r["pts"][1:]:
                    q=tuple(round(v/.05) for v in q); m=max(abs(q[0]-c[-1][0]),abs(q[1]-c[-1][1])); p0=c[-1]
                    c+=[(p0[0]+(q[0]-p0[0])*t//m,p0[1]+(q[1]-p0[1])*t//m) for t in range(1,m+1)]
                f.write(f"{k} {len(c)} "+" ".join(f"{l} {x*.05:.3f} {y*.05:.3f}" for x,y in c)+"\n")
        if "--prep" in sys.argv: return
        if SM:
            r=subprocess.run([ROOT+"/work/router_s",d+"/route.in",d+"/smooth.out","1",d+"/paths.in"],stdout=subprocess.PIPE,text=True); print(r.stdout[-300:],r.returncode); res=[]
            for ln in open(d+"/smooth.out"):
                t=ln.split(); n=int(t[1]); m=int(t[2]); P=[(int(t[3+3*i]),float(t[4+3*i]),float(t[5+3*i])) for i in range(m)]
                if m==1:
                    if (n,P[0][1:]) not in seen: seen.add((n,P[0][1:])); res.append(dict(net=nets[n],via=list(P[0][1:])))
                    continue
                c=[P[0]]
                for a,u,v in zip(P,P[1:],P[2:]):
                    if abs((u[1]-a[1])*(v[2]-u[2])-(u[2]-a[2])*(v[1]-u[1]))>1e-6: c.append(u)
                c.append(P[-1]); res.append(dict(net=nets[n],layer=("F","B","L3")[P[0][0]],w=[0.15,0.3][comps[n][0]],pts=[[x,y] for _,x,y in c]))
            json.dump(res,open(A("--out"),"w"),indent=0); print("points",sum(len(r.get("pts",[])) for r in AR),"->",sum(len(r.get("pts",[])) for r in res)); return
    r=subprocess.run([ROOT+"/work/router_s",d+"/route.in",d+"/route.out",it]+([d+"/paths.in","warm"] if WM else []),stdout=subprocess.PIPE,stderr=open(d+"/route.log","w"),text=True); print(r.stdout[-6000:]); print("\n".join(open(d+"/route.log").read().splitlines()[-6:]))
    res=[]; VC=0
    for ln in open(d+"/route.out"):
        t=ln.split(); n=nets[int(t[1])]; m=int(t[2]); P=[(int(t[3+3*i]),float(t[4+3*i]),float(t[5+3*i])) for i in range(m)]; fin=t[-1]=="1"; cl=comps[int(t[1])][0]
        i=0; segs=[]; vias=[]; cur=[P[0]]
        for p,q in zip(P,P[1:]):
            if q[0]!=p[0]: vias.append(p[1:]); segs.append(cur); cur=[q]
            else: cur.append(q)
        segs.append(cur)
        if fin or (WM and m==1): vias.append(P[-1][1:])
        for s in segs:
            if len(s)<2: continue
            c=[s[0]]
            for a,u,v in zip(s,s[1:],s[2:]):
                if abs((u[1]-a[1])*(v[2]-u[2])-(u[2]-a[2])*(v[1]-u[1]))>1e-6: c.append(u)
            c.append(s[-1]); res.append(dict(net=n,layer=("F","B","L3")[s[0][0]],w=[0.15,0.3][cl],pts=[[x,y] for _,x,y in c]))
        for v in vias: res.append(dict(net=n,via=list(v))); VC+=1
    json.dump(res,open(A("--out",ROOT+"/design/routes/auto.json"),"w"),indent=0); print("segments",len(res)-VC,"vias",VC)
main()
