from book import *
import itertools
root=uid('AtlasRoot');lib={};items=[];sn=0
def font(sz=1,just='',b=False,hide=False):
 return f'(effects (font (size {sz} {sz})'+(' (bold yes)' if b else '')+')'+(f'(justify {just})' if just else '')+(' (hide yes)' if hide else '')+')'
def prop(name,v,x=0,y=0,h=False,sz=1.02,a=0):
 return f'(property "{name}" "{v}" (at {x:.4f} {y:.4f} {a}) {font(sz,hide=h)})'
def line(pts,w=.23,fill='none'):
 return '(polyline (pts '+''.join(f'(xy {x:.5f} {y:.5f})' for x,y in pts)+f')(stroke(width {w})(type default))(fill(type {fill})))'
def ps(o):
 d={p.i:p for p in o.ps if p.i};return list(d.values())
def small(o):return len(ps(o))<=2
def points(o):
 if small(o):
  return [(p,-5.08 if i==0 else 5.08,0,i*180) for i,p in enumerate(ps(o))]
 out=[];a=ps(o);nn=(len(a)+1)//2
 if o.r=='U5' or o.r=='U6':
  a=[a[i-1] for i in list(range(1,29))+list(range(29,58))]
 for i,p in enumerate(a):
  k=int(i>=nn);j=i%nn
  out.append((p,(-19.05 if k==0 else 19.05),((nn-1)//2-j)*2.54,180*k))
 return out
def kind(o,p):
 if o.r[0]!='U':return 'passive'
 if p.name in ('XO','IANA','GATE','SD_VCC','VCCOUT','DIR','PG','FLTn','FLGn','INTn','CLK','OUT'):return 'open_collector' if p.name in ('FLTn','INTn','FLGn','PG','DIR') else 'output'
 if p.name in ('XI','EN','MODE','OEn','SEL','FB','ILIM','RBIAS','OVP','BOOT','BOOT1','BOOT2','SCL','ADD','ADDR','PORT','VBUS_DET','EN_CCn','EN_MUXn','RESETn','CFG_BC','CFG_NR','ISENSE','ISP','ISN'):return 'input'
 if p.name.startswith(('GND','VS','VDD','EP','VIN','PGND','AGND','VCC','DVDD','AVDD','VBAT','VREF')):return 'passive'
 return 'bidirectional'
def libid(o):
 if small(o):
  return {'H':'Mount','R':'Resistor','L':'Inductor','C':'Capacitor','D':'Diode','F':'Fuse'}[o.r[0]]+('_LED' if o.fp=='LED_0603' else '_polar' if o.fp.startswith('Al_') else '')
 return re.sub('[^a-zA-Z0-9_]','_',o.mpn)
def symbol(o):
 key=libid(o);pre=o.r[0];pts=points(o);draw='';m=small(o)
 if key in lib:return
 if m:
  if pre in 'RF':
   draw=line([(-2.54,0),(-2.54,.93),(2.54,.93),(2.54,-.93),(-2.54,-.93),(-2.54,0)])
   if pre=='F':draw+=line([(-2.54,0),(2.54,0)],.15)
  if pre=='C':
   for s in [-1,1]:draw+=line([(s*2.54,0),(s*.48,0)])+line([(s*.48,-1.55),(s*.48,1.55)],.34)
   if o.fp.startswith('Al_'):draw+=line([(-2.3,1.12),(-1.3,1.12)],.17)+line([(-1.8,.62),(-1.8,1.62)],.17)
  if pre=='L':
   for i in range(4):draw+=f'(arc(start {-2.54+i*1.27} 0)(mid {-1.905+i*1.27} 0.79)(end {-1.27+i*1.27} 0)(stroke(width 0.24)(type default))(fill(type none)))'
  if pre=='D':
   draw=line([(-2.54,0),(2.54,0)])+line([(-1.1,-1.25),(-1.1,1.25)])+line([(-1.1,0),(1.1,-1.25),(1.1,1.25),(-1.1,0)])
   if o.fp.startswith('LED'):
    for k in (0,1):draw+=line([(k-.5,1.15),(k+.3,1.95),(k-.2,1.9)],.15)
  if pre=='H':draw='(circle(center 0 0)(radius 2.1)(stroke(width 0.33)(type default))(fill(type none)))'
 else:
  t=max(p[2] for p in pts)+2.54;b=min(p[2] for p in pts)-2.54
  draw=f'(rectangle(start -15.24 {t})(end 15.24 {b})(stroke(width .3)(type default))(fill(type background)))'
  draw+=f'(text "{o.fp[:17]}" (at 0 {(b+t)/2} 90) {font(.85)})' if t-b>20 else ''
 pins=''
 for p,x,y,a in pts:
  pins+=f'(pin {kind(o,p)} line(at {x} {y:.3f} {a})(length {2.54 if m else 3.81})(name "{p.name}" {font(1.05)})(number "{p.i}" {font(.91)}))\n'
 opt='(pin_numbers hide)(pin_names (offset .9) hide)' if m else '(pin_names(offset 1.016))'
 lib[key]=f'(symbol "Atlas:{key}" {opt}(exclude_from_sim no)(in_bom yes)(on_board yes){prop("Reference",pre,0,3.81)}{prop("Value",key,0,-3.81)} (symbol "{key}_0_1" {draw})(symbol "{key}_1_1" {pins}))'
def circuit(o,x,y,idx):
 symbol(o);pts=points(o);key=libid(o);r=o.r
 t=max([p[2] for p in pts]+[0]);b=min([p[2] for p in pts]+[0])
 m=small(o)
 props=prop('Reference',r,x,y-t-(3.5 if m else 5),False,1.16)+prop('Value',o.v,x,y-b+(3.35 if m else 5),False,1.05)
 props+=prop('Footprint','Atlas:'+o.fp,x,y,True)+prop('MPN',o.mpn,x,y,True)+prop('LCSC',o.lc,x,y,True)
 ids=''
 for p,u,v,a in pts:
  X=round(x+u,4);Y=round(y-v,4);end=round(X+(-2.54 if a==0 else 2.54),4)
  ids+=f'(pin "{p.i}" (uuid "{uid(r+"pin"+p.i)}"))'
  if p.n=='-':items.append(f'(no_connect(at {X} {Y})(uuid "{uid(r+"nc"+p.i)}"))');continue
  items.append(f'(wire(pts(xy {X} {Y})(xy {end} {Y}))(stroke(width 0)(type default))(uuid "{uid(r+"w"+p.i)}"))')
  items.append(f'(global_label "{p.n}" (shape bidirectional)(at {end} {Y} {180-a}) {font(1.00,"right" if a==0 else "left")}(uuid "{uid(r+"l"+p.i)}"))')
 items.append(f'(symbol(lib_id "Atlas:{key}")(at {x} {y} 0)(unit 1)(exclude_from_sim no)(in_bom yes)(on_board yes)(dnp no)(uuid "{uid(r)}"){props}{ids}(instances(project "Atlas"(path "/{root}/{sheetid(o)}"(reference "{r}")(unit 1)))))')
def txt(x,y,t,sz=1.4,b=False):
 items.append(f'(text "{t}" (exclude_from_sim no)(at {x} {y} 0){font(sz,"left",b)}(uuid "{uid(str(sn)+str(x)+str(y)+t)}"))')
def rule(x,y,X,w=.34):
 items.append(f'(polyline (pts(xy {x} {y})(xy {X} {y}))(stroke(width {w})(type solid)(color 20 112 119 1))(fill(type none))(uuid "{uid(str(sn)+str(x)+str(y)+"rule")}"))')
def save(name,page,title):
 f=out/(name+'.kicad_sch');idx=page-1
 s=f'''(kicad_sch(version 20231120)(generator "eeschema")(uuid "{uid('doc'+str(idx)) if idx else root}")(paper "A3")
 (title_block (title "ATLAS    /    {title}") (date "2026-12-18")(rev "A0")(company "USB 3.2 Gen 1   /   105 W"))
 (lib_symbols '''+'\n'.join(lib.values())+')\n'+'\n'.join(items)+ ('\n(sheet_instances(path "/" (page "1")))' if page==1 else '')+')'
 f.write_text(s);items.clear()
def header(k,title,d):
 txt(17,19,'ATLAS    /    '+f'{k:02}      '+title,2.55,True);txt(17,26,d,1.45);rule(17,31,401,.55)
header(0,'USB 3.2 Gen 1 hub     /     105 W','24 V DC input    /    2 × 45 W USB Power Delivery    /    2 × 7.5 W CDP    /    SD UHS-I')
for i,(name,title) in enumerate(zip(sheetnames,titles)):
 x=19+((i%3)*128);y=50+int(i/3)*59
 if i==6:x=147
 items.append(f'(sheet(at {x} {y})(size 107 35)(stroke(width .4)(type solid))(fill(color 232 244 244 1))(uuid "{uid("sheet"+str(i+1))}")(property "Sheetname" "{i+1:02}  {title}" (at {x} {y-3} 0){font(1.8,"left",True)})(property "Sheetfile" "{name}.kicad_sch" (at {x} {y+38} 0){font(1.22,"left")})(instances(project "Atlas"(path "/{root}"(page "{i+2}")))))')
 for j,t in enumerate([['J1    →    F1    →    Q1    →    VIN24','U1   5 V       U2   1.2 V       U3   3.3 V'],['J2 host    →    U4    →    U5 upstream','J3 and J4    ←    U6 ports 1 and 2'],['U5   P1   SD           P2   U6 upstream','U5   P3   USB-C 1    P4   USB-C 2'],['U5 port 1    →    U7    →    J7','U8 supplies the local reader rails'],['U13    →    Q2 / Q3    →    J5','U11 data mux     U12 protection'],['U16    →    Q4 / Q5    →    J6','U14 data mux     U15 protection'],['U17    STM32G0B1CBT6     J8   SWD','Two UCPD interfaces and nine LEDs']][i]):
  txt(x+6,y+12+10*j,t,1.65)
txt(19,171,'INTERFACES',1.67,True);txt(19,180,'PC_VBUS feeds sensing only.',1.5);txt(19,187,'The power converters run from VIN24.',1.5);txt(19,194,'USB-C source control requires firmware.',1.5)
txt(275,171,'READING THE DRAWINGS',1.67,True);txt(275,180,'Global labels join across sheets.',1.5);txt(275,187,'TXC and RXC denote capacitor inputs.',1.5);txt(275,194,'SS polarity swaps are listed in the checks.',1.5)
rule(18,218,401);txt(19,229,'HOST   →   U5   →   U6      /      Two downstream hub tiers share one 5 Gb/s upstream link.',1.8,True)
txt(19,241,'The two PD sources are independent. Default to VBUS off and advertise only the four specified fixed PDOs.',1.55)
txt(19,250,'A0 engineering prototype     /     See the verification report before ordering or energizing the board.',1.55)
save('Atlas',1,'System index')
full={}
for idx,name in enumerate(sheetnames,1):
 sn=idx;lib.clear();header(idx,titles[idx-1],subs[idx-1])
 oo=[o for o in parts.values() if page(o)==idx];big=[o for o in oo if not small(o)];little=[o for o in oo if small(o)]
 big.sort(key=lambda o:-len(ps(o)))
 y=36
 for j in range(0,len(big),4):
  row=big[j:j+4];H=max((ceil(len(ps(o))/2)-1)*2.54+14 for o in row)
  for i,o in enumerate(row):
   x=round((16+388/len(row)*(i+.5))/1.27)*1.27
   circuit(o,round(x,2),round(round((y+H/2)/1.27)*1.27,2),idx)
  y+=H+4
 txt(17,y+2, ['Filtering, feedback and startup','Host sense, port bulk and ESD','Clock loads, bypass, straps and 100 nF transmitter coupling','Reference, clock, local rails and SD termination','Source protection, regulation and ESD','Source protection, regulation and ESD','Bypass, reset, bus bias and active-low indicators'][idx-1].upper(),1.32,True)
 rule(17,y+6,401)
 cols=6 if len(little)>34 else 5;rows=ceil(len(little)/cols);dy=min(18, floor((254-y-10)/rows/1.27)*1.27)
 assert dy>=10,(idx,y,dy,len(little))
 for i,o in enumerate(little):circuit(o,round(round((16+388/cols*((i%cols)+.5))/1.27)*1.27,2),round(round((y+10+dy*(i//cols+.5))/1.27)*1.27,2),idx)
 full.update(lib);save(name,idx+1,titles[idx-1])
(out/'Atlas.kicad_sym').write_text('(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")\n'+'\n'.join(full.values()).replace('"Atlas:','"')+')')
(out/'sym-lib-table').write_text(open('symlib').read())
