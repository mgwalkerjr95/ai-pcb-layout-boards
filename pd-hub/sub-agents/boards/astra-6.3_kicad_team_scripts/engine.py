from design import *
import sexpdata as sex
from sexpdata import Symbol as S, dumps
import uuid, json, csv, os, sys, itertools, functools
def uid(s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'orbit-hub/'+s))
def q(s):
    return json.dumps(str(s),ensure_ascii=False)
def get(a,k,default=None):
    return next((p for p in a if isinstance(p,list) and str(p[0])==k),default)
def lst(a,k):
    return [p for p in a if isinstance(p,list) and str(p[0])==k]
def rnd(n):
    return round(n,5)+0
def xy(p,x,y):
    c,s=round(math.cos(math.radians(p.rot))),round(math.sin(math.radians(p.rot)))
    if p.side=='B':y=-y
    return rnd(p.x+x*c+y*s),rnd(p.y-x*s+y*c)
def pt(x,y):
    return f'{rnd(x)} {rnd(y)}'
def cat(p):
    n=int(re.search(r'\d+',p.ref)[0])
    return n//100
pages=['','Power','Hub','Reader','Host','Ports','Source1','Source2','Control']
def page(p):
    return pages[cat(p)]
def schid(p):
    return '/'+uid(page(p))+'/'+uid(p.ref)
@dataclass
class Pad:
    p:Part
    num:str
    x:float
    y:float
    w:float
    h:float
    z:int
    shape:str
    drill:object
    net:str
    @property
    def key(self):
        return self.p.ref+'.'+self.num
pads=[]
def readfp(p):
    if isinstance(p.fp,str):
        l,n=p.fp.split(':')
        a=sex.loads((lib/(l+'.pretty')/(n+'.kicad_mod')).read_text())
        return a
    a=[S('footprint'),p.fp.name]
    for t in p.fp.pads:
        num,x,y,w,h,*o=t
        dr=o[0] if o else None
        sh=o[1] if len(o)>1 else ('oval' if dr and w!=h else 'circle' if dr else 'rect')
        if num is None:num=''
        b=[S('pad'),str(num),S(('thru_hole' if str(num) else 'np_thru_hole') if dr else 'smd'),S(sh),[S('at'),x,y],[S('size'),w,h]]
        if dr:
            b.append([S('drill'),S('oval'),*dr] if isinstance(dr,(tuple,list)) else [S('drill'),dr])
        b.append([S('layers'),'*.Cu','*.Mask'] if dr else [S('layers'),'F.Cu','F.Mask','F.Paste'])
        if sh=='roundrect':b.append([S('roundrect_rratio'),0.2])
        if p.ref.startswith('U') and p.pins.get(str(num))=='GND' and min(w,h)>=1.0 and w*h>1.5:
            get(b,'layers').remove('F.Paste')
            nx=math.ceil(w/1.3);ny=math.ceil(h/1.3)
            for i in range(nx):
                for j in range(ny):
                    a.append(sex.loads(f'(pad "" smd rect (at {pt(x+w*((i+.5)/nx-.5),y+h*((j+.5)/ny-.5))}) (size {pt(.79*w/nx,.79*h/ny)}) (layers "F.Paste"))'))
        a.append(b)
    a.append([S('fp_rect'),[S('start'),*p.fp.box[:2]],[S('end'),*p.fp.box[2:]],[S('stroke'),[S('width'),0.1],[S('type'),S('solid')]],[S('fill'),S('none')],[S('layer'),'F.Fab']])
    return a
def flip(a):
    for v in a:
        if isinstance(v,list):
            k=str(v[0])
            if k in ('start','mid','end','center','xy','at','offset') and len(v)>2 and isinstance(v[2],(int,float)):v[2]=-v[2]
            elif k in ('layers','layer'):
                for i in range(1,len(v)):
                    if isinstance(v[i],str) and v[i].startswith('F.'):v[i]='B.'+v[i][2:]
            else:flip(v)
def makefp(p):
    import fpmod
    a=readfp(p)
    fpmod.courtyard(a)
    fpmod.output(p,a)
    if p.side=='B':flip(a)
    side=p.side
    out=f'(footprint {q(p.footprint)} (layer "{side}.Cu") (uuid "{uid("pcb"+p.ref)}") (at {pt(p.x,p.y)} {p.rot})\n'
    for k,v in [('Reference',p.ref),('Value',p.value),('MPN',p.mpn),('LCSC',p.lcsc),('Description',p.desc),('Datasheet',p.url)]:
        if not v: continue
        hide='(hide yes)' if k!='Reference' else ''
        out+=f'(property "{k}" {q(v)} (at 0 0 {p.rot}) (layer "{side}.Fab") {hide} (effects (font (size 0.55 0.55) (thickness 0.09)) {"(justify mirror)" if side=="B" else ""}))\n'
    out+=f'(path "{schid(p)}")\n'
    for b in a:
        if not isinstance(b,list): continue
        k=str(b[0])
        if k=='pad':
            num=str(b[1])
            net=p.pins.get(num)
            if not num:net=None
            if net:b.append([S('net'),nets[net],net])
            elif num:
                no=f'unconnected-({p.ref}-{p.names.get(num,"~")}-Pad{num})'
                no=no.replace("/","{slash}")
                if no not in nets:nets[no]=len(nets)+1
                b.append([S('net'),nets[no],no])
            if num and p.names.get(num):
                b.append([S('pinfunction'),str(p.names[num])]);b.append([S('pintype'),'passive' if net else 'passive+no_connect'])
            at=get(b,'at')
            x,y=at[1:3]
            if side=='B':y=-y
            if p.ref in ('J400','J500','J510') and num.startswith('B'):get(b,'size')[1:]=[.70,.70]
            w,h=get(b,'size')[1:]
            r=(at[3] if len(at)>3 else 0)*(1 if side=='F' else -1)+p.rot
            at[3:]=[r]
            if r%180:w,h=h,w
            dr=get(b,'drill')
            lay=get(b,'layers')[1:]
            if 'F.Cu' in lay or 'B.Cu' in lay or '*.Cu' in lay:
                pads.append(Pad(p,num,*xy(p,x,y),w,h,2 if dr else int(side=='B'),str(b[3]),dr[-1] if dr else 0,net))
            out+=dumps(b)+'\n'
        if k in ('fp_line','fp_arc','fp_circle','fp_rect','fp_poly') and str(get(b,'layer')[1]).endswith(('.Fab','.CrtYd')):
            out+=dumps(b)+'\n'
        if k in ('model','attr'):out+=dumps(b)+'\n'
    p.nums=list(dict.fromkeys(b.num for b in pads if b.p==p and b.num))
    if set(p.pins)-set(p.nums): print('MISSING PADS',p.ref,set(p.pins)-set(p.nums))
    return out+')\n'
def load(files):
    global nets,footprints
    for name in files:
        if Path(name+'.py').exists():__import__(name)
    if Path('adjust.py').exists():__import__('adjust')
    nets={k:i+1 for i,k in enumerate(sorted(set(n for p in parts.values() for n in p.pins.values() if n)))}
    footprints=''.join(makefp(p) for p in parts.values())
    print(len(parts),'components',len(pads),'pads',len(nets),'nets')
    for n in nets:
        nodes=[b for b in pads if b.net==n]
        if not n.startswith('unconnected-') and len(nodes)<2:print('single',n,[b.key for b in nodes])
    with open('pads.txt','w') as f:
        for b in pads:
            print(b.key,b.net or '-',b.x,b.y,b.w,b.h,b.z,b.shape,b.drill,file=f)
        for b in pads:
            if b.key in ['J400.A7','J500.A7','J510.A7','J400.A5','J500.A5','J510.A5']:
                print('Fixed',b.net,b.x,round(b.y,1),.45,.45,2,'circle',.2,file=f)
        for n,start,end in cross:
            print('Link',n,*end,.45,.45,2,'circle',.2,file=f)
            x,y=start; u,v=end
            for i in range(-5,50):
                for j in range(-6,8):
                    if abs(j)>4:continue
                    print('Barrier','-',x+(.1*i if u>x else -.1*i),y+.1*j+(.7 if v<10 else -.7),.1,.1,0,'rect',0,file=f)
        for x,y in corners:print('M3 -',x,y,6.8,6.8,2,'circle',3.2,file=f)
cross=[('C1_CC1',(13.3,70.8),(17.4,70.8)),('C2_CC1',(85.3,70.8),(89.4,70.8)),('H_CC1',(45.8,9.2),(41.7,9.2))]
corners=[(4,4),(96,4),(4,76),(96,76)]
project='Orbit'
def header():
    s='''(kicad_pcb (version 20240108) (generator "pcbnew")
(general (thickness 1.6))
(paper "A4")
(title_block (title "ORBIT   /   105 W USB 3.2 Gen 1 hub") (rev "A0") (comment 1 "JLC04161H-7628   /   Engineering review"))
(layers (0 "F.Cu" signal) (1 "In1.Cu" power) (2 "In2.Cu" power) (31 "B.Cu" signal)
(32 "B.Adhes" user "B.Adhesive") (33 "F.Adhes" user "F.Adhesive") (34 "B.Paste" user) (35 "F.Paste" user) (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user) (46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard") (48 "B.Fab" user) (49 "F.Fab" user))
(setup (stackup
(layer "F.SilkS" (type "Top Silk Screen"))
(layer "F.Paste" (type "Top Solder Paste"))
(layer "F.Mask" (type "Top Solder Mask") (thickness 0.0152) (epsilon_r 3.8))
(layer "F.Cu" (type "copper") (thickness 0.035))
(layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "FR4 7628") (epsilon_r 4.4))
(layer "In1.Cu" (type "copper") (thickness 0.0152))
(layer "dielectric 2" (type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.6))
(layer "In2.Cu" (type "copper") (thickness 0.0152))
(layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "FR4 7628") (epsilon_r 4.4))
(layer "B.Cu" (type "copper") (thickness 0.035))
(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.0152) (epsilon_r 3.8))
(layer "B.Paste" (type "Bottom Solder Paste"))
(layer "B.SilkS" (type "Bottom Silk Screen"))
(copper_finish "ENIG") (dielectric_constraints yes))
(pad_to_mask_clearance 0))
(net 0 "")
'''
    for k,i in nets.items():s+=f'(net {i} {q(k)})\n'
    s+='(gr_rect (start 0 0) (end 100 80) (stroke (width 0.05) (type solid)) (fill none) (layer "Edge.Cuts"))\n'
    for i,(x,y) in enumerate(corners):
        s+=f'''(footprint "Orbit:MountingHole_3.2mm_M3" (layer "F.Cu") (at {x} {y})
        (property "Reference" "H{i+1}" (at 0 -4) (layer "F.Fab") (hide yes))
        (property "Value" "M3" (at 0 4) (layer "F.Fab") (hide yes))
        (attr exclude_from_pos_files exclude_from_bom board_only)
        (fp_circle (center 0 0) (end 3.25 0) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS"))
        (pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask")))\n'''
    return s
def zone(net,layer,points,priority=0,clearance=.21):
    if net not in nets:return ''
    polygon=' '.join(f'(xy {pt(x,y)})' for x,y in points)
    return f'''(zone (net {nets[net]}) (net_name {q(net)}) (layer "{layer}") (hatch edge 0.5) (priority {priority})
    (connect_pads yes (clearance {clearance})) (min_thickness 0.15)
    (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.3))
    (polygon (pts {polygon})))\n'''
def track(n,x1,y1,x2,y2,z,w):
    if n not in nets:return ''
    return f'(segment (start {pt(x1,y1)}) (end {pt(x2,y2)}) (width {w}) (layer "{["F","B","In2","In1"][z]}.Cu") (net {nets[n]}))\n'
def via(n,x,y,d=.45,dr=.2):
    if n not in nets:return ''
    return f'(via (at {pt(x,y)}) (size {d}) (drill {dr}) (layers "F.Cu" "B.Cu") (net {nets[n]}))\n'
def board(routes='',zones='',silk=''):
    s=header()+footprints+routes+silk
    for layer in ('In1.Cu','In2.Cu'):
        s+=zone('GND',layer,[(0,0),(100,0),(100,80),(0,80)])
    Path(project+'.kicad_pcb').write_text(s+zones+')\n')
    nc=dict(clearance=.1,track_width=.15,via_diameter=.45,via_drill=.2,diff_pair_gap=.15,diff_pair_width=.25,diff_pair_via_gap=.25,microvia_diameter=.3,microvia_drill=.1)
    settings={'board':{'design_settings':{'rules':dict(min_clearance=.1,min_track_width=.1,min_via_diameter=.45,min_through_hole_diameter=.2,min_via_annular_width=.1,min_hole_clearance=.2,min_hole_to_hole=.2,min_copper_edge_clearance=.25,min_silk_clearance=.15,min_text_height=.8,min_text_thickness=.12),'track_widths':[0,.1,.12,.15,.25,.26,.3,.5,.8,1,1.5,2],'via_dimensions':[dict(diameter=.45,drill=.2)]}},'net_settings':{'classes':[dict(name='Default',**nc),dict(nc,name='USB90',track_width=.25),dict(nc,name='Power',track_width=1.0)],'netclass_patterns':[dict(netclass='USB90',pattern=k) for k in ['*_P','*_N','*_DP','*_DM']]+[dict(netclass='Power',pattern=k) for k in ['VIN','+5V','*_VBUS','*_SW1','*_SW2']]},'meta':{'filename':project+'.kicad_pro','version':1}}
    Path(project+'.kicad_pro').write_text(json.dumps(settings,indent=2))
if __name__=='__main__':
    load(sys.argv[1:] or ['usb','mcu','rails','pd','hubs'])
    board()
