from math import *
from collections import defaultdict
from types import SimpleNamespace as NS
import glob,sexpdata as sex,os,json,re,uuid,csv
from pathlib import Path
out=Path('../Atlas')
def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,'atlas45/'+s))
def rot(x,y,a):
 c=round(cos(radians(a)),9); s=round(sin(radians(a)),9)
 return round(x*c+y*s,6),round(-x*s+y*c,6)
def P(i,x,y,w,h,d=0):return (str(i),x,y,w,h,d)
def ic(n,m,rx,ry,p,w,h,ep=None):
 a=[]
 for k,j in enumerate([n,m,n,m]):
  for i in range(j):
   x,y=rot(-(rx if k%2==0 else ry),(i-(j-1)/2)*p,k*90)
   a.append(P(len(a)+1,x,y,*((h,w) if k%2==0 else (w,h))))
 if ep:a.append(P(len(a)+1,0,0,*ep))
 return a
def std(name,dx=0,dy=0):
 f=glob.glob('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/*.pretty/'+name+'.kicad_mod')[0]
 a=[]
 for p in sex.loads(open(f).read())[1:]:
  if type(p)!=list or str(p[0])!='pad':continue
  k={str(t[0]):t[1:] for t in p[4:]};x,y,*an=k['at'];w,h=k['size'];d=k.get('drill',[0])
  d=d[0] if len(d)==1 else tuple(d[1:3])
  if an and an[0]%180: w,h=h,w
  a.append(P(p[1],x+dx,y+dy,w,h,d))
 return a
parts={};pads=[];cnt=defaultdict(int); bynet=defaultdict(list);pins={};silk=[]; groups={};pairs=[];fix=[];vfix=[]
def section(name):
 global group
 group=name;groups[name]=[]
def part(r,mpn,fp,x,y,geom,nets,names='',a=0,z=0,body=None,v='',lc='',desc=''):
 if len(r)==1:
  cnt[r]+=1;r+=str(cnt[r])
 assert r not in parts,r
 if isinstance(nets,str):nets=nets.split()
 if type(names)==str:names=names.split()
 def get(l,i):
  if type(l)==dict:return l.get(i,'-')
  if i.isdigit() and len(l)>=int(i):return l[int(i)-1]
  return '-'
 obj=parts[r]=NS(r=r,mpn=mpn,fp=fp,x=x,y=y,a=a,z=z,body=body,geom=geom,ps=[],v=v or mpn,lc=lc,desc=desc,g=group)
 groups[group].append(obj)
 for i,s,t,w,h,d in geom:
  if z:t=-t
  u,b=rot(s,t,a); n=get(nets,i);name=get(names,i)
  if name=='-':name='~'
  if a%180: w,h=h,w
  pad=NS(i=i,x=round(x+u,5),y=round(y+b,5),w=w,h=h,d=d,n=n,name=name,z=2 if d else z,r=r,s=s,t=t)
  obj.ps.append(pad);pads.append(pad);pins[r,i]=pad
  if n!='-': bynet[n].append(pad)
 return obj
def two(sp,w,h):return [P(1,-sp/2,0,w,h),P(2,sp/2,0,w,h)]
sizes={'0402':(.98,.54,.55),'0603':(1.6,.8,.9),'0805':(1.9,1,1.3),'1206':(2.9,1.25,1.75),'1210':(2.9,1.3,2.6),'LED':(1.55,.85,.85),'ESD':(.7,.3,.5),'L7':(5.1,2.4,3.25),'L5':(3.6,1.9,2.55),'SMA':(4.3,2,1.9),'SMB':(4.5,2.2,2.5),'2410':(5,2.2,3)}
def pas(r,v,n,m,x,y,a=0,z=0,size='0402',mpn='',lc='',desc=''):
 sp,w,h=sizes[size]
 bw,bh={'L7':(7.5,7.1),'L5':(5.55,5.35),'SMA':(6.3,2.85),'SMB':(6.7,3.65),'LED':(2.4,.9),'ESD':(1.04,.52)}.get(size,(sp+w,h))
 return part(r,mpn or v,('LED_0603' if size=='LED' else 'X1SON_DPY' if size=='ESD' else r+'_'+size),x,y,two(sp,w,h),[n,m],{'D':['K','A']}.get(r,''),a,z,(bw,bh),v,lc,desc)
def R(v,n,m,x,y,a=0,z=0,size='0402',**kw):return pas('R',v,n,m,x,y,a,z,size,**kw)
def C(v,n,x,y,a=0,z=0,size='0402',m='GND',**kw):return pas('C',v,n,m,x,y,a,z,size,**kw)
def cap(n,x,y,a=0,z=0):return C('100n',n,x,y,a,z)
def label(x,y,t,sz=.85,a=0,z=0):silk.append((x,y,t,sz,a,z))
def crystal(pre,x,y,a=0):
 part('Y','X322525MOB4SI','Crystal_3225',x,y,[P(1,-1.2,.9,1.3,1.1),P(2,1.2,.9,1.3,1.1),P(3,1.2,-.9,1.3,1.1),P(4,-1.2,-.9,1.3,1.1)],[pre+'XI','GND',pre+'XO','GND'],'XI CASE XO CASE',a,0,(3.7,2.9),'25MHz CL12p')
 for k in [-1,1]:
  u,b=rot(k*2.55,0,a);C('18p',pre+('XI' if k==-1 else 'XO'),x+u,y+b,a+90*k)
def icpart(r,m,fp,x,y,geom,nets,names,a=0,z=0,body=None,lc=''):
 assert len(geom)==len(nets.split())==len(names.split()),(r,len(geom),len(nets.split()),len(names.split()))
 return part(r,m,fp,x,y,geom,nets,names,a,z,body,lc=lc)
def sot(n):return [P(j+1,-1.25,(j-1)*.95,1.05,.6) for j in range(3)]+[P(j+4,1.25,.95-j*1.9/(n-4),1.05,.6) for j in range(n-3)]
section('01   DC input and shared supplies')
G='GND';V='V3V3';W='V1V2';F='V5';T='VIN24'
for i,(x,y) in enumerate([(4,4),(96,4),(4,76),(96,76)]):
 part('H','M3 NPTH','MountingHole_3.2',x,y,[P('',0,0,3.2,3.2,3.2)],'',body=(6.6,6.6))
part('J1','PJ-063AH','CUI_PJ063AH',84,11.3,std('BarrelJack_CUI_PJ-063AH_Horizontal'),{'1':'DC_IN','2':G,'MP':G},{'1':'CENTER','2':'SLEEVE','MP':'SHELL'},180,0,(11,13,0,5.5))
pas('F','7A 63V','DC_IN','FUSED',85.5,15,180,0,'2410','0451007.MRL')
part('Q','AOD409','TO252',74,15.95,[P(1,-3.25,-2.28,2.2,1.45),P(2,3.1,0,6.4,5.7),P(3,-3.25,2.28,2.2,1.45)],'PGATE FUSED VIN24','G D S',body=(10.7,6.7,.98,0))
R('47k','PGATE',G,68,12.7)
pas('D','12V',T,'PGATE',68.3,15,90,0,'0603','BZT52C12T')
pas('D','SMBJ24A',T,G,64.8,14,-90,0,'SMB')
def bulk(n,x,y,v='47u 35V',a=0,z=0):
 part('C','EEEFK1V470P' if '35' in v else 'EEEFK1A151P','Al_6x6',x,y,two(5,3.5,1.7),[n,G],'+ -',a,z,(8.5,6.6),v)
bulk(T,74,6, a=180)
# LMR51450
icpart('U1','LMR51450SDRRR','DRR12',19,9,ic(6,0,1.39,0,.5,.25,.62,(1.3,2.5)),
'SW5 SW5 SW5 BOOT5 PG5 - FB5 GND VIN24 VIN24 VIN24 VIN24 GND','SW SW SW BOOT PG RT FB AGND EN VIN VIN VIN PGND',body=(3.4,3))
C('100n 16V','BOOT5',16.35,9,90,0,m='SW5')
pas('L','6.8uH 8A','SW5',F,11.6,9,180,0,'L7','XAL7070-682MEC')
for i in range(2):C('10u 50V',T,23.1,7.7+i*2.1,0,0,'1206')
C('100n 50V',T,19,6.8,180,0,'0603')
for i in range(3):C('22u 10V',F,6.6+i*2.2,15,-90,0,'1206')
R('100k',F,'FB5',19,11.35);R('18.7k','FB5',G,20.9,11.35)
R('10k','PG5',V,16.8,11.5,-90)
for j,(x,y,n,vin,val,l) in enumerate([(33.6,9,W,F,'10.2k','2.2uH'),(71,23.5,V,T,'45.3k','10uH')]):
 b='B'+str(j);en='EN33' if j else '-'
 icpart('U'+str(j+2),'TPS54202DDCR','SOT23_6',x,y,sot(6),f'GND {b}SW {vin} {b}FB {en} {b}BT','GND SW VIN FB EN BOOT',body=(3.55,3))
 C('100n 16V',b+'BT',x,y-2.2,180,0,m=b+'SW')
 pas('L',l+' 3A',b+'SW',n,x-5.2,y,180,0,'L5','FAUL0530-100MT' if j else 'XAL5030-222MEC')
 C('10u 50V' if j else '10u 10V',vin,x,y+2.9,180,0,'1206' if j else '0805')
 for h in [-1,1]:C('22u 10V',n,x-6.3+h*1.2,y+5,-90,0,'1206')
 R(val,n,b+'FB',x+2.5,y+1.6,90);R('10k',b+'FB',G,x+3.55,y+1.6,-90)
 if j:
  R('100k',F,en,x+3.4,y-.4);R('100k',en,G,x+5.4,y-.4);cap(en,x+4.4,y-1.45)
label(77,1.5,'24V / 6A',1,0,1)
label(86,18.4,'DC   + CENTER',.85)
section('02   Host and reversible mux')
usbc=std('USB_C_Receptacle_Amphenol_12401548E4-2A')
def typec(ref,p,x,y,a,bus):
 nets={};names={}
 for side in 'AB':
  k=1 if side=='A' else 2
  ns=[G,p+f'T{k}_P',p+f'T{k}_N',bus,p+f'CC{k}',p+'D_P',p+'D_N','-',bus,p+f'R{3-k}_N',p+f'R{3-k}_P',G]
  for i,t in enumerate('GND TX+ TX- VBUS CC D+ D- SBU VBUS RX- RX+ GND'.split()):
   key=side+str(i+1);nets[key]=ns[i];names[key]=t
 nets['SH']=G;names['SH']='SHELL'
 return part(ref,'12401548E4-2A','Amphenol_USB_C_24',x,y,usbc,nets,names,a,0,(10,10.6))
typec('J2','PC',50,4.45,180,'PC_VBUS')
# RNH30: ends shortened to avoid adjacent corner land
geom=ic(10,5,1.227,2.227,.4,.2,.5,(1.2,3.2))
icpart('U4','HD3SS3220RNHR','RNH30',50,15.4,geom,
'PCCC2 PCCC1 GND GND PC_DET PCTX_P PCTX_N V3V3 PCRX_P PCRX_N PC_DIR GND GND PCR1_N PCR1_P PCT1_N PCT1_P PCR2_N PCR2_P PCT2_N PCT2_P GND PC_INT - SDA SCL - GND GND V5 GND',
'CC2 CC1 CURRENT PORT VBUS_DET TX+ TX- VCC33 RX+ RX- DIR EN_MUXn GND RX1- RX1+ TX1- TX1+ RX2- RX2+ TX2- TX2+ ADDR INTn VCONN_FLTn SDA SCL ID GND EN_CCn VDD5 EP',90,0,(2.5,4.5))
R('909k','PC_VBUS','PC_DET',47.6,12.2,0,1);R('49.9k','PC_VBUS','PC_VALID',43,11.8,0,1);R('100k','PC_VALID',G,41,11.8,0,1)
R('200k','PC_DIR',V,53.6,17.5);R('10k','PC_INT',V,56.4,13.1)
cap(V,49,18,0,1);cap(F,54.8,15.5);C('4.7u 10V',F,56.6,15.5,90,0,'0603')
C('100n 16V','PC_VBUS',44.5,8,90,1)
for j in (1,2):pas('D','ESD5V','PCCC'+str(j),G,43,5+j*1.2,0,1,'0402','PESD5V0S1BL,315')
pas('D','ESD5V','PC_VBUS',G,44,10,0,1,'0402','PESD5V0S1BL,315')
label(38,3,'HOST   DATA',1.05)
section('03   Hub fabric and clocks')
def hub(j,x,y,ports):
 b='H'+str(j);up=('PC','CAS')[j-1]
 def lanes(p,d=False):
  tx,rx=(('RXC','TX') if d else ('TXC','RX'))
  return [p+'D_P',p+'D_N',p+tx+'_P',p+tx+'_N',W,p+rx+'_P',p+rx+'_N'] if p else [V,V,'-','-',W,'-','-']
 ns=lanes(ports[0])+lanes(ports[1])+[W,V]+lanes(ports[2])+lanes(ports[3])+[V,('C2_PWR' if j==1 else '-'),W,('C1_PWR' if j==1 else '-'),('CAS_EN' if j==1 else 'A2_PWR'),('SD_EN' if j==1 else 'A1_PWR'),('PC_VALID' if j==1 else 'CAS_EN'),('HUB_SCL' if j==2 else '-'),('HUB_SDA' if j==2 else '-'),b+'BC',b+'NR',b+'RESET',W,V]+lanes(up,j==2)+[G,b+'XO',b+'XI',V,b+'BIAS',G]
 def labels(p):return f'{p}D+ {p}D- {p}TX+ {p}TX- VDD12 {p}RX+ {p}RX- '
 nm=labels('1')+labels('2')+'VDD12 VDD33 '+labels('3')+labels('4')+'VDD33 CTL4 VDD12 CTL3 CTL2 CTL1 VBUS_DET SMCLK SMDAT CFG_BC CFG_NR RESETn VDD12 VDD33 '+labels('UP')+'ATEST XO XI VDD33 RBIAS EP'
 icpart('U'+str(j+4),'USB5744-I/2G','VQFN56',x,y,ic(14,14,3.4,3.4,.4,.21,.75,(4.6,4.6)),' '.join(ns),nm,body=(7.55,7.55))
 crystal(b,x-4.4 if j==1 else x-2.4,y-(6.55 if j==1 else 8.6),0)
 R('12k',b+'BIAS',G,x-5.25 if j==1 else x-3.5,y-4.25)
 for idx,(dx,dy,rail,a) in enumerate([(-4.4,-1,W,0),(-4.4,1.5,W,0),(-2.6,4.3,W,90),(-1.4,4.3,V,90),(.2,4.3,W,90),(2,4.3,W,90),(4.3,2,V,0),(4.3,.5,W,0),(3,-4.3,W,90),(1.8,-4.3,V,90),(-.4,-3.2,W,90),(-2.7,-4.3,V,90)]):
  cap(rail,x+dx,y+dy,a,1)
 for k,n in enumerate([V,W]):C('4.7u 10V',n,x+6.2,y+1.2+1.5*k,180,0,'0603')
 R('10k' if j==2 else '200k',b+'BC',G,x+5.2,y-2.6)
 R('200k' if j==2 else '10k',b+'NR',G,x+5.2,y-3.65)
 R('10k',V,b+'RESET',x+5.4,y-4.7);C('1u',b+'RESET',x+5.4,y-5.8)
hub(1,50,29,['SD','CAS','C1','C2'])
hub(2,36.5,50,['A1','A2',None,None])
for i,n in enumerate(['HUB_SDA','HUB_SCL']):R('10k',n,V,42.75,48.25+1.05*i)
section('04   SD reader and socket')
part('J7','DM1AA-SF-PEJ(82)','SD_Hirose',14,34.7,std('SD_Hirose_DM1AA_SF_PEJ82'),dict(zip('1 2 3 4 5 6 7 8 9 CP SW WP SH'.split(),'DAT3 CMD GND SD_VCC SDCLK GND DAT0 DAT1 DAT2 GND CARDn LOCK GND'.split())),dict(zip('1 2 3 4 5 6 7 8 9 CP SW WP SH'.split(),'D3 CMD VSS VDD CLK VSS D0 D1 D2 COM CD WP SHELL'.split())),-90,0,(31,31.9))
icpart('U7','GL3224-OIY04','QFN32',36,30,ic(8,8,2.43,2.43,.5,.25,.75,(3.1,3.1)),
'SDRXC_N SDRXC_P GL12 SDTX_N SDTX_P GLXI GLXO GL33 GLTERM - - - - - GL5 GL33 GL12 DAT1 DAT0 SCK CMD DAT3 DAT2 VUHS GL33 SD_VCC GND LOCK CARDn GL33 SDD_N SDD_P GND',
'TX- TX+ AVDD12 RX- RX+ X1 X2 AVDD33 RTERM MISO MOSI SCLK CS LED VBUS DVDD33 DVDD12 D1 D0 CLK CMD D3 D2 VUHS DVDD33 SD_VCC GND WP CDn AVDD33 D- D+ EP',180,0,(5.6,5.6),'C157357')
crystal('GL',37,23.65,0)
R('680', 'GLTERM',G,34.35,26)
R('22','SCK','SDCLK',32.1,30,0,1)
for idx,(n,x,y) in enumerate([('GL33',36.9,26),('GL33',34.6,34.3),('GL12',32,28),('GL12',40,30.7),('GL33',33,26),('GL33',37,34.3)]):cap(n,x,y,0,1)
for i,n in enumerate(['GL5','GL33','GL12','VUHS','SD_VCC']):
 C('4.7u 10V',n,32.2+i*2.5,36,90,1,'0603')
C('10u 10V','SD_VCC',27.1,35,0,1,'0805')
icpart('U8','TPS2069CDBVR','SOT23_5',36,17.5,sot(5),'GL5 GND SD_EN SD_EN V5','OUT GND FLTn EN IN',body=(3.55,3))
cap(F,38,15.2);C('10u 10V','GL5',33,17.4,90,0,'0805')
label(14,17.9,'SD   /   UHS-I',1)
section('05   Type-A charging outputs')
for j,x in enumerate([15,35]):
 p='A'+str(j+1);b=p+'_5V';e=p+'_PWR'
 part('J'+str(3+j),'48393-0001','USB3_Molex_A',x,69.5,std('USB3_A_Molex_48393-001',-3.5),dict(zip('1 2 3 4 5 6 7 8 9 SH'.split(),[b,p+'D_N',p+'D_P',G,p+'RX_N',p+'RX_P',G,p+'TX_N',p+'TX_P',G])),dict(zip('1 2 3 4 5 6 7 8 9 SH'.split(),'VBUS D- D+ GND RX- RX+ GND TX- TX+ SHELL'.split())),body=(14,14.25,0,4.62))
 icpart('U'+str(9+j),'TPS2069CDBVR','SOT23_5',x-8,60,sot(5),f'{b} GND {e} {e} V5','OUT GND FLTn EN IN',180,0,(3.55,3))
 cap(F,x-9,62.1)
 C('10u 10V',F,x-10.9,60,90,0,'0805')
 bulk(b,x-(10.7 if j else 10.15),54.8,'150u 10V',180,j)
 cap(b,x-6.2,62.1)
 pas('D','ESD5V',b,G,x-5,65,0,0,'0402','PESD5V0S1BL,315')
 label(x,78,'A'+str(j+1)+'    CDP',.9,0,1)
for j,x in enumerate([54,78]):
 section('0'+str(6+j)+'   PD '+str(j+1)+' switching and data')
 p='C'+str(j+1);b=p+'_BUS';s=p+'SRC';gate=p+'G';src=p+'RAW';pr=p+'OUT';isn=p+'IS';vc=p+'VC';fault=p+'FLT';en=p+'EN'
 typec('J'+str(5+j),p,x,75.55,0,b)
 mux=[P(1,-.25,-2.15,.25,.6)]+[P(i+2,-1.15,(i-3.5)*.5,.6,.25) for i in range(8)]+[P(10,-.25,2.15,.25,.6),P(11,.25,2.15,.25,.6)]+[P(i+12,1.15,(3.5-i)*.5,.6,.25) for i in range(8)]+[P(20,.25,-2.15,.25,.6),P(21,0,0,1,3)]
 icpart('U'+str(11+j*3),'HD3SS3212IRKSR','RKS20',x,64,mux,
 f'- GND {p}RX_P {p}RX_N GND V3V3 {p}TX_P {p}TX_N {p}SEL - GND {p}T1_N {p}T1_P {p}R1_N {p}R1_P {p}T2_N {p}T2_P {p}R2_N {p}R2_P GND GND',
 'RSV OEn A0+ A0- GND VCC A1+ A1- SEL RSV GND C1- C1+ C0- C0+ B1- B1+ B0- B0+ GND EP',-90,0,(2.5,4.9))
 cap(V,x,61.6,0,1);R('100k',p+'SEL',G,x-3.5,62.6,90)
 t=x+8
 icpart('U'+str(12+j*3),'TCPP02-M18','QFN18',t,69,ic(5,4,1.6,1.6,.5,.27,.6,(2.16,2.16)),
 f'{en} {p}U1 V5 {p}U2 {p}I {gate} {s} {b} {isn} GND {p}CC2 {p}BIAS {p}CC1 GND '+(G if j==0 else V)+f' SDA SCL {fault} GND',
 'EN CC1 VCONN CC2 IANA GATE SRC VBUSc ISENSE GND CC2c CBIAS CC1c GND ADD SDA SCL FLGn EP',180,0,(3.85,3.85))
 C('100n 50V',p+'BIAS',t-2.9,68.8,90,0,'0603')
 C('1u',F,t+2.55,69,90)
 for k in range(2):C('330p 50V',p+'CC'+str(k+1),x+6,72+k*1.1)
 R('10k',fault,V,t+2,72);R('100k',en,G,t+2,73.1)
 R('100k',b,p+'V',t,74.3);R('15k',p+'V',G,t+2,74.3);C('1n',p+'V',t+4,74.3)
 C('4.7u 35V',b,t,76.3,180,0,'1206')
 pas('D','SMAJ20A',b,G,x+14,72,180,1,'SMA')
 # Both SO-8 drains point out from common source
 for h in range(2):
  n=isn if h else pr
  icpart('Q'+str(2+j*2+h),'AO4406A','SO8',x+15,55.2+h*7.9,ic(4,0,2.7,0,1.27,.65,1.9),f'{s} {s} {s} {gate} {n} {n} {n} {n}','S S S G D D D D',90 if not h else -90,0,(7.3,5.2))
 R('10m 1%',isn,b,x+15,69.2,-90,0,'1206',mpn='WSL1206R0100FEA')
 R('1M',gate,s,x+11.3,58,90)
 label(x,78.7,'PD '+str(j+1)+'    45W',.7,0,1)
 section('0'+str(8+j)+'   PD '+str(j+1)+' converter')
 # RYQ has full-length VIN/SW/PGND/SW/VOUT bars
 X=x+12;Y=39
 ryq=[P(i+1,-2.4,(i-1.5)*.5,.6,.25) for i in range(4)]+[P(5,-2.04,1.375,.25,.65),P(6,-1.54,1.375,.25,.65)]+[P(7+i,u,0,.33 if not u else .25,3.4) for i,u in enumerate([-1.04,-.54,0,.54,1.04])]+[P(12,1.54,1.375,.25,.65),P(13,2.04,1.375,.25,.65)]+[P(14+i,2.4,(1.5-i)*.5,.6,.25) for i in range(4)]+[P(18+i,u,-1.375,.25,.65) for i,u in enumerate([2.04,1.54,-1.54,-2.04])]
 sw=p+'SW';bo=p+'BT';mode=V if not j else G
 icpart('U'+str(13+j*3),'TPS55289RYQR','RYQ21',X,Y,ryq,
 f'{en} {mode} SCL SDA GND {p}FS VIN24 {sw}1 GND {sw}2 {src} {src} {pr} {fault} {p}COMP - GND {vc} {bo}2 {bo}1 V3V3',
 'EN MODE SCL SDA SYNC FSW VIN SW1 PGND SW2 VOUT ISP ISN INTn COMP CDC AGND VCC BOOT2 BOOT1 EXTVCC',body=(5.4,3.4))
 for k,o in enumerate([-1,1]):
  C('100n 16V',bo+str(k+1),X+o*1.08,Y-2.43,0 if k==0 else 180,0,m=sw+str(k+1))
 pas('L','4.7uH 9A',sw+'1',sw+'2',X,Y+6.25,0,0,'L7','XAL7070-472MEC')
 C('10u 10V',vc,X+3.9,Y-2.48,0,0,'0805')
 C('100n 50V',T,X-3.4,Y-2.4,180,0,'0603')
 for k in range(2):C('10u 50V',T,X-2.25-2.2*k,Y-6,90,0,'1206')
 for k in range(4):C('22u 35V',src,X+.5+2.15*k,Y-6,90,0,'1206')
 R('10m 1%',src,pr,X+5,Y+3,-90,0,'1206',mpn='WSL1206R0100FEA')
 R('49.9k',p+'FS',G,X-3.5,Y+2.1)
 R('15k',p+'COMP',p+'RC',X+4,Y)
 C('10n',p+'RC',X+6,Y);C('47p',p+'COMP',X+4,Y-1)
section('10   Control and indicators')
icpart('U17','STM32G0B1CBT6','LQFP48',49.2,49,ic(12,12,4.25,4.25,.5,.28,1.5),
'FAULT_LED H1RESET H2RESET V3V3 V3V3 V3V3 GND C1_PWR C2_PWR NRST C1V C2V C1I C2I C1EN C2EN C1FLT C2FLT C1SEL C2SEL PC_INT A1_PWR A2_PWR A1_LED A2_LED C1_LED C1U2 C1U1 - C2_LED PD1_LED - HUB_SCL HUB_SDA SWDIO SWCLK PD2_LED C2U1 - C2U2 - PC_LED PG5 - SCL SDA - -',
'PC13 PC14 PC15 VBAT VREF+ VDD_A VSS_A PF0 PF1 NRST PA0 PA1 PA2 PA3 PA4 PA5 PA6 PA7 PB0 PB1 PB2 PB10 PB11 PB12 PB13 PB14 PB15_CC2 PA8_CC1 PA9 PC6 PC7 PA10 PA11 PA12 PA13 PA14 PA15 PD0_CC1 PD1 PD2_CC2 PD3 PB3 PB4 PB5 PB6 PB7 PB8 PB9',180,0,(10,10))
for i in range(3):cap(V,55.3,49+i*1.1,0 if i==0 else 180)
C('4.7u 10V',V,57.3,50,90,0,'0603')
cap('NRST',55.3,46.3);R('10k','NRST',V,55.3,45.2)
for i,n in enumerate(['SCL','SDA']):R('2.2k',n,V,50+i*1.1,55,90)
part('J8','PZ2.54-1X5P-H25','SWD_1x05',86,23,[P(i+1,(i-2)*2.54,0,1.7,1.7,1) for i in range(5)],'V3V3 SWDIO SWCLK NRST GND','VTREF DIO CLK RST GND',body=(12.7,2.54))
label(86,25.4,'3V  IO  CK  R  G',.75);label(86,20.7,'SWD',.8)
for i,(p,x,y,col) in enumerate([('PWR',95,11,'GN'),('FAULT',95,16,'RD'),('PC',42,6,'GN'),('A1',6,68,'GN'),('A2',25,72,'GN'),('C1',47,73,'GN'),('PD1',47,77,'BL'),('C2',71,73,'GN'),('PD2',71,77,'BL')]):
 n=p+'_K'
 pas('D',col,n,V,x,y,0,0,'LED',{'GN':'KT-0603G','BL':'KT-0603B','RD':'KT-0603R'}[col])
 R('680' if col!='BL' else '330',n,G if i==0 else p+'_LED',x,y+1.25)
 label(x,y-1.45,('ON','ERR','LINK','A1','A2','C1','PD','C2','PD')[i],.75)
def box(o):
 w,h,*q=o.body
 x,y=rot(*q,o.a) if q else (0,0)
 if o.a%180:w,h=h,w
 return o.x+x,o.y+y,w,h
def dist(a,b):
 x,y,w,h=a;X,Y,W,H=b
 return max(abs(x-X)-(w+W)/2,abs(y-Y)-(h+H)/2)
def check():
 for i,p in enumerate(list(parts.values())):
  for q in list(parts.values())[:i]:
   if p.z==q.z and dist(box(p),box(q))<.105:print('overlap',p.r,q.r,box(p),box(q))
 for n,l in bynet.items():
  if len(l)==1:print('single',n)
 for i,p in enumerate(pads):
  for q in pads[:i]:
   if p.r!=q.r and (p.z==q.z or max(p.z,q.z)==2) and dist((p.x,p.y,p.w,p.h),(q.x,q.y,q.w,q.h))<.1:print('pads',p.r,q.r)
if __name__=='__main__':check()
section('11   SuperSpeed AC coupling')
def ends(n):return [bynet[n+k][0] for k in ('_P','_N')]
def normal(p):
 o=parts[p.r]
 if p.r[0]=='J':return (0,1 if p.r=='J2' else -1)
 if abs(p.x-o.x)>abs(p.y-o.y) and p.w>p.h or p.w>p.h:return (1 if p.x>o.x else -1,0)
 return (0,1 if p.y>o.y else -1)
def ss_cap(n):
 u,v=ends(n+'C')
 dx,dy=normal(u)
 for k,(p,q) in enumerate(((u,v),(v,u))):
  x=(p.x+q.x)*.5+dx*1.82+(.395*copysign(1,p.x-q.x) if dy else 0)
  y=(p.y+q.y)*.5+dy*1.82+(.395*copysign(1,p.y-q.y) if dx else 0)
  C('100n',p.n,x,y,round(degrees(atan2(-dy,dx))),0,m=n+('_N' if k else '_P'))
for n in ['PCTX','CASTX','CASRX','SDTX','SDRX','A1TX','A2TX','C1TX','C2TX']:ss_cap(n)
if __name__=='__main__':check()
