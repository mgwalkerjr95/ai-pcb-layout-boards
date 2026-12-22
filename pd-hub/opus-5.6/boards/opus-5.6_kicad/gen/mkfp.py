"""Writes hub.pretty. Pad geometry: TI land patterns (RYQ, RPW, DRR), Microchip 7x7 QFN56, XKB drawings."""
import os,sys,shutil
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work')); 
from schlib import uid
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); O=R+'/hub/hub.pretty'; M=R+'/hub/3d'
os.makedirs(O,exist_ok=True); os.makedirs(M,exist_ok=True)
def fp(name,desc,pads,body,court,pin1=None,model=None,mrot=0,moff=(0,0,0),silk=None,tht=False,extra=''):
    u=lambda *a: uid(name,*a)
    o=[f'(footprint "{name}" (version 20241229) (generator "pcbnew") (generator_version "9.0") (layer "F.Cu") (descr "{desc}") (attr {"through_hole" if tht else "smd"})',
     f'(property "Reference" "REF**" (at 0 {court[1]-0.8:.2f} 0) (layer "F.SilkS") (uuid "{u("r")}") (effects (font (size 0.8 0.8) (thickness 0.12))))',
     f'(property "Value" "{name}" (at 0 {court[3]+0.8:.2f} 0) (layer "F.Fab") (uuid "{u("v")}") (effects (font (size 0.8 0.8) (thickness 0.12))))']
    def line(a,b,c,d,l,w,k): o.append(f'(fp_line (start {a} {b}) (end {c} {d}) (stroke (width {w}) (type solid)) (layer "{l}") (uuid "{u(l,k,a,b,c,d)}"))')
    x1,y1,x2,y2=body
    for k,(a,b,c,d) in enumerate(((x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1))): line(a,b,c,d,'F.Fab',0.1,k)
    x1,y1,x2,y2=court
    for k,(a,b,c,d) in enumerate(((x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1))): line(a,b,c,d,'F.CrtYd',0.05,k)
    for k,s in enumerate(silk or []): line(*s,'F.SilkS',0.15,k)
    if pin1: o.append(f'(fp_circle (center {pin1[0]} {pin1[1]}) (end {pin1[0]+0.12} {pin1[1]}) (stroke (width 0.15) (type solid)) (fill solid) (layer "F.SilkS") (uuid "{u("p1")}"))')
    for k,p in enumerate(pads):
        n,x,y,w,h=p[:5]; kw=p[5] if len(p)>5 else {}
        if kw.get('drill'):
            dx,dy=kw['drill']; o.append(f'(pad "{n}" thru_hole {"oval" if w!=h else "circle"} (at {x} {y}) (size {w} {h}) (drill oval {dx} {dy}) (layers "*.Cu" "*.Mask") (uuid "{u("pad",k)}"))')
        else:
            ly=kw.get('layers','"F.Cu" "F.Paste" "F.Mask"'); sh='roundrect' if min(w,h)<=0.5 or kw.get('rr') else 'rect'
            o.append(f'(pad "{n}" smd {sh} (at {x} {y}) (size {w} {h}) (layers {ly}) {"(roundrect_rratio %.3f) "%min(0.25,0.05/min(w,h)) if sh=="roundrect" else ""}(uuid "{u("pad",k)}"))')
    if model:
        shutil.copy(f'{R}/ee/ee.3dshapes/{model}',f'{M}/{model}'); o.append(f'(model "${{KIPRJMOD}}/3d/{model}" (offset (xyz {moff[0]} {moff[1]} {moff[2]})) (scale (xyz 1 1 1)) (rotate (xyz 0 0 {mrot})))')
    o.append(extra+'(embedded_fonts no))'); open(f'{O}/{name}.kicad_mod','w').write('\n'.join(o))
def corners(x,y,l): return [s for sx in(-1,1) for sy in(-1,1) for s in((sx*x,sy*y,sx*(x-l),sy*y),(sx*x,sy*y,sx*x,sy*(y-l))) if not(sx<0 and sy<0)]
def ep(n,w,h,nx,ny,cov=0.6):
    k=(cov/(nx*ny)*w*h)**.5; pw=(w/nx)*cov**.5; ph=(h/ny)*cov**.5
    return [(n,0,0,w,h,dict(layers='"F.Cu" "F.Mask"'))]+[('',round(-w/2+w/nx*(i+.5),3),round(-h/2+h/ny*(j+.5),3),round(pw,3),round(ph,3),dict(layers='"F.Paste"',rr=1)) for i in range(nx) for j in range(ny)]
# --- QFN-56, pin 1 top left
P=[]
for i in range(14):
    d=round(-2.6+0.4*i,2)
    P+=[(str(1+i),-3.5,d,0.8,0.2),(str(15+i),d,3.5,0.2,0.8),(str(29+i),3.5,-d,0.8,0.2),(str(43+i),-d,-3.5,0.2,0.8)]
fp('Microchip_VQFN-56_7x7mm_P0.4mm_EP4.6','USB5744 VQFN-56 7x7 mm, EP 4.6 mm',P+ep('57',4.6,4.6,4,4),(-3.5,-3.5,3.5,3.5),(-4.15,-4.15,4.15,4.15),(-3.95,-3.1),'HVQFN-56_L7.0-W7.0-H0.9-P0.40-BL-EP.step',0,silk=corners(3.61,3.61,0.55))
# --- TPS55289 RYQ
P=[(str(1+i),-2.4,-0.75+0.5*i,0.6,0.25) for i in range(4)]+[('5',-2.04,1.375,0.25,0.65),('6',-1.54,1.4,0.25,0.6)]
P+=[(n,x,0,w,3.4) for n,x,w in(('7',-1.04,.25),('8',-.54,.25),('9',0,.33),('10',.54,.25),('11',1.04,.25))]
P+=[('12',1.54,1.4,0.25,0.6),('13',2.04,1.375,0.25,0.65)]+[(str(14+i),2.4,0.75-0.5*i,0.6,0.25) for i in range(4)]+[('18',2.04,-1.375,.25,.65),('19',1.54,-1.4,.25,.6),('20',-1.54,-1.4,.25,.6),('21',-2.04,-1.375,.25,.65)]
fp('TI_RYQ0021A_VQFN-HR-21_3x5mm','TPS55289 VQFN-HR-21 5x3 mm (TI RYQ0021A)',P,(-2.5,-1.5,2.5,1.5),(-2.95,-1.95,2.95,1.95),(-2.95,-1.15),silk=[s for s in corners(2.61,1.82,0.3)])
# --- TPS25947 RPW
P=[]
for n,sx,sy in(('1',-1,-1),('4',-1,1),('7',1,1),('10',1,-1)): P+=[(n,sx*.9,sy*.7,.6,.3),(n,sx*.725,sy*.875,.25,.65)]
P+=[('2',-.9,-.225,.6,.25),('3',-.9,.225,.6,.25),('8',.9,.225,.6,.25),('9',.9,-.225,.6,.25),('5',-.25,0,.3,2.4),('6',.25,0,.3,2.4)]
fp('TI_RPW0010A_VQFN-HR-10_2x2mm','TPS25947xx VQFN-HR-10 2x2 mm (TI RPW0010A)',P,(-1,-1,1,1),(-1.45,-1.45,1.45,1.45),(-1.35,-1.05),'VQFN-10_L2.0-W2.0-P0.45-TL.step')
# --- LMR51450 DRR
P=[(str(1+i),-1.41,-1.25+.5*i,.62,.25) for i in range(6)]+[(str(7+i),1.41,1.25-.5*i,.62,.25) for i in range(6)]
fp('TI_DRR0012_WSON-12_3x3mm_P0.5mm','LMR51450 WSON-12 3x3 mm (TI DRR0012)',P+ep('13',1.3,2.5,1,2,.7),(-1.5,-1.5,1.5,1.5),(-1.97,-1.75,1.97,1.75),(-2.05,-1.5),'WSON-12_L3.0-W3.0-P0.50-TL-EP-2.step',silk=[(-1.5,1.62,1.5,1.62),(-1.5,-1.62,1.5,-1.62)])
# --- USB-A, opening +y; mating face y=12.92
P=[(n,x,-.58,.7,1.6) for n,x in(('9',-4),('1',-3),('8',-2),('2',-1),('7',0),('3',1),('6',2),('4',3),('5',4))]+[(n,x,.58,1.2,3.0,dict(drill=(.65,2.5))) for n,x in(('10',-6.4),('11',6.4))]
fp('USB3_A_XKB_U231-091N-4BLRA00-F','USB 3.0 type A receptacle, SMD, XKB U231-091N-4BLRA00-F',P,(-6.55,-1.28,6.55,12.92),(-7.25,-1.65,7.25,13.1),None,'USB-3.0-SMD_XKB_231-091N-4BLRA00-F.step',moff=(0,-12.3,4.1),silk=[(-6.67,2.3,-6.67,12.5),(6.67,2.3,6.67,12.5)])
# --- DC jack, mouth towards -x
P=[('5',3,-2.4,1.6,4.2,dict(drill=(1.0,3.6))),('4',.05,2.4,3.8,1.6,dict(drill=(3.2,1.0))),('3',-3,-2.4,1.6,3.8,dict(drill=(1.0,3.2)))]
fp('DC_Jack_XKB_DC-005R-8A-2.5','DC jack 5.5/2.5 mm, 30 V 8 A, XKB DC-005R-8A-2.5',P,(-10.7,-6.9,3.7,2.1),(-10.9,-7.1,4.1,3.45),None,'DC-IN-TH_DC-005R-8A-2.5.step',moff=(-3.5,2.45,0),silk=[(3.82,-.1,3.82,2.2),(3.82,-7.02,3.82,-4.7),(-10.4,-7.02,3.82,-7.02),(-10.4,2.22,-2.1,2.22),(2.2,2.22,3.82,2.22)],tht=True)
# --- copies of the KiCad library footprints this board uses, with silkscreen strokes at JLCPCB's 0.15 mm minimum
import re
def liblocal():
    import design; FP='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
    for n in sorted(set(design.SRC.values())|{'MountingHole:MountingHole_3.2mm_M3'}):
        l,f=n.split(':')
        if l=='hub': continue
        t=open(f'{FP}{l}.pretty/{f}.kicad_mod').read(); i=0; o=''
        for m in re.finditer(r'\n\t\((fp_line|fp_poly|fp_circle|fp_arc|fp_rect)\n.*?\n\t\)',t,re.S):
            b=m[0]
            if '"F.SilkS"' in b: b=re.sub(r'\(width ([\d.]+)\)',lambda w:'(width 0.15)' if 0<float(w[1])<.15 else w[0],b)
            o+=t[i:m.start()]+b; i=m.end()
        t=o+t[i:]
        if '12401610E4' in f:   # JLCPCB: no non-plated slot under 1.0 mm. Peg is 0.40 mm, so a round 0.65 mm hole still clears it.
            a=t; t=re.sub(r'np_thru_hole oval(\s+\(at 3\.6 -4\.36\)\s+)\(size 0\.95 0\.65\)(\s+)\(drill oval 0\.95 0\.65\)',r'np_thru_hole circle\1(size 0.65 0.65)\2(drill 0.65)',t); assert t!=a
        open(f'{O}/{f}.kicad_mod','w').write(t)
if __name__=='__main__': liblocal()
