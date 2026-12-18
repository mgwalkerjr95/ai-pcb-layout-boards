"""Port and power definitions. All distances in mm, Y positive toward input edge."""
from catalog import *
from collections import Counter,defaultdict
import math,re,csv
G,V,F,K,B='GND','V33','V5','V12','VIN'
nc='-'
parts=[]; count=Counter(); pages=[]; footprints={}
def sheet(t):
 global section
 pages.append(t); section=len(pages)
def pad(n,x,y,w,h,d=0,l=0):return [str(n),x,y,w,h,d,l]
def fp(c):
 if c in footprints:return footprints[c]
 a=data(c)['packageDetail']['dataStr']; ox,oy=[float(a['head'][k]) for k in 'xy']; p=[]
 for i in a['shape']:
  s=i.split('~')
  if s[0]=='HOLE':
   d=.508*float(s[3]);p.append(pad('',(float(s[1])-ox)*.254,(oy-float(s[2]))*.254,d,d,d));continue
  if s[0]!='PAD':continue
  n=s[8]; x,y,w,h=map(float,s[2:6]);x=(x-ox)*.254;y=(oy-y)*.254
  if float(s[11])%180:w,h=h,w
  w*=.254;h*=.254
  if s[1]=='POLYGON' and s[10]:
   u=list(map(float,s[10].split()))
   a1,b1=min(u[::2]),max(u[::2]);a2,b2=min(u[1::2]),max(u[1::2])
   x=((a1+b1)/2-ox)*.254;y=(oy-(a2+b2)/2)*.254;w=(b1-a1)*.254;h=(b2-a2)*.254
  if c=='701817' and s[1]=='POLYGON':
   if w>h:x+=math.copysign(.03,x);w-=.06
   else:y+=math.copysign(.03,y);h-=.06
  p.append(pad(n,x,y,w,h,float(s[9])*.508,float(s[13] or 0)*.254))
 footprints[c]=p;return p
def add(r,val,c,pos,nets,pads=None,labels=None,angle=0,layer='top',fixed=True,pkg=''):
 if len(r)==1:count[r]+=1;r+=str(count[r])
 if isinstance(nets,str):nets=nets.split()
 if pads==None:pads=fp(c)
 if not val:val=data(c)['title']
 if not labels and c and pads is footprints.get(c):
  lab={i.split('~')[3]:i.split('^^')[3].split('~')[4].split('/')[0] for i in data(c)['dataStr']['shape'] if i.startswith('P~')}
 else:lab={}
 if isinstance(labels,str):labels=labels.split()
 pins=[]; holes=[]; k=0
 for n,x,y,w,h,d,l in sorted(pads,key=lambda u:int(u[0]) if u[0].isdigit() else 100):
  for _ in range(angle//90):x,y,w,h=-y,x,h,w
  if not n:holes.append([round(i,3) for i in (x,y,d)]);continue
  net=nets[n] if isinstance(nets,dict) else nets[int(n)-1]
  label=labels[int(n)-1] if labels else lab.get(n,n)
  if n=='0' or (n=='10' and c=='7501850'):label='SH'
  pins.append(dict(num=n,label=label,net=net,x=round(x,3),y=round(y,3),w=round(w,3),h=round(h,3),drill=round(d,3),slot=round(l,3)))
 if r.startswith("D"):pins.reverse()
 if type(nets)==list:assert len(nets)==len(pins),(r,nets,pins)
 m=dict(ref=r,value=val,code='C'+c if c else '',x=pos[0],y=pos[1],side=layer,pins=pins,holes=holes,section=section,fixed=fixed,pkg=pkg or c)
 parts.append(m);return m
sz={'0402':(.5,.55,.55),'0603':(.82,.86,.9),'0805':(1.,1.05,1.32),'1206':(1.5,1.35,1.8),'1210':(1.52,1.4,2.75),'2512':(2.85,1.5,3.5),'2410':(2.75,2,3),'SMB':(2.25,2.1,2.5),'SMC':(3.35,2.5,3.4),'SOD323':(1.12,.75,.85),'SOD123':(1.65,1.15,1.25),'7030':(2.95,2.35,3.5),'3030':(1.22,1.25,2.7),'E63':(2.35,3.5,1.7)}
def two(r,v,a,b,x,y,p='0402',c='',angle=0,side='top',fix=False):
 t,w,h=sz[p]
 return add(r,v,c,(x,y),[a,b],[pad(1,-t,0,w,h),pad(2,t,0,w,h)],'K A' if r=='D' else '1 2',angle,side,fix,p)
def R(v,a,b,x,y,p='0402',**kw):return two('R',v,a,b,x,y,p,**kw)
def C(v,a,x,y,p='0402',b=G,**kw):
 if v=='100n' and p=='0402':kw['c']='1525'
 if v=='100n' and p=='0603':kw['c']='14663'
 if v=='1u' and p=='0402':kw['c']='52923'
 return two('C',v,a,b,x,y,p,**kw)
def bypass(u,ns):
 for i in u['pins']:
  if i['net'] in ns:C('100n',i['net'],u['x']+i['x']*1.45,u['y']+i['y']*1.45)
def pair(n):return [n+'P',n+'N']
def rev(n):return pair(n)[::-1]
def link(n):return pair(n+'D')+pair(n+'TX')+pair(n+'RX')
def ac(src,dst,x,y,rot=0):
 for k,s in enumerate('PN'):C('100n',src+s,x+(k-.5)*1.05*(rot==90),y+(k-.5)*1.05*(rot==0),b=dst+s,angle=rot)
def xtal(n,x,y):
 add('Y','25MHz CL10pF 20ppm','',(x,y),[n+'XI',G,n+'XO',G],[pad(i+1,a*1.1,b*.85,1.35,1.15) for i,(a,b) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)])],pkg='3225')
 for i,net in enumerate(['XI','XO']):C('15p',n+net,x+4*i-2,y-2)
def tvs(n,v,x,y):two('D',v,n,G,x,y,'SMB','908801' if v=='SMBJ24A' else '')
def esd(ch,x,y,rot=0):
 pads=[pad(i+1,-.4175 if i<5 else .4175,[1,.5,0,-.5,-1,-1,-.5,0,.5,1][i],.565,.4 if i in [2,7] else .2) for i in range(10)]
 add('Z','TPD4E02B04DQAR','106794',(x,y),ch[:2]+[G]+ch[2:]+[nc,nc,G,nc,nc],pads,'IO1 IO2 GND IO3 IO4 NC NC GND NC NC',rot,fixed=False,pkg='DQA10')
sheet('Input protection and DC rails')
add('J1','','22434582',(34,31.2),{'1':'JACK','2':G,'0':G})
two('F','0451007.MRL 7A','JACK','FUSED',24,35,'2410','99548',fix=True)
add('Q1','IPD90P04P4L-04-VB','7429006',(14,33),['REV_GATE','FUSED',B],[pad(1,-2.28,-3.7,1.5,2.5),pad(2,0,1.8,6.5,5.7),pad(3,2.28,-3.7,1.5,2.5)],'G D S',pkg='DPAK')
R('15k','REV_GATE',G,10,29,'0603');two('D','BZT52C12',B,'REV_GATE',14,27,'SOD123','43491')
tvs(B,'SMBJ24A',23,30);C('47u 50V',B,42,24,'E63')
for i,(x,v,lo) in enumerate([(7,F,'18.7k'),(30,V,'32k')]):
 s='BUCK'+str(i);y=20
 add('U'+str(5+i),'','6890985',(x,y),[s]*3+[s+'BST',nc,nc,s+'FB',G,B]+[B]*3+[G])
 two('L','4.7uH',s,v,x-6.7,y,'7030','1337018',fix=True)
 C('100n',s+'BST',x-2.6,y-1,b=s)
 R('100k',v,s+'FB',x+2,y-2);R(lo,s+'FB',G,x+3,y-3)
 for j in range(2):C('10u 50V',B,x+4,y+2*j,'1210',angle=90)
 C('100n',B,x+2.7,y+1,'0603')
 for j in range(3):C('22u 10V',v,x-7+2.3*j,y-5,'0805',angle=90)
add('U7','','141836',(-12,22),[V,G,'CORE_SW',V,'CORE_FB'])
two('L','1uH 3A','CORE_SW',K,-7.7,22,'3030',fix=True)
R('100k',K,'CORE_FB',-12,20);R('100k','CORE_FB',G,-13,20)
C('10u 6V3',V,-15,23,'0603');C('22u 10V',K,-7,19,'0805')
sheet('Primary hub and host detection')
for idx,(x,y,r,up,ports) in enumerate([(-1,5,0,'PC',['CAS',None,'C1','C2']),(-15.3,-10.8,270,'CAS',['SD',None,'A1','A2'])]):
 if idx:sheet('Secondary hub and reader power')
 h='H'+str(idx+1)
 def dn(p):
  if not p:return [V,V,nc,nc,K,nc,nc]
  a=link(p);return a[:2]+pair(p+'RAW')+[K]+a[4:]
 nd=dn(ports[0])+dn(ports[1])+[K,V]+dn(ports[2])+dn(ports[3])
 upstream=pair(up+'D')+pair(up+'RET')+[K]+pair(up+'TX') if idx else pair('PCD')+pair('PCRAW')+[K]+pair('PCRX')
 u=add('U'+str(idx+1),'','633621',(x,y),nd+[V,ports[3]+'CTL',K,ports[2]+'CTL',nc,ports[0]+'CTL',h+'DET',nc,nc,h+'BC',h+'NR',h+'RST',K,V]+upstream+[G,h+'XO',h+'XI',V,h+'BIAS',G],angle=r)
 bypass(u,[V,K]);C('4u7',K,x+2,y+5,'0603');C('4u7',V,x-3,y+5,'0603')
 for i,p in enumerate(ports):
  if not p:continue
  pin=u['pins'][[2,9,18,25][i]]
  ac(p+'RAW',p+'TX',x+pin['x']*1.6,y+pin['y']*1.6,90 if abs(pin['y'])>3 else 0)
 ac(up+'RET' if idx else 'PCRAW',up+'RX' if idx else 'PCTX',x if idx else x-6,y+6 if idx else y+1,90 if idx else 0)
 R('12k',h+'BIAS',G,x-5,y+3)
 R('200k',h+'BC',G,x-2,y+5);R('200k',V,h+'NR',x-1,y+5)
 R('49.9k','HOST_VBUS' if not idx else 'CAS5',h+'DET',x+1,y+6);R('100k',h+'DET',G,x+2,y+6)
 R('10k',h+'RST',G,x+3,y+5)
 xtal(h,x-7 if not idx else x+1.6,y-4.3 if not idx else y+10.4)
add('U8','','131941',(-9,-3.7),[F,G,'CASCTL','CAS_CT','CAS5','CAS5'])
add('U9','','131941',(-25,-12),[F,G,'SDCTL','SD_CT','SD5','SD5'])
for n,x,y in [('CAS',-11,-2),('SD',-25,-12)]:
 C('1n',n+'_CT',x+2,y);C('1u',F,x-2,y);C('1u',n+'5',x+3,y)
sheet('Full size SD and SuperSpeed reader')
u=add('U3','','157357',(-14,8),rev('GLRAW')+['GL12']+rev('SDTX')+['GLXI','GLXO','GL33','GLTERM']+[nc]*5+['SD5','GL33','GL12','SD1','SD0','SDCLK','SDCMD','SD3','SD2','UHS','GL33','CARD',G,'WP','CD','GL33','SDDN','SDDP',G],angle=0)
add('J7','','506790',(-35,7),['SD3','SDCMD',G,'CARD','SDCLK',G,'SD0','SD1','SD2','WP',G,'CD',G,G,G,G],angle=180)
ac('GLRAW','SDRX',-14,3.5,90);xtal('GL',-17.7,1.8)
bypass(u,['GL33','GL12']);R('680','GLTERM',G,-18,6)
for n in ['GL33','GL12','UHS','SD5','CARD']:C('4u7',n,-18,10,'0603')
for n in ['SD0','SD1','SD2','SD3','SDCMD']:R('47k','UHS',n,-17,13)
for j,x in enumerate([-3,11,34]):
 n=['PC','C1','C2'][j];vbus='HOST_VBUS' if not j else n+'BUS'
 sheet(['Computer UFP and orientation','PD1 connector and CC protection','PD2 connector and CC protection'][j])
 d=1 if j else -1;y=-35*d
 a=[G]+pair(n+'T1')+[vbus,n+'CC1']+pair(n+'D')+[n+'SB1',vbus]+rev(n+'R2')+[G]
 b=[G]+pair(n+'T2')+[vbus,n+'CC2']+pair(n+'D')+[n+'SB2',vbus]+rev(n+'R1')+[G]
 pins={s+str(i+1):u for s,l in zip('AB',[a,b]) for i,u in enumerate(l)}
 add(['J2','J5','J6'][j],'','134092',(x,y),dict(pins,**{'0':G}),angle=0 if j else 180)
 for i in (1,2):esd(pair(n+'T'+str(i))+pair(n+'R'+str(i)),x+(-2 if i==1 else 2),y+d*4.9,90)
 add('U'+str(10+j),'','2649810',(x-7.8,y+d*6),[n+'SB1',n+'SB2',n+'BIAS',n+'CC1',n+'CC2',G,G,G,'FAULTN',V,n+'B',n+'A',G,nc,nc,nc,nc,G,n+'DN',n+'DP',G],angle=0 if j else 180)
 C('100n',n+'BIAS',x-7,y+d*4,'0603');C('1u',V,x-9,y+d*6)
 if not j:
  add('U13','','701817',(x,26),['PCB','PCA',G,G,'VBDET']+pair('PCTX')+[V]+pair('PCRX')+['DIR',G,G]+rev('PCR1')+rev('PCT1')+rev('PCR2')+rev('PCT2')+[G,nc,'FAULTN','SDA','SCL',nc,G,G,F,G])
  R('900k',vbus,'VBDET',x-3,28);R('200k',V,'DIR',x+3,24)
  C('100n',V,x,24);C('1u',F,x-3,25);tvs(vbus,'SMBJ5.0A',x+8,32)
  continue
 add('U'+str(13+j),'','544517',(x,-26),[nc,G]+pair(n+'RX')+[G,V]+pair(n+'TX')+[n+'SEL',nc,G]+rev(n+'T2')+rev(n+'R2')+rev(n+'T1')+rev(n+'R1')+[G,G],angle=180)
 C('100n',V,x,-24);R('100k',n+'SEL',G,x-3,-25)
 for i,s in enumerate('AB'):
  t=n+'V'+s
  add('U'+str(15+2*j+i),'','55266',(x-8+i*4.6,-21.6),[F,G,t,'FAULTN',t+'L',n+s])
  R('82k',t+'L',G,x-8+i*4.6,-21);R('47k',t,G,x-7+i*4.6,-21)
  C('1u',F,x-6+i*4.6,-22)
 sheet('PD'+str(j)+' programmable supply and VBUS switch')
 z=15 if j==1 else 38
 def m(s):return n+s
 out=m('OUT');raw=m('SRC')
 add('U'+str(20+j),'','5942077',(z,3),[m('UV'),V if j==1 else G,'SCL','SDA',G,m('FSW'),B,m('SW1'),G,m('SW2'),out,out,raw,'FAULTN',m('COMP'),nc,G,F,m('BT2'),m('BT1'),G])
 two('L','4.7uH',m('SW1'),m('SW2'),z,-3,'7030','1337018',fix=True)
 for k in [1,2]:C('100n',m('BT'+str(k)),z+(-1 if k==1 else 1)*1.6,5.5,b=m('SW'+str(k)))
 R('150k',B,m('UV'),z-4,5);R('10k',m('UV'),G,z-4,4)
 R('49.9k',m('FSW'),G,z-2,1);C('10u 10V',F,z+2,6,'0805')
 R('10k',m('COMP'),m('CZ'),z+3,3);C('4n7',m('CZ'),z+4,3);C('47p',m('COMP'),z+3,2)
 for k in range(3):C('10u 50V',B,z-5-k*3.1,7,'1210',angle=90)
 C('100n',B,z-1,6,'0603');C('100n',out,z+2,6,'0603')
 for k in range(4):C('22u 35V',out,z+5+(k%2)*3.1,6-(k//2)*4.5,'1210',angle=90)
 R('0.010 1% 1W',out,raw,z+6,-2,'1206',angle=90)
 add('U'+str(23+j),'','3662799',(z+5,-10),[m('EN'),m('OV'),nc,'FAULTN',raw,vbus,m('DVDT'),G,m('ILIM'),nc])
 R('47k',m('EN'),G,z+3,-10);R('174k',raw,m('OV'),z+3,-9);R('10k',m('OV'),G,z+3,-11)
 R('909',m('ILIM'),G,z+7,-10);C('1n',m('DVDT'),z+7,-11)
 C('10u 35V',raw,z+4,-7,'1210')
 C('10u 35V',vbus,z+4,-13,'1210')
 R('100k',vbus,m('ADC'),z+1,-11);R('15k',m('ADC'),G,z+1,-12);C('1n',m('ADC'),z+1,-13)
 R('330 1W',vbus,m('DRAIN'),z+3,-18,'2512',angle=90)
 add('Q'+str(1+j),'2N7002','111581',(z+4,-24),[m('DIS'),G,m('DRAIN')],[pad(1,-.95,-1,1,.95),pad(2,.95,-1,1,.95),pad(3,0,1,1,.95)],'G S D',pkg='SOT23')
 R('47k',m('DIS'),G,z+4,-26);R('100k',vbus,G,z+6,-26)
 tvs(vbus,'SMBJ20A',z+3,-30)
for j,x in enumerate([-33,-12]):
 n='A'+str(j+1);sheet('USB-A '+str(j+1)+' charging and attach monitor')
 def m(s):return n+s
 add('J'+str(j+3),'','7501850',(x,-27.4),dict(zip(map(str,range(1,11)),[m('BUS'),m('M'),m('P'),G]+rev(m('RX'))+[G]+rev(m('TX'))+[G])))
 esd(pair(m('TX'))+pair(m('RX')),x,-24,90)
 esd([m('M'),m('P'),G,G],x,-21,90)
 add('U'+str(j+26),'','117009',(x,-18),[F,m('M'),m('P'),V,m('CTL'),V,V,V,m('STAT'),m('DP'),m('DN'),m('OUT'),m('CTL'),G,m('LO'),m('HI'),G])
 R('27.4k',m('HI'),G,x-3,-18);R('80.6k',m('LO'),G,x-3,-17)
 R('10k',V,m('STAT'),x+2,-15)
 C('1u',F,x-2,-19);C('10u 10V',F,x-4,-19,'0805')
 R('0.030 1% 0.5W',m('OUT'),m('BUS'),x-4,-16,'1206')
 C('150u 10V',m('BUS'),x-8,-20,'E63')
 add('U'+str(28+j),'INA190A2IDCKR','',(x-6,-16),[G,G,V,m('OUT'),m('BUS'),m('I')],[pad(i+1,-.95 if i<3 else .95,[.65,0,-.65,-.65,0,.65][i],.85,.4) for i in range(6)],'REF GND VS INP INN OUT',pkg='SC70-6')
 C('100n',V,x-6,-12)
sheet('Dual UCPD and debug')
u=add('U4','','2847904',(1,-10),'''LED_PWR LED_FAULT LED_PC V33 V33 V33 GND H1RST H2RST NRST
 C1ADC C2ADC A1I A2I A1STAT A2STAT C1EN C2EN C1DIS C2DIS FAULTN C1VA C1VB C1SEL
 C1CTL C2CTL C1B C1A - C2VA C2VB - C2SEL LED_A1 SWDIO SWCLK LED_A2 C2A - C2B - LED_C1 LED_C2 LED_PD1 SCL SDA LED_PD2 -''')
bypass(u,[V]);C('4u7',V,-4,-9,'0603')
R('10k',V,'NRST',-4,-11);C('100n','NRST',-4,-12)
for n in ['SCL','SDA','FAULTN']:R('2.2k',V,n,3,-4)
add('J8','SWD 1x5 2.54mm','',(-30,35),[V,'SWDIO',G,'SWCLK','NRST'],[pad(i+1,(i-2)*2.54,0,1.8,1.8,1) for i in range(5)],'VTREF SWDIO GND SWCLK NRST',pkg='PTH')
sheet('Front panel indicators')
for j,(n,x,y) in enumerate([('PWR',42,31.4),('FAULT',42,29),('PC',-10,37),('A1',-43.5,-30),('A2',-22.6,-34),('C1',4,-37),('PD1',4,-34),('C2',27,-37),('PD2',27,-34)]):
 col='red' if j==1 else 'blue' if n.startswith('PD') else 'green'
 R('1k' if j<3 else '470',V,'L_'+n,x+(-2.5 if j<2 else 0),y+(0 if j<2 else 1.3))
 two('D',col+' LED','LED_'+n,'L_'+n,x,y,'0603',{'green':'965804','red':'2286','blue':'2288'}[col],fix=True)
# Place local parts near nominated IC pads, respecting the connector bodies.
def limits(m):
 p=m['pins']
 a,b=[max(abs(u['x'])+u['w']/2 for u in p),max(abs(u['y'])+u['h']/2 for u in p)]
 if m['pkg']=='7030':b=3.55
 if m['pkg']=='E63':b=3.35
 if m['pkg']=='SMB':b=1.95
 if m['pkg']=='2410':b=1.6
 if m['ref'] in ['J3','J4']:return (-8.3,-12.6,8.3,3.25)
 if m['ref']=='J7':a=14.8
 if m['ref']=='J1':b=8.5
 return -a,-b,a,b
keep=[(i*46-3.4,j*36-3.4,i*46+3.4,j*36+3.4,'MH') for i in (1,-1) for j in (1,-1)]
for m in sorted(parts,key=lambda m:(not m['fixed'],0 if m['ref'][0]=='Z' or (m['ref'][0]=='C' and m['pins'][1]['net']!=G) else 1,-limits(m)[2]*limits(m)[3])):
 a,b,c,d=limits(m); x,y=m['x'],m['y']
 def coll(x,y):
  for l,t,r,s,k in keep:
   if x+c+.42>l and y+d+.42>t and x+a-.42<r and y+b-.42<s:return k
 if m['fixed']:
  if coll(x,y):print('overlap',m['ref'],coll(x,y))
 else:
  def poses():
   for i in range(50):
    for j in sorted(range(-i,i+1),key=abs):
     for k in ([i,-i] if abs(j)<i else sorted(range(-i,i+1),key=abs)):
      u,v=round(x+j*.45,2),round(y+k*.45,2)
      if u+a<-49.25 or u+c>49.25 or v+b<-39.2 or v+d>39.2:continue
      if not coll(u,v):yield (u,v)
  m['x'],m['y']=x,y=next(poses())
 keep.append((x+a,y+b,x+c,y+d,m['ref']))
for m in parts:
 if m["ref"] in "F1 D1 C8 C80 R3 C12 R6 C19 C34 C35 C47 C49 C56 C62 C63 C64 C65 R15 C76 C77 C83 R38 R39 R57 R58".split():
  for p in m["pins"]:p["x"]*=-1;p["y"]*=-1
assert len(set(m['ref'] for m in parts))==len(parts)
nets=defaultdict(list)
for m in parts:
 for i in m['pins']:nets[i['net']].append(m['ref']+'.'+i['num'])
print(len(parts),len(nets),'singles',[k for k,v in nets.items() if len(v)==1])
json.dump(dict(parts=parts,pages=pages),open('design/hub.json','w'),indent=1)
