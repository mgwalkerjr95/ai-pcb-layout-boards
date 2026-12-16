from layout import *
doc=[];defs={};used=set();root=uid('sheet')
def add(s):doc.append(s)
def mm(i):return str(round(i*1.27,4))
def loc(x,y):return mm(x)+' '+mm(y)
def eff(h=1,just='',hide='',bold=False):return f'(effects(font(size {mm(h)} {mm(h)}){"(bold yes)" if bold else ""}){("(justify "+just+")") if just else ""} {hide})'
def text(t,x,y,h=1.1,bold=False,color='25 62 78'):
 add(f'(text "{t}"(at {loc(x,y)} 0)(effects(font(size {mm(h)} {mm(h)})(color {color} 1){"(bold yes)" if bold else ""})(justify left)))')
def line(x,y,u,v,w=.28):
 add(f'(polyline(pts(xy {loc(x,y)})(xy {loc(u,v)}))(stroke(width {w})(type solid)(color 38 111 125 1))(fill(type none)))')
def wire(x,y,u,v):
 add(f'(wire(pts(xy {loc(x,y)})(xy {loc(u,v)}))(stroke(width 0)(type default)))')
def label(n,x,y,side=-1):
 if n is None:add(f'(no_connect(at {loc(x,y)}))');return
 a=180 if side<0 else 0
 add(f'(global_label "{n}"(shape passive)(at {loc(x,y)} {a}){eff(.92,"right" if a else "left")})')
def dot(x,y):add(f'(junction(at {loc(x,y)})(diameter 0)(color 0 0 0 0))')
def symline(*p,w=.27):
 return '(polyline(pts '+' '.join('(xy '+loc(x,-y)+')' for x,y in p)+f')(stroke(width {w})(type default))(fill(type none)))'
def box(x,y,u,v):
 return f'(rectangle(start {loc(x,-y)})(end {loc(u,-v)})(stroke(width .28)(type default))(fill(type background)))'
def define(ref,name,x,y,body,pinlist,refpos,valpos,hide=False):
 flag=ref.startswith('#')
 if flag: v='PWR_FLAG';mp='';key=''
 else:
  v,mp,key,names,ns,*_=parts[ref]
  assert set(names)==set(str(k) for k,*_ in pinlist),(ref,set(names)-set(str(k) for k,*_ in pinlist))
  key='Kestrel:'+key
  assert ref not in used
  used.add(ref)
 sym='Kestrel:'+name
 pins='';ids=''
 for k,px,py,angle,length in pinlist:
  k=str(k)
  fn='~' if flag else names[k]
  tp='power_out' if flag else electrical(ref,k)
  pins+=f'(pin {tp} line(at {loc(px,-py)} {angle})(length {mm(length)})(name "{fn}" {eff(.94)})(number "{k}" {eff(.85)}))'
  ids+=f'(pin "{k}" (uuid "{uid(ref+"_"+k)}"))'
 if name not in defs:
  defs[name]=f'''(symbol "{name}" (pin_names(offset 1.0)) {"(pin_numbers hide)" if hide else ""} (in_bom {"no" if flag else "yes"})(on_board {"no" if flag else "yes"})
  (property "Reference" "{ref[0] if not flag else '#FLG'}"(at 0 3.81 0){eff()})
  (property "Value" "{name}"(at 0 -3.81 0){eff()})
  (symbol "{name}_0_1" {body})(symbol "{name}_1_1" {pins}))'''
 props=''
 for attr,val,pos,h in [('Reference',ref,refpos,1),('Value',v,valpos,1),('Footprint',key,None,1),('Manufacturer part',mp,None,1)]:
  u,t,*jj=pos or (0,0)
  props+=f'(property "{attr}" "{val}"(at {loc(x+u,y+t)} 0){eff(h,jj[0] if jj else "","(hide yes)" if not pos else "",attr=="Reference")})'
 add(f'''(symbol(lib_id "{sym}")(at {loc(x,y)} 0)(unit 1)(in_bom {"no" if flag else "yes"})(on_board {"no" if flag else "yes"})(dnp no)(uuid "{uid(ref)}"){props}{ids}
 (instances(project "Kestrel"(path "/{root}"(reference "{ref}")(unit 1)))))''')
def chip(ref,name,x,y,w,L,R,pitch=4):
 ns=parts[ref][4];h=(max(len(L),len(R))-1)*pitch/2+3
 body=box(-w,-h,w,h);pins=[]
 for side,kk in [(-1,L),(1,R)]:
  for j,k in enumerate(kk):
   yy=round(-h+3+j*pitch)
   if k==None:continue
   xx=side*(w+4)
   pins.append((k,xx,yy,0 if side<0 else 180,4))
   n=ns[str(k)]
   if n:
    wire(x+xx,y+yy,x+xx+side*3,y+yy)
    label(n,x+xx+side*3,y+yy,side)
   else:label(None,x+xx,y+yy)
 define(ref,name,x,y,body,pins,(-w,-h-2,'left'),(w,-h-2,'right'))
def two(ref,x,y,vertical=False,labels=True):
 kind=ref[0];b=''
 if kind=='R':b=box(-2.6,-.9,2.6,.9)
 elif kind=='C':
  for t in [-.55,.55]:
   b+=symline((t,-1.5),(t,1.5),w=.42)+symline((t,0),(t*5,0))
 else:
  for j in [-2.1,-.7,.7,2.1]:
   b+=f'(arc(start {loc(j-.7,0)})(mid {loc(j,.7)})(end {loc(j+.7,0)})(stroke(width .32)(type default))(fill(type none)))'
 if vertical:
  assert kind=='C'
  b=''
  for t in [-.55,.55]:b+=symline((-1.5,t),(1.5,t),w=.42)+symline((0,t),(0,t*5))
  define(ref,'C_vertical',x,y,b,[(1,0,-4,270,1.25),(2,0,4,90,1.25)],(2.1,-1.2,'left'),(2.1,1.2,'left'),True)
  return
 length={'C':1.25,'R':1.4,'L':1.2}[kind]
 define(ref,kind,x,y,b,[(1,-4,0,0,length),(2,4,0,180,length)],(0,-2.65),(0,2.75),True)
 if labels:
  for s,k in [(-1,'1'),(1,'2')]:
   wire(x+s*4,y,x+s*8,y);label(parts[ref][4][k],x+s*8,y,s)
def bank(refs,x,y,step=13):
 first=x-6;last=x+step*(len(refs)-1)
 n=parts['C'+str(refs[0])][4]['1']
 for j,r in enumerate(refs):
  xx=x+j*step;ref='C'+str(r)
  assert parts[ref][4]['1']==n
  two(ref,xx,y,True)
  for a in [-1,1]:
   wire(xx,y+4*a,xx,y+6*a)
   wire(first if not j else xx-step,y+6*a,xx,y+6*a)
   if xx!=last:dot(xx,y+6*a)
 label(n,first,y-6);label(G,first,y+6)
def title(s,x,y,w):
 text(s,x,y,1.5,True);line(x,y+3,x+w,y+3,.38)
text('K E S T R E L',15,15,2.8,True)
text('USB-C to NVMe   /   USB 3.2 Gen 2   +   PCIe Gen 3 ×2',69,15,1.65)
text('A1     /     ENGINEERING PROTOTYPE      •      110 × 28 mm      •      4 LAYERS',348,15,1.16,True)
line(15,20,452,20,.6)
title('01    /    USB-C upstream',15,26,112)
title('02    /    Bridge and PHY',137,26,119)
title('03    /    PCIe to M.2    •    M key, 2280',266,26,186)
chip('J1','USB_C_24',54,66,14,['A'+str(j) for j in range(1,13)]+['SH'],['B'+str(j) for j in range(1,13)],4.5)
chip('U4','TPS22975',104,54,8,[1,2,3,4],[8,7,6,5,9],4)
two('C37',104,76);two('C38',104,88)
for i in range(4):two('C'+str(10+i),48,108+11*i)
two('R4',100,108);two('R5',100,119)
text('5.1 kΩ on each CC pin',81,131)
text('Connect to a 5 V / 3 A source.',81,136)
text('No USB PD negotiation.',81,141)
text('A and B lanes feed the internal orientation switch.',16,151,1.2)
text('100 nF series capacitors on bridge TX only.',16,156,1.2)
chip('U1','JMS583',196,97,21,
[21,22,24,23,26,27,29,28,18,17,62,61,16,19,15,60,3,4,5,7,8,9,10,12,13,14,57,58,59,50,51,39,63],
[45,44,42,41,38,37,35,34,48,47,54,55,1,64,6,11,32,56,52,2,31,53,20,25,30,33,36,40,43,46,49,65],3.6)
chip('J2','M2_Key_M',391,97,19,list(range(1,59,2))+[67,69,71,73,75],list(range(2,59,2))+[68,70,72,74,'MP'],3.52)
for j in range(4):two('C'+str(6+j),304,48+11*j)
two('R9',304,96)
chip('H1','SSD_mount',304,116,10,[1],[])
text('J2 pin names use the host convention.',267,132)
text('35 / 37 and 47 / 49 receive bridge TX.',267,137)
text('The SSD supplies its own TX coupling.',267,142)
text('Lanes 2 and 3 are unused.',267,147)
text('CLKREQ_N has a 10 kΩ pull-up.',267,152)
title('04    /    3.3 V supply    •    3 A shared',15,169,139)
title('05    /    Core, bypass and reset',164,169,151)
title('06    /    Clock, flash and straps',325,169,127)
chip('U2','TPS563201',51,195,11,[3,5,1],[6,2,4],6)
two('C3',113,185);two('L1',113,198)
bank([1,2],40,221,17);bank([4,5,30,31,35],91,221)
two('R1',55,242);two('R2',111,242)
text('0.768 V × (1 + 33.2 kΩ / 10 kΩ) = 3.318 V nominal',16,255,1.25,True)
text('C4 and C5 are local to L1. C30, C31 and C35 bypass the socket.',16,261)
text('Allow for the bridge I/O, crystal and flash in the 3 A rail budget.',16,266)
title('07    /    Assembly and bring-up',15,276,139)
text('Use filled, capped vias in pads. Fit a spacer under the 2280 mounting notch.',16,285)
text('Program U3 with a compatible JMicron image before functional test.',16,291)
text('Verify the 1 V and 3.3 V ramps, then RESET_N and the 25 MHz clock.',16,297)
text('Qualify both cable orientations before sustained read / write testing.',16,303)
two('L2',188,185);bank([15,24,25,26,27,28,29,36],224,185,11)
bank([18,19,20,21,22,23],191,209,17)
bank([14,17],192,232,18);bank([16],269,232)
text('LDO33 is the internal USB analog output. Keep it separate from +3V3.',165,247)
two('R8',191,260);two('C34',246,260);two('R3',294,260)
text('RESET_N crosses 1.77 V at about 245 ms with nominal RC values.',165,271)
text('Check capacitance at bias, leakage and recovery after a short unplug.',165,276)
text('REXT uses a 1% resistor. TME is tied low for normal operation.',165,285)
text('The exposed pad and pin 63 return to the L2 ground plane.',165,291)
chip('Y1','Quartz_4',363,192,11,[1,2],[3,4],6)
two('C32',420,186);two('C33',420,198)
text('CL = 10 pF target. Confirm load and startup on the assembled PCB.',326,209)
chip('U3','W25Q16JV',363,231,11,[1,2,3,4],[8,7,6,5],4.5)
two('R10',423,231)
two('R6',359,253);two('R7',421,253)
text('GPIO6 senses +5V_SW through a 10 kΩ / 15 kΩ divider.',326,264)
text('GPIO4 and unused customer GPIOs are open.',326,269)
for i,n in enumerate(['VBUS',V,T,G]):
 x=345+i*29;y=286 if i<2 else 286
 ref='#FLG0'+str(i+1)
 define(ref,'PWR_FLAG',x,y,symline((0,0),(-1.8,-1.1),(0,-2.2),(1.8,-1.1),(0,0)),[(1,0,0,90,0)],None,None,True)
 wire(x,y,x,y+3);label(n,x,y+3,1)
text('Rail sources at J1, L1 and L2',325,279,1.1,True)
assert used==parts.keys(),parts.keys()-used
symbols='\n'.join(defs.values())
Path('../Kestrel.kicad_sym').write_text('(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")'+symbols+')')
Path('../sym-lib-table').write_text('(sym_lib_table\n (version 7)\n (lib (name "Kestrel")(type "KiCad")(uri "${KIPRJMOD}/Kestrel.kicad_sym")(options "")(descr "Local symbols"))\n)\n')
symbols=symbols.replace('(symbol "', '(symbol "Kestrel:') if False else '\n'.join(t.replace('(symbol "', '(symbol "Kestrel:',1) for t in defs.values())
Path('../Kestrel.kicad_sch').write_text(f'''(kicad_sch(version 20231120)(generator "eeschema")(uuid "{root}")(paper "A2")
(title_block(title "KESTREL  /  USB-C to M.2 NVMe")(date "2026-12-16")(rev "A1")(comment 1 "JMS583    |    TPS563201    |    5 V input"))
(lib_symbols {symbols})
'''+'\n'.join(doc)+f'\n(sheet_instances(path "/" (page "1"))))')
