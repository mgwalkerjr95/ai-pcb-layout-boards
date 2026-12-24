#!/usr/bin/env python3
"""Generate hw/usbpd_hub.kicad_sch (+ sheets) from design/blocks/*.py, run ERC, verify netlist.
   --only <sheet>  : single sheet into work/sch/<sheet>/ with PNG"""
import sys,os,uuid,glob,json,math,subprocess,importlib,xml.etree.ElementTree as ET
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE))
sys.path[:0]=[HERE,ROOT+"/design/blocks",ROOT+"/design"]
import dsl; from sexp import *
G=1.27; SYMDIR="/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"; PROJ="usbpd_hub"
ORDER=["power_in","power_logic","buckboost","host","hub","card","usba","mcu","pdport"]
def uid(*a): return str(uuid.uuid5(uuid.UUID("7d2f4a52-6c1e-4d0b-9f5b-1a2b3c4d5e6f"),"/".join(map(str,a))))
_libs={}
def lib(n):
    if n not in _libs:
        p=f"{ROOT}/hw/lib/{n}.kicad_sym"
        if not os.path.exists(p): p=f"{SYMDIR}/{n}.kicad_sym"
        if os.path.exists(p): t=parse(open(p,encoding="utf8").read()); _libs[n]={s[1]:s for s in findall(t,"symbol")}
        else:
            d=f"{SYMDIR}/{n}.kicad_symdir"; _libs[n]={}
            for f in glob.glob(d+"/*.kicad_sym"):
                for s in findall(parse(open(f,encoding="utf8").read()),"symbol"): _libs[n][s[1]]=s
            if not _libs[n]: raise SystemExit("no symbol library "+n)
    return _libs[n]
def symbol(lid):
    n,s=lid.split(":"); L=lib(n)
    if s not in L: raise SystemExit(f"symbol {lid} not found")
    x=L[s]; e=find(x,"extends")
    if e:
        par=symbol(n+":"+e[1]); y=[i for i in par]
        props={p[1]:p for p in findall(x,"property")}
        out=["symbol",Q(s)]
        for i in y[2:]:
            if isinstance(i,list) and i[0]=="property" and i[1] in props: out.append(props[i[1]])
            elif isinstance(i,list) and i[0]=="symbol": out.append(["symbol",Q(s+i[1][len(e[1]):])]+i[2:])
            else: out.append(i)
        x=out
    return x
class Sym:
    cache={}
    def __new__(c,lid):
        if lid in c.cache: return c.cache[lid]
        o=super().__new__(c); c.cache[lid]=o; o.load(lid); return o
    def load(o,lid):
        x=symbol(lid); o.lid=lid; name=lid.split(":")[1]
        o.sx=["symbol",Q(lid)]+[i for i in x[2:]]
        o.units={}; o.npins=set(); o.hidden=set()
        o.power=find(x,"power") is not None
        for u in findall(x,"symbol"):
            un,st=u[1].rsplit("_",2)[-2:]
            if int(st)>1: continue
            pins=[]; pts=[]
            for p in findall(u,"pin"):
                at=find(p,"at"); num=find(p,"number")[1]; hid=("hide" in p) or (find(p,"hide") and find(p,"hide")[1]=="yes")
                pins.append((num,float(at[1]),float(at[2]),int(float(at[3])) if len(at)>3 else 0,p[1],find(p,"name")[1],bool(hid)))
            for k in u:
                if isinstance(k,list) and k[0] in("rectangle","polyline","circle","arc","bezier"):
                    if k[0]=="circle":
                        c=find(k,"center"); r=float(find(k,"radius")[1]); cx,cy=float(c[1]),float(c[2]); pts+=[(cx-r,cy-r),(cx+r,cy+r)]
                    for t in("start","end","mid"):
                        if find(k,t): pts.append(tuple(map(float,find(k,t)[1:3])))
                    if find(k,"pts"): pts+=[(float(a[1]),float(a[2])) for a in findall(find(k,"pts"),"xy")]
            o.units[int(un)]=(pins,pts)
        for p,_ in o.units.values(): o.npins|={i[0] for i in p}
    def pins(o,unit): return [p for u in (0,unit) if u in o.units for p in o.units[u][0]]
    def bbox(o,unit):
        P=[p for u in(0,unit) if u in o.units for p in o.units[u][1]]
        if not P: P=[(p[1],p[2]) for p in o.pins(unit)] or [(0,0)]
        return min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P)
def xf(x,y,rot,mir):           # library (y up) -> sheet offset (y down)
    y=-y; a=math.radians(rot); c,s=round(math.cos(a)),round(math.sin(a))
    x,y=x*c+y*s,-x*s+y*c
    return (-x,y) if mir else (x,y)
r3=lambda v:round(v+0.0,4)
K=lambda x,y:(round(x*1000),round(y*1000))
def tw(t,size=1.27): return len(t)*size*0.95
class Render:
    def __init__(R,sh,path,allnets,only):
        R.sh=sh; R.path=path; R.out=[]; R.warn=[]; R.used=[]; R.pw=0; R.allnets=allnets; R.rects=[]; R.only=only
    def go(R):
        s=R.sh; pins=[]; bodies=[]
        for p in s.parts:
            S=Sym(p["sym"]); x0,y0=p["at"][0]*G,p["at"][1]*G
            allp=S.npins; miss=sorted({q[0] for q in S.pins(p["unit"])}-set(p["nets"])); extra=sorted(set(p["nets"])-allp)
            if miss: R.warn.append(f"ERROR {p['ref']}: pins without net {miss}")
            if extra: R.warn.append(f"ERROR {p['ref']}: unknown pins {extra}")
            b=S.bbox(p["unit"]); c=[xf(b[i],b[j],p["rot"],p["mirror"]) for i in(0,2) for j in(1,3)]
            bb=(x0+min(q[0] for q in c),y0+min(q[1] for q in c),x0+max(q[0] for q in c),y0+max(q[1] for q in c)); p["bb"]=bb
            bodies.append((p["ref"],bb))
            seen={}
            for num,px,py,ang,typ,nm,hid in S.pins(p["unit"]):
                dx,dy=xf(px,py,p["rot"],p["mirror"]); a=math.radians(ang)
                vx,vy=xf(-math.cos(a),-math.sin(a),p["rot"],p["mirror"]); vx,vy=round(vx),round(vy)
                k=K(x0+dx,y0+dy); net=p["nets"].get(num,"NC")
                if k in seen:
                    if seen[k]!=net: R.warn.append(f"ERROR {p['ref']}.{num}: stacked pin net {net} != {seen[k]}")
                    continue
                seen[k]=net
                if abs(k[0]%1270) or abs(k[1]%1270): R.warn.append(f"WARN {p['ref']}.{num} off grid")
                pins.append(dict(ref=p["ref"],num=num,x=x0+dx,y=y0+dy,d=(vx,vy),net=net,typ=typ))
        # wires
        segs=[]
        for w in s.wires:
            for a,b in zip(w,w[1:]): segs.append((a[0]*G,a[1]*G,b[0]*G,b[1]*G))
        used=set()
        def on(x,y,sg): 
            x1,y1,x2,y2=sg
            return min(x1,x2)-1e-3<=x<=max(x1,x2)+1e-3 and min(y1,y2)-1e-3<=y<=max(y1,y2)+1e-3 and abs((x2-x1)*(y-y1)-(y2-y1)*(x-x1))<1e-3
        def crossbody(x1,y1,x2,y2,skip=()):
            for r,b in bodies:
                if max(x1,x2)>b[0]+.05 and min(x1,x2)<b[2]-.05 and max(y1,y2)>b[1]+.05 and min(y1,y2)<b[3]-.05: return r
        for i,p in enumerate(pins):
            if p["net"]=="NC" or p["net"] in dsl.POWER or any(on(p["x"],p["y"],g) for g in segs): continue
            best=None
            for j,q in enumerate(pins):
                if i==j or q["net"]!=p["net"] : continue
                dx,dy=q["x"]-p["x"],q["y"]-p["y"]; dist=abs(dx)+abs(dy)
                if dist<1e-3: continue
                if p["d"][0]*dx>0 and abs(dy)<1e-3 and q["d"][0]==-p["d"][0] or p["d"][1]*dy>0 and abs(dx)<1e-3 and q["d"][1]==-p["d"][1]:
                    if best is None or dist<best[0]: best=(dist,j)
            if best and best[0]<=50*G:
                q=pins[best[1]]; g=(p["x"],p["y"],q["x"],q["y"])
                if crossbody(*g): continue
                if any(o is not p and o is not q and on(o["x"],o["y"],g) for o in pins): continue
                if any(on(q["x"],q["y"],h) for h in segs): continue
                bad=False
                for h in segs:       # crossing collinear overlap
                    if any(on(*pt,h) for pt in(g[:2],g[2:])) or any(on(*pt,g) for pt in(h[:2],h[2:])): bad=True
                if not bad: segs.append(g)
        # touch pins (coincident pins) handled through union of points
        pts=[]
        for g in segs: pts+=[g[:2],g[2:]]
        pts+=[(p["x"],p["y"]) for p in pins]
        # split
        fin=set()
        for g in segs:
            L=sorted({(r3(x),r3(y)) for x,y in pts if on(x,y,g)},key=lambda t:abs(t[0]-g[0])+abs(t[1]-g[1]))
            for a,b in zip(L,L[1:]):
                if a!=b: fin.add((min(a,b),max(a,b)))
        par={}
        def f(a):
            par.setdefault(a,a)
            while par[a]!=a: par[a]=par[par[a]]; a=par[a]
            return a
        for a,b in fin: par[f(K(*a))]=f(K(*b))
        groups={}
        for p in pins: groups.setdefault(f(K(p["x"],p["y"])),[]).append(p)
        deg={}
        for a,b in fin:
            for t in(a,b): deg[K(*t)]=deg.get(K(*t),0)+1
        pcount={}
        for p in pins: k=K(p["x"],p["y"]); pcount[k]=pcount.get(k,0)+1
        cnt={}
        for gk,ps in groups.items():
            nets={p["net"] for p in ps}
            if len(nets)>1: R.warn.append(f"ERROR short on sheet: {nets} via {[(p['ref'],p['num']) for p in ps]}")
            cnt.setdefault(ps[0]["net"],0); cnt[ps[0]["net"]]+=1
        for a,b in fin:
            g=(*a,*b); c=crossbody(*g)
            if c: R.warn.append(f"WARN wire {a}-{b} crosses body {c}")
            R.out.append(["wire",["pts",["xy",r3(a[0]),r3(a[1])],["xy",r3(b[0]),r3(b[1])]],["stroke",["width",0],["type","default"]],["uuid",Q(uid(s.name,"w",a,b))]])
        for k in deg:
            if deg[k]+pcount.get(k,0)>=3: R.junction(k[0]/1000,k[1]/1000)
        for gk,ps in groups.items():
            net=ps[0]["net"]
            if net=="NC":
                for p in ps: R.out.append(["no_connect",["at",r3(p["x"]),r3(p["y"])],["uuid",Q(uid(s.name,"nc",p["ref"],p["num"]))]])
                continue
            isg=net in dsl.POWER or net in dsl.GLOBALS or net in dsl.EXTRA_GLOBALS
            wired=[e for e in fin if f(K(*e[0]))==gk]
            if not wired:
                for p in ps[:1]:
                    x,y=p["x"]+p["d"][0]*G*(1 if net in dsl.POWER else 1),p["y"]+p["d"][1]*G
                    R.out.append(["wire",["pts",["xy",r3(p["x"]),r3(p["y"])],["xy",r3(x),r3(y)]],["stroke",["width",0],["type","default"]],["uuid",Q(uid(s.name,"s",p["ref"],p["num"]))]])
                    R.tag(net,x,y,p["d"],f"{p['ref']}.{p['num']}")
                if len(ps)==1 and cnt[net]==1 and not isg: R.warn.append(f"WARN net {net} has a single pin {ps[0]['ref']}.{ps[0]['num']}")
                continue
            need=isg or cnt[net]>1 or net[-2:] in("_P","_N")
            ends=[]
            for a,b in wired:
                for t,o in((a,b),(b,a)):
                    if deg[K(*t)]==1 and K(*t) not in pcount:
                        L=math.hypot(t[0]-o[0],t[1]-o[1]); ends.append((t,(round((t[0]-o[0])/L),round((t[1]-o[1])/L))))
            if ends: R.tag(net,*ends[0][0],ends[0][1],"wire")
            else:
                a,b=max(wired,key=lambda e:abs(e[0][0]-e[1][0])*1.01+abs(e[0][1]-e[1][1])); L=abs(a[0]-b[0])+abs(a[1]-b[1])
                if net in dsl.POWER:
                    mx,my=(round((a[0]+b[0])/2/G)*G,round((a[1]+b[1])/2/G)*G); d=(0,-1) if net!="GND" else (0,1)
                    if abs(a[0]-b[0])<1e-3: d=(1,0)
                    R.tag(net,mx,my,d,"wiremid"); R.junction(mx,my)
                elif need or L>=tw(net)+1:
                    if L<tw(net) and not need: continue
                    a,b=min(a,b),max(a,b)
                    if isg:      # global label hung off the wire on a short branch
                        mx,my=(round((a[0]+b[0])/2/G)*G,round((a[1]+b[1])/2/G)*G); d=(0,-1) if abs(a[1]-b[1])<1e-3 else (1,0)
                        R.tag(net,mx,my,d,"wiremid")
                    else:
                        horiz=abs(a[1]-b[1])<1e-3
                        off=max(0,(L-tw(net))/2) if horiz else 0; off=round(off/G)*G
                        R.label(net,a[0]+off if horiz else a[0],a[1] if horiz else b[1],(1,0) if horiz else (0,-1))
        for net,at in s.flags:
            x,y=at[0]*G,at[1]*G; R.pwr("PWR_FLAG",x,y,0,"flag"+net); R.tag(net,x,y,(0,1),"flag")
        for p in s.parts: R.part(p)
        for x,y,t,z in s.texts:
            R.out.append(["text",Q(t),["exclude_from_sim","no"],["at",r3(x*G),r3(y*G),0],["effects",["font",["size",z,z]],["justify","left","top"]],["uuid",Q(uid(s.name,"t",x,y,t))]])
            ls=t.split("\n"); R.rect("text:"+t[:20],x*G,y*G,x*G+max(tw(l,z) for l in ls),y*G+len(ls)*z*1.6)
        for x1,y1,x2,y2,t in s.boxes:
            R.out.append(["rectangle",["start",r3(x1*G),r3(y1*G)],["end",r3(x2*G),r3(y2*G)],["stroke",["width",0.2],["type","dash"],["color",110,110,110,1]],["fill",["type","none"]],["uuid",Q(uid(s.name,"b",x1,y1))]])
            if t: R.out.append(["text",Q(t),["exclude_from_sim","no"],["at",r3(x1*G+1),r3(y1*G+1),0],["effects",["font",["size",2,2],["bold","yes"]],["justify","left","top"]],["uuid",Q(uid(s.name,"bt",x1,y1))]])
        for r,b in bodies: R.rect(r,*b)
        W,H={"A4":(297,210),"A3":(420,297),"A2":(594,420)}[s.paper]
        for i,a in enumerate(R.rects):
            if a[1]<10 or a[2]<10 or a[3]>W-10 or a[4]>H-10: R.warn.append(f"WARN {a[0]} outside page")
            for b in R.rects[i+1:]:
                if a[0].split(".")[0]==b[0].split(".")[0]: continue
                if min(a[3],b[3])-max(a[1],b[1])>0.4 and min(a[4],b[4])-max(a[2],b[2])>0.4: R.warn.append(f"OVERLAP {a[0]} / {b[0]} near ({a[1]/G:.0f},{a[2]/G:.0f})")
        return R
    def junction(R,x,y): R.out.append(["junction",["at",r3(x),r3(y)],["diameter",0],["color",0,0,0,0],["uuid",Q(uid(R.sh.name,"j",r3(x),r3(y)))]])
    def rect(R,n,x1,y1,x2,y2): R.rects.append((n,min(x1,x2),min(y1,y2),max(x1,x2),max(y1,y2)))
    def trect(R,n,x,y,d,L,h=1.6):
        if d[0]: R.rect(n,x,y-h/2,x+d[0]*L,y+h/2)
        else: R.rect(n,x-h/2,y,x+h/2,y+d[1]*L)
    def label(R,net,x,y,d):
        ang={(1,0):0,(-1,0):180,(0,-1):90,(0,1):270}[d]
        R.out.append(["label",Q(net),["at",r3(x),r3(y),ang],["effects",["font",["size",1.27,1.27]],["justify","left" if ang in(0,90) else "right","bottom"]],["uuid",Q(uid(R.sh.name,"l",net,r3(x),r3(y)))]])
        if d[0]: R.rect(net+".lbl",x,y-1.6,x+d[0]*tw(net),y)
        else: R.rect(net+".lbl",x-1.6,y,x,y+d[1]*tw(net))
    def tag(R,net,x,y,d,who):
        if net in dsl.POWER:
            up=net!="GND"
            rot={(0,-1):0,(-1,0):90,(0,1):180,(1,0):270}[d]
            if not up: rot=(rot+180)%360
            R.pwr(net,x,y,rot,who,d)
        elif net in dsl.GLOBALS or net in dsl.EXTRA_GLOBALS:
            ang={(1,0):0,(-1,0):180,(0,-1):90,(0,1):270}[d]
            shape="bidirectional"
            R.out.append(["global_label",Q(net),["shape",shape],["at",r3(x),r3(y),ang],["effects",["font",["size",1.27,1.27]],["justify","left" if ang in(0,90) else "right"]],["uuid",Q(uid(R.sh.name,"g",net,r3(x),r3(y)))],
              ["property",Q("Intersheetrefs"),Q("${INTERSHEET_REFS}"),["at",r3(x),r3(y),0],["effects",["font",["size",1.27,1.27]],["hide","yes"]]]])
            R.trect(net+".gl",x,y,d,tw(net)+4,2.2)
        else: R.label(net,x,y,d)
    def pwr(R,net,x,y,rot,who,d=(0,-1)):
        lid="power:"+net; S=Sym(lid); R.pw+=1; ref=f"#{'FLG' if net=='PWR_FLAG' else 'PWR'}{R.sh.idx:02d}{R.pw:03d}"
        u=uid(R.sh.name,"p",who,net,r3(x),r3(y)); R.used.append(lid)
        L=3.4; ox,oy=d[0]*L,d[1]*(L+0.4); just=[]
        if d[0]: just=[["justify","left" if d[0]>0 else "right"]]; ox=d[0]*2.9
        if net=="PWR_FLAG": ox,oy=0,-4
        ang=90 if rot in(90,270) else 0
        hide=[["hide","yes"]] if net=="PWR_FLAG" else []
        if rot==180 and False: pass
        def j():
            if not d[0]: return []
            v="left" if d[0]>0 else "right"
            # justification is mirrored by symbol orientation
            return [["justify",v]] if (rot in(0,270)) else [["justify",{"left":"right","right":"left"}[v]]]
        R.out.append(["symbol",["lib_id",Q(lid)],["at",r3(x),r3(y),rot],["unit",1],["exclude_from_sim","no"],["in_bom","yes"],["on_board","yes"],["dnp","no"],["uuid",Q(u)],
          ["property",Q("Reference"),Q(ref),["at",r3(x),r3(y),0],["effects",["font",["size",1.27,1.27]],["hide","yes"]]],
          ["property",Q("Value"),Q(net),["at",r3(x+ox),r3(y+oy),ang],["effects",["font",["size",1.27,1.27]]]+j()+hide],
          ["property",Q("Footprint"),Q(""),["at",r3(x),r3(y),0],["effects",["font",["size",1.27,1.27]],["hide","yes"]]],
          ["property",Q("Datasheet"),Q(""),["at",r3(x),r3(y),0],["effects",["font",["size",1.27,1.27]],["hide","yes"]]]]
          +[["pin",Q(p[0]),["uuid",Q(uid(u,p[0]))]] for p in S.pins(1)]
          +[["instances",["project",Q(PROJ),["path",Q(R.path),["reference",Q(ref)],["unit",1]]]]])
        if d[0]: R.trect(net+".pw",x,y,d,3+tw(net),1.6)
        else: R.rect(net+".pw",x-tw(net)/2,y,x+tw(net)/2,y+d[1]*4.6)
    def part(R,p):
        S=Sym(p["sym"]); R.used.append(p["sym"]); x,y=p["at"][0]*G,p["at"][1]*G; u=uid("part",p["ref"],p["unit"]); bb=p["bb"]
        rot=p["rot"]; w,h=bb[2]-bb[0],bb[3]-bb[1]; ang=90 if rot in(90,270) else 0
        small=len(S.npins)<=3 and w<8 and h<8
        dirs={}
        for num,px,py,a,*_ in S.pins(p["unit"]):
            v=xf(-math.cos(math.radians(a)),-math.sin(math.radians(a)),rot,p["mirror"]); dirs[(round(v[0]),round(v[1]))]=1
        val=p["value"]
        side=small and (1,0) not in dirs
        if side:
            rx,ry,vx,vy,ju=bb[2]+0.8,y-1.1,bb[2]+0.8,y+1.1,"left"
            R.rect(p["ref"]+".ref",rx,ry-.8,rx+tw(p["ref"]),ry+.8); R.rect(p["ref"]+".val",vx,vy-.8,vx+tw(val),vy+.8)
        elif small and (0,-1) in dirs and (0,1) in dirs and (-1,0) not in dirs:
            rx,ry,vx,vy,ju=bb[0]-0.8,y-1.1,bb[0]-0.8,y+1.1,"right"
            R.rect(p["ref"]+".ref",rx-tw(p["ref"]),ry-.8,rx,ry+.8); R.rect(p["ref"]+".val",vx-tw(val),vy-.8,vx,vy+.8)
        elif small:
            rx,ry,vx,vy,ju=x,bb[1]-1.4,x,bb[3]+1.4,None
            R.rect(p["ref"]+".ref",rx-tw(p["ref"])/2,ry-.8,rx+tw(p["ref"])/2,ry+.8); R.rect(p["ref"]+".val",vx-tw(val)/2,vy-.8,vx+tw(val)/2,vy+.8)
        else:
            up=(0,-1) in dirs; ju="left"
            rx,vx=bb[0],bb[0]
            if up: 
                topx=[ (x+xf(q[1],q[2],rot,p["mirror"])[0]) for q in S.pins(p["unit"]) if (lambda v:(round(v[0]),round(v[1])))(xf(-math.cos(math.radians(q[3])),-math.sin(math.radians(q[3])),rot,p["mirror"]))==(0,-1)]
                if max(topx)<bb[2]-6: rx=vx=max(topx)+1.6
                elif min(topx)-bb[0]>=tw(max(p["ref"],val,key=len)): pass
                else: rx=vx=bb[2]+1.0
            ry,vy=bb[1]-3.3,bb[1]-1.2
            R.rect(p["ref"]+".ref",rx,ry-.8,rx+tw(p["ref"]),ry+.8); R.rect(p["ref"]+".val",vx,vy-.8,vx+tw(val),vy+.8)
        flip=(rot in(180,270)) ^ (p["mirror"] and rot in(0,180))
        if p["mirror"] and rot in (90,270): flip=rot==270
        def jus():
            if not ju: return []
            return [["justify",{"left":"right","right":"left"}[ju] if flip else ju]]
        mk=lambda n,v,X,Y,hide:["property",Q(n),Q(v),["at",r3(X),r3(Y),ang if not hide else 0],["effects",["font",["size",1.27,1.27]]]+([["hide","yes"]] if hide else jus())]
        yn=lambda b:"yes" if b else "no"
        o=["symbol",["lib_id",Q(p["sym"])],["at",r3(x),r3(y),rot]]
        if p["mirror"]: o.append(["mirror","y"])
        o+=[["unit",p["unit"]],["exclude_from_sim","no"],["in_bom",yn(p["in_bom"])],["on_board","yes"],["dnp",yn(p["dnp"])],["uuid",Q(u)],
          mk("Reference",p["ref"],rx,ry,False),mk("Value",val,vx,vy,False),mk("Footprint",p["fp"],x,y,True),mk("Datasheet",p["ds"],x,y,True),mk("Description",p["desc"],x,y,True)]
        for n,k in(("LCSC","lcsc"),("MPN","mpn"),("Manufacturer","mfr")):
            if p[k]: o.append(mk(n,p[k],x,y,True))
        o+=[["pin",Q(q[0]),["uuid",Q(uid(u,q[0]))]] for q in S.pins(p["unit"])]
        o.append(["instances",["project",Q(PROJ),["path",Q(R.path),["reference",Q(p["ref"])],["unit",p["unit"]]]]])
        R.out.append(o)
def doc(uu,paper,title,body,libs,root,company="",page="1"):
    ls=["lib_symbols"]+[Sym(l).sx for l in sorted(set(libs))]
    d=["kicad_sch",["version",20250114],["generator",Q("gen_sch")],["generator_version",Q("9.0")],["uuid",Q(uu)],["paper",Q(paper)],
       ["title_block",["title",Q(title)],["date",Q("2026-12-23")],["rev",Q("A")],["company",Q("USB-C PD hub")]],ls]+body
    if root: d.append(["sheet_instances",["path",Q("/"),["page",Q("1")]]])
    d.append(["embedded_fonts","no"])
    return dump(d)+"\n"
def load(only=None):
    sheets=[]
    fs=sorted(os.path.basename(f)[:-3] for f in glob.glob(ROOT+"/design/blocks/*.py"))
    for f in fs:
        if f.startswith("_"): continue
        m=importlib.import_module(f)
        if hasattr(m,"build"): sheets+=m.build()
    names=[s.name for s in sheets]
    assert len(set(names))==len(names),names
    key=lambda s:next((i for i,o in enumerate(ORDER) if s.name.startswith(o)),99)
    sheets.sort(key=lambda s:(key(s),s.name))
    try: tab=json.load(open(ROOT+"/design/passives.json"))
    except FileNotFoundError: tab={}
    refs={}
    for i,s in enumerate(sheets):
        s.idx=i+1
        for p in s.parts:
            if (p["ref"],p["unit"]) in refs: raise SystemExit("duplicate ref "+p["ref"])
            refs[(p["ref"],p["unit"])]=s.name
            if p["pkg"] and not p["lcsc"]:
                t=tab.get(f"{p['ref'].rstrip('0123456789')}|{p['value']}|{p['pkg']}")
                if t: p["lcsc"],p["mpn"],p["mfr"]=t["lcsc"],t["mpn"],t["mfr"]
    return sheets
def want(sheets):
    n={}
    for s in sheets:
        for p in s.parts:
            for k,v in p["nets"].items():
                if v=="NC": continue
                g=v if v in dsl.POWER|dsl.GLOBALS|dsl.EXTRA_GLOBALS else s.name+"/"+v
                n.setdefault(g,set()).add((p["ref"],k))
    return n
def check(xml,sheets):
    W=want(sheets); H={}
    for net in ET.parse(xml).getroot().find("nets"):
        H[net.get("name")]={(q.get("ref"),q.get("pin")) for q in net if not q.get("ref").startswith("#")}
    bad=0; hs={frozenset(v) for v in H.values() if v}
    for k,v in W.items():
        if frozenset(v) not in hs:
            bad+=1; a=next(iter(v)); got=[(n,x) for n,x in H.items() if v&x]
            print(f"NETLIST MISMATCH {k}: want {sorted(v)[:12]}\n   got {[(n,sorted(x)[:12]) for n,x in got][:4]}")
    print(f"netlist: {len(W)} nets, {sum(map(len,W.values()))} pins, {bad} mismatches"); return bad
def cli(*a): return subprocess.run(["kicad-cli",*a],capture_output=True,text=True)
def erc(sch,out):
    r=cli("sch","erc","--format","json","--severity-all","-o",out,sch)
    try: d=json.load(open(out))
    except Exception: print(r.stdout,r.stderr); return
    c={}
    for sh in d["sheets"]:
        for v in sh["violations"]: c.setdefault((v["severity"],v["type"]),[]).append((v["description"],[i["description"] for i in v["items"]]))
    for k,v in sorted(c.items()):
        print("ERC",k,len(v))
        for e in v[:(12 if k[0]=="error" else 5)]: print("    ",e)
    if not c: print("ERC clean")
def libtables(d,rel):
    used_s,used_f=set(),set()
    own=sorted(os.path.basename(f)[:-10] for f in glob.glob(ROOT+"/hw/lib/*.kicad_sym"))
    ownf=sorted(os.path.basename(f)[:-7] for f in glob.glob(ROOT+"/hw/lib/*.pretty"))
    for l in Sym.cache: used_s.add(l.split(":")[0])
    return own,ownf,used_s
def tables(d,rel,sheets):
    own,ownf,us=libtables(d,rel); uf={p["fp"].split(":")[0] for s in sheets for p in s.parts}|set(ownf)
    def uri(n,ext,var):
        if ext=="kicad_sym":
            if n in own: return f"${{KIPRJMOD}}/{rel}/{n}.kicad_sym"
            return "${KICAD10_SYMBOL_DIR}/"+n+(".kicad_symdir" if os.path.isdir(f"{SYMDIR}/{n}.kicad_symdir") else ".kicad_sym")
        return f"${{KIPRJMOD}}/{rel}/{n}.pretty" if n in ownf else "${KICAD10_FOOTPRINT_DIR}/"+n+".pretty"
    open(d+"/sym-lib-table","w").write("(sym_lib_table\n  (version 7)\n"+"".join(f'  (lib (name "{n}")(type "KiCad")(uri "{uri(n,"kicad_sym","")}")(options "")(descr ""))\n' for n in sorted(us|set(own)))+")\n")
    open(d+"/fp-lib-table","w").write("(fp_lib_table\n  (version 7)\n"+"".join(f'  (lib (name "{n}")(type "KiCad")(uri "{uri(n,"pretty","")}")(options "")(descr ""))\n' for n in sorted(uf) if n)+")\n")
ROOTSHEETS=None
def main():
    only=sys.argv[sys.argv.index("--only")+1] if "--only" in sys.argv else None
    if only:      # a broken file of another owner must not block this one
        sheets=[]
        for f in sorted(f for f in glob.glob(ROOT+"/design/blocks/*.py") if not os.path.basename(f).startswith("_")):
            try: 
                m=importlib.import_module(os.path.basename(f)[:-3]); sheets+=[s for s in (m.build() if hasattr(m,"build") else []) if s.name==only]
            except Exception as e:
                if os.path.basename(f)[:-3] in only or only in f: raise
        for s in sheets: s.idx=1
        if not sheets: raise SystemExit("sheet not found: "+only)
        d=f"{ROOT}/work/sch/{only}"; os.makedirs(d,exist_ok=True); s=sheets[0]; ru=uid("only",only)
        R=Render(s,"/"+ru,None,True).go(); f=f"{d}/{only}.kicad_sch"
        open(f,"w").write(doc(ru,s.paper,s.title,R.out,R.used,True)); json.dump({"meta":{"version":3}},open(f"{d}/{only}.kicad_pro","w"))
        tables(d,"../../../hw/lib",sheets)
        print("\n".join(R.warn)); erc(f,d+"/erc.json"); cli("sch","export","netlist","--format","kicadxml","-o",d+"/net.xml",f); check(d+"/net.xml",sheets)
        print(cli("sch","export","pdf","--no-background-color","-o",d+"/s.pdf",f).stderr[-300:]); subprocess.run(["pdftoppm","-r","130","-png",d+"/s.pdf",d+"/"+only]); print("PNG:",glob.glob(d+"/*.png")); return
    sheets=load(); hw=ROOT+"/hw"; ru=uid("root"); body=[]; libs=[]; nw=0
    import root_page
    pos=root_page.POS
    for i,s in enumerate(sheets):
        su=uid("sheet",s.name); path=f"/{ru}/{su}"; R=Render(s,path,None,False).go(); libs+=[]
        for w in R.warn: print(s.name,w); nw+=1
        open(f"{hw}/{s.name}.kicad_sch","w").write(doc(uid("file",s.name),s.paper,s.title,R.out,R.used,False))
        x,y,w,h=pos.get(s.name,(20+ (i%4)*60,30+(i//4)*40,45,20))
        body.append(["sheet",["at",x,y],["size",w,h],["exclude_from_sim","no"],["in_bom","yes"],["on_board","yes"],["dnp","no"],["stroke",["width",0.25],["type","solid"]],["fill",["color",*root_page.FILL.get(s.name[:3],(255,255,245)),1]],["uuid",Q(su)],
          ["property",Q("Sheetname"),Q(s.name),["at",x,r3(y-0.8),0],["effects",["font",["size",1.5,1.5],["bold","yes"]],["justify","left","bottom"]]],
          ["property",Q("Sheetfile"),Q(s.name+".kicad_sch"),["at",x,r3(y+h+0.8),0],["effects",["font",["size",1.1,1.1]],["justify","left","top"]]],
          ["instances",["project",Q(PROJ),["path",Q("/"+ru),["page",Q(str(i+2))]]]]])
    gb,gl=root_page.graphics(Render,uid,ru,sheets); body+=gb; libs+=gl
    import project; project.write(hw,PROJ,[(su_,s_.name) for su_,s_ in [(uid("sheet",x.name),x) for x in sheets]],ru)
    main_=f"{hw}/{PROJ}.kicad_sch"; open(main_,"w").write(doc(ru,"A3","USB-C PD hub, 2x PD 45 W + 2x USB-A CDP + SD",body,libs,True))
    tables(hw,"lib",sheets)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(lambda f:cli("sch","upgrade",f),glob.glob(hw+"/*.kicad_sch")):
            if r.returncode: print("upgrade",r.stderr)
        nl=ex.submit(cli,"sch","export","netlist","--format","kicadxml","-o",ROOT+"/work/netlist.xml",main_)
        print("sheet warnings:",nw); erc(main_,ROOT+"/work/erc.json"); nl.result()
    return check(ROOT+"/work/netlist.xml",sheets)
if __name__=="__main__": sys.exit(main())
