from inspectfp import *
import os,math,collections,json,uuid,csv
b=p.BOARD(); b.SetCopperLayerCount(4)
V=lambda x,y:p.VECTOR2I_MM(x,y)
B='V5';G='GND';A='V33';D='V12';I='VIN24';N='-'
parts={};nets={};count=collections.Counter(); keep=[]; queue=[]
def box(x,y,w,h): keep.append((x,y,w/2,h/2))
def custom(name):
 f=p.FOOTPRINT(b);f.SetFPID(p.LIB_ID('Hub',name))
 def pad(i,x,y,w,h):
  a=p.PAD(f);a.SetNumber(str(i));a.SetAttribute(p.PAD_ATTRIB_SMD);a.SetShape(p.PAD_SHAPE_RECT);a.SetSize(V(w,h));a.SetPosition(V(x,y));a.SetLayerSet(p.PAD.SMDMask());f.Add(a)
 for s in [-1,1]:
  if name=='RYQ':
   for i in range(4): pad(i+1 if s<0 else 17-i,s*2.4,(i-1.5)*.5,.6,.25)
   for i in range(2):
    pad(6-i if s<0 else 12+i,s*(1.5+i*.54),1.375,.25,.65)
    pad(20+i if s<0 else 19-i,s*(1.5+i*.54),-1.375,.25,.65)
   pad(7 if s<0 else 11,s*1,0,.25,3.4)
  if name=='RKS':
   for i in range(8):pad(i+2 if s<0 else 19-i,s*1.15,(i-3.5)*.5,.6,.25)
   for i in range(2):pad([1,20,10,11][i+int(s+1)],i*.5-.25,s*2.15,.25,.6)
  if name=='DRR':
   for i in range(6):pad(i+1 if s<0 else 12-i,s*1.39,(i-2.5)*.5,.62,.25)
  if name=='TCPP':
   for i in range(5):pad(i+1 if s<0 else 14-i,s*1.8,(i-2)*.5,.5,.27)
   for i in range(4):pad(i+6 if s>0 else 18-i,(i-1.5)*.5,s*1.8,.27,.5)
 if name=='RYQ':
  for i in range(3):pad(8+i,i*.5-.5,0,.25,3.4)
 else:
  n,w,h={'RKS':(21,1,3),'DRR':(13,1.3,2.5),'TCPP':(19,2.2,2.2)}[name];pad(n,0,0,w,h)
 return f
def add(ref,val,pat,x,y,nn,rot=0,auto=False,names=''):
 if len(ref)==1: count[ref]+=1;ref+=str(count[ref])
 if pat.startswith('@'):f=custom(pat[1:]);lib='Hub:'+pat[1:]
 else:
  path=glob.glob('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/*.pretty/'+pat+'.kicad_mod')[0]
  lib=path.split('/')[-2][:-7]+':'+path.split('/')[-1][:-10];f=p.FootprintLoad(*path[:-10].rsplit("/",1));f.SetFPID(p.LIB_ID(*lib.split(':')))
 f.SetReference(ref);f.SetValue(val)
 for t in [f.Reference(),f.Value()]:t.SetVisible(False)
 f.SetOrientationDegrees(rot)
 if type(nn)==str:nn=nn.split()
 if type(nn)==list:nn={str(i+1):n for i,n in enumerate(nn)}
 keys=list(dict.fromkeys(a.GetNumber() for a in f.Pads() if a.GetNumber()))
 assert set(keys)==set(nn),(ref,keys,nn)
 nm=names.split()
 if nm:assert len(nm)==len(keys),(ref,nm,keys)
 parts[ref]=[val,lib,nn,dict(zip(keys,nm)),str(uuid.uuid5(uuid.NAMESPACE_URL,ref))]
 b.Add(f)
 for a in f.Pads():
  n=nn.get(a.GetNumber(),N)
  if n==N:continue
  if n not in nets:nets[n]=p.NETINFO_ITEM(b,n);b.Add(nets[n])
  a.SetNet(nets[n])
 bb=f.GetBoundingBox(False,False);w=bb.GetWidth()/1e6;h=bb.GetHeight()/1e6
 if ref.startswith('J') and not auto:
  if 'PJ-' in val:box(x,6,12,14)
  elif '105450' in val:box(x,y,10,9)
  elif 'Hirose' in val:box(15,y,33,33)
  elif '6921' in val:box(x,y,17,21)
  else:box(x,y+5,4,14)
 elif auto:queue.append((f,x,y,w,h));return
 else:box(x,y,w,h)
 f.SetPosition(V(x,y))
def r(x,y,a,c,v='10k',size='0402',rot=0):add('R',v,'R_'+size+'_*Metric',x,y,[a,c],rot,True)
def cap(x,y,a,v='100n',size='0402',c=G,rot=0):add('C',v,'C_'+size+'_*Metric',x,y,[a,c],rot,True)
def xt(x,y,k):
 add('Y','25MHz 10pF','Crystal_SMD_3225-4Pin_3.2x2.5mm',x,y,[k+'I',G,k+'O',G])
 for i,n in enumerate('IO'):cap(x+3*i-1.5,y-2.6,k+n,'15p')
def pair(k):return [k+'_P',k+'_N']
def ac(x,y,a,c,rot=0):
 for i in range(2):cap(x+(i-.5)*bool(rot)*1.35,y+(i-.5)*(not rot)*1.35,pair(a)[i],'100n','0402',pair(c)[i],rot)
for x in [4,96]:
 for y in [4,76]:add('H','M3','MountingHole_3.2mm_M3',x,y,{})
add('J','CUI PJ-063AH','BarrelJack_CUI_PJ-063AH_Horizontal',83,11.8,{'1':'RAW','2':G,'MP':N},180)
add('F','7A 32V fast','Fuse_1206_3216Metric',83,16,['RAW',I])
add('D','SMBJ24A','D_SMB',91,16,[I,G])
for x in (78,86):cap(x,20,I,'10u 50V','1210')
for j,x in enumerate([50,57,80]):
 k=['U','P','Q'][j];v=['HOST',k+'BUS',k+'BUS'][j];nn={'SH':G}
 for i,h in enumerate('AB'):
  z=k+str(i+1)
  for m,n in enumerate([G,*pair(z+'T'),v,z+'CC',*pair(k+'D'),N,v,*pair(k+str(2-i)+'R')[::-1],G]):nn[h+str(m+1)]=n
 add('J','Molex 105450-0101','USB_C*105450*',x,4.6 if not j else 75.4,nn,0 if j else 180)
add('U','HD3SS3220RNH','Texas_RNH0030A*3.2mm',50,13,'U2CC U1CC GND GND HDET UTX_P UTX_N V33 URX_P URX_N - GND GND U1R_N U1R_P U1T_N U1T_P U2R_N U2R_P U2T_N U2T_P - - - - - - GND GND V5 GND',90,names='CC2 CC1 CURRENT PORT VDET TX+ TX- V33 RX+ RX- DIR MUX_ENn GND R1- R1+ T1- T1+ R2- R2+ T2- T2+ ADDR INT FLT SDA SCL ID GND CC_ENn VDD5 EP')
r(46,11,'HOST','HDET','900k');r(44,10,'HOST','HOST_OK','22k');r(44,12,'HOST_OK',G,'33k')
cap(53,14,A);cap(47,13,B);ac(49,23,'UT0','UTX',90)
add('J','Hirose DM1AA','SD_Hiro*',14.9,30,dict(zip('1 2 3 4 5 6 7 8 9 CP SH SW WP'.split(),'SD3 CMD GND SDV CLK GND SD0 SD1 SD2 GND GND CD WP'.split())),-90)
add('U','GL3224-OIY04','QFN-32-1EP_5x5mm_P0.5mm_EP3.3x3.3mm',36,29,'SRT_N SRT_P V12 STX_N STX_P SXI SXO V33 TERM - - - - - V5 V33 V12 SD1 SD0 CLK CMD SD3 SD2 UHS V33 SDV GND WP CD V33 SD_N SD_P GND',180,names='TX- TX+ AV12 RX- RX+ XI XO AV33 RTERM MISO MOSI CLK CS LED VBUS DV33 DV12 D1 D0 CK CM D3 D2 VUHS DV33 SDV GND WP CD AV33 D- D+ EP')
xt(36,22,'SX');r(40,25,'TERM',G,'680');ac(39,26,'SRT','SRX',90)
for i,n in enumerate([D,D,A,A,A,A,B,'SDV','UHS']):cap(36+4*math.cos(i*.7),29+4*math.sin(i*.7),n,'1u' if i>=7 else '100n')
for k,x,y,ports in [('H',50,31,['S','X','P','Q']),('K',36,51,['A','B','',''])]:
 nn=[]
 for i,z in enumerate(ports):
  if i==2:nn.extend([D,A])
  nn+=pair(z+'D')+pair(z+'T0')+[D]+pair(z+'RX') if z else [A,A,N,N,D,N,N]
 nn += [A,k+'4' if k=='H' else N,D,k+'3' if k=='H' else N,k+'2',k+'1','HOST_OK' if k=='H' else 'LINK_OK',N,N,k+'BC',k+'NR',k+'RST',D,A]
 nn+=pair('UD' if k=='H' else 'XD')+pair('UT0' if k=='H' else 'XRT')+[D]+pair('URX' if k=='H' else 'XTX')+[N,k+'O',k+'I',A,k+'BIAS',G]
 add('U','USB5744/2G','QFN-56-1EP_7x7mm_P0.4mm_EP5.6x5.6mm',x,y,nn,names=' '.join(('D+%d D-%d TX+%d TX-%d V12 RX+%d RX-%d '%((1,)*6)+'D+2 D-2 TX+2 TX-2 V12 RX+2 RX-2 V12 V33 D+3 D-3 TX+3 TX-3 V12 RX+3 RX-3 D+4 D-4 TX+4 TX-4 V12 RX+4 RX-4 V33 CTL4 V12 CTL3 CTL2 CTL1 VDET SCL SDA BC NR RESET V12 V33 UD+ UD- UT+ UT- V12 UR+ UR- TEST XO XI V33 BIAS EP').split()))
 xt(x-5 if k=='H' else x,y-6,k);r(x-5,y-4,k+'BIAS',G,'12k')
 for i,z in enumerate(['BC','NR','RST']):r(x+5,y-1.6*i,k+z,A if i==2 else G,'10k' if i==2 or (k=='K' and i==0) else '200k')
 cap(x+6,y-4,k+'RST','1u')
 for i,n in enumerate([t for t in nn if t in [A,D]][:12 if k=='H' else 12]):cap(x+5*math.cos(i*.53),y+5*math.sin(i*.53),n)
r(42,44,'H2','LINK_OK','1k');r(43,45,'LINK_OK',G,'100k')
for i,j,a,c,o in [(43,30,'ST0','STX',0),(43,34,'XT0','XTX',0),(37,43,'XRT','XRX',90),(49,38,'PT0','PTX',90),(54,38,'QT0','QTX',90),(29,49,'AT0','ATX',0),(29,54,'BT0','BTX',0)]:ac(i,j,a,c,o)
for k,x in zip('AB',[16,36]):
 add('J','Wuerth 692122030100','USB3_A_Rec*',x,72.7,dict(zip('1 2 3 4 5 6 7 8 9 SH'.split(),[k+'BUS',*pair(k+'D')[::-1],G,*pair(k+'RX')[::-1],G,*pair(k+'TX')[::-1],G])))
 r(x-4,60,k+'OUT',k+'BUS','20m 1%','1206')
 add('U','INA180A1','SOT-23-5',x-8,59,[k+'MON',G,B,k+'BUS',k+'OUT'],names='OUT GND VS IN- IN+')
 cap(x-9,57,B);cap(x-5,66,k+'BUS','100u 10V','1210')
add('U','TPS2561DGNR','MSOP-10-1EP*1.73x1.98mm',21,55,'GND V5 V5 K1 K2 K2 LIM BOUT AOUT K1 GND',names='GND IN IN EN1 EN2 FLT2 ILIM OUT2 OUT1 FLT1 EP')
r(24,55,'LIM',G,'30.1k');cap(17,55,B,'10u 10V','0805')
add('U','LMR51450DRR','@DRR',13,50,'SW SW SW BST - - FB GND VIN24 VIN24 VIN24 VIN24 GND',names='SW SW SW BOOT PG RT FB AGND EN VIN VIN VIN PGND')
add('L','6.8uH 8A','L_Coilcraft_XAL6060-XXX',5,51,['SW',B],180)
cap(11,52,'BST','100n','0402','SW');r(15,53,B,'FB','100k');r(15,52,'FB',G,'19.1k')
for i in range(3):cap(4+4*i,57,B,'22u 10V','1206');cap(17+4*i,48,I,'10u 50V','1210')
cap(15,49,I,'100n 50V','0603')
for z,x in [(A,15),(D,31)]:
 add('U','AP63200WU','TSOT-23-6',x,6,[z+'FB',z+'EN',I,G,z+'SW',z+'BT'],names='FB EN IN GND SW BST')
 r(x-2,4,I,z+'EN','100k');r(x-2,6,z+'EN',G,'20k')
 add('L','6.8uH 3A','L_Coilcraft_XAL6020-XXX',x+6.5,6,[z+'SW',z])
 cap(x,10,I,'10u 50V','1210');cap(x+3,3,z+'BT','100n','0402',z+'SW')
 for i in range(2):cap(x+7,10+2*i,z,'22u 10V','0805')
 r(x-3,3,z,z+'FB','31.2k' if z==A else '4.99k');r(x-3,5,z+'FB',G)
for j,k in enumerate('PQ'):
 x=66+j*23;t=57+j*23
 def u(s):return [k+n[1:] if n.startswith('.') else n for n in s.split()]
 add('U','HD3SS3212RKS','@RKS',t,63,u('- GND .TX_P .TX_N GND V33 .RX_P .RX_N .SEL - GND .2R_N .2R_P .2T_N .2T_P .1R_N .1R_P .1T_N .1T_P GND GND'),-90,names='RSV OE A0+ A0- GND VCC A1+ A1- SEL RSV GND C1- C1+ C0- C0+ B1- B1+ B0- B0+ GND EP')
 cap(t,60,A);r(t+3,60,k+'SEL',G,'100k')
 add('U','TCPP02-M18','@TCPP',t-6,69,u('.EN .CC1 V5 .CC2 .ANA .G .SRC .BUS .IS GND .2CC .BIAS .1CC GND '+(A if j else G)+' SDA SCL FAULT GND'),names='EN CC1 VCONN CC2 IANA GATE SRC VBUSc ISENSE GND CC2c CBIAS CC1c GND ADDR SDA SCL FLGn EP')
 cap(t-3,69,k+'BIAS','100n 50V','0603');cap(t-9,69,B,'1u')
 r(t-7,66,k+'EN',G,'100k')
 for m in [1,2]:cap(t-4,69+m,k+str(m)+'CC','220p 50V')
 add('U','TPS55289RYQ','@RYQ',x,38,u('V33 '+(A if j else G)+' SCL SDA GND .F VIN24 .S1 GND .S2 .VO .VO .REG .INT .COMP - GND .VCC .B2 .B1 V33'),names='EN MODE SCL SDA DITH FSW VIN SW1 PGND SW2 VOUT ISP ISN INT COMP CDC AGND VCC BOOT2 BOOT1 EXTVCC')
 add('L','4.7uH 9A','L_Coilcraft_XAL6060-XXX',x,45,u('.S1 .S2'))
 for m in [1,2]:cap(x+2*m-3,35,k+'B'+str(m),'100n','0402',k+'S'+str(m),90)
 cap(x+3,35,k+'VCC','4.7u 10V','0603');r(x-3,40,k+'F',G,'39.2k')
 r(x+4,37,k+'COMP',k+'RC','10k');cap(x+5,38,k+'RC','10n');cap(x+4,36,k+'COMP','47p');r(x+4,39,k+'INT',A)
 for i in range(3):
  cap(x-6,41+i*3,I,'10u 50V','1210');cap(x+6,41+i*3,k+'VO','22u 35V','1210')
 cap(x-2,41,I,'100n 50V','0603');cap(x+2,41,k+'VO','100n 50V','0603')
 r(x+4,50,k+'VO',k+'REG','10m 1%','1206')
 for i in [0,1]:
  add('Q','AO4400','SOIC-8_3.9x4.9mm_P1.27mm',x,53.5+8*i,u('.SRC .SRC .SRC .G '+('.IS ' if i else '.REG ')*4),90 if not i else -90,names='S S S G D D D D')
 r(x,66,k+'IS',k+'BUS','10m 1%','1206')
 cap(x,69,k+'BUS','4.7u 35V','1206')
 add('D','ESDA25P35-1U1M','D_SOD-323',x,72,[k+'BUS',G],0,True)
 r(x+2,70,k+'BUS',k+'ADC','100k');r(x+2,72,k+'ADC',G,'15k')
add('U','STM32G0B1CBT6','LQFP-48_7x7mm_P0.5mm',68,22,'LED_H LED_ERR LED_A V33 V33 V33 GND - - RESET PADC QADC PANA QANA AMON BMON HOST_OK FAULT H3 H4 PINT QINT PSEL QSEL PEN QEN PCC2 PCC1 - LED_P LED_Q - LED_B LED_PC SWDIO SWCLK LED_QC QCC1 - QCC2 - - - - SCL SDA - -',names='PC13 PC14 PC15 VBAT VREF VDD VSS PF0 PF1 NRST PA0 PA1 PA2 PA3 PA4 PA5 PA6 PA7 PB0 PB1 PB2 PB10 PB11 PB12 PB13 PB14 PB15 PA8 DB1 PC6 PC7 DB2 PA11 PA12 PA13 PA14 PA15 PD0 PD1 PD2 PD3 PB3 PB4 PB5 PB6 PB7 PB8 PB9')
for n in ['SCL','SDA','FAULT','RESET']:r(68,15,n,A,'2.2k' if n in ['SCL','SDA'] else '10k')
cap(62,24,'RESET')
for i in range(4):cap(62,19+i,A,'100n' if i else '4.7u')
add('J','SWD','PinHeader_1x05_P2.54mm_Vertical',96,21,'V33 SWDIO SWCLK RESET GND')
for k,x,y in [('ON',69,3),('ERR',74,3),('H',57,4),('A',26,77),('B',46,77),('P',50,77),('PC',64,77),('Q',73,77),('QC',87,77)]:
 add('D','RED' if k=='ERR' else 'BLUE' if len(k)==2 and k!='ON' else 'GREEN','LED_0603_1608Metric',x,y,[G,'LA'+k])
 r(x,y+(-2 if y>40 else 2),A if k=='ON' else 'LED_'+k,'LA'+k,'1k')
for k,x,y in [('U',50,8),('A',16,62),('B',36,62),('P',57,70),('Q',80,70)]:
 for i,z in enumerate((['1T','1R','2T','2R'] if k in 'UPQ' else ['TX','RX'])+['D']):
  for m,n in enumerate(pair(k+z)):add('D','ESD5V0D5B-TP TBD','D_SOD-523',x+2.1*(i-2),y+m*1.3,[n,G],90,True)
for f,x,y,w,h in sorted(queue,key=lambda a:-a[3]*a[4]):
 for dx,dy in sorted(((a,b) for a in range(-35,36) for b in range(-35,36)),key=lambda t:t[0]**2+t[1]**2):
  X=x+dx*.5;Y=y+dy*.5
  if w/2+.55<X<99.45-w/2 and h/2+.55<Y<79.45-h/2 and all(abs(X-i)>w/2+c+.05 or abs(Y-j)>h/2+d+.05 for i,j,c,d in keep):
   box(X,Y,w,h);f.SetPosition(V(X,Y));break
 else:raise Exception(f.GetReference())
json.dump(parts,open('parts.json','w'))
edge=p.PCB_SHAPE(b);edge.SetShape(p.SHAPE_T_RECT);edge.SetStart(V(0,0));edge.SetEnd(V(100,80));edge.SetWidth(50000);edge.SetLayer(p.Edge_Cuts);b.Add(edge)
p.SaveBoard('base.kicad_pcb',b)
out=open('pads','w')
for f in b.GetFootprints():
 for a in f.Pads():
  bb=a.GetBoundingBox();w=bb.GetWidth()/1e6;h=bb.GetHeight()/1e6
  if not a.GetNumber() and not a.GetDrillSize().x:continue
  print(a.GetNetname() or 'NC',bb.GetCenter().x/1e6,bb.GetCenter().y/1e6,w,h,int(bool(a.GetDrillSize().x)),f.GetReference(),a.GetNumber() or '-',file=out)
