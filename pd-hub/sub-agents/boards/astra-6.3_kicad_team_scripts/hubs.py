"""Root hub, secondary CDP hub and integrated SD bridge."""
from design import *

G, V, K = 'GND','+3V3','+1V2'
hub_doc='https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB5744-Data-Sheet-DS00001855.pdf'
gl_doc='https://datasheet.lcsc.com/datasheet/pdf/5c4f88684f5251afc47f0c71b7afbb47.pdf'
# DS00001855M fig 11-3. EP with via matrix in board routing.
hub_fp=custom('Microchip_2G_VQFN56_7x7_P0.40_EP4.6',[
    *[(1+i,-3.40,-2.60+.40*i,.70,.20) for i in range(14)],
    *[(15+i,-2.60+.40*i,3.40,.20,.70) for i in range(14)],
    *[(29+i,3.40,2.60-.40*i,.70,.20) for i in range(14)],
    *[(43+i,2.60-.40*i,-3.40,.20,.70) for i in range(14)],
    (57,0,0,4.60,4.60)],(-3.5,-3.5,3.5,3.5))
hub_labels = """
 DP1 DM1 TX1+ TX1- VDD12 RX1+ RX1- DP2 DM2 TX2+ TX2- VDD12 RX2+ RX2-
 VDD12 VDD33 DP3 DM3 TX3+ TX3- VDD12 RX3+ RX3- DP4 DM4 TX4+ TX4- VDD12
 RX4+ RX4- VDD33 PRT_CTL4 VDD12 PRT_CTL3 PRT_CTL2 PRT_CTL1 VBUS_DET SMCLK SMDAT CFG_BC_EN CFG_NON_REM RESET_N
 VDD12 VDD33 UP_DP UP_DM UP_TX+ UP_TX- VDD12 UP_RX+ UP_RX- ATEST XTALO XTALI VDD33 RBIAS VSS_EP
""".split()
catalog={
 '100n':('CL05B104KO5NNNC','C1525'), '1u':('CL05A105KA5NQNC','C52923'),
 '10u':('CL10A106KP8NNNC','C19702'), '18p':('CL05C180JB5NNNC','C307443'),
 '12k':('0402WGF1202TCE','C25752'), '10k':('0402WGF1002TCE','C25744'),
 '200k':('0402WGF2003TCE','C25764'), '680R':('0402WGF6800TCE','C25130'),
 '47k':('0402WGF4702TCE','C25792'), '22R':('0402WGF220JTCE','C25092')}
def rc(ref,val,x,y,a,b=G,r=0,side='F',desc=''):
    m,l=catalog[val]
    passive(ref,val,'0603' if val=='10u' else '0402',x,y,a,b,r,side,mpn=m,lcsc=l,desc=desc)

def xtal(i,x,y,xi,xo,r,loads):
    part(f'Y{i}','25 MHz','Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',x,y,[xi,G,xo,G],rot=r,
         mpn='X322525MOB4SI',lcsc='C9006',desc='25 MHz, 12 pF load crystal',names=['X1','CASE','X2','CASE'])
    for j,(X,Y,R) in enumerate(loads):
        rc(f'C{i+20+j}','18p',X,Y,(xi,xo)[j],r=R,desc='Crystal load C0G')

def ac(i,x,y,r,n,bus):
    rc(f'C{i}','100n',x,y,bus+'_AC_'+n,bus+'_'+n,r,desc='SuperSpeed TX series coupling')

def controller(i,x,y,r):
    root=i==200
    h='RH' if root else 'DH'
    def pos(a,b):
        return (x+a,y+b) if root else (x+b,y-a)
    def cmp(ref,val,a,b,n,t=G,rot=0,side='F',d=''):
        rc(ref,val,*pos(a,b),n,t,(rot+r)%360,side,d)
    def downstream(p):
        if not p:
            return [V,V,None,None,K,None,None] # DS00001855M §3.4.2
        return [p+'_DP',p+'_DM',p+'_TX_AC_P',p+'_TX_AC_N',K,p+'_RX_P',p+'_RX_N']
    p1,p2,p3,p4=(None,'C1','CAS','SDU') if root else ('A1','A2','C2',None)
    up='H' if root else 'CAS'
    utx='H_TX' if root else 'CAS_RX'
    urx='H_RX' if root else 'CAS_TX'
    pins=[*downstream(p1),*downstream(p2),K,V,*downstream(p3),*downstream(p4),
          V,'SD_CTL' if root else None,K,'CAS_DET' if root else None,None if root else 'A2_CTL',
          None if root else 'A1_CTL','HOST_DET' if root else 'CAS_DET',
          None if root else 'HUB_SCL',None if root else 'HUB_SDA',h+'_BC',h+'_REM',h+'_RSTn',
          K,V,up+'_DP',up+'_DM',utx+'_AC_P',utx+'_AC_N',K,urx+'_P',urx+'_N',G,h+'_XO',h+'_XI',V,h+'_BIAS',G]
    assert len(pins)==len(hub_labels)==57
    part(f'U{i}','USB5744-I/2G',hub_fp,x,y,pins,r,mpn='USB5744-I/2G',lcsc='C633621',url=hub_doc,
         desc='First tier USB 3 hub' if root else 'Second tier USB 3 hub, BC1.2 CDP on 1 and 2',names=hub_labels)
    for j,(n,s) in enumerate([('P',-.48),('N',.48)]):
        ac(i+j,*pos(.8-s,-5.6),90+r,n,utx)
        for k,port in enumerate((p1,p2,p3,p4)):
            if not port: continue
            a,b,phi=(-5.6,-1.6+2.8*k+s,180) if k<2 else (-.8+(k-2)*2.8+s,5.6,270)
            ac(i+2*(k+1)+j,*pos(a,b),(phi+r)%360,n,port+'_TX')
    # One local bypass per supply pin. Back side keeps data lanes clear.
    for j,(p,a,b,rail,rot) in enumerate([
        (5,-4.25,-1,K,180),(12,-4.25,1.8,K,180),(15,-2.8,4.4,K,270),
        (16,-1.6,4.4,V,270),(21,-.2,4.4,K,270),(28,2.6,4.4,K,270),
        (31,4.3,2,V,0),(33,4.3,.8,K,0),(43,2.8,-4.4,K,90),
        (44,1.6,-4.4,V,90),(49,.2,-4.4,K,90),(55,-2.2,-4.4,V,90),
        (0,-5.5,-3.8,K,180),(0,5.5,-3.8,V,0)]):
        cmp(f'C{i+25+j}','100n' if p else '10u',a,b,rail,rot=rot,side='B',d=f'Pin {p} bypass' if p else 'Local reservoir')
    # XTALI and XTALO leave together through the north west corner.
    xtal(i,*pos(-3.75,-6.15),h+'_XI',h+'_XO',r,[(*pos(-4.85,-3.98),180+r),(*pos(-2.6,-8.5),r)])
    cmp(f'R{i}','12k',-3.1,-5.9,h+'_BIAS',rot=90,side='B',d='USB PHY reference, 1%')
    for j,(sig,res,b,t) in enumerate([
          (h+'_RSTn','10k',-3.0,V),(h+'_REM','200k',-1.85,G),(h+'_BC','200k' if root else '10k',-.70,G)]):
        cmp(f'R{i+1+j}',res,5.65,b,sig,t,d='Reset pull-up' if not j else 'Hub configuration strap')
    cmp(f'C{i+22}','100n',5.65,-4.15,h+'_RSTn',d='Reset delay')
    if not root:
        for j,n in enumerate(['HUB_SDA','HUB_SCL']):
            cmp(f'R{i+4+j}','10k',7.8,-1.85+1.15*j,n,V,d='SMBus boot and runtime pull-up')

controller(200,40,31,0)
controller(250,58,48,90)

reader_pins=['SDU_RX_AC_N','SDU_RX_AC_P','SD_1V2','SDU_TX_N','SDU_TX_P','SD_XI','SD_XO','SD_3V3',
             'SD_RTERM','SD_MISO',None,None,None,None,'SD_5V','SD_3V3','SD_1V2','SD_D1','SD_D0','SD_CK_SRC',
             'SD_CMD','SD_D3','SD_D2','SD_VUHS','SD_3V3','SD_VCC',G,'SD_WP','SD_CDn','SD_3V3','SDU_DM','SDU_DP',G]
reader_names="""
 TXN TXP AVDD12 RXN RXP X1 X2 AVDD33 RTERM SPI_MISO SPI_MOSI SPI_CK SPI_CS LED VBUS DVDD33
 DVDD12 SD_D1 SD_D0 SD_CK SD_CM SD_D3 SD_D2 VUHSI DVDD33 SD_VCC GND SD_WP SD_CDZ AVDD33 DM DP EP
""".split()
part('U300','GL3224-OIY04','Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.1x3.1mm',67,23,reader_pins,
     names=reader_names,mpn='GL3224-OIY04',lcsc='C157357',url=gl_doc,desc='USB 3 to SD UHS-I reader, 32-pin variant')
# Root downstream port 4 control gates the reader, including its internal LDOs.
part('U301','TPS2051C','Package_TO_SOT_SMD:SOT-23-5',67.8,30.4,['SD_5V',G,'SD_CTL','SD_CTL','+5V'],rot=0,
     names=['OUT','GND','FLTn','EN','IN'],mpn='TPS2051CDBVR',lcsc='C129581',
     url='https://www.ti.com/lit/ds/symlink/tps2051c.pdf',desc='Current-limited SD reader supply, active high')
ac(300,62.4,21,180,'N','SDU_RX')
ac(301,62.4,22,180,'P','SDU_RX')
xtal(300,61.4,26.5,'SD_XI','SD_XO',270,[(60.55,24,0),(63.5,27.6,270)])
rc('R300','680R',65.15,27.5,'SD_RTERM',r=270,desc='USB reference, 1%')
rc('R301','47k',66.45,27.5,'SD_MISO',r=270,desc='No external SPI flash')
rc('R302','22R',71.25,23.25,'SD_CK_SRC','SD_CLK',desc='Clock series damping')
for j,(a,b,rail,rot,val) in enumerate([
    (63.3,22.25,'SD_1V2',180,'100n'), (63.3,24.75,'SD_3V3',180,'100n'), (66.25,19.4,'SD_3V3',90,'100n'),
    (68.75,19.4,'SD_3V3',90,'1u'),(68.7,26.7,'SD_3V3',270,'10u'),(70.8,24.75,'SD_1V2',0,'1u'),
    (70.8,21.25,'SD_VUHS',0,'1u'),(68.25,27.0,'SD_5V',270,'1u'),(69.4,28.4,'+5V',0,'1u'),
    (67.15,19.4,'SD_VCC',90,'1u'),(78,22.82,'SD_VCC',0,'10u'),(66.7,26.8,'SD_5V',270,'10u')]):
    rc(f'C{302+j}',val,a,b,rail,r=rot,side='F' if j in (7,8) else 'B',desc='Bridge and slot bypass')
# Pull-ups track the SD IO supply through the UHS voltage transition.
for j,(sig,y) in enumerate([('D2',12.82),('D3',15.32),('CMD',17.82),('D0',30.25),('D1',31.95)]):
    rc(f'R{310+j}','47k',72.6,y,'SD_'+sig,'SD_VUHS',180,'B',desc='SD I/O bias')
part('J300','SD card','Connector_Card:SD_Kyocera_145638009211859+',88.2,22.2,
     {1:'SD_D3',2:'SD_CMD',3:G,4:'SD_VCC',5:'SD_CLK',6:G,7:'SD_D0',8:'SD_D1',9:'SD_D2',10:'SD_CDn',11:'SD_WP','SH':G},
     rot=90,names={1:'DAT3',2:'CMD',3:'VSS1',4:'VDD',5:'CLK',6:'VSS2',7:'DAT0',8:'DAT1',9:'DAT2',10:'CD',11:'WP','SH':'SHIELD'},
     mpn='145638009211859+',lcsc='C5872100',desc='Full-size SD push-pull socket, normal orientation',
     url='https://ele.kyocera.com/en/product/connector/memory_card_connectors/5638/')
for j,(sig,y) in enumerate([('D2',12.82),('D3',15.32),('CMD',17.82),('CDn',19.52),('VCC',22.82),('CLK',25.32),('D0',30.25),('D1',31.95),('WP',35.44)]):
    part(f'D{300+j}','ESD 5V','Capacitor_SMD:C_0402_1005Metric',73.35,y,['SD_'+sig,G],rot=180,
         mpn='PESD0402-05-GK',lcsc='C53283250',desc='Bidirectional SD contact ESD, 0.05 pF',names=['IO','GND'])
