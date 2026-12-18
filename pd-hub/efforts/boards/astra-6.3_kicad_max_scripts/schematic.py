from board import *
title=['Quay    /    System map','USB fabric    /    Root and secondary hubs','Computer    /    USB-C data input','Storage    /    SD reader','Charging    /    Type-A ports','Source 1    /    Type-C interface','Source 2    /    Type-C interface','Power    /    Input and fixed rails','Converter 1    /    45 W PD','Converter 2    /    45 W PD','Control    /    SWD and indication']
files=['Quay','Hubs','Computer','Storage','Type_A','Type_C1','Type_C2','Rails','Power_C1','Power_C2','Control']
notes=[
 [],
 ['U1  •  Port 1 to card reader, ports 2 and 3 to CDPs, port 4 to U2. U2 ports 1 and 2 are disabled.','Load the BC1.2 and non-removable masks on U1 over SMBus before AA56h attach. Keep runtime access enabled.','100 nF series parts sit at the transmitting ends. USB 3.x receivers handle lane polarity inversion.'],
 ['Fixed UFP. PORT and both active-low enables are grounded. The local 5 V rail powers U3 only.','PCVB reaches the Schmitt input and 899 kΩ detector. 10 kΩ bleeds PCVB when unplugged.','Read attach over I²C at 0x47. The exposed shell is bonded to the ground plane.'],
 ['U1 port 1  •  SDT drives the reader. SDR carries the return lane. GL5 is switched by SD_CTL.','GL33 and GL12 are local regulator nodes. Keep these isolated from the two hub supplies.','The full-size socket uses its detect and write-protect contacts. SD_IO is the reader pad supply.'],
 ['U1 ports 2 and 3  •  Enable BC1.2 CDP over SMBus. A1_CTL and A2_CTL combine enable and active-low fault.','30.9 kΩ sets the dual switch to 1.81 A typical per channel. Each receptacle is rated here for 1.5 A.','Read the link registers for device presence. Port enable alone does not indicate attachment.'],
 *[[f'U2 port {i+3}  •  Drive SEL high for CC1 and low for CC2. Channel A1 carries TX and A0 carries RX.',f'TCPP02 address 0x{52+i:02X}. Keep the source gate off until valid attachment. Only energize VCONN on the unused CC.', '9 mΩ post-switch shunt for OCP. Enable internal discharge and the pulsed external bleed after isolating the source.'] for i in range(2)],
 ['Center positive, 24 V regulated. F1 and the reverse-connected P-channel MOSFET protect the incoming feed.','LMR51450 at 500 kHz. The feedback divider targets 5.08 V before cable, switch and routing losses.','Core supply 1.2 V from the adjustable buck. Delay the 3.3 V converter with EN33. Hold hub reset during ramp.'],
 *[[f'Address 0x{116+i:02X}  •  Internal feedback, internal VCC regulator and a nominal 400 kHz switching frequency.','Start at 5 V. Source fixed 5, 9 and 15 V at 3 A, and 20 V at 2.25 A. Set current limit for the active PDO.','Sense the drop across the first 10 mΩ resistor with ISP and ISN. The 9 mΩ shunt belongs to port protection.'] for i in range(2)],
 ['Use PB6 and PB7 for I²C1, PB10 and PB11 for the first hub SMBus. SWD uses PA13 and PA14.','PA8 and PB15 handle UCPD1. PD0 and PD2 handle UCPD2. Disable dead-battery pull-downs. PA9 drives the first Type-C LED.','White power is direct. The other eight LEDs are active low. Blue indicates an explicit PD contract and red a fault.']]
def fx(h=1.27,j='',bold=False):
 return f'(effects(font(size {h} {h})'+(' (bold yes)' if bold else '')+')'+(f'(justify {j})' if j else '')+')'
def prop(n,v,x,y,hide=False,h=1.27,j='',bold=False):
 return f'(property {q(n)} {q(v)} (at {xy(x,y)} 0) '+('(hide yes)' if hide else '')+fx(h,j,bold)+')'
def stroke(w=.254,col=None):
 return '(stroke(width '+fmt(w)+')(type default)'+(' (color '+col+' 1)' if col else '')+')'
def line(x,y,u,v,w=.254,col=None):return f'(polyline(pts(xy {xy(x,y)})(xy {xy(u,v)})){stroke(w,col)}(fill(type none)))'
def schrect(x,y,u,v,w=.254):return f'(rectangle(start {xy(x,y)})(end {xy(u,v)}){stroke(w)}(fill(type background)))'
def text(t,x,y,h=1.27,j='left',bold=False):return f'(text {q(t)}(at {xy(x,y)} 0){fx(h,j,bold)}(uuid {uid([t,x,y,slide])}))\n'
def wire(x,y,u,v):return f'(wire(pts(xy {xy(x,y)})(xy {xy(u,v)})){stroke(0)}(uuid "{uid([x,y,u,v,slide])}"))'
def label(net,x,y,side):
 rot=180 if side<0 else 0;j='right' if side<0 else 'left'
 return f'(global_label "{net}" (shape passive)(at {xy(x,y)} {rot}){fx(1.16,j)}(uuid "{uid([net,x,y,slide])}")'+prop('Intersheetrefs','${INTERSHEET_REFS}',x,y,True)+')'
def pinlist(a):
 return list({p['num']:p for p in a['pads'] if p['num']}.values())
def symkey(a):
 r=a['ref'][0]
 if r=='D':return 'LED' if a['val'].startswith('LED') else 'Clamp'
 if r=='C' and a['val'].endswith('+'):return 'Polarized'
 if r in 'URQJY':return a['val'].replace('/','_').replace(' ','_') if r!='R' else 'R'
 return dict(H='MountingHole',C='C',L='L',F='Fuse')[r]
def schema(a):
 name=symkey(a);pins=pinlist(a);r=a['ref'][0]
 mini=len(pins)<=2
 outline='';spec=[];half=5.08
 if mini:
  if not pins:outline=f'(circle(center 0 0)(radius 2.54){stroke(.508)}(fill(type none)))'
  else:
   for m,p in enumerate(pins):spec.append((p,[-6.35,6.35][m],0,m*180,3.81 if r not in 'CD' else 5.08))
   if r in 'RF':outline=schrect(-2.54,1.07,2.54,-1.07,.32)+(line(-3,0,3,0) if r=='F' else '')
   if r=='L':
    for j in range(4):
     x=-2.54+j*1.27;outline+=f'(arc(start {xy(x,0)})(mid {xy(x+.635,.635)})(end {xy(x+1.27,0)}){stroke(.26)}(fill(type none)))'
   if r=='C':
    outline=line(-1.27,0,-.56,0)+line(.56,0,1.27,0)+line(-.56,1.24,-.56,-1.24,.37)+line(.56,1.24,.56,-1.24,.37)
    if name=='Polarized':outline+=line(-1.8,.95,-1.1,.95)+line(-1.45,1.3,-1.45,.6)
   if r=='D':
    outline=line(-1.27,1.3,-1.27,-1.3,.32)+line(1.27,1.3,1.27,-1.3,.3)+line(1.27,1.3,-1.27,0,.3)+line(1.27,-1.3,-1.27,0,.3)
    if name=='LED':
     for t in [0,.8]:outline+=line(.55+t,1.24,1.2+t,1.89,.16)+line(.83+t,1.89,1.2+t,1.89,.16)
 else:
  count=(len(pins)+1)//2;half=(count-1)*1.905+3.81
  hw=15.24 if r not in 'QY' else 10.16
  outline=schrect(-hw,half,hw,-half,.3)
  for j,p in enumerate(pins):
   left=j<count; x=(-1 if left else 1)*(hw+3.81);y=half-3.81-(j if left else len(pins)-1-j)*3.81
   spec.append((p,x,y,0 if left else 180,3.81))
 def build(lib):
  b='(symbol "'+('Quay:' if lib else '')+name+'" '
  if mini:b+='(pin_numbers hide)(pin_names (offset .508) hide)'
  else:b+='(pin_names (offset .95))'
  b+='(exclude_from_sim no)(in_bom yes)(on_board yes)'
  b+=prop('Reference',r,0,half+3)+prop('Value',name,0,half+1.5)+prop('Footprint','',0,0,True)+prop('Datasheet','',0,0,True)
  b+=f'(symbol "{name}_0_1" {outline})'
  if spec:
   b+=f'(symbol "{name}_1_1"'
   for p,x,y,rot,le in spec:b+=f'(pin {etype(p)} line (at {xy(x,y)} {rot})(length {le})(name {q(p["name"])}{fx(1.13)})(number {q(p["num"])}{fx(1.02)}))'
   b+=')'
  return b+')\n'
 return build(True),build(False),spec,half
def instance(a,x,y):
 ref=a['ref'];key=symkey(a);lib,mod,spec,hh=schema(a);mini=len(spec)<=2
 loclib[key]=lib;alllib[key]=mod
 s=f'(symbol(lib_id "Quay:{key}")(at {xy(x,y)} 0)(unit 1)(exclude_from_sim no)(in_bom {"no" if ref[0]=="H" else "yes"})(on_board yes)(dnp no)(uuid "{uid(ref)}")'
 s+=prop('Reference',ref,x,y-(2.35 if mini else hh+5.15),False,1.25 if mini else 1.65,'',True)
 s+=prop('Value',a['val'],x,y+(2.48 if mini else -hh-2.16),False,1.14 if mini else 1.37)
 for name,value in [('Footprint','Quay:'+a['fp']),('Datasheet',''),('MPN',a['mpn']),('LCSC',a['lid'])]:s+=prop(name,value,x,y,True)
 content=''
 for p,dx,dy,r,l in spec:
  s+=f'(pin "{p["num"]}"(uuid "{uid((ref,p["num"]))}"))'
  xx=x+dx;yy=y-dy;sign=-1 if dx<0 else 1;xx2=xx+sign*2.54
  if p['n']=='-':content+=f'(no_connect(at {xy(xx,yy)})(uuid "{uid((ref,p["num"],"nc"))}"))'
  else:content+=wire(xx,yy,xx2,yy)+label(p['n'],xx2,yy,sign)
 s+=f'(instances(project "Quay" (path "/{root}/{uid("page"+str(slide))}"(reference "{ref}")(unit 1)))))\n'
 return s+content
def write(i,body):
 lib=''.join(loclib.values())
 heading=f'''(kicad_sch (version 20231120)(generator "eeschema")(uuid "{root if i==0 else uid("child"+str(i))}")(paper "A3")
 (title_block (title "{title[i]}")(date "2026-12-18")(rev "A")(company "QUAY    •    USB 3.2 GEN 1    /    DUAL 45 W")(comment 1 "Engineering prototype   |   Firmware required")(comment 2 "JLC04161H-7628    /    100 x 80 mm"))
 (lib_symbols {lib})\n'''
 tail='(sheet_instances(path "/"(page "1")))' if i==0 else ''
 (P/(files[i]+'.kicad_sch')).write_text(heading+body+tail+')')
alllib={};root=uid('project')
for slide in range(1,11):
 loclib={}
 group=[a for a in parts.values()if a['stage']==slide]
 body=text('Q   /   '+str(slide).zfill(2)+'     '+title[slide],17.78,19.05,2.8,'left',True)+line(17.78,24.13,401.32,24.13,.45,'25 123 126')
 main=[a for a in group if len(pinlist(a))>2];mini=[a for a in group if a not in main]
 ns={1:[(1,0),(1,2),(1,1),(2,2)],2:[(1,0),(1,1),(1,2)],3:[(1,0),(1,1),(1,2),(2,2)],4:[(1,0),(1,1),(1,2)],5:[(1,0),(1,1),(1,2),(2,0),(2,1),(2,2)],6:[(1,0),(1,1),(1,2),(2,0),(2,1),(2,2)],7:[(1,0),(2,0),(1,1),(1,2),(2,2)],8:[(1,0)],9:[(1,0)],10:[(1,0),(1,1)]}[slide]
 for a,(m,k) in zip(main,ns):
  hh=schema(a)[-1]
  xc=77.47+k*129.54;yc=39.37+hh if m==1 else (114.3 if slide in [5,6] else 95.25)
  body+=instance(a,xc,yc+(.635 if round((yc-hh)/0.635)%2 else 0))
 if slide in (8,9):
  body+=text('FIXED PDOs    /    ONE CONNECTOR',162,40,1.7,'left',True)
  for m,t in enumerate(['5 V     ×     3.00 A       /       15 W','9 V     ×     3.00 A       /       27 W','15 V   ×     3.00 A       /       45 W','20 V   ×     2.25 A       /       45 W']):body+=text(t,162,49+m*7,1.64)
  body+=text('VIN24    →    four-switch converter    →    10 mΩ    →    source FETs',250,51,1.48)
  body+=text('Current limit and setpoint are programmed over I²C.',250,61,1.35)
  body+=text('See sheet 0'+str(slide-3)+' for the source disconnect and VCONN.',250,70,1.35)
 if slide==10:body+=text('SWD    /    3.3 V target reference',283,44,1.65,'left',True)+text('Control by STM32G0B1, internal oscillator',283,54,1.38)+text('Read host state from U3 and Type-A link state from U1.',283,64,1.38)
 start={1:162.56,2:125.73,3:125.73,4:105.41,5:138.43,6:138.43,7:124.46,8:110.49,9:110.49,10:149.86}[slide]
 body+=line(17.78,start-7.62,401.32,start-7.62,.32,'25 123 126')
 cols=5 if slide==1 else 4;rows=math.ceil(len(mini)/cols)
 for k,a in enumerate(mini):
  xc=(48.26+k//rows*80.01) if cols==5 else (62.23+k//rows*97.79)
  yc=start+(k%rows)*min(16.51,math.floor((242-start)/max(1,rows-1)/1.27)*1.27)
  body+=instance(a,xc,yc)
 for j,t in enumerate(notes[slide]):body+=text(t,17.78,253.5+6.35*j,1.32)
 write(slide,body)
slide=0;loclib={}
body=text('QUAY',19.05,30.48,7.4,'left',True)+text('Dual USB PD hub     /     5 Gb/s + USB 2.0',73.66,30.48,3.4,'left',True)+text('REV   A      /      ENGINEERING PROTOTYPE',315,30.48,1.75,'left',True)+line(19,41,400,41,.76,'25 123 126')
for i in range(1,11):
 x=21.59 if i<=5 else 215.9;y=59.69+((i-1)%5)*32.0;su=uid('page'+str(i))
 body+=f'(sheet(at {xy(x,y)})(size 171.45 18.0)(exclude_from_sim no)(in_bom yes)(on_board yes)(dnp no){stroke(.32)}(fill(color 235 246 246 1))(uuid "{su}")'
 body+=prop('Sheetname',str(i).zfill(2)+'    '+title[i],x,y-3.5,False,1.98,'left',True)+prop('Sheetfile',files[i]+'.kicad_sch',x,y+21,True)
 body+=f'(instances(project "Quay"(path "/{root}"(page "{i+1}")))))\n'
 body+=text(['','USB5744    ×    2    •    Cascaded hub topology, straps and clocks','J2    •    HD3SS3220 in UFP mode, no VBUS source','J7    •    GL3224-OIY04 to a full-size SD socket','J3 + J4    •    BC1.2 charging downstream ports at 1.5 A','J5    •    TCPP02 and HD3SS3212, VCONN and discharge','J6    •    TCPP02 and HD3SS3212, VCONN and discharge','J1    •    24 V DC, reverse protection, 5 V, 3.3 V and 1.2 V','TPS55289    •    Channel 1 pre-switch power stage','TPS55289    •    Channel 2 pre-switch power stage','U17    •    STM32G0B1CBT6, nine indicators and J8'][i],x+6,y+8.8,1.62)
body+=line(19,216,400,216,.45,'25 123 126')+text('DATA PATH',20,226,1.85,'left',True)+text('J2   →   U3   →   U1     /     1  SD reader       2  A1       3  A2       4  U2   →   3  C1       4  C2',64,226,1.61)+text('INPUT POWER',20,237,1.85,'left',True)+text('24 V at 6 A  •  144 W available     /     90 W USB PD + 15 W CDP     /     39 W for the board and conversion loss',64,237,1.61)+text('READING THE DRAWINGS',20,251,1.55,'left',True)+text('Global labels carry signals between sheets. TX and RX use the transmitter and receiver naming at the root of each link.',20,260,1.35)+text('P and N indicate pair members. See the lane schedule for receive polarity inversion and individual segment lengths.',20,267,1.35)
write(0,body)
(P/'Quay.kicad_sym').write_text('(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")\n'+''.join(alllib.values())+')')
(P/'sym-lib-table').write_text('(sym_lib_table\n (version 7)\n (lib (name "Quay")(type "KiCad")(uri "${KIPRJMOD}/Quay.kicad_sym")(options "")(descr "Quay symbols")))\n')
