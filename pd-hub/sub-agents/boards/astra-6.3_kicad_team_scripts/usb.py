"""Five external links. AC coupling is at the hub transmitters on Hub sheet."""
from design import *
G='GND'
V='+3V3'
TI='https://www.ti.com/lit/ds/symlink/'
def r(ref,value,x,y,a,b,rot,desc,side='F'):
    code,lcsc={'150k':('1503','C25755'),'750k':('7503','C122545'),'49.9k':('4992','C25897'),
               '200k':('2003','C25764'),'100k':('1003','C25741'),'10k':('1002','C25744')}[value]
    passive('R'+str(ref),value,'0402',x,y,a,b,rot,side,mpn='0402WGF'+code+'TCE',lcsc=lcsc,desc=desc+', 1%')
def cap(ref,x,y,net,rot,side='F'):
    passive('C'+str(ref),'100n 16V','0402',x,y,net,G,rot,side,mpn='CL05B104KO5NNNC',lcsc='C1525',desc='USB bypass, X7R')
def mux_fp(rnh=False):
    # TI RNH0030A or RKS0020A. Corner toes on RNH retain outer edge, shorten heel to allow corner gap.
    pads=[]
    for i in range(10 if rnh else 8):
        w,t,dx=(.5,.2,1.2) if rnh else (.6,.25,1.15)
        if rnh and i in (0,9): w,dx=.43,1.235
        y=(-1.8+.4*i) if rnh else (-1.75+.5*i)
        pads+=[((1 if rnh else 2)+i,-dx,y,w,t,0,'roundrect'),((25 if rnh else 19)-i,dx,y,w,t,0,'roundrect')]
    if rnh:
        for i in range(5):
            h,y=(.43,2.235) if i in (0,4) else (.5,2.2)
            pads += [(11+i,-.8+.4*i,y,.2,h,0,'roundrect'),(30-i,-.8+.4*i,-y,.2,h,0,'roundrect')]
        pads += [(31,0,0,1.2,3.2)]
    else:
        pads += [(n,x,y,.25,.6,0,'roundrect') for n,x,y in [(1,-.25,-2.15),(20,.25,-2.15),(10,-.25,2.15),(11,.25,2.15)]]
        pads += [(21,0,0,1,3)]
    return custom('TI_RNH0030A' if rnh else 'TI_RKS0020A',sorted(pads),(-1.25,-2.25,1.25,2.25))
dqa=custom('TI_DQA0010A',[(n,-.4175 if n<6 else .4175,(n-3 if n<6 else 8-n)*.5,.565,.4 if n in (3,8) else .2,0,'roundrect') for n in range(1,11)],(-.5,-1.25,.5,1.25))
def esd(ref,x,y,signals,rot=90,side='F',cc=False):
    # DQA, copper continues across each optional through-route land to the opposite shunt clamp.
    positive_order=(rot==90) != (side=='B')
    a,b,c,d=signals if positive_order else signals[::-1]
    name='TPD4E05U06' if cc else 'TPD4E02B04'
    part('D'+str(ref),name,dqa,x,y,[a,b,G,c,d,d,c,G,b,a],rot,side,
         mpn=name+'DQAR',lcsc='C138714' if cc else 'C106794',
         desc='Host CC and USB2 rail-less ESD' if cc else 'SuperSpeed 0.25pF bidirectional ESD',
         names='IO1 IO2 GND IO3 IO4 NC NC GND NC NC'.split(),url=TI+name.lower()+'.pdf')
def usb2esd(ref,x,y,port,side):
    part('D'+str(ref),'TPD2E2U06','Package_TO_SOT_SMD:SOT-323_SC-70',x,y,[port+'_DM',port+'_DP',G],90,side,
         mpn='TPD2E2U06DCKR',lcsc='C1855726',desc='USB2 D+/D- ESD',names=['IO1','IO2','GND'],url=TI+'tpd2e2u06.pdf')
# Würth WR-COM 632723300011 rev 002.001, drawing page 1, recommended land pattern.
# Distances below are measured inward from the manufacturer's nominal PCB end.
# The finished board ends 1.41 mm further inboard for additional enclosure clearance.
def wr_com():
    pads=[('A'+str(i),.5*i-3.25,-10.58,.30,1.20,0,'roundrect') for i in range(1,13)]
    xvals=[2.8,2.4,1.6,1.2,.8,.4,-.4,-.8,-1.2,-1.6,-2.4,-2.8]
    pads += [('B'+str(i),dx,-9.33 if i in (1,4,6,7,9,12) else -8.63,.70,.70,.35)
             for i,dx in enumerate(xvals,1)]
    pads += [('SH',dx,-9.33,.70,.70,.35) for dx in (-2,2)]
    pads += [('SH',dx,dy,1,1.6,(.6,1.2),'oval') for dx in (-4.27,4.27) for dy in (-8.18,-3.45)]
    pads += [('SH',0,dy,.2,1) for dy in (-6,-2.9)]
    return custom('Wurth_632723300011',[(n,x,y+4.365,*args) for n,x,y,*args in pads],(-4.37,-5.915,4.37,5.915))
def usb_c(ref,port,x):
    host=port=='H'
    bus=port+'_VBUS'
    pins={'SH':G}
    names={'SH':'SHELL'}
    for row in 'AB':
        tx,rx=('TX1','RX2') if row=='A' else ('TX2','RX1')
        for i,key in enumerate(('GND',tx+'_P',tx+'_N','VBUS','CC'+('1' if row=='A' else '2'),
                               'DP','DM','SBU'+('1' if row=='A' else '2'),'VBUS',rx+'_N',rx+'_P','GND'),1):
            pin=row+str(i)
            names[pin]=key
            pins[pin]=G if key==G else None if key.startswith('SBU') else port+'_'+key
    part('J'+str(ref),port+' USB-C',wr_com(),x,2.955 if host else 77.045,pins,180 if host else 0,
         names=names,mpn='632723300011',lcsc='C2830802',desc='24-contact Type C receptacle, hybrid, '+('UFP data only' if host else 'DFP source'),
         url='https://www.mouser.com/datasheet/2/445/632723300011-3088165.pdf')
    for row in 'AB':
        keys=[row+str(n) for n in (2,3,10,11)]
        if host != (row=='B'): keys.reverse()
        side='F' if row=='A' else 'B'
        esd(ref+(row=='B'),x,(11.3 if host else 68.7) if row=='A' else (10.7 if host else 69.3),[pins[k] for k in keys],-90 if host else 90,side)

# Upstream is hard-wired UFP. No switch, 5 V rail, ADC or output GPIO on H_VBUS.
usb_c(400,'H',45)
part('U400','HD3SS3220',mux_fp(True),45,15.7,
     ['H_CC2','H_CC1',G,G,'H_DETECT','H_TX_P','H_TX_N',V,'H_RX_P','H_RX_N',
      'H_DIR',G,G,'H_RX1_P','H_RX1_N','H_TX1_P','H_TX1_N','H_RX2_N','H_RX2_P','H_TX2_N','H_TX2_P',
      None,None,None,None,None,None,G,G,'+5V',G],90,
     mpn='HD3SS3220RNHR',lcsc='C165155',desc='Autonomous UFP Type C orient and SuperSpeed mux',
     names='CC2 CC1 CURRENT_MODE PORT VBUS_DET TXp TXn VCC33 RXp RXn DIR ENn_MUX GND RX1n RX1p TX1n TX1p RX2n RX2p TX2n TX2p ADDR INTn/OUT3 VCONN_FAULTn SDA/OUT1 SCL/OUT2 ID GND ENn_CC VDD5 EP'.split(),
     url=TI+'hd3ss3220.pdf')
r(400,'200k',49,16.5,'H_DIR',V,0,'Orientation pull-up')
r(401,'750k',40,13.3,'H_VBUS','H_MID',-90,'VBUS_DET series A')
r(402,'150k',40,15.4,'H_MID','H_DETECT',-90,'VBUS_DET series B')
cap(400,41.4,15.8,'+5V',-90)
cap(401,46,17.6,V,0,'B')
esd(402,40.7,11.1,['H_CC2','H_DM','H_DP','H_CC1'],-90,'B',True)
part('D403','TPD1E05U06','Diode_SMD:D_SOD-523',45,4.2,['H_VBUS',G],0,'B',
     mpn='TPD1E05U06DYAR',lcsc='C3702980',desc='UFP VBUS ESD',names=['IO','GND'],url=TI+'tpd1e05u06.pdf')
cap(402,45,2.5,'H_VBUS',0,'B')
r(403,'49.9k',48.8,10.8,'H_VBUS','H_DIV',-90,'Host detect top','B')
r(404,'100k',50,10.8,'H_DIV',G,90,'Host detect bottom','B')
part('U401','SN74LVC1G17','Package_TO_SOT_SMD:SOT-353_SC-70-5',49.3,13.9,[None,'H_DIV',G,'HOST_DET',V],0,'B',
     names=['NC','A','GND','Y','VCC'],mpn='SN74LVC1G17DCKR',lcsc='C10425',desc='One-way host sense, Schmitt input with Ioff',url=TI+'sn74lvc1g17.pdf')
cap(403,49.8,16.1,V,180,'B')

# Downstream mux. A0 is the RX channel and A1 is TX. SEL=1 selects C (CC1), SEL=0 selects B (CC2).
for k,x in enumerate([14,86]):
    p='C'+str(1+k)
    b=500+10*k
    usb_c(b,p,x)
    usb2esd(b+2,x,75.5,p,'B')
    nets=['NC','OEn','RX_P','RX_N',G,V,'TX_P','TX_N','SEL','NC',G,
          'TX1_P','TX1_N','RX1_P','RX1_N','TX2_N','TX2_P','RX2_N','RX2_P',G,G]
    part('U'+str(b),'HD3SS3212',mux_fp(),x,64.9,[n if n in (V,G) else None if n=='NC' else p+'_'+n for n in nets],-90,
         names='RSVD1 OEn A0p A0n GND VCC A1p A1n SEL RSVD2 GND C1n C1p C0n C0p B1n B1p B0n B0p GND EP'.split(),
         mpn='HD3SS3212IRKSR',lcsc='C544517',desc=p+' orientation switch, SEL high on CC1',url=TI+'hd3ss3212.pdf')
    cap(b,x,63.5,V,180,'B')
    r(b,'10k',x+3.4,64.1,p+'_OEn',V,-90,'Disable until attached')
    r(b+1,'100k',x-3.4,64.1,p+'_SEL',G,-90,'Default orientation')

# XKB A2 drawing 2025-08-20. Clearance slots under both sets of shield tabs.
pads_a=[(i,a,-6.4,.7,1.6,0,'roundrect') for i,a in enumerate([-3,-1,1,3,4,2,0,-2,-4],1)]
pads_a += [('SH',x,y,1.2,3.1,(.6,2.5),'oval') for x in (-6.4,6.4) for y in (-5.25,.95)]
fpa=custom('XKB_U231_091N_A2',pads_a,(-7.25,-7.1,7.25,7.1))
for k,x in enumerate([39,61]):
    b=520+10*k
    p='A'+str(k+1)
    pins={n:p+'_'+s for n,s in [(1,'VBUS'),(2,'DM'),(3,'DP'),(5,'RX_N'),(6,'RX_P'),(8,'TX_N'),(9,'TX_P')]}
    pins.update({4:G,7:G,'SH':G})
    names=dict(enumerate('VBUS D- D+ GND SSRX- SSRX+ DRAIN SSTX- SSTX+'.split(),1))
    names['SH']='SHELL'
    part('J'+str(b),p+' USB-A',fpa,x,74.9,pins,mpn='U231-091N-4BLRA00-S',lcsc='C2880618',
         names=names,desc='XKB 9-contact Type A 1.5A 30V',url='https://www.lcsc.com/datasheet/C2880618.pdf')
    esd(b,x,65.2,[pins[n] for n in (9,8,6,5)])
    usb2esd(b+1,x+3.8,65.5,p,'F')
