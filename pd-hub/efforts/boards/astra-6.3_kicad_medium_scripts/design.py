import json,os,glob,math,uuid,collections,csv,re,sys
from sexpdata import loads,dumps,Symbol as S
def sub(a,k):return [t for t in a if type(t)==list and str(t[0])==k]
def g(a,k,d=[]):return next(iter(sub(a,k)),d)
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'delta45/'+k))
G,V,W,F,P='GND','3V3','1V2','5V1','24V'
parts=[];boxes=[];count=collections.Counter();lib={}
court={}
def footprint(f):
 if f in lib:return lib[f]
 if type(f)==int:
  a=json.load(open('research/%s.json'%f))['result'];b=a['packageDetail']['dataStr'];title=a['title'];names={t.split('~')[3]:t.split('^^')[3].split('~')[4] for t in a['dataStr']['shape'] if t.startswith('P~')};pads=[]
  for t in b['shape']:
   if not t.startswith('PAD~'):continue
   v=t.split('~');x,y,w,h=[round((float(v[j])-float(b['head']['xy'[j-2]]) if j<4 else float(v[j]))*.254,3) for j in range(2,6)]
   shape='oval' if v[1]=='OVAL' or f==165155 else 'rect'
   pads.append(loads(f'(pad "{v[8]}" smd {shape} (at {x} {y} {v[11]}) (size {w} {h})(layers "F.Cu" "F.Paste" "F.Mask"))'))
  fn=title.replace('/', '_')
 else:
  p=glob.glob(os.environ['F']+'/*.pretty/'+f+'.kicad_mod')[0];a=loads(open(p).read());pads=sub(a,'pad');names={};fn=a[1];title=fn
  xy=[g(t,key)[1:3] for t in a if type(t)==list and g(t,'layer',[0,''])[1]=='F.CrtYd' for key in ('start','end') if g(t,key)]
  if xy:court[f]=[max(map(abs,k)) for k in zip(*xy)]
 lib[f]=fn,pads,names,title
 return lib[f]
def rot(x,y,a):return [(x,y),(y,-x),(-x,-y),(-y,x)][a//90%4]
def add(t,f,n,x,y,a=0,val='',size=None,fix=False):
 count[t]+=1;ref=t+str(count[t]);fn,pads,nm,title=footprint(f);val=val or title
 if type(n)==str:n=n.split()
 if type(n)==list:n={str(i+1):v for i,v in enumerate(n)}
 ps=[];ext=[]
 for pad in pads:
  k=pad[1];at=g(pad,'at');dx,dy=rot(*at[1:3],a);ang=(at[3:] or [0])[0]+a;w,h=g(pad,'size')[1:]
  if ang%180:w,h=h,w
  net=n[k] if k else '-'
  ps.append((pad,k,net,dx,dy,w,h,ang));ext.append((abs(dx)+w/2,abs(dy)+h/2))
 if size:b,c=size[0]/2,size[1]/2
 elif f in court:
  b,c=court[f][::-1] if a%180 else court[f]
 else:b,c=[k+.2 for k in map(max,zip(*ext))]
 def clear(i,j):return b+.4<i<99.6-b and c+.4<j<79.6-c and all(abs(i-u)>=b+m+.045 or abs(j-v)>=c+l+.045 for u,v,m,l in boxes)
 if not fix and not clear(x,y):
  for r in range(1,100):
   opts=[(x+i*.3,y+j*.3) for i in range(-r,r+1) for j in range(-r,r+1) if max(abs(i),abs(j))==r and clear(x+i*.3,y+j*.3)]
   if opts:
    x,y=min(opts,key=lambda z:(z[0]-x)**2+(z[1]-y)**2);break
  else:raise Exception(ref)
 boxes.append((x,y,b,c));parts.append((group,ref,val,fn,f,n,nm,ps,x,y,a,b,c))
 return ref
def two(t,val,l,r,x,y,a=0,f=None):return add(t,f or t+'_0402_1005Metric',[l,r],x,y,a,val)
def R(val,l,r,x,y,a=0):two('R',val,l,r,x,y,a)
def C(l,x,y,val='100n',r=G,a=0,sz='0402_1005'):two('C',val,l,r,x,y,a,'C_'+sz+'Metric')
def bulk(l,x,y,v='10u 35V'):C(l,x,y,v,sz='1210_3225')
def led(l,x,y,color='Green'):
 two('D',color,l+'K',l,x,y,0,'LED_0603_1608Metric');R('1k',l+'K',G,x,y+(-1.7 if y>40 else 1.7))
def pair(s):return [s+'_P',s+'_N']
def ac(s,x,y,a=0):
 for j,k in enumerate(['_P','_N']):
  xx,yy=rot(0,(.55-j*1.1 if a==270 else j*1.1-.55),a);C(s+'AC'+k,x+xx,y+yy,'100n',s+k,a)
def esd(l,r,x,y,a=0):add('U',90627,pair(l)+[G]+(pair(r) if l!=r else ['-','-'])+['-','-',G,'-','-'],x,y,a)
group='01  /  Entry and rails'
for x in (4,96):
 for y in (4,76):add('H','MountingHole_3.2mm_M3',{},x,y,size=(7,7),val='M3',fix=True)
add('J','BarrelJack_CUI_PJ-063AH_Horizontal',{'1':'JACK','2':G,'MP':G},80,11,180,'PJ-063AH',size=(12,4),fix=True)
boxes.append((80,5,6,6))
group='02  /  External interfaces'
for s,x,y,a,bus in [('HOST',45,4.6,180,'VBUS_IN'),('C1',60,75.4,0,'VBUS1'),('C2',83,75.4,0,'VBUS2')]:
 n={'SH':G}
 for i,b in enumerate('AB'):
  for j,v in enumerate([G,*pair(s+'T'+str(i+1)),bus,s+'CC'+str(i+1),*pair(s+'D'),'-',bus,*pair(s+'R'+str(2-i))[::-1],G]):n[b+str(j+1)]=v
 add('J','USB_C_Receptacle_Amphenol_12401548E4-2A',n,x,y,a,'12401548E4-2A',size=(11,12.6),fix=True)
for s,x in [('A1',17),('A2',38)]:
 n=dict(zip('123456789',[s+'V',*pair(s+'D')[::-1],G,*pair(s+'R')[::-1],G,*pair(s+'T')[::-1]]));n['SH']=G
 add('J','USB3_A_Receptacle_Wuerth_692122030100',n,x,76,0,'692122030100',size=(16.8,21),fix=True)
n=dict(zip('123456789','SD3 SDCMD GND SDV SDCLK GND SD0 SD1 SD2'.split()));n.update(CP=G,SH=G,SW='CD',WP='WP')
add('J','SD_Hirose_DM1AA_SF_PEJ82',n,14,26,270,'DM1AA-SF-PEJ(82)',size=(33,32),fix=True)
for s,x,y in [('HOST',53,3),('A1',7,71),('A2',47,71),('C1',52,77),('C2',75,77),('PD1',68,77),('PD2',91,71),('POWER',68,3),('FAULT',61,3)]:led(V if s=='POWER' else 'LED_'+s,x,y,'Red' if s=='FAULT' else 'Blue' if s.startswith('PD') else 'Green')
group='03  /  Host and hub cascade'
add('U',165155,'HOSTCC2 HOSTCC1 GND GND HSENSE HT_P HT_N 3V3 HR_P HR_N - GND GND HOSTR1_N HOSTR1_P HOSTT1_N HOSTT1_P HOSTR2_N HOSTR2_P HOSTT2_N HOSTT2_P GND HOST_IRQ - SDA SCL - GND GND 5V1 GND',45,15)
add('U',626713,['-']*57,48,31)
add('U',626713,['-']*57,30,51,90)
group='04  /  SD reader'
add('U',157357,'SDTXAC_N SDTXAC_P 1V2 SDRX_N SDRX_P GX GY 3V3 GREF - - - - - 5V1 3V3 1V2 SD1 SD0 SDCK SDCMD SD3 SD2 UHS 3V3 SDV GND WP CD 3V3 SDD_N SDD_P GND',36,25,90)
group='05  /  Control and debug'
add('U',2847904,'LED_FAULT LED_HOST LED_C1 3V3 3V3 3V3 GND LED_C2 LED_PD1 NRST IA1 IA2 IP1 IP2 VM1 VM2 LED_PD2 LED_A1 LED_A2 P1EN P2EN T1EN T2EN IRQ1 IRQ2 HOST_IRQ CC12 CC11 SEL1 SEL2 CTL3 CTL4 INT1 INT2 SWDIO SWCLK - CC21 - CC22 - - - - SCL SDA A1CTL A2CTL',64,38)
add('J','PinHeader_2x05_P1.27mm_Vertical','3V3 SWDIO GND SWCLK GND - - - GND NRST',6,49,val='Cortex SWD')
group='01  /  Entry and rails'
add('U',6890985,'SW SW SW BOOT - - FB GND 24V 24V 24V 24V GND',63,12)
two('L','4.7uH XAL7030-472','SW',F,56,10,180,f='L_Coilcraft_XAL7030-472')
for j,x in enumerate([20,30]):
 s='B'+str(j);rail=[W,V][j];add('U',141836,[F if not j else 'SEQ',G,s,F,s+'FB'],x,5)
 two('L','2.2uH',s,rail,x+3.4,5,f='L_3.0x3.0mm_H*' if False else 'L_1210_3225Metric')
for i,x in enumerate([60,83],1):
 group=f'0{5+i}  /  PD source {i}'
 s='C'+str(i);p='P'+str(i);z=str(i);v='VBUS'+z;d=p+'DC';t=p+'SRC';o=p+'OUT';m=p+'MON';u=69.2 if i==1 else 91;y=21 if i==1 else 30
 add('U',129320,['-',G,*pair(p+'R'),G,V,*pair(p+'T'),'SEL'+z,'-',G,*pair(s+'T1')[::-1],*pair(s+'R1')[::-1],*pair(s+'T2')[::-1],*pair(s+'R2')[::-1],G,G],x,62,180)
 add('U',5942077,[p+'EN',G if i==1 else V,'SCL','SDA',G,p+'FS',P,p+'S1',G,p+'S2',d,d,o,'INT'+z,p+'COMP','-',G,p+'LDO',p+'B2',p+'B1',V],u,y)
 two('L','6.8uH XAL7030-682',p+'S1',p+'S2',u,y-6,f='L_Coilcraft_XAL7030-682')
 add('U',3662929,['T'+z+'EN','CC'+z+'1',F,'CC'+z+'2','IP'+z,p+'G',t,v,m,G,s+'CC2',p+'BIAS',s+'CC1',G,G if i==1 else V,'SDA','SCL','IRQ'+z,G],x+7,57)
 for k,bus in enumerate([o,m]):add('Q','SOIC-8_3.9x4.9mm_P1.27mm',[t]*3+[p+'G']+[bus]*4,x+10,46.3+k*5.6,0,'AO4406A-VB')
 two('R','10m 1% 0.5W',m,v,x+8,61,90,'R_1206_3216Metric')
 two('R','10m 1% 0.5W',d,o,u+2,y+3,0,'R_1206_3216Metric')
 C(p+'B1',u-2,y-2.5,'100n',p+'S1');C(p+'B2',u+2,y-2.5,'100n',p+'S2')
 C(p+'LDO',u+4,y-2,'10u 10V',sz='0805_2012')
 R('49.9k',p+'FS',G,u-2,y+2.4)
 R('20k',p+'COMP',p+'RC',u+4,y)
 C(p+'RC',u+4,y+1,'4.7n');C(p+'COMP',u+4,y-1,'47p')
 for j in range(2):bulk(P,u-3,y+4+j*3);bulk(d,u+3,y+6+j*3,'22u 35V')
 C(P,u-1,y+2.6,'100n 50V');C(d,u+1,y+2.6,'100n 50V')
 C(p+'BIAS',x+5,58,'100n 50V',sz='0603_1608');C(F,x+4,56,'1u 10V',sz='0603_1608')
 C(v,x+6,67,'1u 35V',sz='0805_2012')
 two('D','PESD24VS1UB',v,G,x+7,65,0,'D_SOD-323')
 R('100k',v,'VM'+z,x+10,60);R('15k','VM'+z,G,x+10,61)
 for j,b in enumerate([p+'EN','T'+z+'EN','SEL'+z,'INT'+z,'IRQ'+z]):R('10k' if j>=3 else '100k',b,V if j>=3 else G,x+4,49+j)
 C(V,x+3.6,62);ac(p+'T',x-1.5,57,270)
 for j in (1,2):
  add('U',90627,pair(s+'T'+str(j))[::1 if j==1 else -1]+[G]+pair(s+'R'+str(j))[::1 if j==1 else -1]+['-','-',G,'-','-'],x+(-2.5 if j==1 else 2.5),67,0)
 esd(s+'D',s+'D',x,65)
group='03  /  Host and hub cascade'
def edit(ref,n):
 for i,part in enumerate(parts):
  if part[1]!=ref:continue
  _,_,_,_,_,nets,_,ps,*_=part
  assert len(n)==len(nets),(ref,len(n));nets.update({str(j+1):v for j,v in enumerate(n)})
  ps[:]=[(pad,k,nets[k],*tail) for pad,k,net,*tail in ps]
def dn(d,t,r):return [*pair(d),*pair(t+'AC'),W,*pair(r)]
for i,(x,y) in enumerate([(48,31),(30,51)]):
 s='H'+str(i)
 if not i:
  n=dn('SDD','SDRX','SDTX')+dn('LINKD','LINKT','LINKR')+[W,V]+dn('C1D','P1T','P1R')+dn('C2D','P2T','P2R')+[V,'CTL4',W,'CTL3','CASEN','-','VBDET','-','-'];up=['HOSTD','HT','HR']
 else:
  n=dn('A1D','A1T','A1R')+dn('A2D','A2T','A2R')+[W,V]+['-']*4+[W]+['-']*6+[W,'-','-',V,'-',W,'-','A2CTL','A1CTL','CASEN','-','-'];up=['LINKD','LINKR','LINKT']
 edit('U'+str(i+2),n+[s+'BC',s+'NR',s+'RESET',W,V,*pair(up[0]),*pair(up[1]+'AC'),W,*pair(up[2]),G,s+'XO',s+'XI',V,s+'REF',G])
 R('10k' if i else '200k',s+'BC',G,x+6,y)
 R('200k' if i else '10k',s+'NR',G,x+6,y+1)
 R('10k',s+'RESET',V,x+6,y+2);C(s+'RESET',x+6,y+3,'1u')
 xx,yy=(x-6,y+5) if i else (x-3,y-7)
 add('Y','Crystal_SMD_3225-4Pin_3.2x2.5mm',[s+'XI',G,s+'XO',G],xx,yy,val='25MHz 10pF')
 C(s+'XI',xx-2,yy+2,'15p');C(s+'XO',xx+2,yy-2,'15p');R('12k',s+'REF',G,xx-2,yy+3)
 for p in next(t[7] for t in parts if t[1]=='U'+str(i+2)):
  if p[2] in (V,W):C(p[2],x+p[3]*1.55,y+p[4]*1.55)
 for b in [V,W]:C(b,x,y+7,'10u 10V',sz='0805_2012')
for k,x,y,a in [('HT',47,19,90),('LINKT',40,34,0),('LINKR',37,47,180),('SDRX',42,29,0),('SDTX',40,24,180),('A1T',26,58,270),('A2T',32,58,270)]:ac(k,x,y,a)
R('900k','VBUS_IN','HSENSE',41,13);R('49.9k','VBUS_IN','VBDET',40,16);R('100k','VBDET',G,40,17)
R('10k','HOST_IRQ',V,41,15);C(F,42,15);C(V,45,17.4)
for j in [1,2]:esd('HOSTT'+str(j),'HOSTR'+str(j),45+(-3 if j==2 else 3),12)
esd('HOSTD','HOSTD',45,12)
add('U',90627,'HOSTCC1 HOSTCC2 GND - - - - GND - -',39,10)
group='04  /  SD reader'
add('Y','Crystal_SMD_3225-4Pin_3.2x2.5mm',['GX',G,'GY',G],36,19,val='25MHz 10pF')
C('GX',34,17,'15p');C('GY',38,17,'15p');R('680','GREF',G,36,21)
R('22','SDCK','SDCLK',31.8,22.5,180);C('SDV',32.5,29,'10u 10V',sz='0805_2012');C('UHS',32,33,'1u')
for j,b in enumerate([F,V,V,V,V,W,W]):C(b,34+j%4*2,29+j//4*2)
group='05  /  Control and debug'
for j,b in enumerate([V,V,'NRST']):C(b,60,37+j)
C(V,60,40,'4.7u',sz='0603_1608')
for j,b in enumerate(['SDA','SCL']):R('2.2k',b,V,65+j*2,33)
R('10k','NRST',V,59,36)
group='08  /  CDP and current monitors'
for i,x in enumerate([17,38],1):
 z=str(i);s='A'+z
 add('U',470965,[F,G,s+'CTL',s+'CTL',s+'IL',s+'SW'],x-6,57)
 R('30.9k',s+'IL',G,x-6,59)
 two('R','30m 1% 0.25W',s+'SW',s+'V',x-6,61,90,'R_1206_3216Metric')
 add('U',192764,['IA'+z,G,s+'SW',s+'V',V],x-10,60)
 C(V,x-10,62);C(F,x-6,54,'10u 10V',sz='0805_2012')
 two('C','150u 10V',s+'V',G,x+4,59,0,'CP_Elec_6.3x5.4')
 esd(s+'T',s+'R',x,64);esd(s+'D',s+'D',x,62)
 two('D','PESD5V0S1UB',s+'V',G,x-6,65,0,'D_SOD-323')
group='01  /  Entry and rails'
two('F','8A 32V','JACK',P,81,15,0,'Fuse_1206_3216Metric')
two('D','SMBJ24A',P,G,87,16,0,'D_SMB')
C('BOOT',61,14.3,'100n','SW');R('102k',F,'FB',65,14);R('19.1k','FB',G,65,15)
for j in range(2):bulk(P,67,10+j*3)
for j in range(3):bulk(F,56,16+j*3,'22u 16V')
for j,x in enumerate([20,30]):
 s='B'+str(j);rail=[W,V][j]
 R('100k' if not j else '453k',rail,s+'FB',x,2);R('100k',s+'FB',G,x,3)
 C(F,x-3.4,5,'10u 10V',sz='0805_2012');C(rail,x+3,8,'22u 10V',sz='0805_2012')
R('100k',F,'SEQ',28,7);C('SEQ',28,8,'100n')
nets=sorted(set(p[2] for t in parts for p in t[7])-{'-'})
with open('pads','w') as out:
 for _,ref,val,fn,f,n,nm,ps,x,y,a,b,c in parts:
  for pad,k,net,dx,dy,w,h,ang in ps:
   print(net,round(x+dx,4),round(y+dy,4),w,h,int(str(pad[2])!='smd'),ref,k or 'x',file=out)
