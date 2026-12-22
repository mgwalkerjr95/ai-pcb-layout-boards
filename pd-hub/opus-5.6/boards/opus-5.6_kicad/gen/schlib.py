"""Small KiCad schematic writer: custom symbols, attachment-style drawing, hierarchical sheets."""
import re, uuid, os, json
SYM='/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/'
NS=uuid.UUID('6f0c1b7e-1111-4222-8333-0123456789ab')
def uid(*a): return str(uuid.uuid5(NS,'|'.join(map(str,a))))
G=1.27
def f(v):
    s=('%.4f'%v).rstrip('0').rstrip('.'); return '0' if s in('-0','') else s
# ---------- library extraction ----------
_cache={}
def _block(t,name):
    i=t.find('(symbol "%s"'%name)
    if i<0: raise KeyError(name)
    d=0;q=False
    for j in range(i,len(t)):
        c=t[j]
        if c=='"' and t[j-1]!='\\': q=not q
        if q: continue
        if c=='(': d+=1
        elif c==')':
            d-=1
            if d==0: return t[i:j+1]
def lib_symbol(lib,name):
    k=(lib,name)
    if k in _cache: return _cache[k]
    t=open(SYM+lib+'.kicad_sym').read()
    b=_block(t,name)
    m=re.search(r'\(extends "([^"]+)"\)',b)
    if m:
        base=_block(t,m.group(1)).replace('"%s"'%m.group(1),'"%s"'%name).replace('"%s_'%m.group(1),'"%s_'%name)
        v=re.search(r'\(property "Value" "([^"]*)"',b).group(1)
        base=re.sub(r'\(property "Value" "[^"]*"','(property "Value" "%s"'%v,base,count=1); b=base
    pins={}
    for p in re.split(r'(?=\(pin \w+ \w+)',b)[1:]:
        at=re.search(r'\(at (\S+) (\S+) (\S+)\)',p); num=re.search(r'\(number "([^"]*)"',p).group(1); nm=re.search(r'\(name "([^"]*)"',p).group(1)
        pins[num]=(float(at.group(1)),float(at.group(2)),int(float(at.group(3))),nm)
    b=b.replace('(symbol "%s"'%name,'(symbol "%s:%s"'%(lib,name),1)
    _cache[k]=(b,pins); return _cache[k]
# ---------- custom IC symbols ----------
CUSTOM={}
TY={'i':'input','o':'output','b':'bidirectional','p':'power_in','P':'power_out','a':'passive','c':'open_collector','n':'no_connect'}
def ic(name,left,right,w=None,desc='',top=None):
    """left/right: list of (num,name,type) or int blank rows. num may be 'a,b,c' = stacked pins"""
    if w is None:
        ml=max([len(p[1]) for p in left if not isinstance(p,int)]+[0]); mr=max([len(p[1]) for p in right if not isinstance(p,int)]+[0])
        w=max(10.16,((ml+mr)*1.05+5)); w=(int(w/5.08)+1)*5.08
    def rows(L):
        y=0;o=[]
        for p in L:
            if isinstance(p,int): y+=p; continue
            o.append((y,p)); y+=1
        return o,y
    lo,ln=rows(left); ro,rn=rows(right); n=max(ln,rn)
    H=(n+1)*2.54; y0=round((n-1)/2)*2.54
    top=y0+2.54; bot=y0-(n)*2.54
    pins={}; s=[]
    for side,o in((-1,lo),(1,ro)):
        for r,(num,nm,ty) in o:
            for k,one in enumerate(num.split(',')):
                x=side*(w/2+2.54); y=y0-r*2.54
                pins[one]=(x,y,0 if side<0 else 180,nm)
                t=TY[ty] if k==0 or ty in 'a' else ('passive')
                s.append(f'(pin {t} line (at {f(x)} {f(y)} {0 if side<0 else 180}) (length 2.54) {"(hide yes) " if k else ""}(name "{nm}" (effects (font (size 1.27 1.27)))) (number "{one}" (effects (font (size 1.27 1.27)))))')
    g=f'(rectangle (start {f(-w/2)} {f(top)}) (end {f(w/2)} {f(bot)}) (stroke (width 0.254) (type default)) (fill (type background)))'
    body=(f'(symbol "@@{name}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes) '
      f'(property "Reference" "U" (at {f(-w/2)} {f(top+1.27)} 0) (effects (font (size 1.27 1.27)) (justify left))) '
      f'(property "Value" "{name}" (at {f(-w/2)} {f(bot-1.27)} 0) (effects (font (size 1.27 1.27)) (justify left))) '
      f'(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes))) '
      f'(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes))) '
      f'(property "Description" "{desc}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes))) '
      f'(symbol "{name}_0_1" {g}) (symbol "{name}_1_1" {" ".join(s)}))')
    CUSTOM[name]=(body,pins,(w,top,bot))
# ---------- sheets ----------
class Sheet:
    def __init__(s,name,file,title,paper='A3',instances=None):
        s.name=name;s.file=file;s.title=title;s.paper=paper
        s.items=[];s.used={};s.pins={};s.refs=[];s.hier={};s.n=0;s.wires=[];s.parts={}
        s.instances=instances or []   # list of (path uuid chain, ref mapper)
    def _id(s,k): s.n+=1; return uid(s.file,k,s.n)
    def wire(s,*pts):
        for a,b in zip(pts,pts[1:]):
            if abs(a[0]-b[0])<1e-6 and abs(a[1]-b[1])<1e-6: continue
            s.wires.append((a,b))
    def text(s,x,y,t,size=1.8,bold=False):
        t=t.replace('"',"'").replace('\n','\\n')
        s.items.append(f'(text "{t}" (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) (justify left bottom)) (uuid "{s._id("t")}"))')
    def box(s,x1,y1,x2,y2,title):
        s.items.append(f'(rectangle (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width 0.2) (type dash)) (fill (type none)) (uuid "{s._id("r")}"))')
        s.text(x1+1.5,y1+4,title,2.0,True)
    def nc(s,p): s.items.append(f'(no_connect (at {f(p[0])} {f(p[1])}) (uuid "{s._id("nc")}"))')
    def label(s,p,net,d):
        a={'r':0,'u':90,'l':180,'d':270}[d]; j={'r':'left bottom','u':'left bottom','l':'right bottom','d':'right bottom'}[d]
        s.items.append(f'(label "{net}" (at {f(p[0])} {f(p[1])} {a}) (effects (font (size 1.27 1.27)) (justify {j})) (uuid "{s._id("l")}"))')
    def hlabel(s,p,net,d,shape='bidirectional'):
        a={'r':0,'u':90,'l':180,'d':270}[d]; j={'r':'left','u':'left','l':'right','d':'right'}[d]
        s.hier[net]=shape
        s.items.append(f'(hierarchical_label "{net}" (shape {shape}) (at {f(p[0])} {f(p[1])} {a}) (effects (font (size 1.27 1.27)) (justify {j})) (uuid "{s._id("h")}"))')
    def place(s,ref,lib,name,x,y,rot=0,value='',fp='',fields=None,dnp=False,power=False,bom=True,refpos=None,mirror=None):
        if lib=='hub': body,pins=CUSTOM[name][0].replace('@@','hub:',1),CUSTOM[name][1]
        else: body,pins=lib_symbol(lib,name)
        s.used[(lib,name)]=body
        import math
        P={}
        for n,(px,py,pa,nm) in pins.items():
            if mirror=='y': px=-px
            if mirror=='x': py=-py
            r=math.radians(rot); qx=px*math.cos(r)-py*math.sin(r); qy=px*math.sin(r)+py*math.cos(r)
            P[n]=(round(x+qx,4),round(y-qy,4))
        s.pins[ref]=(P,{v[3]:k for k,v in pins.items()},(x,y))
        if not power: s.refs.append(ref)
        u=s._id('s'+ref)
        # text positions
        if power:
            rx,ry,vx,vy=x,y,x,y; j=''
        elif lib=='hub':
            w,top,bot=CUSTOM[name][2]; rx,ry,vx,vy=x-w/2,y-top-1.27,x-w/2,y-bot+1.9; j=' (justify left)'
        elif name in('D_Zener','LED','D'):
            if rot in(90,270): rx,ry,vx,vy=x+2.6,y-1.0,x+2.6,y+1.4; j=' (justify left)' if rot==90 else ' (justify right)'
            else: rx,ry,vx,vy=x,y-3.6,x,y+3.2; j=''
        elif rot in(0,180): rx,ry,vx,vy=x+2.0,y-1.0,x+2.0,y+1.4; j=' (justify left)' if rot==0 else ' (justify right)'
        else: rx,ry,vx,vy=x,y-2.4,x,y+2.6; j=''
        if refpos: rx,ry,vx,vy=x+refpos[0],y+refpos[1],x+refpos[2],y+refpos[3]
        prot=rot if rot in(90,270) else 0
        pr=[]
        def prop(k,v,px,py,hide,a=0,just=''): pr.append(f'(property "{k}" "{v}" (at {f(px)} {f(py)} {a}) (effects (font (size {"1.27 1.27" if not power else "1.1 1.1"})){just}{" (hide yes)" if hide else ""}))')
        prop('Reference',ref,rx,ry,power,prot,j)
        if power:
            # value text beyond symbol tip
            d={0:(0,1)}.get(rot,(0,1)); up=not name.startswith('GND')
            off=3.9
            ang=rot%360
            v={0:(0,-off if up else off),180:(0,off if up else -off),90:(-off if up else off,0),270:(off if up else -off,0)}[ang]
            prop('Value',name,x+v[0]*1.0,y+v[1]*1.0,name=='GND',0 if ang in(0,180) else 0,'' if ang in(0,180) else (' (justify right)' if v[0]<0 else ' (justify left)'))
        else: prop('Value',value,vx,vy,False,prot,j)
        prop('Footprint',fp,x,y,True); prop('Datasheet','',x,y,True); prop('Description','',x,y,True)
        for k,v in (fields or {}).items(): prop(k,v,x,y,True)
        inst=[]
        for k,(path,mapper) in enumerate(s.instances): inst.append((path,mapper(ref) if not power else ref+('' if k==0 else str(k))))
        s.items.append(('SYM',lib,name,x,y,rot,mirror,u,pr,inst,dnp,bom and not power,power,[n for n in pins]))
        if not power: s.parts[ref]=dict(value=value,fp=fp,**(fields or {}))
        return P
    npw=0
    def pwr(s,p,name,d='u'):
        """power symbol at p, symbol body pointing direction d"""
        s.npw+=1
        gnd=name in('GND',)
        rot={'u':0,'l':90,'d':180,'r':270}[d] if not gnd else {'d':0,'r':90,'u':180,'l':270}[d]
        s.place(f'#PWR{s.pwrbase}{s.npw:03d}','power',name,p[0],p[1],rot,power=True)
    pwrbase=0
    def flag(s,p):
        s.npw+=1; s.place(f'#FLG{s.pwrbase}{s.npw:03d}','power','PWR_FLAG',p[0],p[1],0,power=True)
    def pin(s,ref,p):
        P,N,_=s.pins[ref]; p=str(p)
        return P[p] if p in P else P[N[p]]
    # attachment language
    def at(s,ref,p,*items,d=None):
        x,y=s.pin(ref,p) if not isinstance(ref,tuple) else ref
        if d is None: d='l' if x<s.pins[ref][2][0] else 'r'
        s.run((x,y),d,*items)
    def run(s,p,d,*items):
        dx,dy={'l':(-1,0),'r':(1,0),'u':(0,-1),'d':(0,1)}[d]
        x,y=p
        def go(n):
            nonlocal x,y
            q=(round(x+dx*n,4),round(y+dy*n,4)); s.wire((x,y),q); x,y=q
        for it in items:
            k=it[0]
            if k=='W': go(it[1]*2.54)
            elif k=='L': 
                if (x,y)==p: go(2.54)
                s.label((x,y),it[1],d)
            elif k=='H':
                if (x,y)==p: go(2.54)
                s.hlabel((x,y),it[1],d,it[2] if len(it)>2 else 'bidirectional')
            elif k=='P':
                if (x,y)==p: go(2.54)
                nm=it[1]; dd=it[2] if len(it)>2 else ('d' if nm=='GND' else 'u')
                s.pwr((x,y),nm,dd)
            elif k=='NC': s.nc((x,y))
            elif k=='FL': s.flag((x,y))
            elif k=='S':     # series 2-pin part
                r=it[1]; rot={'r':90,'l':270,'u':180,'d':0}[d]
                go(1.27) if (x,y)!=p else go(2.54)
                c=(x+dx*3.81,y+dy*3.81); PARTS(s,r,c[0],c[1],rot if d in 'rl' else rot)
                x,y=round(x+dx*7.62,4),round(y+dy*7.62,4)
            elif k in('SD','SU'):   # shunt down/up at current node: (k,ref,endkind,...)
                r=it[1]; e=it[2] if len(it)>2 else ('P','GND')
                sy=1 if k=='SD' else -1
                if (x,y)==p: go(2.54)
                s.wire((x,y),(x,y+sy*1.27))
                c=(x,y+sy*(1.27+3.81)); PARTS(s,r,c[0],c[1],0 if k=='SD' else 180)
                s.run((x,round(y+sy*(1.27+7.62),4)),'d' if k=='SD' else 'u',*( [('W0',)]+[e]))
            elif k=='W0': p=None
            elif k=='J': s.wire((x,y),it[1])
        return (x,y)
    def bank(s,x,y,refs,top,bot='GND',dx=7.62,flag=False):
        """row of vertical 2-pin parts between two rails; top is ('P',name)/('L',net)/('H',net)"""
        n=len(refs); 
        for i,r in enumerate(refs):
            PARTS(s,r,x+i*dx,y,0)
        t=y-3.81;b=y+3.81
        s.wire((x-2.54,t),(x+(n-1)*dx,t)); s.wire((x,b),(x+(n-1)*dx,b))
        if isinstance(top,str): s.pwr((x-2.54,t),top,'u')
        elif top[0]=='L': s.label((x-2.54,t),top[1],'l')
        elif top[0]=='H': s.hlabel((x-2.54,t),top[1],'l')
        if isinstance(bot,str): s.pwr((x,b),bot,'d')
        else: s.label((x,b),bot[1],'l')
        if flag: s.flag((x+(n-1)*dx,t))
    # ---- output ----
    def render(s,project,root=False,pages=None,extra=''):
        import collections
        # split wires at T junctions / endpoints
        def on(p,a,b):
            return (min(a[0],b[0])-1e-6<=p[0]<=max(a[0],b[0])+1e-6 and min(a[1],b[1])-1e-6<=p[1]<=max(a[1],b[1])+1e-6 and p!=a and p!=b)
        rp=lambda p:(round(p[0],3),round(p[1],3))
        W=[(rp(a),rp(b)) for a,b in s.wires]; W=list(dict.fromkeys(tuple(sorted(w)) for w in W))
        ends=collections.Counter(p for w in W for p in w)
        pinpts=collections.Counter(rp(q) for r,(P,_,_) in s.pins.items() for q in set(P.values()))
        allp=set(ends)|set(pinpts)
        out=[]
        for a,b in W:
            c=sorted([p for p in allp if on(p,a,b)],key=lambda p:(abs(p[0]-a[0])+abs(p[1]-a[1])))
            pts=[a]+c+[b]; out+=list(zip(pts,pts[1:]))
        out=list(dict.fromkeys(tuple(sorted(w)) for w in out))
        ends=collections.Counter(p for w in out for p in w)
        J=[p for p in ends if ends[p]+pinpts.get(p,0)>=3]
        o=[f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{uid("sheet",s.file)}") (paper "{s.paper}")',
           f'(title_block (title "{s.title}") (date "2026-12-21") (rev "A") (company "USB-C PD hub"))','(lib_symbols']
        o+=list(s.used.values()); o.append(')')
        for a,b in out: o.append(f'(wire (pts (xy {f(a[0])} {f(a[1])}) (xy {f(b[0])} {f(b[1])})) (stroke (width 0) (type default)) (uuid "{s._id("w")}"))')
        for p in J: o.append(f'(junction (at {f(p[0])} {f(p[1])}) (diameter 0) (color 0 0 0 0) (uuid "{s._id("j")}"))')
        for it in s.items:
            if isinstance(it,str): o.append(it); continue
            _,lib,name,x,y,rot,mir,u,pr,inst,dnp,bom,pw,pn=it
            ins=' '.join(f'(path "{p}" (reference "{r}") (unit 1))' for p,r in inst)
            o.append(f'(symbol (lib_id "{lib}:{name}") (at {f(x)} {f(y)} {rot}) {"(mirror "+mir+") " if mir else ""}(unit 1) (exclude_from_sim no) (in_bom {"yes" if bom else "no"}) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid "{u}") {" ".join(pr)} '+' '.join(f'(pin "{n}" (uuid "{uid(u,n)}"))' for n in pn)+f' (instances (project "{project}" {ins})))')
        o.append(extra)
        if root: o.append('(sheet_instances '+' '.join(f'(path "{p}" (page "{n}"))' for p,n in pages)+')')
        o.append('(embedded_fonts no))')
        return '\n'.join(o)
PARTS=None
def set_parts(fn):
    global PARTS; PARTS=fn
