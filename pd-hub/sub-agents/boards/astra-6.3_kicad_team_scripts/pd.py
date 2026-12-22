"""Two independently programmable UCPD source channels."""
from design import *

# SLVSGA9A RYQ0021A land pattern, five full-length exposed current bars
ryq=custom('TI_RYQ0021A',[
    *[(1+j,-2.40,-.75+.50*j,.60,.25) for j in range(4)],
    (5,-2.04,1.375,.25,.65),(6,-1.54,1.4,.25,.6),
    *[(7+j,x,0,.33 if j==2 else .25,3.4) for j,x in enumerate((-1.04,-.54,0,.54,1.04))],
    (12,1.54,1.4,.25,.6),(13,2.04,1.375,.25,.65),
    *[(14+j,2.40,.75-.50*j,.60,.25) for j in range(4)],
    (18,2.04,-1.375,.25,.65),(19,1.54,-1.4,.25,.60),
    (20,-1.54,-1.4,.25,.60),(21,-2.04,-1.375,.25,.65)], (-2.5,-1.5,2.5,1.5))
# DS13787 fig 12, thermal pad no.19
qfn18=custom('ST_TCPP02_QFN18L',[
    *[(1+j,-1.55,-1+.5*j,.5,.3) for j in range(5)],
    *[(6+j,-.75+.5*j,1.55,.3,.5) for j in range(4)],
    *[(10+j,1.55,1-.5*j,.5,.3) for j in range(5)],
    *[(15+j,.75-.5*j,-1.55,.3,.5) for j in range(4)],
    (19,0,0,2.2,2.2)],(-1.75,-1.75,1.75,1.75))
hcm=custom('Eaton_HCM0703',[(1,-2.55,0,2.30,3.30),(2,2.55,0,2.30,3.30)],(-3.55,-3.4,3.55,3.4))
tvs=custom('ST_QFN2L_1.6x1.0',[(1,-.625,0,.55,.80),(2,.625,0,.55,.80)],(-.8,-.5,.8,.5))
# preferred ordering codes
r10=('0402WGF1002TCE','C25744')
shunt=('HoYH1206-1W-10mR-1%','C601085')
hf=('CL05B104KB54PNC','C307331')
bulk=('CL31B106KBHNNNE','C89632')
cout=('TCC1210X5R226K350MT','C50767278')
for port,dx in ((1,0.),(2,74.1)):
    n=600+(port-1)*100
    p='C'+str(port)+'_'
    g='GND'
    en,flt=p+'EN',p+'FLTn'
    raw,pre,src,out,vbus=[p+a for a in ('RAW','PRE','SRC','OUT','VBUS')]
    gate=p+'GATE'
    sw1,sw2,boot1,boot2=p+'SW1',p+'SW2',p+'BST1',p+'BST2'
    def ps(ref,value,size,x,y,a,b,mpn,rot=0,desc='',side='F'):
        passive(ref[0]+str(n+int(ref[1:])),value,size,x+dx,y,a,b,rot,side,mpn[0],mpn[1],desc)
    part('U'+str(n),'TPS55289',ryq,8+dx,47.5,[
        en,'+3V3' if port==1 else g,'PD_SCL','PD_SDA',g,p+'FSW','VIN',sw1,g,sw2,raw,raw,pre,
        flt,p+'COMP',None,g,'+5V',boot2,boot1,g],
        names='EN/UVLO MODE SCL SDA DITH/SYNC FSW VIN SW1 PGND SW2 VOUT ISP ISN FB/INT COMP CDC AGND VCC BOOT2 BOOT1 EXTVCC'.split(),
        mpn='TPS55289RYQR',lcsc='C5942077',desc='I2C buck-boost, 400 kHz, internal FB, 0x'+('74' if port==1 else '75'),
        url='https://www.ti.com/lit/ds/symlink/tps55289.pdf')
    part('L'+str(n),'4.7uH',hcm,8+dx,40.9,[sw1,sw2],mpn='HCM0703-4R7-R',lcsc='C427309',
        desc='Eaton molded, Irms 5.5A, Isat 10A',names=['1','2'])
    ps('C0','100n 50V','0402',6.96,45.10,boot1,sw1,hf)
    ps('C1','100n 50V','0402',9.04,45.10,sw2,boot2,hf)
    ps('C2','100n 50V','0402',6.99,49.92,'VIN',g,hf)
    ps('C3','100n 50V','0402',9.01,49.92,g,raw,hf)
    ps('C4','10u 16V','0805',12.35,44.95,'+5V',g,('CL21Y106KOQ4PNE','C472845'))
    for j in range(3):
        ps('C'+str(j+5),'10u 50V','1206',5.45,51.85+2.50*j,'VIN',g,bulk)
        ps('C'+str(j+8),'22u 35V','1210',10.55,52.15+3.35*j,g,raw,cout)
    ps('C11','22u 35V','1210',5.45,60.1,g,raw,cout)
    ps('R0','49.9k 1%','0402',4.75,49.8,g,p+'FSW',('0402WGF4992TCE','C25897'))
    ps('R1','8.2k 1%','0402',12.18,47.60,p+'COMP',p+'RC',('0402WGF8201TCE','C25924'))
    ps('C12','33n 50V','0402',14.21,47.6,p+'RC',g,('CC0402KRX7R9BB333','C106862'))
    ps('C13','33p 50V','0402',12.18,46.55,p+'COMP',g,('CL05C330JB51PNC','C307343'))
    ps('R2','10m 1W','1206',14.95,49.58,raw,pre,shunt,desc='TPS55289 output current')
    ps('R3','10k 1%','0402',4.1,46.45,g,en,r10,desc='Shutdown during MCU reset')
    part('Q'+str(n),'AO4884', 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',21.15+dx,50.9,
         [src,gate,src,gate,pre,pre,out,out],rot=180,names='S1 G1 S2 G2 D2 D2 D1 D1'.split(),
         mpn='AO4884',lcsc='C49022727',desc='JSMSEMI dual N 40V, anti-series, common sources',
         url='https://jlcpcb.com/partdetail/JSMSEMI-AO4884/C49022727')
    ps('R4','10m 1W','1206',15.4,55.5,out,vbus,shunt,rot=270,desc='TCPP02 VBUS monitor + 4.2A nominal trip')
    part('U'+str(n+1),'TCPP02-M18',qfn18,19.55+dx,57.85,[
        en,p+'UCC1','+5V',p+'UCC2',p+'ISENSE',gate,src,vbus,out,g,p+'CC2',p+'BIAS',
        p+'CC1',g,g if port==1 else '+3V3','PD_SDA','PD_SCL',flt,g],rot=270,
        names='EN CC1 VCC_VCONN CC2 IANA GATE SRC VBUSc ISENSE GND CC2c CBIAS CC1c GND I2C_ADD SDA SCL FLGn EP'.split(),
        mpn='TCPP02-M18',lcsc='C3662929',desc='CC OVP, VCONN, VBUS gate drive, OCP, discharge, 0x'+('34' if port==1 else '35'),
        url='https://www.st.com/resource/en/datasheet/tcpp02-m18.pdf')
    ps('R5','10k 1%','0402',23.0,56.7,flt,'+3V3',r10,desc='Shared open-drain fault')
    ps('R6','75k 1%','0402',14.65,59.40,vbus,p+'VSENSE',('0402WGF7502TCE','C25798'))
    ps('R7','10k 1%','0402',14.65,60.6,g,p+'VSENSE',r10)
    ps('C14','100n 50V','0603',19.55,60.67,p+'BIAS',g,('CL10B104KB8WPNC','C307348'),desc='CC transient reservoir')
    ps('C15','100n 50V','0402',19.55,55.02,'+5V',g,hf)
    for j in range(2):
        ps('C'+str(16+j),'330p 50V','0402',17.27+4.56*(1-j),60.65,p+'CC'+str(j+1),g,('CL05C331JB5NNNC','C13533'),rot=270)
    x=7.0 if port==1 else 93.0
    part('D'+str(n),'ESDA25P35-1U1M',tvs,x,69.4,[vbus,g],rot=180 if port==1 else 0,
         mpn='ESDA25P35-1U1M',lcsc='C1974707',names=['K','A'],desc='Connector VBUS ESD',
         url='https://www.st.com/resource/en/datasheet/esda25p35-1u1m.pdf')
    ps('C18','2.2u 50V','0805',x-dx,67.50,vbus,g,('CL21B225KBYNNNE','C2762602'),rot=180 if port==1 else 0)
