from design import *
sy=[];items=[];sheet=uid('root')
def fx(h=1.05,tail=''):return f'(effects(font(size {h} {h})){tail})'
def prop(k,v,x,y,hide=False):return f'(property "{k}" "{v}"(at {x} {y} 0){fx(1.1,"(hide yes)" if hide else "")})'
def pr(k,v,fn,x,y):
 return prop("Reference",k,x,y)+prop("Value",v,x,y+2.54)+prop('Footprint','Delta:'+fn,x,y,True)+prop('Datasheet','',x,y,True)
def line(pts):return '(polyline(pts'+''.join(f'(xy {i} {j})' for i,j in pts)+')(stroke(width 0.3)(type default))(fill(type none)))'
def draw(t,xx,yy,bw,bh):
 group,r,val,fn,f,n,nm,ps,*_=t
 small=len(n)==2
 prefix=r[0];id='Delta:'+r;pinlist=list(n)
 if all(k.isdigit() for k in pinlist):pinlist.sort(key=int)
 x=round(xx/1.27)*1.27;y=round(yy/1.27)*1.27
 half=math.ceil(len(n)/2)
 height=1.27*(half+1) if n else 2.54
 wid=2.54 if small else 19.05 if len(n)>32 else 12.7
 if not n:wid=5.08
 art=f'(rectangle(start {-wid} {height})(end {wid} {-height})(stroke(width 0.25)(type default))(fill(type background)))'
 if small:
  if prefix=='C':art=line([(-2.54,0),(-.6,0)])+line([(.6,0),(2.54,0)])+''.join(line([(a,-1.9),(a,1.9)]) for a in [-.6,.6])
  elif prefix=='D':art=line([(-2.54,0),(2.54,0)])+line([(-1.25,-1.55),(-1.25,1.55)])+line([(-1.25,0),(1.25,-1.55),(1.25,1.55),(-1.25,0)])
  elif prefix=='L':art=''.join(f'(arc(start {i} 0)(mid {i+.635} .635)(end {i+1.27} 0)(stroke(width .3)(type default))(fill(type none)))' for i in [-2.54,-1.27,0,1.27])
  else:art=art.replace('2.54)(end 2.54 -2.54)','1)(end 2.54 -1)')
 pins='';inst=''
 for j,k in enumerate(pinlist):
  side=-1 if j<half else 1;off=1.27*(half-1-2*(j%half));px=side*(wid+2.54);net=n[k]
  name=nm.get(k,k)
  if prefix=='Q':name='SSSGDDDD'[int(k)-1]
  if prefix=='J' and r in ['J2','J3','J4']:name=['GND','TX+','TX-','VBUS','CC','D+','D-','SBU','VBUS','RX-','RX+','GND'][int(k[1:])-1] if k!='SH' else 'Shield'
  if prefix=='J' and r in ['J5','J6']:name=['VBUS','D-','D+','GND','RX-','RX+','Drain','TX-','TX+'][int(k)-1] if k!='SH' else 'Shield'
  if r=='J1':name={'1':'Center','2':'Sleeve','MP':'Shell'}[k]
  if small:name='~'
  if len(name)>16:name=name.split('/')[0]
  pins+=f'(pin passive line(at {px} {off} {0 if side==-1 else 180})(length 2.54)(name "{name}"{fx(.87)})(number "{k}"{fx(.82)}))'
  inst+=f'(pin "{k}"(uuid "{uid(r+'_'+k+"schpin")}"))'
  u,v=x+px,y-off
  if net=='-':items.append(f'(no_connect(at {u} {v})(uuid "{uid(r+'_'+k+"nc")}"))')
  else:
   end=u+side*2.54
   items.append(f'(wire(pts(xy {u} {v})(xy {end} {v}))(stroke(width 0)(type default))(uuid "{uid(r+'_'+k+"wire")}"))')
   items.append(f'(global_label "{net}"(shape bidirectional)(at {end} {v} {180 if side<0 else 0})'+fx(.85,'(justify '+('right' if side<0 else 'left')+')')+f'(uuid "{uid(r+'_'+k+"label")}"))')
 sy.append(f'(symbol "{id}"'+('(pin_numbers hide)' if small else '')+'(pin_names(offset .7))(in_bom yes)(on_board yes)'+pr(prefix,val,fn,0,height+5.08)+f'(symbol "{r}_0_1"{art})(symbol "{r}_1_1"{pins}))')
 items.append(f'(symbol(lib_id "{id}")(at {x} {y} 0)(unit 1)(in_bom yes)(on_board yes)(dnp no)(uuid "{uid(r)}")'+pr(r,val,fn,x,y-height-3.81)+inst+f'(instances(project "Delta"(path "/{sheet}"(reference "{r}")(unit 1)))))')
def title(s,x,y,h):items.append(f'(text "{s}"(exclude_from_sim no)(at {x} {y} 0){fx(h,"(justify left)")}(uuid "{uid(s)}"))')
notes=['24 V center positive  /  5.07 V bus  /  1.2 V core before 3.3 V I/O','J2 upstream   •   J3 and J4 PD   •   J5 and J6 CDP   •   J7 SD','U2 ports 1 and 2 fixed   •   U3 ports 1 and 2 charging   •   AC suffix on transmitter side','QFN32   /   SD_VCC switched card supply   /   VUHSI internal','UCPD1 and UCPD2   •   SWD at 3.3 V   •   firmware required','5 / 9 / 15 V at 3 A   •   20 V at 2.25 A   •   TCPP02 address 0x34','5 / 9 / 15 V at 3 A   •   20 V at 2.25 A   •   TCPP02 address 0x35','1.5 A per port   /   30 mOhm shunt   /   1.5 V per ampere']
title('DELTA    /    USB 3.2 GEN 1     +     DUAL 45 W PD',16,15,3.6)
title('D01     •     ENGINEERING REVIEW     /     24 V  6 A     /     105 W OUTPUT',16,23,1.5)
Y=[31,31];WID=468
for j,group in enumerate(sorted(set(t[0] for t in parts))):
 col=[0,1,0,1,1,0,1,1][j];base=13+(WID+8)*col;y=Y[col]
 title(group.upper(),base+4,y+5,2.1);title(notes[j],base+4,y+10,1.2)
 row=[0]*10
 for t in sorted([t for t in parts if t[0]==group],key=lambda t:-len(t[5])):
  num=len(t[5]);w=2 if num>2 else 1;h=12+2.54*max(2,math.ceil(num/2))
  i=min(range(11-w),key=lambda i:max(row[i:i+w]));top=max(row[i:i+w])
  draw(t,base+(i+w/2)*WID/10,y+14+top+h/2+2,w,h);row[i:i+w]=[top+h]*w
 Y[col]=y+18+max(row)
 items.append(f'(rectangle(start {base} {y})(end {base+WID} {Y[col]-3})(stroke(width .35)(type default)(color 41 94 112 1))(fill(type none))(uuid "{uid(group)}"))')
open('Delta.kicad_sch','w').write(f'(kicad_sch(version 20231120)(generator "eeschema")(uuid "{sheet}")(paper "User" 970 {max(Y)+45})(lib_symbols\n'+'\n'.join(sy)+')\n'+'\n'.join(items)+'(sheet_instances(path "/"(page "1"))))')
print(Y)
open('Delta.kicad_sym','w').write('(kicad_symbol_lib(version 20231120)(generator kicad_symbol_editor)\n'+'\n'.join(s.replace('"Delta:', '"',1) for s in sy)+')')
for kind,loc in [('sym','Delta.kicad_sym'),('fp','Delta.pretty')]:
 open(kind+'-lib-table','w').write('('+kind+'_lib_table\n (version 7)\n (lib (name "Delta")(type "KiCad")(uri "${KIPRJMOD}/'+loc+'")(options "")(descr "Delta project library")))\n')
p='Delta.kicad_sch'
s=open(p).read().replace('(lib_symbols','(title_block (title "DELTA   |   USB-C PD hub") (rev "D01") (comment 1 "Engineering review   /   24 V DC") )(lib_symbols',1)
open(p,'w').write(s)
