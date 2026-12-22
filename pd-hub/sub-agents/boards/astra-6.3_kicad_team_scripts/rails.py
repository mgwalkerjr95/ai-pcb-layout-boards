"""DC entry, regulated rails and BC1.2 port switches."""
from design import *

def ti(partname):
    return 'https://www.ti.com/lit/ds/symlink/'+partname+'.pdf'
g='GND'
res={
    '360k':'C163471','3k9':'C131467','16k9':'C25858','3k':'C137987',
    '174k':'C138048','10k':'C60490','47k':'C93943','64k9':'C851081',
    '12k':'C215763','1k':'C11702','5k76':'C185405','33k2':'C130276',
    '30k9':'C185428','100R':'C106232','100k':'C60491'
}
def r(n,v,x,y,a,b,rot=0,side='F',desc=''):
    prec=v in ('64k9','12k')
    alt={'64k9':'AT0402BRD0764K9L','12k':'ERA2AEB123X','16k9':'0402WGF1692TCE','1k':'0402WGF1001TCE'}
    mpn=('RT0402BRD07' if prec else 'RC0402FR-07')+v.upper()+'L'
    passive('R'+str(n),v+(' 0.1%' if prec else ' 1%'),'0402',x,y,a,b,rot,side,alt.get(v,mpn),res[v],desc)
caps={
    '1u 100V':('1206','FCC1206B105K101HT','C54619734','X7R'),
    '22n 25V':('0402','CL05B223KA5NNNC','C318578','X7R'),
    '10u 50V':('1206','CL31A106KBHNNNE','C13585','X5R'),
    '100n 50V':('0603','CL10B104KB8NNNC','C1591','X7R'),
    '47u 10V':('1206','CL31A476MPHNNNE','C96123','X5R'),
    '100n 16V':('0402','CL05B104KO5NNNC','C1525','X7R'),
    '33p 50V':('0402','CC0402JRNPO9BN330','C107005','C0G'),
    '22u 25V':('0805','CL21A226MAYNNNE','C602037','X5R'),
    '10u 25V':('0805','CL21A106KAYNNNE','C15850','X5R'),
    '1u 25V':('0402','CL05A105KA5NQNC','C52923','X5R')
}
def c(n,v,x,y,a,b=g,rot=0,side='F'):
    size,mpn,code,die=caps[v]
    passive('C'+str(n),v,size,x,y,a,b,rot,side,mpn,code,die)

# PJ-063BH has the same terminal layout as PJ-063AH. Body face projects 1 mm.
part('J100','PJ-063BH','Connector_BarrelJack:BarrelJack_CUI_PJ-063AH_Horizontal',
     15,11,{1:'DC_RAW',2:g,'MP':g},180,mpn='PJ-063BH',lcsc='C3095900',
     desc='Same Sky 24V 8A, 2.5mm centre positive, 6.5mm opening',
     url='https://www.sameskydevices.com/product/resource/pj-063bh.pdf',
     names={1:'TIP',2:'SLEEVE','MP':'SHIELD'})
part('D100','SMBJ26CA','Diode_SMD:D_SMB',4.55,10.85,['DC_RAW',g],180,
     mpn='SMBJ26CA',lcsc='C5381863',desc='ShunYe 26V bidirectional TVS',names=['A1','A2'])
c(100,'1u 100V',5.60,14.6,'DC_RAW',rot=180)
# TI SLPS549B p.9, common drain contact consolidated in a single land.
q3=custom('TI_CSD19537Q3',[(j+1,-.975+.65*j,1.435,.50,.63) for j in range(4)]+
          [(5,0,-.595,2.45,2.31)],(-1.65,-1.65,1.65,1.65))
part('Q100','CSD19537Q3',q3,15.05,15.05,['DC_RAW']*3+['DC_GATE','DC_IN'],180,
     mpn='CSD19537Q3T',lcsc='C134143',url=ti('csd19537q3'),
     desc='100V blocking NFET. Drain land includes pins 5-8',names='S S S G D'.split())
part('Q101','BSS138','Package_TO_SOT_SMD:SOT-23',10.85,14.95,['DC_DRV','DC_RAW','DC_GATE'],90,
     mpn='BSS138',lcsc='C52895',desc='Fast blocking FET gate pull-down',names='G S D'.split())
part('U100','TPS26630','Package_DFN_QFN:Texas_RGE0024H_VQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm',
     14.45,20.1,['DC_IN','DC_IN','DC_GATE','DC_DRV','DC_RAW','DC_UV','DC_OV',g,
     'DC_DVDT','DC_LIMIT',g,None,None,None,'DC_PGTH','DC_PG','VIN','VIN']+[None]*6+[g],
     -90,mpn='TPS26630RGER',lcsc='C1850276',url=ti('tps2663'),
     desc='Input eFuse, 6A nominal, auto-retry, programmed UVLO/OVP',
     names='IN IN B_GATE DRV IN_SYS UVLO OVP GND dVdT ILIM MODE SHDN IMON FLT PGTH PGOOD OUT OUT NC NC NC NC NC NC EP'.split())
r(100,'360k',9.35,17.75,'DC_RAW','DC_UV',desc='Input qualification')
r(101,'3k9',10.20,19.05,'DC_UV','DC_OV')
r(102,'16k9',7.90,19.05,'DC_OV',g,180)
c(101,'22n 25V',10.2,20.40,'DC_DVDT',rot=180)
r(103,'3k',10.2,21.70,'DC_LIMIT',g,180,desc='6A nominal current limit')
r(104,'174k',13.50,23.54,'VIN','DC_PGTH',180)
r(105,'10k',11.33,23.54,'DC_PGTH',g,180)
r(106,'47k',15.77,23.54,'VIN','DC_PG',180,desc='Start 5V when input ready')
part('D101','SS34','Diode_SMD:D_SMA',19.12,17.53,['VIN',g],90,
     mpn='SS34',lcsc='C8678',desc='Negative spike clamp after eFuse',names=['K','A'])
c(102,'10u 50V',19.52,22.61,'VIN')

# TI SLUSEP7, DRR0012G, p.20 table 9-2. RT left open for 500 kHz.
drr=custom('TI_DRR0012G',[(1+i,-1.39,-1.25+i*.5,.62,.25) for i in range(6)]+
       [(7+i,1.39,1.25-i*.5,.62,.25) for i in range(6)]+[(13,0,0,1.3,2.5)],
       (-1.5,-1.5,1.5,1.5))
part('U101','LMR51450',drr,17.15,28.72,['SW5']*3+['BST5',None,None,'FB5',g,'DC_PG']+['VIN']*3+[g],
     mpn='LMR51450SDRRR',lcsc='C6890985',url=ti('lmr51450'),
     desc='5.127V nominal, 5A buck, 500kHz',
     names='SW SW SW BOOT PG RT FB AGND EN VIN VIN VIN PGND'.split())
part('L101','4.7uH','Inductor_SMD:L_Coilcraft_XAL7030-472',9.30,28.55,['SW5','+5V'],180,
     mpn='XAL7030-472MEC',lcsc='C19191671',desc='Coilcraft 9A shielded',names=['1','2'])
c(103,'100n 16V',14.35,28.70,'BST5','SW5',90)
c(104,'100n 50V',17.56,25.74,'VIN',rot=180)
for j in range(3):
    c(105+j,'10u 50V',20.62+2.50*j,27.25,'VIN',rot=90)
for j in range(4):
    c(108+j,'47u 10V',2.62,24.6+j*2.5,'+5V',rot=180)
r(107,'64k9',17.80,31.28,'+5V','FB5')
r(108,'12k',20.03,31.28,'FB5',g)
c(112,'33p 50V',17.8,32.60,'+5V','FF5')
r(109,'1k',20.03,32.60,'FF5','FB5')

# 3V3 has an RC-delayed start to let the 1V2 core regulator rise first.
for j,(v,top) in enumerate([('12','5k76'),('33','33k2')]):
    out=['+1V2','+3V3'][j]
    y=5.4+12.0*j
    sw='SW'+v
    boot='BST'+v
    fb='FB'+v
    en='+5V' if not j else 'DELAY_3V3'
    part('U'+str(102+j),'TPS563201','Package_TO_SOT_SMD:TSOT-23-6',29.05,y,
         [g,sw,'+5V',fb,en,boot],mpn='TPS563201DDCR',lcsc='C116592',url=ti('tps563201'),
         desc='3A synchronous buck to '+out,names='GND SW VIN VFB EN VBST'.split())
    part('L'+str(102+j),'2.2uH','Inductor_SMD:L_Coilcraft_XAL4020-XXX',24.20,y,[sw,out],180,
         mpn='XAL4020-222MEC',lcsc='C3151182',desc='Coilcraft 5.5A shielded',names=['1','2'])
    c(113+4*j,'100n 16V',29.05,y-2.60,boot,sw,180)
    c(114+4*j,'10u 25V',27.20,y+3.60,'+5V',rot=180)
    for k in range(2):
        c(115+4*j+k,'22u 25V',23.68,y+3.60+k*2.10,out)
    r(110+2*j,top,30.58,y+2.97,out,fb)
    r(111+2*j,'10k',30.58,y+4.29,fb,g,180)
r(114,'100k',28.62,23.51,'+5V','DELAY_3V3')
c(121,'100n 16V',30.85,23.51,'DELAY_3V3')

# Shared active-high switch enable and open-drain active-low fault.
drv=custom('TI_DRV0006A',[(i+1,-.975,-.65+i*.65,.45,.30) for i in range(3)]+
           [(i+4,.975,.65-i*.65,.45,.30) for i in range(3)]+[(7,0,0,1,1.60)],
           (-1.,-1.,1.,1.))
dpy=custom('TI_DPY0002A',[(1,-.35,0,.30,.50),(2,.35,0,.30,.50)],(-.5,-.30,.5,.30))
for j,x in enumerate([39.,61.]):
    prefix='A'+str(j+1)+'_'
    out,ctl,ilim,flt=[prefix+z for z in ('VBUS','CTL','ILIM','FLTn')]
    part('U'+str(104+j),'TPS25221',drv,x,67.9,[out,ilim,flt,ctl,g,'+5V',g],0,'B',
         mpn='TPS25221DRVR',lcsc='C2872281',url=ti('tps25221'),
         desc='USB-A high side switch, 1.79A nominal',names='OUT ILIM FAULT EN GND IN EP'.split())
    r(115+2*j,'30k9',x-2.56,67.57,ilim,g,180,'B')
    r(116+2*j,'100R',x,65.96,ctl,flt,180,'B')
    c(122+3*j,'1u 25V',x+2.34,68.36,'+5V',g,90,'B')
    c(123+3*j,'100n 16V',x-2.56,68.96,out,g,180,'B')
    part('C'+str(124+3*j),'150u 10V','Capacitor_SMD:CP_Elec_6.3x5.7',x,75.4,
         [out,g],0,'B',mpn='VZH151M1ATR-0606',lcsc='C249851',
         desc='Lelon, USB-A bulk, 105C',names=['+','-'])
    part('D'+str(102+j),'TPD1E05U06',dpy,x-3,70.34,[out,g],0,'B',
         mpn='TPD1E05U06DPYR',lcsc='C436349',url=ti('tpd1e05u06'),
         desc='5.5V VBUS ESD clamp',names=['IO','GND'])
