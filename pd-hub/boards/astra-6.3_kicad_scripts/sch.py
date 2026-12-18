from board import *
groupnames={'Power':('Input and regulated rails','J1 center positive   /   F1 7 A   /   V5 main   /   V12 core   /   V33 logic'),
'Control':('PD policy and status','UCPD1 on PA8 and PB15   /   UCPD2 on PD0 and PD2   /   PB6 and PB7 for I2C1'),
'Host':('Computer interface','J3 is a fixed UFP. VBUS_PC only feeds detection and ESD protection.'),
'Fabric 1':('Primary USB5744','Port 1 reader   /   Port 2 C1   /   Port 3 C2   /   Port 4 cascades to U7'),
'Fabric 2':('Secondary USB5744','Ports 1 and 2 are CDPs. Strap ports 3 and 4 off. Issue SMBus attach after setup.'),
'Storage':('Full-size SD reader','SD_EN controls the 5 V load switch. Keep the reader LDO rails local.'),
'Type A':('Charging downstream ports','ACTL combines active-high enable and open-drain overcurrent. IA1 and IA2 sense load.')}
for i in '12':
 groupnames['Type C '+i]=('C'+i+'    /    Source and orientation','TCPP02 controls VCONN, gates and discharge. SEL high selects CC1. Check VBUS before switching.')
 groupnames['Converter '+i]=('C'+i+'    /    Programmable supply','Internal feedback   /   400 kHz   /   I2C '+('0x74' if i=='1' else '0x75')+'   /   10 mΩ output shunt')
groups=list(dict.fromkeys(p.group for p in parts))
def file(g):return g.replace(' ','')+'.kicad_sch'
def fx(h=1.27,j='',hidden=False,bold=False):
 return f'(effects(font(size {h} {h})'+('(bold yes)' if bold else '')+')'+(f'(justify {j})' if j else '')+('(hide yes)' if hidden else '')+')'
def text(x,y,t,h=1.6,bold=False):
 return f'(text "{t}"(exclude_from_sim no)(at {x} {y} 0){fx(h,"left",bold=bold)}(uuid "{uid(str((x,y,t)))}"))\n'
def value(p):
 if p.id in ['C105362','C350012','C2833309','C99548','C3911753','C3911513','C96890','C2286','C12624','C2288','C9006','C134092','C5355286','C53055675','C436349','C1974707']:
  return dict(zip('C105362 C350012 C2833309 C99548 C3911753 C3911513 C96890 C2286 C12624 C2288 C9006 C134092 C5355286 C53055675 C436349 C1974707'.split(),['10mΩ 1W','100u 35V','220u 10V','7A','6.8uH','4.7uH','1uH','RED','GREEN','BLUE','25MHz','USB-C 105450','USB-A 692122','SWD 1x5','TPD1E05U06','ESDA25P35']))[p.id]
 if p.r[0]=='R':return re.search(r'[0-9.]+[kM]?Ω',stock[p.id]['description']).group()
 if p.r[0]=='C':
  des=stock[p.id]['description'];return re.search(r'[0-9.]+[nup]F',des).group()+' '+re.search(r'[0-9]+V',des).group()
 return p.val
def line(pts,fill='none'):
 return '(polyline(pts'+''.join(f'(xy {x} {y})' for x,y in pts)+f')(stroke(width 0.254)(type default))(fill(type {fill})))'
def rect(l,t,r,b):
 return f'(rectangle(start {l} {t})(end {r} {b})(stroke(width 0.254)(type default))(fill(type background)))'
def drawing(p):
 if p.r[0]=='H':return '(circle(center 0 0)(radius 1.8)(stroke(width 0.3)(type default))(fill(type none)))'
 if p.r[0]=='C':return line([(-.635,-2),(-.635,2)])+line([(.635,-2),(.635,2)])+line([(-2.54,0),(-.635,0)])+line([(.635,0),(2.54,0)])+(line([(-2.3,1.6),(-1.3,1.6)])+line([(-1.8,1.1),(-1.8,2.1)]) if p.names['1']=='+' else '')
 if p.r[0]=='D':return line([(-2.54,0),(2.54,0)])+line([(-1.27,-1.52),(-1.27,1.52)])+line([(1.27,-1.52),(-1.27,0),(1.27,1.52),(1.27,-1.52)],'outline')
 if p.r[0]=='L':return line([(-2.54,0),(-1.905,1),(-1.27,0),(-.635,1),(0,0),(.635,1),(1.27,0),(1.905,1),(2.54,0)])
 return rect(-2.54,1,2.54,-1)+(line([(-3,0),(3,0)]) if p.r[0]=='F' else '')
root=uid('main')
def prop(k,v,x,y,hide=False):
 return f'(property "{k}" "{v}"(at {x} {y} 0){fx(1.15,hidden=hide,bold=k=="Reference")})'
def comp(p,x,y,ww):
 ns=list(p.n);small=len(ns)<=2;nm='Part_'+p.r;ident='Strait:'+nm
 half=(len(ns)+1)//2
 H=2.54 if small else (half+1)*2.54/2
 W=2.54 if small else ww
 flags='(exclude_from_sim no)(in_bom yes)(on_board yes)'
 lib=f'(symbol "{ident}"'+('(pin_numbers hide)(pin_names(offset 0) hide)' if small else '(pin_names(offset 0.7))')+flags
 inst=f'(symbol(lib_id "{ident}")(at {x} {y} 0)(unit 1)'+flags+f'(dnp no)(uuid "{uid(p.r)}")'
 for k,w,dist in [('Reference',p.r,-H-3.81),('Value',value(p),-H-1.27),('Footprint','Strait:'+name(p),0),('Datasheet','',0),('MPN',p.val,0),('LCSC',p.id,0)]:
  lib+=prop(k,w,0,-dist,not dist);inst+=prop(k,w,x,y+dist,not dist)
 lib+=f'(symbol "{nm}_0_1"'+(drawing(p) if small else rect(-W,H,W,-H))+f')(symbol "{nm}_1_1"'
 st=''
 for idx,k in enumerate(ns):
  sig=p.n[k];left=idx<half;sign=-1 if left else 1
  dx=sign*(W+2.54);dy=0 if small else (idx%half-(half-1)/2)*2.54
  pn=p.names[k];pn=pn.replace('USB3DN_','SS').replace('USB2DN_','HS').split('/PRT_DIS')[0].replace('USB2UP_','UP_').replace('USB3UP_','UP_')
  typ='passive'
  if p.r[0]=='U':
   if pn in ('GND','VSS','VSS/VSSA','EP','AGND','PGND','VCC33','VDD33','VDD12','VBAT','VDD/VDDA','VREF+','VDD5','VIN','VCC_VCONN'):typ='power_in'
   elif pn in ('SEL','EN','OEn','PORT','VBUS_DET','RESET_N','EN/UVLO','MODE','I2C_ADD','SCL','EXTVCC','FB','CC1c','CC2c','ILIM','RBIAS','DIR_IN','VBUSc','Isense'):typ='input'
   elif pn in ('DIR','FLGn','FAULTn','PG'):typ='open_collector'
   elif pn in ('GATE','IANA','OUT','SW','SW1','SW2'):typ='output' if pn not in ('SW','SW1','SW2') else 'passive'
   elif p.r=='U4' or pn in ('CC1','CC2','SDA') or sig.endswith(('_P','_N')):typ='bidirectional'
  if (p.r=='J1' and k=='2') or (p.r=='F1' and k=='2') or (p.r in ('L1','L2','L3') and k=='2'):typ='power_out'
  lib+=f'(pin {typ} line(at {dx} {-dy} {0 if left else 180})(length 2.54)(name "{pn}" {fx(1.0)})(number "{k}" {fx(1.0)}))'
  inst+=f'(pin "{k}"(uuid "{uid(p.r+"pin"+k)}"))'
  u=x+dx;vv=y+dy;a=u+sign*2.54
  if sig=='-':st+=f'(no_connect(at {u} {vv})(uuid "{uid(p.r+"nc"+k)}"))\n'
  else:
   st+=f'(wire(pts(xy {u} {vv})(xy {a} {vv}))(stroke(width 0)(type default))(uuid "{uid(p.r+"w"+k)}"))'
   st+=f'(global_label "{sig}"(shape bidirectional)(at {a} {vv} {180 if left else 0}){fx(1.05,("right" if left else "left"))}(uuid "{uid(p.r+"lbl"+k)}"))\n'
 inst+=f'(instances(project "Strait"(path "/{root}/{uid(p.group)}"(reference "{p.r}")(unit 1)))))\n'
 return lib+'))\n',inst+st
def head(u,title):
 return f'(kicad_sch(version 20231120)(generator "eeschema")(uuid "{u}")(paper "A3")(title_block(title "STRAIT     /     {title}")(rev "A0")(date "2026-12-17"))\n'
alllib='';top=head(root,'System map')+'(lib_symbols)'+text(20,23,'STRAIT     /     USB 3.2 GEN 1',4,True)+text(20,34,'Dual 45 W sources    +    two 7.5 W CDPs    +    SD    /    24 V DC, 6 A',2)
for i,grp in enumerate(groups):
 title,desc=groupnames[grp]
 A1=[p for p in parts if p.group==grp];big=[p for p in A1 if len(p.n)>2];sm=[p for p in A1 if p not in big]
 high=max(math.ceil(len(p.n)/2) for p in big)*2.54+58
 lib='';ins=text(19,20,f'{i+1:02d}     /     '+title,3,True)+text(19,30,desc)
 for j,p in enumerate(big):
  y=48.26+((len(p.n)+1)//2+1)*1.27
  width=17.78 if len(big)<=4 else 11.43
  l,a=comp(p,round((12+(j+.5)*394/len(big))/1.27)*1.27,y,width);lib+=l;ins+=a
 for j,p in enumerate(sm):
  l,a=comp(p,(32+52*(j%6))*1.27,round((high+13)/1.27)*1.27+(j//6)*19.05,0);lib+=l;ins+=a
 ins+=text(19,high,'PASSIVES   /   PROTECTION   /   INDICATORS',1.45,True)
 (base/file(grp)).write_text(head(uid('page'+grp),title)+'(lib_symbols '+lib+')\n'+ins+')')
 alllib+=lib
 x=20+(i%3)*133;y=53+(i//3)*49
 top+=f'(sheet(at {x} {y})(size 115 23)(stroke(width .32)(type default))(fill(color 231 244 244 1))(uuid "{uid(grp)}")(property "Sheetname" "{grp}"(at {x} {y-1.27} 0){fx(1.4,"left bottom")})(property "Sheetfile" "{file(grp)}"(at {x} {y+24.27} 0){fx(1.15,"left top")})(instances(project "Strait"(path "/{root}"(page "{i+2}")))))'
 top+=text(x+5,y+7,f'{i+1:02d}     /     '+title,1.9,True)+text(x+5,y+16,'    '.join(p.r for p in big),1.55)
top+=text(20,252,'U5   →   U6   →   U8  /  C1  /  C2  /  U7     •     U7   →   A1  /  A2',2,True)+text(20,262,'V33 = 3.3 V       V12 = 1.2 V       V5 = 5 V       VIN24 = fused input       VBUS_PC = sense only',1.5)
(base/'Strait.kicad_sch').write_text(top+'(sheet_instances(path "/"(page "1"))))')
(base/'Strait.kicad_sym').write_text('(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")'+alllib.replace('Strait:Part_','Part_')+')')
(base/'sym-lib-table').write_text('(sym_lib_table\n (version 7)\n (lib (name "Strait")(type "KiCad")(uri "${KIPRJMOD}/Strait.kicad_sym")(options "")(descr "Hub symbols")))')
