from inspectlib import *
import math,os,uuid,copy,json,csv,collections,random
from pathlib import Path
from math import hypot
def uid(n):return str(uuid.uuid5(uuid.NAMESPACE_DNS,'kestrel.'+str(n)))
def f(a):return str(round(a+0.,5))
def xy(x,y):return f(x)+' '+f(y)
def pt(x,y):return xy(x+90,y+85)
def lib(n):return s.loads(open(d+'footprints/'+n+'.kicad_mod').read())
def rm(a,*t):return [p for p in a if type(p)!=list or str(p[0]) not in t]
def bare(n,w,h,cx,cy,pads):
 return s.loads(f'''(footprint "{n}" (version 20260206)(generator "pcbnew")(layer "F.Cu")(attr smd)
 (fp_rect(start {-w/2} {-h/2})(end {w/2} {h/2})(stroke(width 0.1)(type solid))(fill none)(layer "F.Fab"))
 (fp_rect(start {-cx} {-cy})(end {cx} {cy})(stroke(width 0.05)(type solid))(fill none)(layer "F.CrtYd"))
 {pads})''')
def land(i,x,y,w,h,paste=True):
 return f'(pad "{i}" smd rect (at {xy(x,y)})(size {xy(w,h)})(layers "F.Cu" "F.Mask" {"F.Paste" if paste else ""}))'
p=''
for i in range(16):
 t=-3+i*.4
 for j,(x,y,w,h) in enumerate([(-3.85,t,.75,.2),(t,3.85,.2,.75),(3.85,-t,.75,.2),(-t,-3.85,.2,.75)]):
  p+=land(i+1+j*16,x,y,w,h)
p+=land(65,0,0,4.46,4.46,False)
for x in [-1.44,0,1.44]:
 for y in [-1.44,0,1.44]:
  p+=f'(pad "" smd rect(at {x} {y})(size 1.15 1.15)(layers "F.Paste"))'
p+='(fp_circle(center -4.15 -4.15)(end -4 -4.15)(stroke(width .12)(type solid))(fill solid)(layer "F.SilkS"))'
qfn=bare('QFN64_8x8_P0.4_EP4.46',8,8,4.45,4.45,p)
parts={};pads={};obs=[];lines=[];vias=[];nets={};libs={};fpstr=[];b=[]
def net(n):
 if not n:return ''
 if n not in nets:nets[n]=len(nets)+1
 return f'(net {nets[n]} "{n}")'
def tr(x,y,a,back=False):
 if back:x=-x
 return [(x,y),(y,-x),(-x,-y),(-y,x)][(a//90)%4]
def electrical(ref,k):
 i=int(k) if k.isdigit() else 0
 if ref=='U1':
  if i in [1,2,6,11,16,20,25,30,31,32,33,36,40,43,46,49,52,53,56,63,65]:return 'power_in'
  if i in [64,19]:return 'power_out'
  if i in [4,5,7,21,22,23,24,37,38,44,45,47,48,51,54]:return 'output'
  if i in [3,10,15,26,27,28,29,34,35,39,41,42,50,60,61,62]:return 'input'
  return 'bidirectional'
 if ref=='U2':return ['','power_in','power_out','power_in','input','input','passive'][i]
 if ref=='U4':return ['','power_in','power_in','input','power_in','power_in','output','power_out','passive','power_in'][i]
 if ref=='U3':return ['','input','tri_state','input','power_in','input','input','input','power_in'][i]
 return 'passive'

def place(ref,v,mp,foot,x,y,names,ns,a=0,back=False):
 fo=copy.deepcopy(foot);key=fo[1]
 if type(ns)==str:ns=ns.split()
 if type(names)==str:names=names.split()
 if type(ns)==list:ns={str(k+1):i for k,i in enumerate(ns)}
 if type(names)==list:names={str(k+1):i for k,i in enumerate(names)}
 assert ns.keys()==names.keys(),(ref,ns,names)
 for k in ns:
  if ns[k]=='-':ns[k]=None
 parts[ref]=(v,mp,key,names,ns,x,y,a,back)
 fo=rm(fo,'property','fp_text','uuid','generator_version')
 def clean(n):
  if type(n)!=list:return n
  return [clean(j) for j in rm(n,'uuid')]
 fo=clean(fo)
 if ref=='H1':one(fo,'attr').remove(s.Symbol('exclude_from_bom'))
 if ref=='J2':
  for pad in many(fo,'pad'):
   if one(pad,'drill')[1:]==[1.8]:
    one(pad,'drill')[1]=1.6
    one(pad,'size')[1:]=[1.6,1.6]
  one(fo,'descr')[1]='TE 1-2199230-6 Key M, drawing C-2199230 rev B3'
 if ref[0] in 'CJL' and ref!='J2':
  fo=[t for t in fo if type(t)!=list or str(one(t,'layer')[1:])!="['F.SilkS']"]
 if ref=='U1':fo.append(s.loads('(model "${KICAD10_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/QFN-64-1EP_8x8mm_P0.4mm_EP6.5x6.5mm.step" (offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0)))'))
 if ref in ['J1','J2','U1']:
  one(fo,'model')[1]='${KIPRJMOD}/Models/'+{'J1':'TypeC','J2':'KeyM','U1':'JMS583'}[ref]+'.wrl'
 props='''(property "Reference" "REF**" (at 0 0)(layer "F.SilkS")(hide yes)(effects(font(size .7 .7)(thickness .12))))
 (property "Value" "VAL**"(at 0 0)(layer "F.Fab")(hide yes)(effects(font(size .7 .7)(thickness .1))))'''
 libs[key]=s.dumps(fo)[:-1]+props+')'
 fo=rm(fo,'version','generator','layer')
 fo[1]='Kestrel:'+key
 for item in fo[2:]:
  t=str(item[0])
  if t=='pad':
   at=one(item,'at');xx,yy=at[1:3];ori=at[3] if len(at)>3 else 0
   if back:at[2]=-yy;ori=180-ori
   at[3:]=[a+ori]
   dx,dy=tr(xx,yy,a,back);w,h=one(item,'size')[1:]
   if (a+ori)%180:w,h=h,w
   if one(item,'layers')[1]=='F.Paste' and len(one(item,'layers'))==2:
    if back:one(item,"layers")[1]="B.Paste"
    continue
   pl=2 if str(item[2])!='smd' else int(back);i=item[1];n=ns.get(i)
   if i:
    assert i in ns,(i,ref)
    item.append(s.loads(net(n if n else 'unconnected-('+ref+'-'+names[i].replace('/','{slash}')+'-Pad'+i+')')))
    item.append(s.loads(f'(pinfunction "{names[i]}")'))
    item.append(s.loads(f'(pintype "{electrical(ref,i)}")'))
   xx=round(x+dx,5);yy=round(y+dy,5)
   tag=ref+'.'+i
   while tag in pads:tag+='_'
   pads[tag]=(xx,yy,pl,n,w,h)
   obs.append((n or 'NC',pl,xx,yy,xx,yy,w,h,0 if str(item[3])!='circle' else 1))
  if t=='zone':
   for o in many(one(one(item,'polygon'),'pts'),'xy'):
    xx,yy=tr(*o[1:],a);o[1:]=[round(90+x+xx,5),round(85+y+yy,5)]
  if back:
   for l in many(item,'layer')+many(item,'layers'):
    for j in range(1,len(l)):l[j]=str(l[j]).replace('F.','B.')
   for name in ('start','mid','end','center','xy'):
    for o in many(item,name):o[2]=-o[2]
   if t=='fp_poly':
    for o in many(one(item,'pts'),'xy'):o[2]=-o[2]
   if t=='model':
    rot=one(one(item,'rotate'),'xyz')
    pass
 pr=props.replace('REF**',ref).replace('VAL**',v)
 pr+=f'(property "Manufacturer part" "{mp}" (at 0 0)(layer "F.Fab")(hide yes)(effects(font(size .7 .7)(thickness .1))))'
 if back:pr=pr.replace('"F.','"B.')
 fpstr.append(f'(footprint "Kestrel:{key}"(layer "{"B" if back else "F"}.Cu")(uuid "{uid("pcb"+ref)}")(at {pt(x,y)} {(a+180 if back else a)}){pr}(path "/{uid(ref)}") (sheetname "Root")(sheetfile "Kestrel.kicad_sch") '+ ' '.join(s.dumps(i) for i in fo[2:])+')')
G='GND';V='+3V3';T='+1V0';U='+5V_SW'
place('U1','JMS583','JMicron JMS583 (QFN64)',qfn,14.5,13.1,
'VDDREG VCCK GPIO0/SO GPIO1/SCK GPIO2/SI VCCO GPIO3/CS# GPIO4/LED GPIO5 GPIO6/DET GPIO7_VCCO GPIO7 GPIO8/TX GPIO9/RX RST# VBUS DM DP AVDD33 AVDDL U_TXP1 U_TXN1 U_TXN2 U_TXP2 AVDDL U_RXP1 U_RXN1 U_RXN2 U_RXP2 AVDDL VCCK VCCO AVDDL P_RXN1 P_RXP1 AVDDL P_TXN1 P_TXP1 REXT AVDDL P_RXN0 P_RXP0 AVDDL P_TXN0 P_TXP0 AVDDL CLKN CLKP AVDDL XIN XOUT XAVDDH VCCK P_RSTN P_CLKREQN VCCO GPIO12 GPIO11 GPIO10 TME CC2 CC1 GND LXO EP'.replace('GPIO7_VCCO','VCCO'),
'+5V_SW +1V0 SPI_MISO SPI_SCK SPI_MOSI +3V3 SPI_CS - - DETECT +3V3 - - - RESET_N +5V_SW USB_N USB_P LDO33 +1V0 TX1C_P TX1C_N TX2C_N TX2C_P +1V0 RX1_P RX1_N RX2_N RX2_P +1V0 +1V0 +3V3 +1V0 PRX1_N PRX1_P +1V0 PTX1C_N PTX1C_P REXT +1V0 PRX0_N PRX0_P +1V0 PTX0C_N PTX0C_P +1V0 REF_N REF_P +1V0 XTAL_I XTAL_O +3V3 +1V0 PERST_N CLKREQ_N +3V3 - - - GND CC2 CC1 GND LX1 GND')
jn={a+str(i+1):n for a,nn in [('A','GND TX1_P TX1_N VBUS CC1 USB_P USB_N - VBUS RX2_N RX2_P GND'),('B','GND TX2_P TX2_N VBUS CC2 USB_P USB_N - VBUS RX1_N RX1_P GND')] for i,n in enumerate(nn.split())}
jn['SH']=G
jnames={k:('SHIELD' if k=='SH' else ('SBU'+('1' if k=='A8' else '2') if n=='-' else n.replace('USB_P','D+').replace('USB_N','D-'))) for k,n in jn.items()}
place('J1','USB-C 10G','Molex 105450-0101',lib('Connector_USB.pretty/USB_C_Receptacle_Molex_105450-0101'),4.325,21.6,jnames,jn,-90)
q=open(d+'symbols/Connector.kicad_sym').read().split('(symbol "Bus_M.2_Socket_M_1_1"')[1].split('(embedded_fonts')[0]
mnames={one(i,'number')[1]:one(i,'name')[1].split('/')[0] for i in many(s.loads('(symbol '+q),'pin')}
mnames['MP']='SHIELD'
mn={k:{'GND':G,'3.3V':V,'SHIELD':G}.get(i,'-') for k,i in mnames.items()}
for i,n in zip([29,31,35,37,41,43,47,49,50,52,53,55],'PRX1_N PRX1_P PTX1_N PTX1_P PRX0_N PRX0_P PTX0_N PTX0_P PERST_N CLKREQ_N REF_N REF_P'.split()):mn[str(i)]=n
place('J2','M.2 M-key','TE Connectivity 1-2199230-6',get('Connector_PCBEdge.pretty/TE_M.2_M'),26.75,14,mnames,mn,90)
place('H1','M2 / 2280','M2 through screw, spacer and nut kit',lib('MountingHole.pretty/MountingHole_2.2mm_M2_Pad'),106.5,14,'CHASSIS','GND')
place('U2','TPS563201','Texas Instruments TPS563201DDCR',lib('Package_TO_SOT_SMD.pretty/SOT-23-6'),20.6,5.1,'GND SW VIN VFB EN VBST','GND SW +5V_SW FB +5V_SW BST',0,True)
place('U3','W25Q16JV','Winbond W25Q16JVSNIQ',lib('Package_SO.pretty/SOIC-8_3.9x4.9mm_P1.27mm'),4.35,11.65,'CS# DO WP# GND DI CLK HOLD# VCC','SPI_CS SPI_MISO +3V3 GND SPI_MOSI SPI_SCK +3V3 +3V3',180)
place('Y1','25 MHz','Kyocera CX3225FB25000F0FZZH1',lib('Crystal.pretty/Crystal_SMD_3225-4Pin_3.2x2.5mm'),17.4,5.55,'XI GND XO GND','XTAL_I GND XTAL_O GND',90)
for k,x,y,back,v,n in [(1,27.22,7.62,True,'2.2uH','SW +3V3'),(2,11.15,5.0,False,'4.7uH','LX1 +1V0')]:
 place('L'+str(k),v,'Coilcraft XAL4020-'+('222' if k==1 else '472')+'MEC',lib('Inductor_SMD.pretty/L_Coilcraft_XAL4020-XXX'),x,y,'~ ~',n,180 if back else 0,back)
caps={'1n':'Murata GRM155R71H102KA01D','100n':'Murata GRM155R71C104KA88D','220n':'Murata GRM155R61A224KE19D','1u':'Murata GRM155R61A105KE15D','4.7u':'Murata GRM188R61A475KE15D','10u':'Murata GRM21BR61A106KE19L','22u':'Murata GRM21BR61A226ME44L','15p':'Murata GRM1555C1H150JA01D'}
def pair(ref,v,x,y,n,m,a=0,z=0,sz='0402'):
 r=ref[0]=='R'
 if sz=='0402':
  foot=bare(ref[0]+'_0402_Dense',1,.5,.83,.36,land(1,-.475,0,.51,.5)+land(2,.475,0,.51,.5))
  foot.append(s.loads('(model "${KICAD10_3DMODEL_DIR}/'+('Resistor' if r else 'Capacitor')+'_SMD.3dshapes/'+ref[0]+'_0402_1005Metric.step" (offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0)))'))
 else:foot=lib('Capacitor_SMD.pretty/C_'+sz+('_2012Metric' if sz=='0805' else '_1608Metric'))
 place(ref,v,('Yageo RC0402FR-07'+v.upper()+'L') if r else ("Murata GRM188R61A105KA61D" if ref=="C31" else caps[v]),foot,x,y,'~ ~',[n,m],a,bool(z))
def cap(k,v,x,y,n,a=0,z=0,sz='0402'):pair('C'+str(k),v,x,y,n,G,a,z,sz)
def res(k,v,x,y,n,m,a=0,z=0):pair('R'+str(k),v,x,y,n,m,a,z)
cap(1,'10u',23.72,5.1,U,-90,1,'0805')
cap(2,'100n',21.6,7.42,U,180,1)
pair('C3','100n',20.6,2.88,'SW','BST',0,1)
for i,x in enumerate([30.7,32.8]):cap(4+i,'22u',x,8.4,V,-90,1,'0805')
res(1,'33K2',18.85,7.42,V,'FB',0,1)
res(2,'10K',17.48,5.87,'FB',G,-90,1)
for i,y in enumerate([11.15,11.89,14.05,14.79]):
 n='PTX'+str(i//2)
 t=['_P','_N'][i%2]
 pair('C'+str(6+i),'220n',20.65,y,n+'C'+t,n+t)
for i,x in enumerate([19.1,19.86]):
 t=['_P','_N'][i]
 pair('C'+str(10+i),'100n',10.1,x+.34,'TX1'+t,'TX1C'+t,0)
for i,y in enumerate([23.35,24.1]):
 t=['_N','_P'][i]
 pair('C'+str(12+i),'100n',10.65,y,'TX2C'+t,'TX2'+t,0,1)
cap(14,'4.7u',8.51,8.15,U,180,0,'0603')
cap(15,'10u',14.65,5.15,T,90,0,'0805')
cap(16,'4.7u',10.52,18.31,'LDO33',180,0,'0603')
cap(17,'1u',9.17,15.91,U,180)
cap(18,'100n',9.2,11.45,V,180)
cap(19,'100n',9.2,13.8,V,180)
cap(20,'100n',14.15,8.1,V,180)
cap(21,'100n',16.15,8.1,V,180)
cap(22,'100n',19.87,17.3,V,0)
cap(23,'100n',2.05,15.25,V,0)
cap(24,'100n',11.6,11.5,T,90,1)
cap(25,'100n',12.9,15.95,T,180,1)
cap(26,'100n',16.55,15.95,T,0,1)
cap(27,'100n',18.5,14.65,T,90,1)
cap(28,'100n',18.5,11.05,T,-90,1)
cap(29,'1u',14.85,9.7,T,180,1)
cap(30,'10u',33.61,20.25,V,180,1,'0805')
cap(31,'1u',33.4,5.45,V,180,1,'0603')
cap(32,'15p',19.9,6.25,'XTAL_I',-90)
cap(33,'15p',17.0,3.05,'XTAL_O',0)
res(3,'12K',20.4,13.7,'REXT',G,180,1)
res(4,'5K1',5.5,16.2,'CC1',G,90,1)
res(5,'5K1',3.48,21.5,'CC2',G,90,1)
res(6,'10K',8.65,12.65,U,'DETECT',0,1)
res(7,'15K',8.65,13.55,G,'DETECT',0,1)
res(8,'68K',8.7,14.85,V,'RESET_N',0,1)
cap(34,'4.7u',9,16.1,'RESET_N',180,1,'0603')
res(9,'10K',32.7,9.55,'CLKREQ_N',V)
res(10,'10K',5.85,15.3,'SPI_CS',V)
cap(35,'100n',32.7,22,V)
cap(36,'100n',12.95,10.3,T,180,1)
place('U4','TPS22975','Texas Instruments TPS22975DSGR',lib('Package_SON.pretty/Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm'),3.8,5.5,'VIN VIN ON VBIAS GND CT VOUT VOUT EP','VBUS VBUS VBUS VBUS GND SLEW +5V_SW +5V_SW GND',180,True)
cap(37,'4.7u',1.23,5.5,'VBUS',-90,1,'0603')
cap(38,'1n',6.37,4.97,'SLEW',-90,1)
if __name__=='__main__':print(len(parts),len(pads));print({k:pads[k] for k in ['Y1.1','Y1.3','L1.1','C3.1','C4.1','R1.1','U1.39','U1.44','J1.A1','J2.29','J2.50','C16.1']})
