from core import *
cats.update({('C','100n 16V','0402'):'C1525',('C','1u 10V','0402'):'C52923',('C','10u 10V','0603'):'C19702',('C','47u 6V3','0805'):'C16780',('C','22u 10V','0805'):'C45783',('C','4u7 50V','1206'):'C29823',('C','10u 50V','1210'):'C0',('R','1k','0402'):'C11702',('R','100k','0402'):'C25741',('R','10k','0402'):'C25744',('R','470k','0402'):'C25790'})
def sip5():return [(-1.1,-.95,1,.6),(-1.1,0,1,.6),(-1.1,.95,1,.6),(1.1,.95,1,.6),(1.1,-.95,1,.6)]
def xtal(p,x,y,r):
 b=int(p=="H2")
 put('Y','25MHz 10pF','XTAL3225',[(-1.2,.9,1.2,1.05),(1.2,.9,1.2,1.05),(1.2,-.9,1.2,1.05),(-1.2,-.9,1.2,1.05)],[p+'XI',G,p+'XO',G],x,y,r,b,'X1 CASE X2 CASE',body=(3.4,2.6),mpn='ABM8-25.000MHZ-10-1-U-T')
 for m,sg in enumerate(['XI','XO']):
  dx,dy=rot((-2.6 if m==0 else 2.6),0,r);cap(p+sg,x+dx,y+dy,90+r+180*m,b,v='15p C0G')
def addhub(u,p,x,y):
 a=p=='H1'; port=['SD','A1','A2','LINK'] if a else [None,None,'C1','C2']; ns=[];names=[]
 for i,name in enumerate(port):
  d=str(i+1)
  if i==2:ns.extend([K,V]);names+=['VDD12','VDD33']
  ns.extend(([name+'D_P',name+'D_N',name+'T0_P',name+'T0_N',K,name+'R_P',name+'R_N']) if name else [p+'DIS'+d+'P',p+'DIS'+d+'N','-','-',K,'-','-'])
  names+=('D+%s D-%s TX%s+ TX%s- VDD12 RX%s+ RX%s-'%((d,)*6)).split()
 ns+=[V,'LINK_EN' if a else 'C2_REQ',K,'A2_CTL' if a else 'C1_REQ','A1_CTL' if a else '-','SD_CTL' if a else '-','HOST_OK' if a else 'LINK_EN','HUB_SCL' if a else '-','HUB_SDA' if a else '-',p+'_BC',p+'_NR','HUB_RSTn',K,V]
 names+='VDD33 CTL4_GANG VDD12 CTL3 CTL2 CTL1 VBUS_DET CLK_SM DAT_SM CFG_BC CFG_NR RESET_N VDD12 VDD33'.split()
 z='PC' if a else 'LINK'
 ns+=[z+'D_P',z+'D_N',z+('T0_P' if a else 'R0_P'),z+('T0_N' if a else 'R0_N'),K,z+('R_P' if a else 'T_P'),z+('R_N' if a else 'T_N'),G,p+'XO',p+'XI',V,p+'RB',G]
 names+='UP_D+ UP_D- UP_TX+ UP_TX- VDD12 UP_RX+ UP_RX- ATEST XO XI VDD33 RBIAS EP'.split()
 put(u,'USB5744-I/2G','VQFN56_EP4.6',row(14,3.38,.4,.74,.2,(4.6,4.6),14,3.38),ns,x,y,names=names,lid='C633621',body=(7,7))
 array(G,x,y,4,4,1.1)
 for n in range(1,57):
  if ns[n-1] not in [K,V]:continue
  i=pa[u+'.'+str(n)];dx=i['x'];dy=i['y'];vx,vy=[(math.copysign(1,dx),0) if abs(dx)>abs(dy) else (0,math.copysign(1,dy))][0]
  px=x+dx-.5*vx;py=y+dy-.5*vy
  if n in [15,43]:px+=(-.17 if n==15 else .17)
  via(i['n'],px,py,.4)
  tr(i['n'],.18,u+'.'+str(n),(px,py))
  shx,shy={12:(0,.1),15:(0,0),33:(0,0),43:(0,0),44:(-.55,0),16:(.95,0),28:(-.65,.83)}.get(n,(0,0))
  if n in (15,43):continue
  cap(i['n'],px-.45*vx+shx,py-.45*vy+shy,(180 if vx==1 else 0) if vx else (90 if vy==1 else -90),1)
 res('12k',p+'RB',G,x-5.1,y-3.6,180)
 xtal(p,x-3.5,y-6.5,0)
 res('10k' if a else '200k',p+'_BC',V if a else G,x+5.2,y-2)
 res('200k',p+'_NR',V if a else G,x+5.2,y-3)
 cap(K,x+5.7,y+.4,b=1,v='10u 10V',sz='0603')
 cap(V,x+5.7,y-1.1,b=1,v='10u 10V',sz='0603')
 if a:
  res('10k','HUB_SCL',V,x+5.2,y)
  res('10k','HUB_SDA',V,x+5.2,y-1)
  res('10k','HUB_RSTn',G,x+5.2,y-4)
 else:
  for i,z in enumerate(['1P','1N','2P','2N']):res('4k7',p+'DIS'+z,V,x-5.3,y+i-2.3,180)
pg(1)
addhub('U1','H1',48,33)
addhub('U2','H2',60,47)
pg(2)
def typec(ref,p,x,y,r):
 nets=['-']+[G,p+'TX1_P',p+'TX1_N',p+'VB',p+'CC1',p+'D_P',p+'D_N','-',p+'VB',p+'RX2_N',p+'RX2_P',G]+[G,p+'TX2_P',p+'TX2_N',p+'VB',p+'CC2',p+'D_P',p+'D_N','-',p+'VB',p+'RX1_N',p+'RX1_P',G]
 names='GND TX1+ TX1- VBUS CC1 D+ D- SBU1 VBUS RX2- RX2+ GND GND TX2+ TX2- VBUS CC2 D+ D- SBU2 VBUS RX1- RX1+ GND'.split()
 labels=['-']+[c+str(i) for c in 'AB' for i in range(1,13)]
 put(ref,'1054500101','Molex_105450-0101',lib('USB_C_Receptacle_Molex_105450'),dict(zip(labels,nets),SH=G),x,y,r,0,dict(zip(labels[1:],names),SH='SHIELD'),'C134092',(9.2,8.2))
typec('J2','PC',48,4.195,180)
put('U3','HD3SS3220RNHR','WQFN30_RNH',row(10,1.2,.4,.5,.2,(1.2,3.2),5,2.26),
'PCCC2 PCCC1 GND GND PC_DET PCT_P PCT_N V3V3 PCR_P PCR_N PC_DIR GND GND PCRX1_N PCRX1_P PCTX1_N PCTX1_P PCRX2_N PCRX2_P PCTX2_N PCTX2_P GND PC_INTn - SDA SCL - GND GND V5 GND',48,15,90,0,
'CC2 CC1 CURR PORT VBUS_DET TX+ TX- VCC33 RX+ RX- DIR MUX_ENn GND RX1- RX1+ TX1- TX1+ RX2- RX2+ TX2- TX2+ ADDR INTn VCONN_FLT SDA SCL ID GND CC_ENn VDD5 EP','C165155',(2.5,4.5))
array(G,48,15,3,1)
res('200k','PC_DIR',V,51.8,16.8)
res('10k','PC_INTn',V,45,17.9,180)
res('900k','PC_DET','PCVB',44.16,13.55)
cap(B,44.3,15.5)
cap(V,46.8,19.1)
tv('PCVB',53.8,9.2)
cap('PCVB',54.4,7.2,0,v='1u 10V')
put('U4','SN74LVC1G17DBVR','SOT23-5',sip5(),'- PCVB GND HOST_OK V3V3',54,13.2,0,0,'NC A GND Y VCC',body=(3,3))
cap(V,54.9,11)
for i in [-1,1]:esd('PCCC'+str((i+3)//2),48-i*4,10.8,0 if i==-1 else 180,1)
pg(3)
put('U5','GL3224-OIY04','HQFN32_EP3',row(8,2.4,.5,.7,.25,(3,3),8,2.4),
'SDR0_N SDR0_P GL12 SDT_N SDT_P GLXI GLXO GL33 GLREF - - - - - GL5 GL33 GL12 SD_DAT1 SD_DAT0 SD_CK SD_CMD SD_DAT3 SD_DAT2 SD_IO GL33 SD_PWR GND SD_WP SD_CDn GL33 SDD_N SDD_P GND',34.5,31.5,180,0,'TX- TX+ AVDD12 RX- RX+ XI XO AVDD33 RTERM MISO MOSI SCK CS LED VBUS DVDD33 DVDD12 SD_D1 SD_D0 SD_CK SD_CMD SD_D3 SD_D2 VUHSI DVDD33 SD_VCC GND SD_WP SD_CDZ AVDD33 DM DP EP','C157357',(5,5))
array(G,34.5,31.5,3,3)
put('J7','DM1AA-SF-PEJ(82)','Hirose_DM1AA',lib('SD_Hirose'),{'1':'SD_DAT3','2':'SD_CMD','3':G,'4':'SD_PWR','5':'SD_CLK','6':G,'7':'SD_DAT0','8':'SD_DAT1','9':'SD_DAT2','CP':'SD_CDn','SW':G,'WP':'SD_WP','SH':G},14,23,-90,0,dict(zip('123456789','D3 CMD GND VDD CLK VSS D0 D1 D2'.split()),CP='DETECT',SW='COMMON',WP='WP',SH='SHELL'),body=(30.5,30.5))
res('22R','SD_CK','SD_CLK',31,31.9,90,1)
res('680R','GLREF',G,37,27.4)
xtal('GL',40,27,90)
put('U6','TPS2051BDBVR','SOT23-5',sip5(),'GL5 GND SD_CTL SD_CTL V5',33.5,23.5,0,0,'OUT GND OCn EN IN',body=(3,3))
cap(B,36,22.6,90);cap('GL5',31,23,90,0,'10u 10V','0603')
for x,y,n,r in [(32,27.5,'GL33',180),(34.4,27.5,'GL5',0),(34.3,35.7,'GL33',0),(31.6,35,'SD_IO',180),(31.9,28.6,'GL12',180),(37,32.3,'GL12',0),(36.4,30.1,'GL33',0),(36.4,34.1,'GL33',0),(30.8,33.8,'SD_PWR',180)]:cap(n,x,y,r,1,'1u 10V')
cap('GL33',34.2,25.8,0,1,'10u 10V','0603');cap('GL12',34.2,29.2,0,1,'10u 10V','0603')
cap('SD_PWR',28,29.6,180,1,'10u 10V','0603')
for i,n in enumerate(['SD_DAT2','SD_DAT3','SD_CMD','SD_CLK','SD_DAT0','SD_DAT1']):
 esd(n,27,32-i*3.6,180,1)
pg(4)
for i,x in enumerate([17,38]):
 p='A'+str(i+1)
 put('J'+str(3+i),'483930003','Molex_48393',lib('USB3_A_Molex_48393',(-3.5,0)),dict(zip('123456789',[p+'VB',p+'D_N',p+'D_P',G,p+'R_N',p+'R_P',G,p+'T_N',p+'T_P']),SH=G),x,69.5,0,0,dict(zip('123456789','VBUS D- D+ GND RX- RX+ GND TX- TX+'.split()),SH='SHIELD'),body=(13.8,14.25))
 for s,m in [(-1,'N'),(1,'P')]:esd(p+'D_'+m,x+s,65,180 if s<0 else 0,1)
 tv(p+'VB',x-6,65,180,1)
 cap(p+'VB',x-6,65.1,180,0,'22u 10V','0805')
 sizes['TAN_B']=(1.4,2.4,1.5)
 two('C','150u 10V +',p+'VB',G,x-7,62.1,180,0,'TAN_B',mpn='T520B157M010ATE070')
put('U7','TPS2561ADRCR','VSON10_DRC',row(5,1.4,.5,.6,.24,(1.65,2.4)),'GND V5 V5 A1_CTL A2_CTL A2_CTL A_ILIM A2VB A1VB A1_CTL GND',25,54,180,1,'GND IN IN EN1 EN2 FLT2 ILIM OUT2 OUT1 FLT1 EP','C473357',(3,3))
array(G,25,54,2,2,.8)
res('30k9','A_ILIM',G,21.4,55.1,180,1)
cap(B,28.6,54,0,1,'22u 10V','0805')
cap(B,27.9,55.5,0,1)
for t in range(2):
 pg(5+t);p='C'+str(t+1);x=61+23*t
 typec('J'+str(5+t),p,x,75.805,0)
 put('U'+str(8+t),'HD3SS3212RKSR','VQFN20_RKS',row(8,1.15,.5,.6,.25,(1,3),2,2.15)[-1:-1]+[( -.25,-2.15,.25,.6)]+row(8,1.15,.5,.6,.25,(1,3),2,2.15)[:18]+[(.25,-2.15,.25,.6),(0,0,1,3)],
 ['-',G,p+'R_P',p+'R_N',G,V,p+'T_P',p+'T_N',p+'_SEL','-',G,p+'TX1_N',p+'TX1_P',p+'RX1_N',p+'RX1_P',p+'TX2_N',p+'TX2_P',p+'RX2_N',p+'RX2_P',G,G],x,62,-90,0,'RSV OEn A0+ A0- GND VCC A1+ A1- SEL RSV GND C1- C1+ C0- C0+ B1- B1+ B0- B0+ GND EP','C129320',(2.5,4.5))
 array(G,x,62,3,1)
 cap(V,x+.3,59.4,90,1)
 res('100k',p+'_SEL',G,x+3.7,60.8)
# Each group follows its physical pin order. Inversion is legal for USB SuperSpeed receivers.
swaps=[]
def endpoints(n,ref):
 a=[next(p for p in npads[n+'_'+j] if p['ref'].startswith(ref)) for j in 'PN']
 return a
def ip(p):return (p['X'],p['Y'])
def d2(p,q):return sum((a-b)**2 for a,b in zip(p,q))
def nearest(p,q):return d2(p[0],q[0])+d2(p[1],q[1]) > d2(p[0],q[1])+d2(p[1],q[0])
def ends(n,a,i,ps,flipOK=True):
 pd=endpoints(n,a)
 xy=list(map(ip,pd))
 if nearest(xy,[p[i] for p in ps]) and flipOK:
  swaps.append((n,a))
  for p in pd:npads[p['n']].remove(p)
  pd[0]['n'],pd[1]['n']=pd[1]['n'],pd[0]['n']
  for p in pd:npads[p['n']].append(p)
  xy=xy[::-1]
 return xy
def path(n,start,end,pts,b=0,via0=None,via1=None,width=.25):
 # calculate source orientation before drawing
 x,y=pts[0];a,k=pts[1];t=(k-y,x-a)
 pd=endpoints(n,start)
 xy=list(map(ip,pd))
 flip=sum(t[i]*(xy[0][i]-xy[1][i]) for i in (0,1))<0
 ps=segpair(n,pts,flip,b,width)
 xy1=ends(n,end,1,ps)
 for j,c in enumerate('PN'):
  net=n+'_'+c
  for i,z,vc in [(0,xy,via0),(1,xy1,via1)]:
   pp=z[j];q=ps[j][i]
   if vc:
    qv=vc[int(flip)^j]
    via(net,*qv,.4)
    tr(net,.2,pp,qv,b=0)
    tr(net,width,qv,q,b=b)
   else:tr(net,width,pp,q,b=b)
 ssid.append(n)
 return flip
def caps(n,x,y,r,src):
 a=endpoints(n+'0',src);p,q=map(ip,a)
 u,v=rot(0,-1,r)
 rev=1 if (p[0]-q[0])*u+(p[1]-q[1])*v>0 else -1
 paircaps(n,x,y,r,.78*rev)
def ac(n,x,y,r,src,fr,to,dest='U',b=0,via0=None,via1=None):
 caps(n,x,y,r,src)
 path(n+'0',src,'C',fr)
 return path(n,'C',dest,to,b,via0,via1)
def esdpair(n,x,y,flip,b=0,h=.2):
 for j,c in enumerate('PN'):
  s=1 if flip==j else -1
  esd(n+'_'+c,x+s*h,y,0 if s>0 else 180,b)
pg(3)
ac('SDT',42,31.4,180,'U1',[(44,31.4),(43,31.4)],[(41,31.4),(39,31.4),(38.9,31.5),(37.55,31.5)],'U5')
ac('SDR',39.4,32.97,0,'U5',[(37.55,33),(38.38,32.97)],[(40.43,32.97),(41.1,32.97),(41.47,32.6),(44,32.6)],'U1')
pg(4)
for i,x in enumerate([17,38]):
 p='A'+str(i+1)
 if i==0:
  fl=ac('A1T',41.35,34.22,180,'U1',[(44,34.2),(42.44,34.22)],[(40.3,34.22),(39.35,34.22),(37.9,35.67),(32,35.67),(27,40.67),(14,53.67),(14,66.2)],'J3')
  fr=path('A1R','U1','J3',[(44,35.4),(39.9,35.4),(38.52,36.78),(33,36.78),(20,49.78),(20,66.2)])
 else:
  fl=ac('A2T',47.0,39,-90,'U1',[(47.2,37),(47.2,37.45),(47,37.65),(47,37.9)],[(47,40.1),(47,41.2),(35,52.75),(35,66.2)],'J4')
  fr=path('A2R','U1','J4',[(48.4,37),(48.4,43),(41,50),(41,66.2)])
 esdpair(p+'T',x-3,63.5,fl)
 esdpair(p+'R',x+3,63.5,fr)
pg(1)
ac('LINKT',50,38.5,-90,'U1',[(50,37),(50,37.5)],[(50,39.5),(50,39.8),(50.85,41.05),(58,41.05),(59.6,42.65),(59.6,43)],'U2')
ac('LINKR',61.2,41.2,90,'U2',[(60.8,43),(61.2,42.3)],[(61.2,40.1),(61.2,39.45),(57.15,35.4),(52,35.4)],'U1')
pg(2)
ac('PCT',48.8,26,90,'U1',[(48.8,29),(48.8,27.05)],[(48.8,24.95),(48.8,22),(48.4,21.6),(48.4,16.8)],'U3')
path('PCR','U3','U1',[(49.6,17.5),(49.6,19),(47.6,21),(47.6,28.25)],1,[(49.9,17.05),(49.3,17.05)],[(47.9,28.68),(47.3,28.68)])
for i in range(2):
 pg(5+i);p='C'+str(i+1);x=61+23*i
 if i==0:
  ac('C1T',59,53.5,-90,'U2',[(59.2,51),(59.2,51.4),(59,52.3)],[(59,54.55),(59,56.6),(60,58),(60,60.25)],'U8')
  path('C1R','U2','U8',[(60.4,51),(60.4,55.4),(62,57.4),(62,60.25)])
 else:
  ac('C2T',62.1,53.5,-90,'U2',[(62,51),(62.1,52.35)],[(62.1,54.6),(62.1,55),(64.2,57.1),(81.2,57.1),(83,58.9),(83,60.25)],'U9')
  path('C2R','U2','U9',[(64,49.4),(66.2,49.4),(72.2,55.4),(82.4,55.4),(85,58),(85,60.25)])
 for s in [-1,1]:
  name=p+('TX1' if s<0 else 'RX2')
  fl=path(name,'U','J',[(x+1.5*s,63.58),(x+1.5*s,63.61),(x+1.81*s,63.92),(x+1.81*s,64.81),(x+2.25*s,65.25),(x+2.25*s,72.3)])
  esdpair(name,x+2.25*s,70.6,fl)
  name=p+('RX1' if s<0 else 'TX2')
  fl=path(name,'U','J',[(x+.82*s,64.75),(x+.82*s,65.37),(x+2*s,66.75),(x+2*s,73.5)],1,[(x+.82*s+.26,64.13),(x+.82*s-.26,64.13)],[(x+2*s+.25,73.88),(x+2*s-.25,73.88)])
  esdpair(name,x+2*s,72,fl,1)
 # route both copies of D+ D- to common nodes
 for j,c in enumerate('PN'):
  n=p+'D_'+c;t=1 if j==0 else -1
  via(n,x+.25*t,73.88,.4)
  esd(n,x-.20*t,69.8,180 if t==1 else 0,1)
  tr(n,.22,(x+.25*t,73.88),(x+.2*t,73.65),(x+.20*t,69.8),b=1)
pg(2)
fl=path('PCTX1','U','J',[(49.6,13.18),(49.6,12.8),(50.25,12.15),(50.25,7.75)])
esdpair('PCTX1',50.25,9.1,not fl)
fl=path('PCRX2','U','J',[(48.8,13.18),(48.8,12.55),(45.75,9.5),(45.75,7.75)])
esdpair('PCRX2',45.75,8.7,not fl)
fl=path('PCTX2','U','J',[(47.75,12.3),(47.75,11.75),(46,9.75),(46,6.55)],1,[(47.53,12.99),(48.05,12.99)],[(45.75,6.11),(46.25,6.11)])
esdpair('PCTX2',46,7.85,not fl,1)
fl=path('PCRX1','U','J',[(51.75,14.4),(52.1,14.4),(52.45,14.05),(52.45,12.65),(50,10.2),(50,6.55)],1,[(51.12,14.1),(51.12,14.7)],[(49.75,6.11),(50.25,6.11)])
esdpair('PCRX1',50,7.85,not fl,1)
for j,c in enumerate('PN'):
 t=1 if j==0 else -1;n='PCD_'+c
 via(n,48-.25*t,6.11,.4)
 tr(n,.22,(48-.25*t,6.11),(48-.2*t,6.55),(48-.2*t,8.35),b=1)
 esd(n,48-.2*t,9.2,180 if t==1 else 0,1)
# local skew tuning
def tune(n,idx,f,sg):
 l=[a for a in tracks if a[0]==n]
 a=l[idx]
 _,b,w,x,y,X,Y=a;L=hypot(X-x,Y-y);dx=(X-x)/L;dy=(Y-y)/L
 assert L>f+2.1,(a,L)
 def at(k,h):return (x+dx*k+dy*sg*h,y+dy*k-dx*sg*h)
 tracks.remove(a)
 tr(n,w,(x,y),at(f,0),at(f+.8,.8),at(f+1.3,.8),at(f+2.1,0),(X,Y),b=b)
tune('A1T_N',5,3,1)
tune('A1R_N',4,4,1)
tune('C2R_P',2,3,-1)
tune('LINKR_N',2,1,1)
tune('PCRX1_P',3,.5,1)
pg(7)
for i,(x,y) in enumerate([(4,4),(96,4),(4,76),(96,76)]):
 put('H'+str(i+1),'M3 clearance','NPTH_3.2',[ (0,0,3.2,3.2,'',[3.2,3.2],'circle')],{},x,y,body=(6.4,6.4))
put('J1','KLDHCX-8-0202-B','Kycon_8A',[(0,12,3.8,1.8,'1',[3,1],'oval'),(0,6,3.1,1.8,'2',[2.3,1],'oval'),(4.5,5,1.65,3.15,'SH',[1,2.5],'oval'),(-4.5,5,1.65,3.15,'SH',[1,2.5],'oval'),(0,3,1.6,1.6,'',[1.6,1.6],'circle')],{'1':'JACK','2':G,'SH':G},74,-1,0,0,{'1':'TIP+','2':'SLEEVE','SH':'SHELL'},body=(10,13))
two('F','7A 63V','JACK','FUSED',82.78,10.4,0,0,'1812',mpn='0451007.MRL')
put('Q1','DMP4015SK3-13','DPAK', [(-5.04,-2.28,2.2,1.2),(1.26,0,6.4,5.8),(-5.04,2.28,2.2,1.2)],['REV_G','FUSED',M],89.5,9.14,90,0,'G D S','C513222',(10,6.6))
two('D','12V Zener',M,'REV_G',89.5,16.12,180,0,'SOD323',mpn='BZT52C12S-7-F')
res('33k','REV_G',G,85.3,15,180)
two('D','SMBJ24A',M,G,65,13,-90,0,'SMB')
sizes['AL8']=(2.65,3.4,3.5)
for x in [57.7,95.1]:
 two('C','100u 50V +',M,G,x,21,-90,0,'AL8',mpn='UWT1H101MNL1GS')
tr('JACK',2.1,(74,11),(80.68,10.4))
tr('FUSED',2.6,(84.88,10.4),(86,11),(88.4,8.6))
tr(M,1.3,(91.78,14.18),(91.78,18.9))
tr(M,3,(91.78,18.9),(57.7,18.9))
tr(M,1.65,(65,10.7),(68,10.7),(68,18.9))
box(M,0,3,90.4,14.5,94,20.35)
array(M,67,18.9,3,2,.8)
# Aux feed across rear
tr(M,1.4,(67,18.9),(67,5),(63.7,1.7),(56,1.7),b=1)
array(M,56,1.7,3,2,.65);array(M,40,1.7,3,2,.65)
tr(M,1.4,(56,1.7),(54,3.85),(42,3.85),(40,1.7))
tr(M,1.4,(40,1.7),(10.5,1.7),(6.9,5.3),(6.9,40),b=1)
array(M,6.9,40,2,2,.8)
sizes['L7']=(2.41,6.5,1.92);sizes['L4']=(1.185,3.4,.98)
def ind(n,m,x,y,r=0,sm=False,vl='4u7'):
 return two('L',vl+' '+('5A' if sm else '13.6A'),n,m,x,y,r,0,'L4' if sm else 'L7',mpn='XAL4030-'+('222' if vl=='2u2' else '472')+'MEB' if sm else 'XAL7070-472MEB')
def hv(n,x,y,r=0,b=0):return cap(n,x,y,r,b,'4u7 50V','1206')
def hf(n,x,y,r=0,b=0):return cap(n,x,y,r,b,'100n 50V','0402',lid='C307331')
# 5.1 V -> CDP, reader and VCONN
put('U10','LMR51450FNDRRR','WSON12_DRR',row(6,1.39,.5,.62,.25,(1.3,2.5)),
 'SW5 SW5 SW5 BST5 - - FB5 GND VIN24 VIN24 VIN24 VIN24 GND',8,46,0,0,'SW SW SW BOOT PG RT FB AGND EN VIN VIN VIN PGND','C5782413',(3,3))
array(G,8,46,1,3,.85)
tr(M,1.6,(6.9,40),(6.9,41.4),(9.7,44.2))
tr(M,.6,(9.49,44.15),(9.49,46.07))
hv(M,11.9,42.5,-90);hv(M,14,42.5,-90)
hf(M,10.9,45.8)
cap('BST5',5.3,46.5,90,lo='SW5')
ind('SW5',B,6.5,52.6,180)
tr('SW5',.54,(6.61,44.75),(6.61,45.75),(5.7,45.75))
tr('SW5',.7,(6.61,44.75),(4.4,44.75),(3.6,45.55),(3.6,48),(4.25,48.65),(8.1,48.65),(8.91,49.46),(8.91,52.6))
box('SW5',0,3,2.9,44.2,4.32,49.28)
box('SW5',0,4,3.6,48.1,9.8,49.8)
res('100k',B,'FB5',12.6,47,180)
res('18k7','FB5',G,12.6,48)
res('1k',B,'FF5',12.6,49)
cap('FF5',10.81,48.25,90,v='33p C0G',lo='FB5')
for i in range(3):cap(B,2.3+i*2.12,59.1, -90,0,'47u 10V','1206')
tr(B,1.55,(4.09,52.6),(4.09,57.65),(7.8,57.65))
array(B,5.35,57.65,3,2,.72)
tr(B,1.75,(5.35,57.65),(5.35,52.75),(7.6,50.5),(26.5,50.5),(27.6,51.6),(27.6,54),b=3)
array(B,27.6,54,1,3,.66)
# auxiliary rail supplies
for i,(x,y,net) in enumerate([(34.75,12,K),(21.3,3.95,V)]):
 name='AP63200WU-7' if i==0 else 'AP63203WU-7';sw='SW_'+net;bt='BS_'+net
 put('U'+str(i+11),name,'TSOT26',row(3,1.1,.95,1,.6),['FB12' if not i else net,M if not i else 'EN33',M,G,sw,bt],x,y,0,0,'FB EN IN GND SW BST','C2071868' if not i else 'C780769',(3,3))
 hv(M,x-3.6-.85*i,y+1.5,-90 if not i else 0)
 hf(M,x-.1,y+2.25)
 cap(bt,x+1.1,y-2.3,180,lo=sw)
 ind(sw,net,x+4.4,y,0,True,'2u2' if not i else '4u7')
 tr(sw,.75,(x+1.1,y),(x+3.215,y))
 tr(net,1,(x+5.585,y),(x+7.5,y))
 for j in [-1,1]:cap(net,x+7.6,y+j*1.97,-j*90,0,'22u 10V','0805')
 array(net,x+6.05,y,1,3,.75) if not i else None
 if not i:
  res('30k9',K,'FB12',x-1.55,y-3,180)
  res('62k','FB12',G,x-1.55,y-2)
  cap(K,x-1.55,y-4,180,0,'100p C0G',lo='FB12',lid='C1546')
 else:
  res('22k',M,'EN33',x-5.4,y-2)
  res('4k7','EN33',G,x-5.4,y-1)
  cap('EN33',x-5.4,y,0,v='1u 10V')
 array(M,x-3.6-2.30*i,y+.05+1.45*i,1,2,.75)
 tr(M,1,(x-3.6-2.30*i,y+.05+1.45*i),(x-3.6-2.30*i,1.7),b=1)
# independently compensated four-switch stages
def ryq():
 pp=[(-2.4,j*.5,.6,.25)for j in (-1.5,-.5,.5,1.5)]
 pp+=[(-2.04,1.375,.25,.65),(-1.54,1.4,.25,.6)]
 pp+=[(i,0,.33 if i==0 else .25,3.4) for i in (-1.04,-.54,0,.54,1.04)]
 pp+=[(1.54,1.4,.25,.6),(2.04,1.375,.25,.65)]
 pp+=[(2.4,j*.5,.6,.25) for j in (1.5,.5,-.5,-1.5)]
 pp+=[(2.04,-1.375,.25,.65),(1.54,-1.4,.25,.6),(-1.54,-1.4,.25,.6),(-2.04,-1.375,.25,.65)]
 return pp
for t in range(2):
 pg(8+t)
 p='C'+str(t+1);x=71+19*t;y=32
 hot=p+'_RAW';src=p+'_SRC';vbus=p+'VB';sw1=p+'_SW1';sw2=p+'_SW2';gate=p+'_G';mid=p+'_MID';oc=p+'_SH';fb=p+'_INTn';en=p+'_EN';bias=p+'_LDO'
 put('U'+str(13+t),'TPS55289RYQR','VQFN21_RYQ',ryq(),
 [en,V if t==0 else G,'SCL','SDA',G,p+'_FS',M,sw1,G,sw2,hot,hot,src,fb,p+'_COMP','-',G,bias,p+'_BT2',p+'_BT1',V],x,y,0,0,
 'EN MODE SCL SDA DITH FSW VIN SW1 PGND SW2 OUT ISP ISN INTn COMP CDC AGND VCC BOOT2 BOOT1 EXTVCC','C5942077',(5,3))
 ind(sw1,sw2,x,y+6.25)
 for s,n in [(-1,sw1),(1,sw2)]:
  tr(n,.27,(x+s*.54,y+.6),(x+s*.54,y+1.8),(x+s*1.25,y+2.51))
  tr(n,.75,(x+s*.94,y+2.32),(x+s*2.41,y+3.79),(x+s*2.41,y+6.25))
  cap(p+('_BT1' if s<0 else '_BT2'),x+s*1.02,y-2.39,0 if s<0 else 180,lo=n)
  tr(n,.225,(x+s*.54,y-2.39),(x+s*.54,y-1))
  tr(n,.21,(x+s*.54,y-1.15),(x+s*.54,y+1.15))
 tr(G,.31,(x,y-2.65),(x,y+2.25))
 for yy in [-2.9,-.82,.58,2.15]:via(G,x,y+yy,.40)
 for s,n in [(-1,M),(1,hot)]:
  tr(n,.25,(x+s*1.04,y+1.4),(x+s*1.04,y-3.22))
  tr(n,.46,(x+s*1.04,y-3.18),(x+s*1.5,y-3.64),(x+s*2.55,y-3.64))
  array(n,x+s*1.6,y-3.65,3,1,.57)
  hf(n,x+s*.96,y-1.75,180 if s>0 else 0,1)
  array(n,x+s*1.04,y,1,3,.68)
  if s<0:
   tr(M,1.6,(x-2,y-3.65),(x-2,18.9))
   for j in range(2):
    cap(M,x-4.4-j*2.95,y-5.15,-90,0,'10u 50V','1210',lid='C18739')
   tr(M,1.35,(x-2,y-6.65),(x-7.35,y-6.65))
  else:
   for j in range(4):
    cap(hot,x+5.5,y-8.2+j*2.98,0,1,'22u 35V','1210',lid='C33546015')
   tr(hot,1.6,(x+4,y-8.2),(x+4,y+3.1),b=1)
   tr(hot,1.05,(x+1.4,y-3.65),(x+4,y-3.65),b=1)
   tr(hot,1.0,(x+1.04,y),(x+4,y),b=1)
   two('R','10m 1% 0.5W',hot,src,x+4,y+5.25,-90,1,'1206',mpn='WSL1206R0100FEA')
   tr(src,1.55,(x+4,y+6.7),(x+4,44),(x+1,47),(x+1,55.1),b=1)
 tr(M,1,(x-1.04,y),(x-3.6,y),b=1)
 tr(M,1.45,(x-3.6,y),(x-3.6,y-3.65),(x-1.6,y-3.65),b=1)
 cap(bias,x+2.15,y-5.25,0,0,'10u 10V','0603')
 res('49k9',p+'_FS',G,x-4.18,y+1.86,180)
 res('100k',en,G,x-4.25,y-1.2,180)
 res('27k4',p+'_COMP',p+'_RC',x+4.1,y+.3)
 cap(p+'_COMP',x+4.1,y-.72,v='100p C0G',lid='C1546')
 cap(p+'_RC',x+5.9,y+.3,v='4n7')
 res('10k',fb,V,x+5.2,y+1.5)
 # Source protection, common source FETs, current measurement 
 pg(5+t)
 u='U'+str(15+t);X=x-(3.7 if not t else -4.6);Y=60.4 if not t else 52.75
 put(u,'TCPP02-M18','QFN18_TCPP',row(5,1.58,.5,.55,.28,(2.18,2.18),4,1.58),
 [p+'_ARM',p+'_CC1',B,p+'_CC2',p+'_IA',gate,mid,vbus,oc,G,p+'CC2',p+'_CB',p+'CC1',G,G if not t else V,'SDA','SCL',p+'_FLG',G],X,Y,180,1,
 'EN CC1 VCONN CC2 IANA GATE SRC VBUSc ISENSE GND CC2c CBIAS CC1c GND ADDR SDA SCL FLGn EP','C3662929',(3.5,3.5))
 array(G,X,Y,2,2,.95)
 q='Q'+str(2+3*t);w='Q'+str(3+3*t)
 mos(q,[gate,mid,src],x+1,56.25,90,1)
 mos(w,[gate,mid,oc],x+1,59.95,-90,1)
 two('R','10m 1% 0.5W',oc,vbus,x+1,64.15,-90,1,'1206',mpn='WSL1206R0100FEA')
 tr(oc,1,(x+1,60.95),(x+1,62.7),b=1)
 tr(mid,.86,q+'.2',(x+1,58.1),w+'.2',b=1)
 array(vbus,x-1.2,66.5,2,2,.64)
 tr(vbus,1.2,(x-1.2,66.5),(x+1,65.6),b=3)
 cap(B,X+2.79,Y+.5,90,1,'1u 10V')
 cap(B,X+2.1,Y+3.3,0,1,'10u 10V','0603')
 hf(p+'_CB',X-2.85 if not t else X-.8,Y if not t else Y+3.45,180,1)
 res('10k',p+'_FLG',V,X,Y-3,0,1)
 res('100k',p+'_ARM',G,X+1,Y-4,0,1)
 for j in range(2):cap(p+'CC'+str(j+1),(X-.9+j*1.8 if not t else 87.75+j*1.25),64.85 if t else 65.45,-90,1,'330p 50V')
 cap(vbus,x-1.2,68,-90,0,'10u 50V','1210',lid='C18739')
 tv(vbus,x+1.45,72,0,0,True)
 res('100k',vbus,p+'_VM',x+3.3,66,0,1)
 res('15k',p+'_VM',G,x+3.3,67,0,1)
 cap(p+'_VM',x+3.3,68,0,1,'1n')
 # external pulse-assisted discharge
 mos('Q'+str(4+3*t),[p+'_DUMP',G,p+'_BLEED'],x+3,72,0,1)
 res('100k',p+'_DUMP',G,x+2,74.15,0,1)
 two('R','1k 1W',vbus,p+'_BLEED',x+6.7,67,-90,1,'2512',mpn='CRCW25121K00FKEG')
pg(10)
put('U17','STM32G0B1CBT6','LQFP48',row(12,4.15,.5,1.45,.3,None,12,4.15),
 'HUB_RSTn PC_INTn - V3V3 V3V3 V3V3 GND - - NRST C1_VM C1_IA C2_VM C2_IA LED_A1 LED_A2 LED_PC LED_FAULT - LED_PD1 LED_C2 HUB_SCL HUB_SDA LED_PD2 C1_REQ C1_SEL C1_CC2 C1_CC1 LED_C1 C1_EN C1_ARM - C1_DUMP C1_FLG SWDIO SWCLK C1_INTn C2_CC1 - C2_CC2 - C2_SEL C2_EN C2_ARM SCL SDA C2_DUMP C2_FLG',50.6,55,0,0,
 'PC13 PC14 PC15 VBAT VREF+ VDD_A VSS_A PF0 PF1 NRST PA0 PA1 PA2 PA3 PA4 PA5 PA6 PA7 PB0 PB1 PB2 PB10 PB11 PB12 PB13 PB14 PB15_CC2 PA8_CC1 PA9 PC6 PC7 PA10 PA11 PA12 PA13 PA14 PA15 PD0_CC1 PD1 PD2_CC2 PD3 PB3 PB4 PB5 PB6 PB7 PB8 PB9','C2847904',(7,7))
# allocate spare oscillators as GPIO, using HSI16 as UCPD reference
for n,num in [('C2_REQ',8),('C2_INTn',9)]:
 p=pa['U17.'+str(num)];p['n']=n;npads[n].append(p)
cap(V,44.56,54.76,180);cap(V,44.56,53.8,180);cap(V,44,52.6,180,0,'10u 10V','0603')
cap('NRST',44.6,56.8,180)
res('10k','NRST',V,44.6,57.8,180)
for i,n in enumerate(['SCL','SDA']):res('2k2',n,V,48+i,48.7,90)
put('J8','SWD 1x05','HDR5_2.54',[(0,2.54*(j-2),1.65,1.65,str(j+1),[1,1],'circle' if j else 'rect') for j in range(5)],'V3V3 SWDIO GND SWCLK NRST',50.75,68,0,0,'VTREF IO GND CLK nRST',body=(2.54,12.7),mpn='Samtec TSW-105-07-G-S')
leds=[('PWR',V,62.4,5),('FAULT','LED_FAULT',62.4,8),('USB','LED_PC',39,6),('A1','LED_A1',8.35,70),('A2','LED_A2',29.35,70),('C1','LED_C1',53.9,74),('PD1','LED_PD1',68.1,76.8),('C2','LED_C2',76.8,74),('PD2','LED_PD2',91.25,76.8)]
for j,(label,n,x,y) in enumerate(leds):
 k='LIGHT_'+label
 v,c=('Red','C2286') if j==1 else (('Blue','C72041') if label.startswith('PD') else ('White','C2290'))
 if not j:
  two('D','LED '+v,G,k,x,y,90,0,'0603L',c,note=label)
  res('680R',V,k,x-1.65,y,90)
 else:
  two('D','LED '+v,n,k,x,y,90,0,'0603L',c,note=label)
  res('680R' if j!=1 else '1k',V,k,x+(-1.65 if j==1 else 0),y+(0 if j==1 else -2.23),90 if j==1 else 0)
# return via fences alongside the lane changes
for x,y in [(46.8,12.9),(49.8,15),(51.3,13.25),(50.62,17.65),(46.6,28.1),(46.6,28.77),(47,4.9),(49,4.9)]+[(z+s,yy)for z in [61,84] for s,yy in [(-2.4,74.98),(2.4,74.98),(-2.73,64.22),(2.73,64.22)]]:via(G,x,y,.4)
# USB 2.0 tightly paired trunks
def usb(n,ps,flip,b=1):return segpair(n+'D',ps,flip,b)
usb('A1',[(43.15,33.4),(41,33.4),(17,57.4),(17,63.95)],True)
usb('A2',[(46.4,38.35),(46.4,41),(38,49.4),(38,62.85)],True)
usb('SD',[(43.27,30.6),(41.1,30.6),(38.62,33.08)],True)
usb('LINK',[(49.2,38.45),(49.2,39.6),(53.5,43.9),(53.5,44.8)],True)
usb('C1',[(58.4,52.8),(58.4,62.15),(59.1,62.85),(59.55,62.85)],True)
usb('C1',[(61,66.95),(61,69.8)],False)
usb('PC',[(50.25,18.65),(50.25,27.8)],False,0)
usb('C2',[(61.2,51.97),(62.6,53.37),(68,53.37)],True)
usb('C2',[(74.35,53),(80.3,53),(81.5,54.2),(81.5,61.72),(82.55,62.77)],True)
usb('C2',[(84,66.95),(84,69.8)],False)
for i,x in enumerate([61,84]):
 for s in [-1,1]:
  n='C%dVB'%(i+1)
  tr(n,.29,(x+1.5*s,72.59),(x+1.5*s,73.06),(x+1.25*s,73.31),(x+1.25*s,73.90))
 tr(n,1.2,(x-1.25,76.13),(x+1.25,76.13))
 tr(n,.32,(x-1.25,76.13),(x-1.25,73.90))
 tr(n,.32,(x+1.25,76.13),(x+1.25,73.90))
 # inner distribution from shunt
 X=72+i*19
 array(n,X,65.62,2,2,.65)
 array(n,x,76.14,3,1,.65)
 tr(n,1.50,(X,65.62),(X,73.9),(X-2.2,76.1),(x,76.1),b=3)
# reinforce main switch nodes at the inductor terminals
for i,x in enumerate([71,90]):
 for s in [-1,1]:
  n='C'+str(i+1)+('_SW1' if s<0 else '_SW2')
  zn(n,0,4,(x+s*.376,33.5),(x+s*.69,33.5),(x+s*2.19,35),(x+s*3.28,35.6),(x+s*3.28,38),(x+s*1.49,38),(x+s*1.49,35.5),(x+s*.376,34.387))
# supply planes
for i in [2,3]:box(G,i,1,.25,.25,99.75,79.75)
# 1.2 V core plane from the dedicated converter, 5 V branch to the CDPs
zn(K,3,4,(38,11),(44,11),(44,28.9),(45.7,30.6),(51.5,30.6),(51.5,34.2),(60.5,43.2),(64,43.2),(64,50.5),(56,50.5),(56,44.5),(47.4,35.9),(43,35.9),(38,30.9))
# plated shunt-to-port and load switch fanouts
tr('A1VB',.3,(23.6,53.5),(22.88,53.5),b=1)
tr('A2VB',.3,(23.6,54),(22.88,54.04),b=1)
via('A1VB',22.88,53.5,.4);via('A2VB',22.88,54.04,.4)
tr('A1VB',1,(22.43,53.26),(14.4,53.26),(12.06,55.6),(12.06,62.1),b=3)
tr('A1VB',.39,(22.88,53.5),(22.43,53.26),b=3)
tr('A2VB',.39,(22.88,54.04),(23.55,55.8),b=3)
tr('A2VB',.96,(23.55,55.8),(30.8,55.8),(33.12,58.12),(33.12,62.1),b=3)
for i in [0,1]:
 x=12.06+21*i;n='A'+str(1+i)+'VB'
 array(n,x,62.1,2,2,.65)
 tr(n,.91,(x,62.1),(x-.27,66.2),(x-.27,68.6),(x+.7,69.5),(x+1.44,69.5),b=1)
# stitching at local bypass banks
for x,y in [(48,33),(60,47)]:
 via(G,x+1.93,y+2.62,.38,.18)
 via(G,x-1.03,y-3.855,.35,.15)
 tr(G,.2,(x-1.03,y-3.855),(x-1,y-3.38))
 tr(V,.22,(x-2.2,y+2.88),(x-1.25,y+2.88),b=1)
 tr(G,.2,(x-1.25,y+1.93),(x-1.65,y+1.65),b=1)
for x in [71,90]:
 tr(M,.81,(x-1.04,31.32),(x-1.04,32.68),b=1)
 tr('C1_RAW' if x==71 else 'C2_RAW',.81,(x+1.04,31.32),(x+1.04,32.68),b=1)

exec(open('work/catalog.py').read())
exec(open('work/pads.py').read())
