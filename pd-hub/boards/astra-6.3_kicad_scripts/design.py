from pads import *
import math,re,csv,collections,uuid,functools
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_DNS,'Soundings-hub1-'+k))
stock={i['lcsc']:i for f in glob.glob('stock/*') for i in json.load(open(f))}
def rot(x,y,a):return [(x,y),(-y,x),(-x,-y),(y,-x)][a%4]
def std(x):
 q=glob.glob(F+'/*/'+x+'*')[0]
 pads=[]
 for p in s.loads(open(q).read())[1:]:
  if type(p)!=list or str(p[0])!='pad':continue
  d={str(k[0]):k[1:] for k in p[4:] if type(k)==list}
  a,b,*r=d['at'];w,h=d['size'];dr=d.get('drill',[0])
  j,k=dr[-1],dr[-1]
  if len(dr)>1:j=dr[-2]
  if r and r[0]%180:w,h,j,k=h,w,k,j
  pads.append((p[1],a,b,w,h,j,k,str(p[3]) in ['circle','oval']))
 return pads
def easy(x):
 a=json.load(open(x+'.json'))['result'];l=a['packageDetail']['dataStr'];pads=[]
 for p in l['shape']:
  if not p.startswith('PAD~'):continue
  b=p.split('~');u,v,w,h=[round(float(k)*.254,3) for k in [float(b[2])-float(l['head']['x']),float(b[3])-float(l['head']['y']),b[4],b[5]]]
  if int(float(b[11]))%180:w,h=h,w
  pads.append((b[8],u,v,w,h,0,0,b[1] in ('OVAL','POLYGON')))
 names={b.split('~')[3]:b.split('^^')[3].split('~')[4].replace('#','n') for b in a['dataStr']['shape'] if b.startswith('P~')}
 return sorted(pads,key=lambda p:int(p[0])),names
cs={'100n':('C1525','0402'),'1u':('C1592','0603'),'10u':('C17024','0805'),'22u':('C29277','0805'),'22u35':('C342620','1206'),'10u50':('C13585','1206'),'100n50':('C1591','0603'),'18p':('C1549','0402'),'4n7':('C1538','0402'),'100p':('C1546','0402'),'4u7':('C1705','0603'),'1u50':('C28323','0805')}
def passive(sz):
 sp,w,h={'0402':(.49,.54,.59),'0603':(.825,.84,.95),'0805':(.99,1.05,1.45),'1206':(1.45,1.2,1.8),'E6':(2.45,3.5,1.8),'L4':(1.6,1.6,3.7)}[sz]
 return [(str(i+1),(2*i-1)*sp,0,w,h,0,0,False) for i in range(2)]
parts=[];boxes=[];cnt=collections.Counter();labels=[]; todo=[]
g='GND';v='V33';d='V12';f='V5';b='VIN24';N='-'
class P:
 def __init__(p,ref,id,x,y,n,a=0,size=None,pads=None,names=None,val=None,side=0,free=False,margin=.33):
  p.group=group;p.id=id;p.val=val or stock[id]['model'];p.a=a;p.z=side;p.x=x;p.y=y
  if len(ref)==1:cnt[ref]+=1;ref+=str(cnt[ref])
  p.r=ref
  if pads==None:pads,names=easy('gl' if id=='C157357' else id)
  if type(n)==str:n=n.split()
  if type(n)==list:n={str(i+1):t for i,t in enumerate(n)}
  if type(names)==str:names=dict(zip(n,names.split()))
  p.names=names or {k:k for k in n};p.n=n;p.p=pads
  assert set(n)==set(k[0] for k in pads if k[0]),(ref,n,pads)
  assert len(p.names)==len(n),(ref,p.names,n)
  p.w,p.h=size or (max(2*abs(k[1])+k[3] for k in pads),max(2*abs(k[2])+k[4] for k in pads))
  p.mar=margin;parts.append(p)
  if free:todo.append(p)
  else:p.place()
 def box(p):
  w,h=(p.w,p.h) if p.a%2==0 else (p.h,p.w)
  if p.id=='C22434582':return (p.x,6.6,11.5,13.5,2,p.r)
  if p.id=='C134092':return (p.x,p.y,10.5,8.02,0,p.r)
  return (p.x,p.y,w+p.mar,h+p.mar,2 if p.p[0][5] or p.r.startswith('J') else p.z,p.r)
 def clear(p):
  x,y,w,h,z,r=p.box()
  if x-w/2<.35 or x+w/2>99.65 or y-h/2<.35 or y+h/2>79.65:return 'edge'
  return p.check()
 def check(p):
  x,y,w,h,z,r=p.box()
  for X,Y,W,H,Z,R in boxes:
   if z+Z!=1 and abs(X-x)<(W+w)/2-.001 and abs(Y-y)<(H+h)/2-.001:return R
 def place(p):
  if p.check():print('collision',p.r,p.x,p.y,p.check())
  boxes.append(p.box())
 def pins(p):
  for k,x,y,w,h,j,m,o in p.p:
   u,t=rot(x,y,p.a)
   if p.a%2:w,h,j,m=h,w,m,j
   yield k,round(p.x+u,4),round(p.y+t,4),w,h,j,m,o,p.n.get(k,N)
 def pin(p,k):return next(i[1:3] for i in p.pins() if i[0]==str(k))
def rc(t,id,sz,x,y,n,m,a=0,fix=False,z=0):
 return P(t,id,x,y,[n,m],a,pads=passive(sz),side=z,free=not fix,margin=.27)
def C(x,y,n,m=g,u='100n',**kw):return rc('C',*cs[u],x,y,n,m,**kw)
def R(x,y,n,m,u,**kw):
 if u=='10m':return rc('R','C105362','1206',x,y,n,m,**kw)
 id=json.load(open('stock/'+u+' 0402'+('' if u=='10R' else ' 1%')))[0]['lcsc']
 return rc('R',id,'0402',x,y,n,m,**kw)
def esd(x,y,n,a=0,z=0,fix=False):return P('D','C436349',x,y,[n,g],a,side=z,free=not fix,margin=.2)
def diff(n):return [n+'_P',n+'_N']
def ac(x,y,n,a=0,rev=False,fix=True):
 for j,sig in enumerate(diff(n)):
  u,t=rot(0,(j-.5)*.94*(-1 if rev else 1),a)
  C(x+u,y+t,sig,sig.replace('_','C_'),a=a,fix=fix)
def xtal(x,y,h,a=0):
 P('Y','C9006',x,y,[h+'XI',g,h+'XO',g],a,pads=[(str(i+1),u,t,1.35,1.15,0,0,False) for i,(u,t) in enumerate([(-1.1,.85),(1.1,.85),(1.1,-.85),(-1.1,-.85)])],names='XI CASE XO CASE')
 for j in [1,-1]:
  u,t=rot(j*2.6,-j*.85,a);C(x+u,y+t,h+('XI' if j<0 else 'XO'),u='18p',a=a+1)
def led(x,y,n,c,tag,off=0):
 P('L' if False else 'D',{'red':'C2286','green':'C12624','blue':'C2288'}[c],x,y,[g,n+'K'],pads=passive('0603'),names='K A')
 R(x+1.5,y+1,n+'K',n,'1k')
 labels.append((x,y+off,tag,.74))
group='Power'
for x in (4,96):
 for y in (4,76):P('H','',x,y,{},size=(6.8,6.8),pads=[('',0,0,3.2,3.2,3.2,3.2,True)],val='M3 clearance')
P('J','C22434582',81,10.8,{'1':'JACK','2':g,'MP':g},2,(11,24),std('BarrelJack_CUI_PJ-063AH_Horizontal.kicad_mod'),'TIP SLEEVE CASE')
P('F','C99548',81,15,['JACK',b],2)
P('D','C169430',74,12,[b,g],1,names='K A')
def can(x,y,n,id):P('C',id,x,y,[n,g],size=(8.4,6.8),pads=passive('E6'),names='+ -')
can(70,6,b,'C350012')
P('U','C6890985',82,23,['SW5']*3+['BST5',N,N,'FB5',g,b,b,b,b,g])
P('L','C3911753',75.4,22,['SW5',f],2,pads=easy('C3911513')[0],size=(7.6,7.4))
C(79.3,24,'BST5','SW5',a=1)
R(82,26,'FB5',f,'100k');R(84,26,'FB5',g,'19.1k')
for i in range(3):C(85.4+i*2.3,22,b,u='10u50',a=1,fix=True)
for i in range(4):C(69,18+i*2,f,u='22u',fix=True)
C(85,25,b,u='100n50')
for i,(x,y,supply) in enumerate([(76,34,d),(90,34,v)]):
 sw='SW'+supply;fb='FB'+supply
 P('U','C141836',x,y,[f if not i else 'ENA33',g,sw,f,fb])
 P('L','C96890',x+5,y-1,[sw,supply],size=(4.85,4.2),pads=passive('L4'))
 R(x-2,y+2.4,fb,g,'20k');R(x,y+2.4,fb,supply,'90.9k' if i else '20k')
 C(x,y-3,f,u='10u',fix=True)
 for j in range(2):C(x+5,y+2.25+j*2,supply,u='22u',fix=True)
R(87,34,'ENA33',f,'10k');C(87,35,'ENA33',u='100n')
led(92,9,v,'green','PWR',-1.55);led(96.5,9,'FAULT','red','ERR',-1.55)
group='Control'
mcu=P('U','C2847904',60,21,('H1RST H2RST SD_EN V33 V33 V33 GND - - NRST VMON1 VMON2 IMON1 IMON2 IA1 IA2 HOST_OK FAULT LHOST LA1 LA2 HSCL HSDA SEL1 SEL2 EN1 CC1B CC1A CTL1 EN2 IRQ1 CTL2 IRQ2 RUN1 SWDIO SWCLK RUN2 CC2A - CC2B - LC1 LC2 LP1 SCL SDA LP2 DIR').split(),1)
for k in (4,5,6):C(*mcu.pin(k),v)
C(54,21,v,u='4u7');C(*mcu.pin(10),'NRST');R(55,24,'NRST',v,'10k')
for k in ['SCL','SDA']:R(62,14,k,v,'2.2k')
for k in ['H1RST','H2RST']:R(56,15,k,g,'10k')
P('J','C53055675',59,5,'V33 SWDIO GND SWCLK NRST',pads=[(str(i+1),2.54*(i-2),0,1.72,1.72,1,1,i!=0) for i in range(5)],names='VTREF SWDIO GND SWCLK NRST',size=(12.7,2.54))
labels.extend([(59,2.1,'3V  IO  G  CK  R',.76),(59,7.6,'SWD',.9)])
group='Host'
def typec(x,y,a,p,bus):
 ns=[g,*diff(p+'T1C'),bus,p+'CC1',*diff(p+'D'),N,bus,*diff(p+'R2')[::-1],g,g,*diff(p+'T2C'),bus,p+'CC2',*diff(p+'D'),N,bus,*diff(p+'R1')[::-1],g,g]
 dic=dict(zip([k+str(j) for k in 'AB' for j in range(1,13)]+['SH'],ns))
 P('J','C134092',x,y,dic,a,(10,9),std('USB_C_Receptacle_Molex'), 'GND TX1+ TX1- VBUS CC1 D+ D- SBU1 VBUS RX2- RX2+ GND GND TX2+ TX2- VBUS CC2 D+ D- SBU2 VBUS RX1- RX1+ GND SH')
 def pt(u,t):
  dx,dy=rot(u,t,a);return x+dx,y+dy
 for j,(n,xx) in enumerate([('T1C',-2.3),('R2',2.3),('R1',-2),('T2C',2),('D',0)]):
  for h,sig in enumerate(diff(p+n)):
   X=xx+(.5-h)*.95*(1 if j in [1,3] else -1)
   px=[-2.25,2.25,-2,2,0][j]
   delta=(1 if X>px else -1)
   esd(*pt(px+delta*.635,(-4.75 if j<2 else -2.75 if j<4 else -5.55)),sig,(0 if delta>0 else 2)+a,z=int(j in (2,3)),fix=True)
 ac(*pt(-2.3,-6.6),p+'T1',a+1,rev=True)
 ac(*pt(2,-6.6),p+'T2',a+1,fix=False)
 for cp in parts[-2:]:cp.z=1;todo.remove(cp);cp.place()
 if p=='H':
  for j in range(2):esd(*pt((2*j-1)*6.3,-5.5),p+'CC'+str(j+1),a+1)
  esd(*pt(-5.9,-2),bus)
typec(43,4.325,2,'H','VBUS_PC')
P('U','C165155',43,16,'HCC2 HCC1 GND GND DET HT_N HT_P V33 HR_N HR_P DIR GND GND HR1_P HR1_N HT1_P HT1_N HR2_N HR2_P HT2_N HT2_P - - - - - - GND GND V5 GND')
R(39,11,'DIR',v,'200k');R(38,10,'VBUS_PC','DETMID','200k');R(38,11,'DETMID','DET2','200k');R(38,12,'DET2','DET3','200k');R(38,13,'DET3','DET4','200k');R(38,14,'DET4','DET5','200k'); # replace below
parts[-1].n={'1':'DET4','2':'DET'};parts[-1].id='C25741';parts[-1].val=stock['C25741']['model']
R(48,13,'VBUS_PC','HOST_OK','49.9k');R(48,14,'HOST_OK',g,'100k')
C(39,15,f);C(39,16,f,u='1u');C(43,18.9,v)
led(36,4,'LHOST','green','LINK',-1.6)
for j,(x,y,a) in enumerate([(46,28,1),(66,44,0)]):
 group='Fabric '+str(j+1)
 h='H'+str(j+1)
 def port(k,l,m):return diff(k)+diff(l)+[d]+diff(m)
 if not j:
  down=port('SDD','SDT','SDRC')+port('C1D','C1T','C1R')+[d,v]+port('C2D','C2T','C2R')+port('XD','XT','XRC')
  down[-2:]=down[-2:][::-1];ctl=['XEN',d,'CTL2','CTL1','SD_EN','HOST_OK',N,N]
  up=port('HD','HT','HR')
  ac(39.7,26.6,'SDT',2,True)
  ac(48,34,'XT',1,True)
 else:
  down=port('A1D','A1T','A1R')+port('A2D','A2T','A2R')+[d,v]+['OFF3P','OFF3N',N,N,d,N,N,'OFF4P','OFF4N',N,N,d,N,N]
  ctl=[N,d,N,'ACTL2','ACTL1','XEN','HSCL','HSDA']
  up=port('XD','XR','XTC');up[-2:]=up[-2:][::-1]
  ac(60,43.2,'XR',2,True)
  ac(64.6,50,'A1T',1,True);ac(67.4,50,'A2T',1,True)
  for m in range(4):R(72,42+m,'OFF'+str(3+m//2)+'PN'[m%2],v,'10k')
  for m,k in enumerate(['HSCL','HSDA']):R(65+m*2,38,k,v,'10k')
 hub=P('U','C633621',x,y,down+[v]+ctl+[h+'BC',h+'REM',h+'RST',d,v]+up+[g,h+'XO',h+'XI',v,h+'BIAS',g],a)
 for m,val in [(40,'10k' if j else '200k'),(41,'200k'),(56,'12k')]:R(*((42,22.35) if not j and m==56 else hub.pin(m)),hub.n[str(m)],g,val)
 for k in [5,12,15,16,21,28,31,33,43,44,49,55]:
  xx,yy=hub.pin(k);C(63.65 if j and k==5 else 44.12 if not j and k==5 else x+(xx-x)*1.37,26.35 if not j and k==5 else y+(yy-y)*1.37,hub.n[str(k)],z=1)
 for k,sup in enumerate([v,d]):C(x+2.7*k,y,sup,u='10u',z=1)
 xtal(*( (39,20.3) if not j else (59,46.6)),h)
group='Storage'
P('J','C506790',14.6,23.5,dict(zip('1 2 3 4 5 6 7 8 9 CP SH SW WP'.split(),'DAT3 CMD GND SD_VDD CLK GND DAT0 DAT1 DAT2 GND GND SD_CD SD_WP'.split())),1,(31.5,32),std('SD_Hirose'),'DAT3 CMD VSS VDD CLK VSS DAT0 DAT1 DAT2 COM SH DET WP')
gl=P('U','C157357',35,26,'SDR_N SDR_P GL12 SDTC_N SDTC_P GLXI GLXO GL33 TERM - - - - - SD5 GL33 GL12 DAT1 DAT0 CLK CMD DAT3 DAT2 VUHS GL33 SD_VDD GND SD_WP SD_CD GL33 SDD_N SDD_P GND',3)
ac(39.7,28.55,'SDR',0,False)
xtal(33.3,32.2,'GL')
R(34,29,'TERM',g,'680R')
for k in (3,8,16,17,24,25,26,30):C(*gl.pin(k),gl.n[str(k)],z=1)
for k in (3,16,24,26,15):C(*gl.pin(k),gl.n[str(k)],u='4u7',z=1)
for k in (28,29):R(*gl.pin(k),gl.n[str(k)],'GL33','47k')
P('U','C470965',33,17,[f,g,'SD_EN','SD_EN','RLSD','SD5'])
R(33,14,'RLSD',g,'100k');C(31,19,f,u='1u')
for i,x in enumerate([16,42],1):
 group='Type C '+str(i);n=str(i);p='C'+n;bus='VBUS'+n
 typec(x,75.675,0,p,bus)
 led(x-7,76,'LC'+n,'green','LINK',3.05);led(x+7,76,'LP'+n,'blue','PD',-1.6)
 P('U','C544517',x,65,[N,g,*diff(p+'R')[::-1],g,v,*diff(p+'T')[::-1],'SEL'+n,N,g,*diff(p+'T1'),*diff(p+'R1'),*diff(p+'T2')[::-1],*diff(p+'R2')[::-1],g,g],2)
 R(x-4,65,'SEL'+n,g,'100k');C(x-2.8,63.2,v,z=1)
 t=x-8
 P('U','C3662929',t,68,['EN'+n,'CC'+n+'A',f,'CC'+n+'B','IMON'+n,'GATE'+n,'SRC'+n,bus,'IS'+n,g,p+'CC2','BIAS'+n,p+'CC1',g,g if i==1 else v,'SDA','SCL','IRQ'+n,g])
 C(t+3.3,67.7,'BIAS'+n,u='100n50',a=1,z=1)
 C(t-3.95,68,f,u='1u',a=1)
 R(t-6,65,'EN'+n,g,'100k');R(t-6,66,'IRQ'+n,v,'10k')
 R(t,72,bus,'VMON'+n,'150k');R(t,73,'VMON'+n,g,'20k')
 P('D','C1974707',t+1.25,71.7,[bus,g],names='K A')
 C(t+5,71,bus,u='1u50',a=1)
 R(t+3.6,64,'IS'+n,bus,'10m',a=1,fix=True)
 for k in (0,1):
  drain=('REG' if not k else 'IS')+n
  P('Q','C201632',t-4.8 if i==1 else t-3,58.6+4.35*k,['SRC'+n]*3+['GATE'+n]+[drain]*5,2*k)
 group='Converter '+n
 # input pins and bootstrap
 X=10+25*(i-1);Y=51 if i==1 else 48
 def nn(s):return s+n
 P('U','C5942077',X,Y,[nn('RUN'),v if i==1 else g,'SCL','SDA',g,nn('FREQ'),b,nn('SWA'),g,nn('SWB'),nn('RAW'),nn('RAW'),nn('REG'),N,nn('COMP'),N,g,nn('LDO'),nn('BTB'),nn('BTA'),v])
 P('L','C3911513',X,Y-6.9,[nn('SWA'),nn('SWB')],size=(7.6,7.4))
 for k,sign in enumerate([-1,1]):
  z='AB'[k]
  C(X+sign*1.05,Y-2.35,nn('BT'+z),nn('SW'+z),a=2*k,fix=True)
  for l in range(2):
   C(X+sign*(1.8+2.32*l),Y+4.3,b if not k else nn('RAW'),u='10u50' if not k else '22u35',a=1,fix=True)
 for l in range(2):C(X+6.5,Y+4.25-2.35*l,nn('RAW'),u='22u35',a=1,fix=False)
 R(X+2.9,Y+7.9,nn('REG'),nn('RAW'),'10m',fix=True)
 R(X-4,Y-1,nn('RUN'),g,'100k');R(X-3,Y+2,nn('FREQ'),g,'49.9k')
 R(X+4,Y,nn('COMP'),nn('RC'),'22k');C(X+5,Y-.8,nn('RC'),u='4n7');C(X+4,Y+1,nn('COMP'),u='100p')
 C(X+4,Y-2,nn('LDO'),u='10u')
group='Type A'
for i,x in enumerate([62,83],1):
 n=str(i);p='A'+n
 P('J','C5355286',x,72.6,dict(zip('1 2 3 4 5 6 7 8 9 SH'.split(),[p+'V',p+'D_N',p+'D_P',g,p+'R_N',p+'R_P',g,p+'TC_N',p+'TC_P',g])),size=(16,20),pads=std('USB3_A_Receptacle'),names='VBUS D- D+ GND RX- RX+ GND TX- TX+ SH')
 for j,h in enumerate(['TC','D','R']):
  for k,sig in enumerate(diff(p+h)):
   sgn=(1-2*k)*(1 if j==1 else -1)
   esd(x+3.75*(j-1)+sgn*.72,61.15,sig,0 if sgn==1 else 2,fix=True)
 led(x+9.8,70,'LA'+n,'green','LINK',-1.6)
 P('U','C470965',x-6,53.6,[f,g,'ACTL'+n,'ACTL'+n,'LIM'+n,p+'SW'],2)
 R(x-6,56.5,'LIM'+n,g,'30.9k');C(x-7,51,f,u='10u')
 R(x-6,58.3,p+'SW',p+'V','10m',a=1,fix=True)
 P('U','C122882',x-2,57,['IA'+n,g,p+'SW',p+'V',v])
 C(x,58,v)
 can(x+5,55.5,p+'V','C2833309')
 esd(x-6.5,62,p+'V',1)
# place small passives
for p in sorted(todo,key=lambda p:-p.w*p.h):
 x,y,a=p.x,p.y,p.a
 def search():
  for j in range(50):
   for i in range(-j,j+1):
    for l in [j,-j] if j else [0]:
     for dx,dy in [(i,l),(l,i)]:
      p.x=round(x+dx*.32,3);p.y=round(y+dy*.32,3)
      for da in (0,1):
       p.a=(a+da)%4
       if not p.clear():return
  raise ValueError(p.r)
 search();p.place()
 if math.hypot(x-p.x,y-p.y)>6:print('moved',p.r,p.x,p.y)
net=collections.defaultdict(list)
for p in parts:
 for k,x,y,w,h,j,m,o,t in p.pins():
  if t!=N:net[t].append((p.r,k))
print(len(parts),len(net),[(k,l) for k,l in net.items() if len(l)==1])
with open('pins','w') as out:
 for p in parts:
  for k,x,y,w,h,j,m,o,t in p.pins():print(t,p.r,k or '.',x,y,w,h,2 if j else p.z,int(o),file=out)
