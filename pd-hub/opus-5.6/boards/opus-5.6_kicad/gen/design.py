import sys,os,re,json
sys.path.insert(0,os.path.dirname(__file__))
from schlib import *
PROJ='usb_pd_hub'
R4='Resistor_SMD:R_0402_1005Metric'; C4='Capacitor_SMD:C_0402_1005Metric'; C6='Capacitor_SMD:C_0603_1608Metric'; C12='Capacitor_SMD:C_1206_3216Metric'
# key: (lib, sym, value, footprint, LCSC, MPN, manufacturer, class)
CAT={}; SRC={}   # SRC: where each footprint comes from; the board uses the copy in the project's own library (mkfp.liblocal)
def cat(k,lib,sym,val,fp,lcsc,mpn,mfr,typ=''): SRC[k]=fp; CAT[k]=(lib,sym,val,'hub:'+fp.split(':')[1],lcsc,mpn,mfr,typ)
for k,l,m in(('10k','C25744','0402WGF1002TCE'),('100k','C25741','0402WGF1003TCE'),('1k','C11702','0402WGF1001TCE'),('200k','C25764','0402WGF2003TCE'),('12k','C25752','0402WGF1202TCE'),('680','C25130','0402WGF6800TCE'),('18.7k','C11476','0402WGF1872TCE'),('7.5k','C25918','0402WGF7501TCE'),('15k','C25756','0402WGF1502TCE'),('20k','C25765','0402WGF2002TCE'),('178k','C26995','0402WGF1783TCE'),('4.7k','C25900','0402WGF4701TCE')):
    cat('R'+k,'Device','R',k+' 1%',R4,l,m,'UNI-ROYAL')
for k,l,m,mf in(('22.1k','C163478','RC0402FR-0722K1L','YAGEO'),('49.9k','C137969','RC0402FR-0749K9L','YAGEO'),('64.9k','C416566','ERJ2RKF6492X','PANASONIC'),('13k','C138057','RC0402FR-0713KL','YAGEO'),('909','C103182','RTT029090FTH','RALEC')):
    cat('R'+k,'Device','R',k+' 1%',R4,l,m,mf)
cat('R900k','Device','R','900k 1%','Resistor_SMD:R_0603_1608Metric','C55585693','RI0603L9003FT','Hottech')
cat('R2.2k_1206','Device','R','2.2k 1206','Resistor_SMD:R_1206_3216Metric','C17948','1206W4F2201T5E','UNI-ROYAL')
cat('R10m','Device','R','10m 1W 1%','Resistor_SMD:R_1206_3216Metric','C188070','RLM12FTCMR010','TA-I')
for k,v,fp,l,m,mf in(('100n','100n 16V',C4,'C1525','CL05B104KO5NNNC','Samsung'),('100n50','100n 50V',C4,'C307331','CL05B104KB54PNC','Samsung'),('1u','1u 16V',C4,'C29266','CL05A105KO5NNNC','Samsung'),
  ('4.7u','4.7u 10V',C6,'C1705','CL10A475KP8NNNC','Samsung'),('10u','10u 10V',C6,'C19702','CL10A106KP8NNNC','Samsung'),('22u','22u 6.3V',C6,'C59461','CL10A226MQ8NRNC','Samsung'),
  ('1u50','1u 50V',C6,'C15849','CL10A105KB8NNNC','Samsung'),('10u50','10u 50V X7R',C12,'C5449000','TCC1206X7R106K500HT','CCTC'),('22u25','22u 25V X5R',C12,'C5448922','TCC1206X5R226K250HT','CCTC'),
  ('47u10','47u 10V X5R',C12,'C5448950','TCC1206X5R476M100HT','CCTC'),('33p','33p C0G',C4,'C1562','0402CG330J500NT','FH'),('330p','330p',C4,'C106206','CC0402KRX7R9BB331','YAGEO'),('220p','220p',C4,'C1530','0402B221K500NT','FH'),
  ('2.2n','2.2n',C4,'C106861','CC0402KRX7R9BB222','YAGEO'),('10n','10n 50V',C4,'C15195','CL05B103KB5NNNC','Samsung'),('22n','22n 50V',C4,'C1532','0402B223K500NT','FH')):
    cat('C'+k,'Device','C',v,fp,l,m,mf)
cat('C100u35','Device','C_Polarized','100u 35V poly','Capacitor_SMD:CP_Elec_6.3x7.7','C5199087','PM101M035E077PTR','Capxon')
cat('C150u','Device','C_Polarized','150u 6.3V poly','Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B','C212682','T520B157M006ATE035','KEMET')
cat('L4.7u','Device','L','4.7uH 9.5A','Inductor_SMD:L_Sunlord_MWSA0804S','C17700167','MWSA0804S-4R7MT','Sunlord')
cat('L2.2u','Device','L','2.2uH 2.95A','Inductor_SMD:L_Sunlord_SWPA4030S','C279948','SWPA4030S2R2NT','Sunlord')
cat('F10A','Device','Fuse','10A 125V','Fuse:Fuse_Littelfuse-NANO2-451_453','C178995','0453010.MR','Littelfuse')
cat('TVS24','Device','D_Zener','SMDJ24A','Diode_SMD:D_SMC','C2842376','SMDJ24A','BORN')
cat('TVS6','Device','D_Zener','SMF6.0A','Diode_SMD:D_SOD-123F','C123790','SMF6.0A','MDD')
cat('Z12','Device','D_Zener','BZT52C12','Diode_SMD:D_SOD-123','C173429','BZT52C12','MDD')
cat('QP','hub','AOD4185','AOD4185','Package_TO_SOT_SMD:TO-252-2','C400894','AOD4185','AOS')
cat('QN','hub','BSS138','BSS138','Package_TO_SOT_SMD:SOT-23','C82045','BSS138LT1G','onsemi')
cat('LEDG','Device','LED','green','LED_SMD:LED_0603_1608Metric','C125098','LTST-C191KGKT','Lite-On')
cat('LEDR','Device','LED','red','LED_SMD:LED_0603_1608Metric','C2286','KT-0603R','Hubei KENTO')
cat('LEDY','Device','LED','yellow','LED_SMD:LED_0603_1608Metric','C2287','KT-0603Y','Hubei KENTO')
cat('X25','Device','Crystal_GND24','25MHz 20pF','Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm','C13740','X322525MSB4SI','YXC')
def icat(k,fp,lcsc,mpn,mfr): cat(k,'hub',k,mpn,fp,lcsc,mpn,mfr)
icat('USB5744','hub:Microchip_VQFN-56_7x7mm_P0.4mm_EP4.6','C633621','USB5744-I/2G','Microchip')
icat('GL3224','Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.1x3.1mm','C157357','GL3224-OIY04','Genesys Logic')
icat('STM32G0B1CBT6','Package_QFP:LQFP-48_7x7mm_P0.5mm','C2847904','STM32G0B1CBT6','STMicroelectronics')
icat('TPS55289','hub:TI_RYQ0021A_VQFN-HR-21_3x5mm','C5942077','TPS55289RYQR','Texas Instruments')
icat('HD3SS3212','Package_DFN_QFN:WQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x2.9mm','C544517','HD3SS3212IRKSR','Texas Instruments')
icat('HD3SS3220','Package_DFN_QFN:Texas_RNH0030A_WQFN-30-1EP_2.5x4.5mm_P0.4mm_EP1.2x3.2mm','C2155924','HD3SS3220RNHT','Texas Instruments')
icat('LMR51450','hub:TI_DRR0012_WSON-12_3x3mm_P0.5mm','C6890985','LMR51450SDRRR','Texas Instruments')
icat('TLV62569P','Package_TO_SOT_SMD:SOT-23-6','C398365','TLV62569PDDCR','Texas Instruments')
icat('TPS259470A','hub:TI_RPW0010A_VQFN-HR-10_2x2mm','C3662799','TPS259470ARPWR','Texas Instruments')
icat('TPD6S300A','Package_DFN_QFN:Texas_RUK0020B_WQFN-20-1EP_3x3mm_P0.4mm_EP1.7x1.7mm','C2876380','TPD6S300ARUKR','Texas Instruments')
icat('TPS2553','Package_TO_SOT_SMD:SOT-23-6','C55266','TPS2553DBVR','Texas Instruments')
icat('AP22653A','Package_TO_SOT_SMD:SOT-23-6','C1511768','AP22653AW6-7','Diodes Inc.')
icat('TPD4E05U06','Package_SON:USON-10_2.5x1.0mm_P0.5mm','C138714','TPD4E05U06DQAR','Texas Instruments')
icat('USBLC6','Package_TO_SOT_SMD:SOT-23-6','C7519','USBLC6-2SC6','STMicroelectronics')
icat('TVS2200','Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm','C42400188','ESTVS2200DRVR','ElecSuper')
icat('USB_C_24P','Connector_USB:USB_C_Receptacle_Amphenol_12401610E4-2A','C5119948','12401610E4#2A','Amphenol ICC')
icat('USB3_A','hub:USB3_A_XKB_U231-091N-4BLRA00-F','C2880619','U231-091N-4BLRA00-F','XKB Connection')
icat('SD_CARD','Connector_Card:SD_Hirose_DM1AA_SF_PEJ82','C506790','DM1AA-SF-PEJ(82)','Hirose')
icat('DC_JACK','hub:DC_Jack_XKB_DC-005R-8A-2.5','C7433305','DC-005R-8A-2.5','XKB Connection')
icat('SWD_2x5','Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD','C41376037','HX PZ1.27-2x5P TP','hanxia')
# ---- symbols
ic('AOD4185',[('3','S','p')],[('2','D','p'),1,('1','G','i')],w=10.16)
ic('BSS138',[('1','G','i')],[('3','D','a'),1,('2','S','a')],w=7.62)
ic('LMR51450',[('10,11,12','VIN','p'),4,('9','EN','i'),5,('6','RT','a'),5,('5','PG','c')],[('4','BOOT','a'),2,('1,2,3','SW','a'),5,('7','FB','i'),2,('8','AGND','p'),('13','PGND','p')])
ic('TLV62569P',[('4','VIN','p'),5,('1','EN','i'),1,('5','PG','c'),1,('2','GND','p')],[('3','SW','a'),6,('6','FB','i')])
ic('TPS55289',[('7','VIN','p'),5,('1','EN/UVLO','i'),('3','SCL','i'),('4','SDA','b'),('2','MODE','i'),('14','FB/~{INT}','c'),1,('18','VCC','p'),5,('21','EXTVCC','i'),1,('5','DITH/SYNC','a'),5,('6','FSW','a')],
  [('20','BOOT1','a'),2,('8','SW1','a'),2,('10','SW2','a'),2,('19','BOOT2','a'),3,('11','VOUT','a'),5,('12','ISP','a'),('13','ISN','a'),('16','CDC','a'),2,('15','COMP','a'),6,('9','PGND','p'),('17','AGND','p')])
ic('TPS259470A',[('5','IN','p'),6,('2','OVLO','i'),4,('1','EN/UVLO','i'),4,('4','~{FLT}','c'),('3','AUXOFF','c')],[('6','OUT','a'),5,('7','DVDT','a'),4,('10','ITIMER','a'),4,('9','ILM','a'),1,('8','GND','p')])
ic('TVS2200',[('4,5,6','IN','a')],[('1,2,3,7','GND','p')],w=10.16)
ic('TPD6S300A',[('12','CC1','b'),('11','CC2','b'),('15','SBU1','b'),('14','SBU2','b'),1,('9','~{FLT}','c'),2,('10','VPWR','p')],
  [('4','C_CC1','b'),('5','C_CC2','b'),('1','C_SBU1','b'),('2','C_SBU2','b'),1,('20','D1','b'),('19','D2','b'),1,('3','VBIAS','a'),5,('7','RPD_G1','a'),('6','RPD_G2','a'),('8,13,16,17,18,21','GND','p')])
ic('TPS2553',[('1','IN','p'),1,('3','EN','i'),1,('4','~{FAULT}','c')],[('6','OUT','a'),1,('5','ILIM','a'),4,('2','GND','p')])
ic('AP22653A',[('1','IN','p'),5,('3','EN','i'),1,('4','~{FAULT}','c')],[('6','OUT','a'),5,('5','ILIM','a'),1,('2','GND','p')])
ic('TPD4E05U06',[('1','D1+','a'),('2','D1-','a'),('4','D2+','a'),('5','D2-','a')],[('10','NC1','a'),('9','NC2','a'),('7','NC3','a'),('6','NC4','a'),('3,8','GND','p')])
ic('USBLC6',[('1','IO1','a'),('3','IO2','a'),1],[('6','IO1','a'),('4','IO2','a'),('5','VBUS','a'),('2','GND','p')])
ic('HD3SS3212',[('3','A0p','b'),('4','A0n','b'),1,('7','A1p','b'),('8','A1n','b'),1,('9','SEL','i'),('2','~{OE}','i'),1,('6','VCC','p')],
  [('19','B0p','b'),('18','B0n','b'),('17','B1p','b'),('16','B1n','b'),1,('15','C0p','b'),('14','C0n','b'),('13','C1p','b'),('12','C1n','b'),1,('1','RSVD1','a'),('10','RSVD2','a'),('5,11,20,21','GND','p')])
ic('HD3SS3220',[('6','TXp','b'),('7','TXn','b'),1,('9','RXp','b'),('10','RXn','b'),2,('30','VDD5','p'),5,('8','VCC33','p'),5,('5','VBUS_DET','i'),1,('4','PORT','i'),('29','~{EN}_CC','i'),('12','~{EN}_MUX','i'),('13,28,31','GND','p')],
  [('15','RX1p','b'),('14','RX1n','b'),('17','TX1p','b'),('16','TX1n','b'),1,('19','RX2p','b'),('18','RX2n','b'),('21','TX2p','b'),('20','TX2n','b'),1,('2','CC1','b'),('1','CC2','b'),1,('11','DIR','c'),6,('22','ADDR','i'),('3','CURRENT_MODE','i'),('23','~{INT}/OUT3','c'),('24','~{VCONN_FAULT}','c'),('25','SDA/OUT1','c'),('26','SCL/OUT2','c'),('27','ID','c')])
ic('USB5744',[('47','USB3UP_TXDP','a'),1,('48','USB3UP_TXDM','a'),1,('50','USB3UP_RXDP','a'),('51','USB3UP_RXDM','a'),('45','USB2UP_DP','a'),('46','USB2UP_DM','a'),1,('37','VBUS_DET','i'),1,('42','~{RESET}','i'),1,('38','SPI_CLK/SMCLK','b'),('39','SPI_DO/SMDAT','b'),('40','SPI_DI/CFG_BC_EN','b'),2,('41','SPI_CE/CFG_NON_REM','b'),3,('54','XTALI','a'),4,('53','XTALO','a'),3,('56','RBIAS','a'),('52','ATEST','a'),2,('16,31,44,55','VDD33','p'),('5,12,15,21,28,33,43,49','VDD12','p'),('57','VSS','p')],
  [('3','USB3DN_TXDP1','a'),1,('4','USB3DN_TXDM1','a'),1,('6','USB3DN_RXDP1','a'),('7','USB3DN_RXDM1','a'),('1','USB2DN_DP1','a'),('2','USB2DN_DM1','a'),('36','PRT_CTL1','b'),1,
   ('10','USB3DN_TXDP2','a'),1,('11','USB3DN_TXDM2','a'),1,('13','USB3DN_RXDP2','a'),('14','USB3DN_RXDM2','a'),('8','USB2DN_DP2','a'),('9','USB2DN_DM2','a'),('35','PRT_CTL2','b'),1,
   ('19','USB3DN_TXDP3','a'),1,('20','USB3DN_TXDM3','a'),1,('22','USB3DN_RXDP3','a'),('23','USB3DN_RXDM3','a'),('17','USB2DN_DP3','a'),('18','USB2DN_DM3','a'),('34','PRT_CTL3','b'),1,
   ('26','USB3DN_TXDP4','a'),1,('27','USB3DN_TXDM4','a'),1,('29','USB3DN_RXDP4','a'),('30','USB3DN_RXDM4','a'),('24','USB2DN_DP4','a'),('25','USB2DN_DM4','a'),('32','PRT_CTL4','b')],w=60.96)
ic('GL3224',[('2','TXP','a'),1,('1','TXN','a'),1,('5','RXP','a'),('4','RXN','a'),('32','DP','a'),('31','DM','a'),3,('6','X1','a'),4,('7','X2','a'),3,('9','RTERM','a'),5,('15','VBUS','p'),('16,25','DVDD33','a'),('8,30','AVDD33','a'),('17','DVDD12','a'),('3','AVDD12','a'),('27,33','GND','p')],
  [('26','SD_VCC','P'),('24','VUHSI','P'),1,('22','SD_D3','b'),('21','SD_CM','b'),('20','SD_CK','o'),('19','SD_D0','b'),('18','SD_D1','b'),('23','SD_D2','b'),1,('29','SD_CDZ','i'),('28','SD_WP','i'),1,('14','LED','o'),('13','SPI_CS','o'),('12','SPI_CK','o'),('11','SPI_MOSI','o'),('10','SPI_MISO','i')])
ic('SD_CARD',[('4','VDD','p'),1,('1','DAT3/CD','a'),('2','CMD','a'),('5','CLK','a'),('7','DAT0','a'),('8','DAT1','a'),('9','DAT2','a'),1,('CD','CD','a'),('WP','WP','a'),1,('CP','CP','a'),('3,6','VSS','p'),('SH','SHIELD','a')],[],w=20.32)
ic('DC_JACK',[],[('5','PIN (+)','a'),1,('3','SLEEVE','a'),('4','SW','a')],w=15.24)
ic('SWD_2x5',[],[('1','VTREF','a'),('2','SWDIO','a'),('4','SWCLK','a'),('6','SWO','a'),('8','TDI','a'),('10','~{RESET}','a'),('3,5,9','GND','a'),('7','KEY','a')],w=15.24)
ic('USB_C_24P',[('A4,A9,B4,B9','VBUS','a'),1,('A5','CC1','a'),('B5','CC2','a'),1,('A6','DP1','a'),('A7','DN1','a'),('B6','DP2','a'),('B7','DN2','a'),1,('A2','TX1+','a'),('A3','TX1-','a'),('B11','RX1+','a'),('B10','RX1-','a'),1,('B2','TX2+','a'),('B3','TX2-','a'),('A11','RX2+','a'),('A10','RX2-','a'),1,('A8','SBU1','a'),('B8','SBU2','a'),1,('A1,A12,B1,B12','GND','a'),('SH','SHIELD','a')],[],w=20.32)
ic('USB3_A',[('1','VBUS','a'),1,('3','D+','a'),('2','D-','a'),1,('6','SSRX+','a'),('5','SSRX-','a'),('9','SSTX+','a'),('8','SSTX-','a'),1,('4,7','GND','a'),('10,11','SHIELD','a')],[],w=20.32)
P=lambda *a:('P',)+a; L=lambda n:('L',n); H=lambda *a:('H',)+a; GN=('P','GND'); W=lambda n:('W',n); NC=('NC',); S=lambda r:('S',r); SD=lambda r,e=GN:('SD',r,e); SU=lambda r,e:('SU',r,e); FL=('FL',)
# ---- part placement hook. refs: "R12=10k"
def put(sh,rk,x,y,rot=0,**k):
    ref,key=rk.split('=')
    lib,sym,val,fp,lcsc,mpn,mfr,_=CAT[key] if key in CAT else CAT[ref[0]+key]
    if not k.pop('raw',False):
        if sym=='D_Zener': rot={0:270,180:90,90:0,270:180}[rot]   # K is the first pin met
        if sym=='LED': rot={0:90,180:270,90:180,270:0}[rot]       # A is the first pin met
    return sh.place(ref,lib,sym,x,y,rot,val,fp,{'LCSC':lcsc,'MPN':mpn,'Manufacturer':mfr},**k)
set_parts(lambda sh,rk,x,y,rot: put(sh,rk,x,y,rot))
ic('STM32G0B1CBT6',[('6','VDD','p'),('4','VBAT','p'),('5','VREF+','p'),('7','VSS','p'),1,('10','PF2/~{NRST}','b'),('35','PA13/SWDIO','b'),('36','PA14/SWCLK','b'),1,('28','PA8/UCPD1_CC1','b'),('27','PB15/UCPD1_CC2','b'),('38','PD0/UCPD2_CC1','b'),('40','PD2/UCPD2_CC2','b'),1,
  ('45','PB6/I2C1_SCL','b'),('46','PB7/I2C1_SDA','b'),('22','PB10','b'),('21','PB2','b'),1,('25','PB13/I2C2_SCL','b'),('26','PB14/I2C2_SDA','b'),('42','PB3/I2C3_SCL','b'),('43','PB4/I2C3_SDA','b'),('48','PB9','b'),('47','PB8','b'),1,('2','PC14','b'),('3','PC15','b')],
  [('29','PA9','b'),('33','PA11','b'),('30','PC6','b'),('31','PC7','b'),('24','PB12','b'),('23','PB11','b'),1,('32','PA10','b'),('34','PA12','b'),('37','PA15','b'),('41','PD3','b'),('44','PB5','b'),('39','PD1','b'),1,('20','PB1','b'),1,
  ('11','PA0/ADC0','b'),('12','PA1/ADC1','b'),('13','PA2/ADC2','b'),('14','PA3/ADC3','b'),1,('8','PF0','b'),('9','PF1','b'),('15','PA4','b'),('16','PA5','b'),('17','PA6','b'),('18','PA7','b'),('19','PB0','b'),('1','PC13','b')],w=50.8)
SH={}
CUSTOM.pop('SD_CARD')
ic('SD_CARD',[('4','VDD','p'),1,('1','DAT3/CD','a'),('2','CMD','a'),('5','CLK','a'),('7','DAT0','a'),('8','DAT1','a'),('9','DAT2','a'),1,('CP','CARD_DET','a'),('WP','WP','a'),1,('SW','SW_COM','a'),('3,6','VSS','p'),('SH','SHIELD','a')],[],w=20.32)
ROOT=uid('sheet','root')
def mk(name,file,title,insts,paper='A3'):
    """insts: list of (sheetname, refoffset)"""
    pl=[(f'/{ROOT}/{uid("sheetsym",n)}',(lambda r,o=o: re.sub(r'\d+',lambda m:str(int(m.group())+o),r,count=1))) for n,o in insts]
    s=Sheet(name,file,title,paper,pl); s.insts=insts; SH[file]=s; s.pwrbase=len(SH); return s
# =====================================================================================  POWER
s=mk('POWER','power.kicad_sch','Input protection, 5 V, 1.2 V and 3.3 V rails',[('POWER',0)])
s.box(12,14,405,92,'24 V INPUT: fuse, reverse-polarity FET, TVS, bulk')
put(s,'J1=DC_JACK',30.48,50.8)
s.at('J1','PIN (+)',W(2),S('F1=F10A'),W(1),L('VIN_FUSED'))
s.at('J1','SLEEVE',W(1),('J',(s.pin('J1','SW')[0]+2.54,s.pin('J1','SW')[1]))); s.at('J1','SW',W(1),GN)
s.text(16,86,'Centre positive, 24 V / 6 A (144 W). 30 V, 8 A jack. Q1 blocks a reversed supply without blowing the fuse.',1.5)
put(s,'Q1=QP',114.3,50.8,0,mirror='y',refpos=(-5,-6,-5,8))
s.at('Q1','D',W(1),L('VIN_FUSED'))
s.at('Q1','S',W(2),SD('D1=Z12',L('Q1_G')),W(5),SD('D2=TVS24'),W(5),SD('C1=100u35'),W(6),SD('C2=100u35'),W(6),SD('C3=10u50'),W(5),P('+24V'))
s.at('Q1','G',W(3),SD('R1=100k')); s.label((s.pin('Q1','G')[0]-7.62,s.pin('Q1','G')[1]),'Q1_G','l')
put(s,'R2=100k',335.28,45.72); put(s,'R3=10k',335.28,60.96); s.pwr(s.pin('R2','1'),'+24V','u'); s.pwr(s.pin('R3','2'),'GND','d'); s.wire(s.pin('R2','2'),s.pin('R3','1'))
s.run((335.28,53.34),'r',W(1),H('VIN_SNS','output')); s.text(315,80,'Supply sense for the MCU ADC: 24 V -> 2.18 V',1.5)
s.box(12,98,214,204,'5 V / 5 A BUCK (500 kHz): starts at 17.9 V in, stops at 14.3 V')
put(s,'U1=LMR51450',88.9,142.24)
s.at('U1','VIN',W(2),SD('C4=100n50'),W(5),SD('C5=10u50'),W(5),SD('C6=10u50'),W(3),P('+24V'))
s.at('U1','EN',W(4),SD('R5=7.5k'),W(4),S('R4=100k'),W(1),P('+24V'))
s.at('U1','RT',NC); s.at('U1','PG',W(4),SU('R6=100k',P('+5V')),W(3),L('PG_5V'))
x,y=s.pin('U1','BOOT'); x2,y2=s.pin('U1','SW')
s.wire((x,y),(x+5.08,y)); put(s,'C7=100n50',x+5.08,y+3.81); s.wire((x2,y2),(x+5.08,y2))
s.run((x+5.08,y2),'r',W(1),S('L1=L4.7u'),W(2),SD('C8=47u10'),W(6),SD('C9=47u10'),W(6),SD('C10=47u10'),W(3),P('+5V'))
s.label((x+2.54,y2),'SW_5V','d')
xf,yf=s.pin('U1','FB')
s.at('U1','FB',W(2),SD('R8=18.7k'),W(6),S('R7=100k'),W(1),P('+5V'))
s.wire((xf+15.24,yf),(xf+15.24,yf+15.24)); s.run((xf+15.24,yf+15.24),'r',S('R9=1k'),S('C11=33p'),W(1),P('+5V'))
s.at('U1','AGND',W(1),('J',(s.pin('U1','PGND')[0]+2.54,s.pin('U1','PGND')[1]))); s.at('U1','PGND',W(1),GN)
s.text(16,200,'5.08 V nominal: covers the USB-A switch drop at 1.5 A and stays under the GL3224 5.25 V limit.',1.5)
for (ox,oy,n,u,l,ra,rb,en,rail,c0) in ((220,98,'1.2 V / 2 A: hub cores. Rises before 3.3 V as the USB5744 requires','U2','L2','R10=100k','R11=100k','PG_5V','+1V2',12),(220,190,'3.3 V / 2 A: enabled by the 1.2 V power-good','U3','L3','R12=100k','R13=22.1k','PG_1V2','+3V3',17)):
    s.box(ox,oy,405,oy+86,n)
    cx=round((ox+64)/2.54)*2.54; cy=round((oy+34)/2.54)*2.54
    put(s,u+'=TLV62569P',cx,cy)
    s.at(u,'VIN',W(2),SD(f'C{c0}=100n'),W(6),SD(f'C{c0+1}=10u'),W(3),P('+5V'))
    s.at(u,'EN',W(1),L(en)); s.at(u,'GND',W(1),GN)
    s.at(u,'SW',W(1),S(l+'=L2.2u'),W(2),SD(f'C{c0+2}=22u'),W(6),SD(f'C{c0+3}=22u'),W(6),SD(f'C{c0+4}=100n'),W(4),P(rail))
    s.at(u,'FB',W(2),SD(rb),W(6),S(ra),W(1),P(rail))
    x,y=s.pin(u,'PG')
    if u=='U2': s.at(u,'PG',W(3),('J',(x-7.62,y+15.24))); s.run((x-7.62,y+15.24),'l',W(3),L('PG_1V2')); s.wire((x-7.62,y+15.24),(x+7.62,y+15.24)); s.run((x+7.62,y+15.24),'r',S('R14=100k'),W(1),P('+5V'))
    else: s.at(u,'PG',W(3),H('HUB_RST_N','output'))
s.text(224,272,'U3 power-good shares the open-drain hub reset net: both hubs stay in reset until 3.3 V is good.',1.5)
s.box(12,210,214,276,'POWER LED (works without firmware)')
s.pwr((30.48,226.06),'+3V3','u'); s.wire((30.48,226.06),(30.48,231.14)); s.run((30.48,231.14),'r',W(1),S('R15=680'),W(1),S('D3=LEDG'),W(1),GN)
s.text(16,250,'Budget at 24 V: PD 2 x 45 W, USB-A 2 x 7.5 W, logic and VCONN about 8 W, converter loss about 8 W: about 121 W, 5.0 A of 6 A.\n5 V rail: USB-A 3.0 A + VCONN 0.4 A + card reader 0.55 A + 3.3 V 0.2 A + 1.2 V 0.38 A = 4.5 A of 5 A.',1.5)
for k,(n) in enumerate(('+24V','+5V','+3V3','+1V2','GND')):
    x=30.48+k*15.24; s.wire((x,264.16),(x+5.08,264.16)); s.pwr((x,264.16),n,'d' if n=='GND' else 'u'); s.flag((x+5.08,264.16))
s.run((116.84,264.16),'r',FL,W(1),L('VIN_FUSED'))
# =====================================================================================  HUBS
def hubsheet(n,file,title,off):
    s=mk(f'HUB{n}',file,title,[(f'HUB{n}',off)])
    U=f'U{n}0=USB5744'; u=f'U{n}0'
    cx,cy=177.8,116.84
    put(s,U,cx,cy)
    c=[100*n]                                      # caps numbered n00...
    def nx(): c[0]+=1; return c[0]
    # upstream
    s.at(u,'USB3UP_TXDP',W(1),S(f'C{nx()}=100n'),W(6),H('UP_TX_P')); s.at(u,'USB3UP_TXDM',W(5),S(f'C{nx()}=100n'),W(2),H('UP_TX_N'))
    for a,b in(('USB3UP_RXDP','UP_RX_P'),('USB3UP_RXDM','UP_RX_N'),('USB2UP_DP','UP_D_P'),('USB2UP_DM','UP_D_N')): s.at(u,a,W(1),H(b))
    if n==1: s.at(u,'VBUS_DET',W(1),H('VBUS_DET','input'))
    else: s.at(u,'VBUS_DET',W(6),S('R201=10k'),W(1),P('+3V3'))
    s.at(u,'~{RESET}',W(1),H('RESET_N','input'))
    s.at(u,'SPI_CLK/SMCLK',W(1),H('SMCLK')); s.at(u,'SPI_DO/SMDAT',W(1),H('SMDAT'))
    s.at(u,'SPI_DI/CFG_BC_EN',W(6),S(f'R{n}02='+('200k' if n==1 else '10k')),W(1),P('GND','l'))
    s.at(u,'SPI_CE/CFG_NON_REM',W(6),S(f'R{n}03='+('10k' if n==1 else '200k')),W(1),P('+3V3') if n==1 else P('GND','l'))
    x1,y1=s.pin(u,'XTALI'); x2,y2=s.pin(u,'XTALO')
    xx=x1-15.24
    put(s,f'Y{n}01=X25',xx,(y1+y2)/2,90,refpos=(4,-2.4,4,2.6)) if False else put(s,f'Y{n}01=X25',xx,(y1+y2)/2,270,refpos=(-6,-3.2,-6,3.6))
    P1=s.pin(f'Y{n}01','1'); P3=s.pin(f'Y{n}01','3'); top,botm=(P1,P3) if P1[1]<P3[1] else (P3,P1)
    s.wire((x1,y1),(xx,y1),top); s.wire((x2,y2),(xx,y2),botm)
    s.run((xx,y1),'l',W(4),S(f'C{nx()}=33p'),W(1),P('GND','l')); s.run((xx,y2),'l',W(4),S(f'C{nx()}=33p'),W(1),P('GND','l'))
    for q in('2','4'):
        pp=s.pin(f'Y{n}01',q); s.pwr(pp,'GND','l' if pp[0]<xx else 'r')
    s.at(u,'RBIAS',W(6),S(f'R{n}04=12k'),W(1),P('GND','l')); s.at(u,'ATEST',W(1),P('GND','l'))
    s.at(u,'VDD33',W(1),P('+3V3')); s.at(u,'VDD12',W(4),P('+1V2')); s.at(u,'VSS',W(1),GN)
    for k in range(1,5):
        used = (k in(2,3)) if n==1 else True
        if used:
            s.at(u,f'USB3DN_TXDP{k}',W(1),S(f'C{nx()}=100n'),W(6),H(f'D{k}_TX_P')); s.at(u,f'USB3DN_TXDM{k}',W(5),S(f'C{nx()}=100n'),W(2),H(f'D{k}_TX_N'))
            for a,b in((f'USB3DN_RXDP{k}',f'D{k}_RX_P'),(f'USB3DN_RXDM{k}',f'D{k}_RX_N'),(f'USB2DN_DP{k}',f'D{k}_D_P'),(f'USB2DN_DM{k}',f'D{k}_D_N')): s.at(u,a,W(1),H(b))
            if n==2 and k in(1,2): s.at(u,f'PRT_CTL{k}',W(1),H(f'PRTCTL{k}'))
            else: s.at(u,f'PRT_CTL{k}',NC)
        else:
            for a in(f'USB3DN_TXDP{k}',f'USB3DN_TXDM{k}',f'USB3DN_RXDP{k}',f'USB3DN_RXDM{k}',f'PRT_CTL{k}'): s.at(u,a,NC)
            x,y=s.pin(u,f'USB2DN_DM{k}'); s.wire((x,y),(x+2.54,y),(x+2.54,y-2.54)); s.at(u,f'USB2DN_DP{k}',W(3),P('+3V3','r'))
    b=lambda v,k:[f'C{nx()}={v}' for _ in range(k)]
    s.box(20,226,404,276,'DECOUPLING: one 100 nF per supply pin plus bulk')
    s.bank(35.56,248.92,b('100n',4)+b('4.7u',1),'+3V3',dx=15.24); s.bank(132.08,248.92,b('100n',8)+b('4.7u',2)+b('22u',1),'+1V2',dx=15.24)
    s.boxes=1
    return s
s=hubsheet(1,'hub1.kicad_sch','Hub 1: USB5744 facing the computer',0)
s.text(290,60,'Port 1: unused, disabled (D+ and D- tied to 3.3 V)\\nPort 2: SD card reader\\nPort 3: hub 2\\nPort 4: unused, disabled',1.8)
s.text(290,90,'Straps\\nCFG_BC_EN 200k down: no battery charging on this hub\\nCFG_NON_REM 10k up: ports 1-3 are non-removable (built in)\\nSMCLK and SMDAT: the pull-ups sit on an MCU pin (see MCU sheet).\\nWith a blank MCU the hub sees no pull-ups and starts from its straps.',1.5)
s=hubsheet(2,'hub2.kicad_sch','Hub 2: USB5744 feeding the four output ports',0)
s.text(290,60,'Port 1: USB-A 2 (CDP)\\nPort 2: USB-A 1 (CDP)\\nPort 3: USB-C PD 2\\nPort 4: USB-C PD 1',1.8)
s.text(290,90,'Straps\\nCFG_BC_EN 10k down: ports 1 and 2 offer BC1.2 charging\\nCFG_NON_REM 200k down: all ports removable\\nVBUS_DET tied high: the upstream hub is always present',1.5)

# =====================================================================================  HOST PORT
s=mk('HOST','host.kicad_sch','Computer port: USB-C, data only (UFP)',[('HOST',0)])
put(s,'J30=USB_C_24P',342.9,121.92,mirror=None)
def usbc(s,j,vbus,cc,d,ss,sbu=None):
    """wire a USB-C connector placed on the right side of a sheet"""
    s.at(j,'VBUS',W(3),L(vbus)); s.at(j,'CC1',W(3),L(cc[0])); s.at(j,'CC2',W(3),L(cc[1]))
    for a,b in(('DP1','DP2'),('DN1','DN2')):
        pa,pb=s.pin(j,a),s.pin(j,b)
    for a,n in(('DP1',d[0]),('DP2',d[0]),('DN1',d[1]),('DN2',d[1])): s.at(j,a,W(3),L(n))
    for a,n in zip(('TX1+','TX1-','RX1+','RX1-','TX2+','TX2-','RX2+','RX2-'),ss): s.at(j,a,W(3),L(n))
    for a,n in zip(('SBU1','SBU2'),sbu or (None,None)):
        s.at(j,a,*( [W(3),L(n)] if n else [NC]))
    s.at(j,'GND',W(1),('J',(s.pin(j,'SHIELD')[0]-2.54,s.pin(j,'SHIELD')[1]))); s.at(j,'SHIELD',W(1),GN)
CSS=['C_TX1_P','C_TX1_N','C_RX1_P','C_RX1_N','C_TX2_P','C_TX2_N','C_RX2_P','C_RX2_N']
usbc(s,'J30','VBUS_HOST',('CC1','CC2'),('D_P','D_N'),CSS)
def esd(s,ref,x,y,nets):
    put(s,ref,x,y); r=ref.split('=')[0]
    for (l,rr),n in zip((('D1+','NC1'),('D1-','NC2'),('D2+','NC3'),('D2-','NC4')),nets):
        s.at(r,l,W(1),L(n)); s.at(r,rr,W(1),L(n))
    s.at(r,'GND',W(1),GN)
s.box(236,30,300,220,'ESD (0.5 pF)')
esd(s,'U32=TPD4E05U06',266.7,60.96,('C_TX1_P','C_TX1_N','C_RX1_P','C_RX1_N'))
esd(s,'U33=TPD4E05U06',266.7,106.68,('C_TX2_N','C_TX2_P','C_RX2_N','C_RX2_P'))
esd(s,'U34=TPD4E05U06',266.7,152.4,('CC1','D_P','D_N','CC2'))
s.box(20,30,226,220,'ORIENTATION SWITCH AND CC LOGIC, STRAPPED AS UFP (SINK ONLY)')
put(s,'U31=HD3SS3220',129.54,111.76)
# hub TX rides the chip RX path and hub RX the chip TX path: passive switch, both paths flip together
s.at('U31','RXn',W(2),H('SS_TX_P')); s.at('U31','RXp',W(2),H('SS_TX_N')); s.at('U31','TXn',W(2),H('SS_RX_P')); s.at('U31','TXp',W(2),H('SS_RX_N'))
for a,n in(('RX1n','C_TX1_P'),('RX1p','C_TX1_N'),('TX1n','C_RX1_P'),('TX1p','C_RX1_N'),('RX2n','C_TX2_N'),('RX2p','C_TX2_P'),('TX2n','C_RX2_N'),('TX2p','C_RX2_P'),('CC1','CC1'),('CC2','CC2')): s.at('U31',a,W(2),L(n))
s.at('U31','VDD5',W(2),SD('C31=100n'),W(6),SD('C32=1u'),W(3),P('+5V')); s.at('U31','VCC33',W(2),SD('C33=100n'),W(6),SD('C34=1u'),W(3),P('+3V3'))
s.at('U31','VBUS_DET',W(2),S('R31=900k'),W(1),L('VBUS_HOST'))
for a in('PORT','~{EN}_CC','~{EN}_MUX','GND'): s.at('U31',a,W(1),P('GND','l'))
s.at('U31','DIR',W(2),S('R32=200k'),W(1),P('+3V3'))
for a in('ADDR','CURRENT_MODE','~{INT}/OUT3','~{VCONN_FAULT}','SDA/OUT1','SCL/OUT2','ID'): s.at('U31',a,NC)
s.text(24,206,'PORT is tied to GND, so the part can only present Rd: it never drives VBUS or VCONN.\nADDR is open: I2C is off, so no firmware can change the role.\nThe hub TX pair uses the chip RX path and hub RX the TX path. The switch is passive and both paths flip together,\nso this only avoids crossing the pairs on the board.',1.5)
s.box(20,226,404,280,'COMPUTER VBUS: SENSED ONLY. No other connection to this net exists, so the hub cannot feed the computer.')
s.run((60.96,246.38),'r',L('VBUS_HOST')) if False else None
s.label((50.8,241.3),'VBUS_HOST','l'); s.run((50.8,241.3),'r',W(1),SD('D31=TVS6'),W(6),SD('C35=1u50'),W(6),S('R33=49.9k'),W(2),SD('R34=100k'),W(6),SD('C36=10n'),W(4),H('VBUS_DET','output'))
s.text(210,262,'5.0 V -> 3.33 V, to the hub 1 VBUS_DET pin and the MCU',1.5)
s.run((330.2,246.38),'r',H('LED','input')) if False else None
s.hlabel((330.2,246.38),'LED','l','input'); s.run((330.2,246.38),'r',W(1),S('R35=680'),W(1),S('D32=LEDG'),W(1),GN); s.text(330,262,'Computer connected',1.5)
s.hlabel((332.74,35.56),'D_P','l'); s.run((332.74,35.56),'r',W(2),L('D_P')); s.hlabel((332.74,40.64),'D_N','l'); s.run((332.74,40.64),'r',W(2),L('D_N'))
# =====================================================================================  CARD READER
s=mk('CARD','card.kicad_sch','SD card reader',[('CARD',0)])
put(s,'U50=GL3224',142.24,106.68)
s.at('U50','TXP',W(1),S('C501=100n'),W(6),H('SS_TX_P')); s.at('U50','TXN',W(5),S('C502=100n'),W(2),H('SS_TX_N'))
for a,b in(('RXP','SS_RX_P'),('RXN','SS_RX_N'),('DP','D_P'),('DM','D_N')): s.at('U50',a,W(1),H(b))
x1,y1=s.pin('U50','X1'); x2,y2=s.pin('U50','X2'); xx=x1-15.24
put(s,'Y501=X25',xx,(y1+y2)/2,270,refpos=(-6,-3.2,-6,3.6))
P1=s.pin('Y501','1'); P3=s.pin('Y501','3'); top,botm=(P1,P3) if P1[1]<P3[1] else (P3,P1)
s.wire((x1,y1),(xx,y1),top); s.wire((x2,y2),(xx,y2),botm)
s.run((xx,y1),'l',W(4),S('C503=33p'),W(1),P('GND','l')); s.run((xx,y2),'l',W(4),S('C504=33p'),W(1),P('GND','l'))
for q in('2','4'):
    pp=s.pin('Y501',q); s.pwr(pp,'GND','l' if pp[0]<xx else 'r')
s.at('U50','RTERM',W(6),S('R501=680'),W(1),P('GND','l'))
s.at('U50','VBUS',W(6),P('+5V')); s.at('U50','DVDD33',W(1),L('RD_3V3')); s.at('U50','AVDD33',W(1),L('RD_3V3')); s.at('U50','DVDD12',W(1),L('RD_1V2')); s.at('U50','AVDD12',W(1),L('RD_1V2')); s.at('U50','GND',W(1),GN)
s.at('U50','SD_VCC',W(3),L('SD_VCC')); s.at('U50','VUHSI',W(3),L('VUHSI'))
for a,n in(('SD_D3','SD_D3'),('SD_CM','SD_CMD'),('SD_CK','SD_CLK'),('SD_D0','SD_D0'),('SD_D1','SD_D1'),('SD_D2','SD_D2'),('SD_CDZ','SD_CD'),('SD_WP','SD_WP')): s.at('U50',a,W(3),L(n))
for a in('LED','SPI_CS','SPI_CK','SPI_MOSI','SPI_MISO'): s.at('U50',a,NC)
put(s,'J50=SD_CARD',327.66,101.6)
for a,n in(('VDD','SD_VCC'),('DAT3/CD','SD_D3'),('CMD','SD_CMD'),('CLK','SD_CLK'),('DAT0','SD_D0'),('DAT1','SD_D1'),('DAT2','SD_D2'),('CARD_DET','SD_CD'),('WP','SD_WP')): s.at('J50',a,W(3),L(n))
s.at('J50','SW_COM',W(1),P('GND','l')); s.at('J50','VSS',W(1),P('GND','l')); s.at('J50','SHIELD',W(1),P('GND','l'))
esd(s,'U51=TPD4E05U06',243.84,83.82,('SD_D2','SD_D3','SD_CMD','SD_CLK')); esd(s,'U52=TPD4E05U06',243.84,121.92,('SD_D0','SD_D1','SD_WP','SD_CD'))
s.text(290,150,'Card-detect and write-protect switches close to SW_COM (GND):\ndetect closes with a card in, WP closes when writing is allowed.\nThe GL3224 pulls both up and switches card power itself.',1.5)
s.text(100,40,'The GL3224 makes its own 3.3 V and 1.2 V from 5 V and runs from internal ROM: the SPI flash pins stay open.',1.5)
s.box(20,206,404,270,'DECOUPLING')
s.bank(40.64,236.22,['C505=4.7u','C506=100n'],'+5V',dx=15.24); s.bank(83.82,236.22,['C507=4.7u','C508=100n','C509=100n','C510=100n','C511=100n'],('L','RD_3V3'),dx=15.24)
s.bank(180.34,236.22,['C512=4.7u','C513=100n','C514=100n'],('L','RD_1V2'),dx=15.24); s.bank(248.92,236.22,['C515=1u'],('L','VUHSI')); s.bank(289.56,236.22,['C516=4.7u','C517=100n'],('L','SD_VCC'),dx=15.24)
# =====================================================================================  USB PD PORT (two instances)
s=mk('PD','pd_port.kicad_sch','USB-C PD output port: 5, 9, 15 V at 3 A, 20 V at 2.25 A',[('PD1',0),('PD2',100)],'A2')
s.box(14,14,300,206,'BUCK-BOOST: 24 V to 5-20 V, set by the MCU over I2C')
put(s,'U600=TPS55289',142.24,99.06)
u='U600'
s.at(u,'VIN',W(2),SD('C600=100n50'),W(6),SD('C601=10u50'),W(7),SD('C602=10u50'),W(7),SD('C603=10u50'),W(4),P('+24V'))
for a,n in(('EN/UVLO','BUCK_EN'),('SCL','SCL'),('SDA','SDA'),('MODE','ADDR'),('FB/~{INT}','BUCK_INT_N')): s.at(u,a,W(3),H(n))
s.at(u,'VCC',W(2),SD('C604=100n'),W(6),SD('C605=10u'),W(4),P('+5V')); s.at(u,'EXTVCC',W(1),P('GND','l'))
s.at(u,'DITH/SYNC',W(2),SD('C606=10n')); s.at(u,'FSW',W(2),SD('R600=49.9k'))
xb,yb=s.pin(u,'BOOT1'); xs,ys=s.pin(u,'SW1'); xt,yt=s.pin(u,'SW2'); xo,yo=s.pin(u,'BOOT2')
s.wire((xb,yb),(xb+7.62,yb)); put(s,'C607=100n50',xb+7.62,yb+3.81); s.wire((xs,ys),(xb+22.86,ys)); put(s,'L600=L4.7u',xb+22.86,ys+3.81); s.wire((xt,yt),(xb+22.86,yt)); put(s,'C608=100n50',xb+7.62,yt+3.81); s.wire((xo,yo),(xb+7.62,yo))
s.label((xb+12.7,ys),'SW1','r'); s.label((xb+12.7,yt),'SW2','r')
s.at(u,'VOUT',W(2),SD('C609=100n50'),W(6),SD('C610=22u25'),W(6),SD('C611=22u25'),W(6),SD('C612=22u25'),W(7),SD('C613=100u35'),W(6),S('R601=R10m'),W(3),L('VPD'))
s.label((xb+7.62,s.pin(u,'VOUT')[1]),'VPD_RAW','r')
s.at(u,'ISP',W(3),L('VPD_RAW')); s.at(u,'ISN',W(3),L('VPD')); s.at(u,'CDC',NC)
xc,yc=s.pin(u,'COMP'); s.at(u,'COMP',W(2),SD('C614=220p'),W(6),SD('R602=20k',W(0))); put(s,'C615=22n',xc+20.32,yc+1.27+7.62+3.81); s.pwr(s.pin('C615','2'),'GND','d')
s.at(u,'PGND',W(1),('J',(s.pin(u,'AGND')[0]+2.54,s.pin(u,'AGND')[1]))); s.at(u,'AGND',W(1),GN)
s.text(18,196,'VCC is fed from the 5 V rail (EXTVCC low), which keeps 0.4 W per converter out of the part.\nThe output is off until firmware sets the OE bit over I2C. Set IOUT_LIMIT to 33-35 mV (3.3-3.5 A) on the 10 mohm shunt.',1.5)
s.box(306,14,580,206,'VBUS SWITCH, DISCHARGE AND SENSE')
v='U601'; put(s,'U601=TPS259470A',414.02,83.82)
s.at(v,'IN',W(2),SD('C616=1u50'),W(3),FL,W(7),L('VPD'))
x,y=s.pin(v,'OVLO'); s.at(v,'OVLO',W(4),SD('R604=10k'),W(4),S('R603=178k'),W(3),L('VPD'))
s.at(v,'EN/UVLO',W(4),SD('R605=100k'),W(8),H('EFUSE_EN','input'))
s.at(v,'~{FLT}',W(4),H('EFUSE_FLT_N','output')); s.at(v,'AUXOFF',NC)
s.at(v,'OUT',W(2),SD('C617=10u50'),W(6),SD('C618=100n50'),W(3),L('VBUS'))
s.at(v,'DVDT',W(2),SD('C619=10n')); s.at(v,'ITIMER',W(2),SD('C620=2.2n')); s.at(v,'ILM',W(6),S('R606=909'),W(1),P('GND','r')); s.at(v,'GND',W(1),GN)
s.text(310,176,'OVLO 22.6 V. ILM 909 ohm: 3.67 A breaker, 3.3 A minimum.\nReverse blocking stops a wrongly attached charger from feeding the hub.\nBleed 1.1 k: VBUS below 0.8 V within 0.65 s with 100 uF attached; safe if left on at 20 V.',1.5)
s.label((492.76,48.26),'VBUS','l'); s.run((492.76,48.26),'r',W(2),SD('R607=R2.2k_1206',L('DISCH_D')),W(6),SD('R608=R2.2k_1206',L('DISCH_D')),W(8),SD('R609=100k',L('VBUS_SNS'))) 
put(s,'Q600=QN',487.68,88.9); s.at('Q600','D',W(2),L('DISCH_D')); s.at('Q600','S',W(1),GN); s.at('Q600','G',W(2),SD('R610=100k'),W(3),H('DISCH','input'))
xq=492.76+2.54*16; s.run((xq,57.15),'d',W(1)); s.run((xq,59.69),'d',W(1)); s.run((xq,62.23),'r',W(1),SD('R611=15k'),W(5),SD('C621=10n'),W(3),H('VBUS_SNS','output'))
s.box(14,212,300,404,'CC: VCONN SWITCHES AND SHORT-TO-VBUS PROTECTION')
for k,(ref,oy) in enumerate((('U602',251.46),('U603',309.88))):
    put(s,ref+'=TPS2553',81.28,oy); s.at(ref,'IN',W(2),SD(f'C{622+k}=4.7u'),W(4),P('+5V')) if False else s.at(ref,'IN',W(3),P('+5V'))
    s.at(ref,'EN',W(4),H(f'VCONN{k+1}_EN','input')); s.at(ref,'~{FAULT}',W(4),L('PROT_FLT_N'))
    s.at(ref,'OUT',W(4),L(f'CC{k+1}')); s.at(ref,'ILIM',W(2),SD(f'R{612+k}=64.9k')); s.at(ref,'GND',W(1),GN)
s.bank(35.56,363.22,['C622=4.7u','C623=100n'],'+5V',dx=15.24); s.bank(76.2,363.22,['R614=100k'],('L','VCONN1_EN')); s.bank(114.3,363.22,['R615=100k'],('L','VCONN2_EN')); s.bank(152.4,363.22,['C624=330p'],('L','CC1')); s.bank(182.88,363.22,['C625=330p'],('L','CC2'))
s.text(18,398,'VCONN limit 0.41 A (1 W needs 0.2 A). TPS2553 has no output discharge, so an idle switch does not load CC.',1.5)
w='U604'; put(s,'U604=TPD6S300A',213.36,274.32)
s.at(w,'CC1',W(3),H('CC1')); s.at(w,'CC2',W(3),H('CC2')); s.at(w,'SBU1',NC); s.at(w,'SBU2',NC); s.at(w,'~{FLT}',W(1),H('PROT_FLT_N','output'))
s.at(w,'VPWR',W(2),SD('C626=1u'),W(5),P('+3V3'))
for a,n in(('C_CC1','C_CC1'),('C_CC2','C_CC2'),('D1','D_P'),('D2','D_N')): s.at(w,a,W(3),L(n))
s.at(w,'C_SBU1',NC); s.at(w,'C_SBU2',NC); s.at(w,'VBIAS',W(3),SD('C627=100n50'))
for a in('RPD_G1','RPD_G2','GND'): s.at(w,a,W(1),P('GND','r'))
s.box(306,212,580,404,'SUPERSPEED ORIENTATION SWITCH, ESD AND CONNECTOR')
m='U605'; put(s,'U605=HD3SS3212',360.68,261.62)
for a,n in(('A0p','SS_RX_N'),('A0n','SS_RX_P'),('A1p','SS_TX_N'),('A1n','SS_TX_P')): s.at(m,a,W(2),H(n))
s.at(m,'SEL',W(2),H('MUX_SEL','input')); s.bank(505.46,350.52,['R618=100k'],('L','MUX_SEL')); s.at(m,'~{OE}',W(1),P('GND','l')); s.at(m,'VCC',W(2),SD('C628=100n'),W(5),SD('C629=1u'),W(3),P('+3V3')) 
for a,n in(('B0p','C_RX2_P'),('B0n','C_RX2_N'),('B1p','C_TX2_P'),('B1n','C_TX2_N'),('C0p','C_RX1_N'),('C0n','C_RX1_P'),('C1p','C_TX1_N'),('C1n','C_TX1_P')): s.at(m,a,W(2),L(n))
s.at(m,'RSVD1',NC); s.at(m,'RSVD2',NC); s.at(m,'GND',W(1),GN)
esd(s,'U606=TPD4E05U06',439.42,248.92,('C_RX2_P','C_RX2_N','C_TX2_P','C_TX2_N')); esd(s,'U607=TPD4E05U06',439.42,284.48,('C_RX1_N','C_RX1_P','C_TX1_N','C_TX1_P'))
put(s,'J600=USB_C_24P',543.56,284.48)
usbc(s,'J600','VBUS',('C_CC1','C_CC2'),('D_P','D_N'),CSS)
s.label((325.12,345.44),'VBUS','l'); s.run((325.12,345.44),'r',W(2),SD('C630=100n50')); 
put(s,'D600=TVS2200',358.14,350.52); s.at('D600','IN',W(2),L('VBUS')); s.at('D600','GND',W(1),GN)
s.hlabel((388.62,345.44),'D_P','l'); s.run((388.62,345.44),'r',W(2),L('D_P')); s.hlabel((388.62,353.06),'D_N','l'); s.run((388.62,353.06),'r',W(2),L('D_N'))
s.hlabel((426.72,345.44),'LED_CONN','l','input'); s.run((426.72,345.44),'r',W(1),S('R616=680'),W(1),S('D601=LEDG'),W(1),GN)
s.hlabel((426.72,360.68),'LED_PD','l','input'); s.run((426.72,360.68),'r',W(1),S('R617=680'),W(1),S('D602=LEDY'),W(1),GN)
s.text(462,341,'device connected',1.5); s.text(462,371,'PD contract made',1.5)
s.text(310,398,'SEL low: port A to B (TX2/RX2, CC2 orientation). SEL high: port A to C (TX1/RX1, CC1 orientation).\nBoth lanes through B are polarity-inverted to keep the pairs straight; USB 3.2 receivers correct that in training.',1.5)

# =====================================================================================  USB-A PORT (two instances)
s=mk('USBA','usba_port.kicad_sch','USB-A output port: 5 V, 1.5 A, BC1.2 CDP',[('USBA1',0),('USBA2',100)])
s.box(14,14,404,100,'5 V SWITCH: 2.0 A LIMIT')
put(s,'U800=AP22653A',93.98,50.8)
s.at('U800','IN',W(3),SD('C800=100n'),W(6),SD('C801=10u'),W(3),P('+5V'))
s.at('U800','EN',W(5),H('PRTCTL')); s.at('U800','~{FAULT}',W(1),('J',(s.pin('U800','EN')[0]-2.54,s.pin('U800','EN')[1])))
s.at('U800','ILIM',W(3),SD('R800=13k')); s.at('U800','GND',W(1),GN)
s.at('U800','OUT',W(12),SD('C802=C150u'.replace('C150u','150u')),W(8),SD('C803=100n'),W(7),SD('D800=TVS6'),W(5),L('VBUS'))
s.text(20,90,'PRT_CTL is one shared line: the hub releases it to switch power on, the switch pulls it low on an overload.\nIt also carries the CDP power state, so the hub does the BC1.2 handshake with no other parts.',1.5)
s.box(14,106,404,270,'CONNECTOR AND ESD')
put(s,'J800=USB3_A',342.9,170.18)
for a,n in(('VBUS','VBUS'),('D+','D_P'),('D-','D_N'),('SSRX+','SS_RX_P'),('SSRX-','SS_RX_N'),('SSTX+','SS_TX_P'),('SSTX-','SS_TX_N')): s.at('J800',a,W(3),L(n))
s.at('J800','GND',W(1),('J',(s.pin('J800','SHIELD')[0]-2.54,s.pin('J800','SHIELD')[1]))); s.at('J800','SHIELD',W(1),GN)
esd(s,'U801=TPD4E05U06',220.98,149.86,('SS_RX_N','SS_RX_P','SS_TX_N','SS_TX_P'))
put(s,'U802=USBLC6',220.98,193.04)

for q,n in((1,'D_N'),(6,'D_N'),(3,'D_P'),(4,'D_P')): s.at('U802',q,W(1),L(n))
s.at('U802','VBUS',W(1),L('VBUS')); s.at('U802','GND',W(1),GN)
for k,n in enumerate(('SS_TX_P','SS_TX_N','SS_RX_P','SS_RX_N','D_P','D_N')):
    y=142.24+k*7.62; s.hlabel((60.96,y),n,'l'); s.run((60.96,y),'r',W(2),L(n))
s.hlabel((60.96,215.9),'LED','l','input'); s.run((60.96,215.9),'r',W(1),S('R801=680'),W(1),S('D801=LEDG'),W(1),GN); s.text(60,226,'device connected',1.5)
# =====================================================================================  MCU
s=mk('MCU','mcu.kicad_sch','PD controller and LED driver',[('MCU',0)])
put(s,'U70=STM32G0B1CBT6',182.88,121.92); m='U70'
s.at(m,'VDD',W(4),P('+3V3'))
for a in('VBAT','VREF+'): s.at(m,a,W(1),('J',(s.pin(m,'VDD')[0]-2.54,s.pin(m,'VDD')[1])))
s.at(m,'VSS',W(1),P('GND','l'))
MCUL=(('10','NRST',0),('35','SWDIO',0),('36','SWCLK',0),('28','CC1_1',1),('27','CC2_1',1),('38','CC1_2',1),('40','CC2_2',1),('45','I2C_SCL',1),('46','I2C_SDA',1),('14','BUCK_EN',1),('13','BUCK_INT_N',1),('25','HUB1_SMCLK',1),('26','HUB1_SMDAT',1),('42','HUB2_SMCLK',1),('43','HUB2_SMDAT',1),('39','SMB_PU',0),('24','HUB_RST_N',1),('9','EFUSE_EN_1',1),('3','EFUSE_FLT_N_1',1),('15','VCONN1_EN_1',1),('17','VCONN2_EN_1',1),('11','DISCH_1',1),('8','MUX_SEL_1',1),('41','EFUSE_EN_2',1),('2','EFUSE_FLT_N_2',1),('31','VCONN1_EN_2',1),('30','VCONN2_EN_2',1),('47','DISCH_2',1),('37','MUX_SEL_2',1),('44','PROT_FLT_N',1),('12','VBUS_SNS_1',1),('18','VBUS_SNS_2',1),('22','VIN_SNS',1),('21','VBUS_DET',1),('23','LED_HOST',1),('32','LED_A1',1),('29','LED_A2',1),('16','LED_CONN_1',1),('48','LED_PD_1',1),('34','LED_CONN_2',1),('33','LED_PD_2',1),('1','LED_FAULT_N',0))
for a,n,h in MCUL:
    if h: s.at(m,a,W(8),H(n)); q=s.pin(m,a); s.label((q[0]+(2.54 if q[0]>182 else -2.54),q[1]),n,'r' if q[0]>182 else 'l') if n in('I2C_SCL','I2C_SDA','BUCK_EN','BUCK_INT_N','HUB1_SMCLK','HUB1_SMDAT','HUB2_SMCLK','HUB2_SMDAT','HUB_RST_N','PROT_FLT_N','EFUSE_FLT_N_1','EFUSE_FLT_N_2') else None
    else: s.at(m,a,W(3),L(n))
s.at(m,'PB0',NC); s.at(m,'PB1',NC)
put(s,'J70=SWD_2x5',337.82,60.96)
s.at('J70','VTREF',W(6),P('+3V3')); s.at('J70','SWDIO',W(2),L('SWDIO')); s.at('J70','SWCLK',W(2),L('SWCLK')); s.at('J70','~{RESET}',W(2),L('NRST')); s.at('J70','GND',W(1),P('GND','r'))
for a in('SWO','TDI','KEY'): s.at('J70',a,NC)
s.text(320,40,'SWD header, 1.27 mm Cortex 10-pin',1.5)
s.pwr((314.96,111.76),'+3V3','u'); s.wire((314.96,111.76),(314.96,116.84)); s.run((314.96,116.84),'r',W(1),S('R70=680'),W(1),S('D70=LEDR'),W(2),L('LED_FAULT_N')); s.text(312,126,'FAULT LED: sunk by PC13 (1.9 mA of its 3 mA rating)',1.5)
s.text(290,150,'Every enable has a pull-down at its load, and the TPS55289 outputs stay off\nuntil written over I2C, so a blank or crashed-at-reset MCU gives no VBUS.\nThe hubs have a fixed SMBus address, so each has its own bus.\nSMB_PU low or floating: hubs start by themselves. SMB_PU high before\nHUB_RST_N rises: hubs wait for the MCU to configure them.',1.5)
s.box(14,204,404,276,'PULL-UPS AND DECOUPLING')
s.bank(33.02,231.14,['C70=100n','C71=100n','C72=4.7u'],'+3V3',dx=15.24); s.bank(86.36,231.14,['C73=100n'],('L','NRST')); s.bank(116.84,231.14,['C74=1u'],('L','HUB_RST_N')); s.bank(147.32,231.14,['R71=100k'],('L','BUCK_EN'))
pu=[('R72=10k','HUB_RST_N'),('R73=10k','BUCK_INT_N'),('R74=10k','PROT_FLT_N'),('R75=10k','EFUSE_FLT_N_1'),('R76=10k','EFUSE_FLT_N_2'),('R77=4.7k','I2C_SCL'),('R78=4.7k','I2C_SDA')]
for k,(r,n) in enumerate(pu):
    x=180.34+k*15.24; put(s,r,x,226.06); s.pwr(s.pin(r.split('=')[0],'1'),'+3V3','u'); s.at(r.split('=')[0],'2',W(1),L(n),d='d')
s.wire((297.18,222.25),(297.18+45.72,222.25)); s.label((297.18,222.25),'SMB_PU','l')
for k,(r,n) in enumerate((('R79=10k','HUB1_SMCLK'),('R80=10k','HUB1_SMDAT'),('R81=10k','HUB2_SMCLK'),('R82=10k','HUB2_SMDAT'))):
    x=297.18+k*15.24; put(s,r,x,226.06); s.at(r.split('=')[0],'2',W(1),L(n),d='d')
# =====================================================================================  ROOT
def root():
    r=Sheet('ROOT','root','USB-C PD hub: overview','A2',[(f'/{ROOT}',lambda x:x)]); r.pwrbase=99
    pages=[('/',1)]; extra=[]
    SF={x.name:(fn,x) for fn,x in SH.items()}
    ss=lambda a,b:{'SS_TX_P':a+'_TX_P','SS_TX_N':a+'_TX_N','SS_RX_P':a+'_RX_P','SS_RX_N':a+'_RX_N','D_P':a+'_D_P','D_N':a+'_D_N'}
    def pdmap(i): 
        d=ss(f'PD{i}',0); d.update({k:f'{k}_{i}' for k in('EFUSE_EN','EFUSE_FLT_N','VCONN1_EN','VCONN2_EN','DISCH','MUX_SEL','VBUS_SNS','LED_CONN','LED_PD')}); d.update(SCL='I2C_SCL',SDA='I2C_SDA',CC1=f'CC1_{i}',CC2=f'CC2_{i}',ADDR='+5V' if i==1 else 'GND'); return d
    h1={'UP_TX_P':'HOST_TX_P','UP_TX_N':'HOST_TX_N','UP_RX_P':'HOST_RX_P','UP_RX_N':'HOST_RX_N','UP_D_P':'HOST_D_P','UP_D_N':'HOST_D_N','RESET_N':'HUB_RST_N','SMCLK':'HUB1_SMCLK','SMDAT':'HUB1_SMDAT'}
    for a in('TX_P','TX_N','RX_P','RX_N','D_P','D_N'): h1['D2_'+a]='CARD_'+a; h1['D3_'+a]='LINK_'+(a if a[0]=='D' else {'TX':'DN','RX':'UP'}[a[:2]]+a[2:])
    # hub 1 port 3 to hub 2 upstream: each 5 Gb/s pair is polarity-swapped so it runs straight between the chips
    h2={'UP_TX_P':'LINK_UP_N','UP_TX_N':'LINK_UP_P','UP_RX_P':'LINK_DN_N','UP_RX_N':'LINK_DN_P','UP_D_P':'LINK_D_P','UP_D_N':'LINK_D_N','RESET_N':'HUB_RST_N','SMCLK':'HUB2_SMCLK','SMDAT':'HUB2_SMDAT','PRTCTL1':'PRTCTL_A2','PRTCTL2':'PRTCTL_A1'}
    for k,q in((1,'USBA2'),(2,'USBA1'),(3,'PD2'),(4,'PD1')):
        for a in('TX_P','TX_N','RX_P','RX_N','D_P','D_N'): h2[f'D{k}_{a}']=f'{q}_{a}'
    def amap(i): d=ss(f'USBA{i}',0); d.update(PRTCTL=f'PRTCTL_A{i}',LED=f'LED_A{i}'); return d
    hm=ss('HOST',0); hm.update(LED='LED_HOST')
    cm=ss('CARD',0); cm={**cm,'SS_TX_P':'CARD_RX_P','SS_TX_N':'CARD_RX_N','SS_RX_P':'CARD_TX_P','SS_RX_N':'CARD_TX_N'}
    LAY=[('POWER','POWER',{},45,40),('MCU','MCU',{},45,80),('HOST','HOST',hm,45,220),('HUB1','HUB1',h1,175,40),('CARD','CARD',cm,175,220),('HUB2','HUB2',h2,305,40),('PD1','PD',pdmap(1),435,40),('PD2','PD',pdmap(2),435,140),('USBA1','USBA',amap(1),435,240),('USBA2','USBA',amap(2),435,290)]
    pg=2
    for nm,key,mp,X,Y in LAY:
        X=round(X/2.54)*2.54; Y=round(Y/2.54)*2.54
        fn,x=SF[key]; pins=list(x.hier.items()); 
        half=(len(pins)+1)//2 if len(pins)>3 else 0
        if len(pins)>3: Lp,Rp=pins[:half],pins[half:]
        else: Lp,Rp=[],pins
        w=66.04; h=(max(len(Lp),len(Rp))+1)*2.54+2.54
        u=uid('sheetsym',nm); o=[f'(sheet (at {f(X)} {f(Y)}) (size {f(w)} {f(h)}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (stroke (width 0.2) (type solid)) (fill (color 255 255 225 1.0)) (uuid "{u}") (property "Sheetname" "{nm}" (at {f(X)} {f(Y-0.7)} 0) (effects (font (size 1.8 1.8) (bold yes)) (justify left bottom))) (property "Sheetfile" "{fn}" (at {f(X)} {f(Y+h+0.6)} 0) (effects (font (size 1.27 1.27)) (justify left top)))']
        for side,Q in((0,Lp),(1,Rp)):
            for k,(pn,sh) in enumerate(Q):
                px=X+side*w; py=Y+2.54*(k+1)+1.27-1.27
                o.append(f'(pin "{pn}" {sh} (at {f(px)} {f(py)} {180 if side==0 else 0}) (effects (font (size 1.27 1.27)) (justify {"left" if side==0 else "right"})) (uuid "{uid("sp",nm,pn)}"))')
                net=mp.get(pn,pn); d='l' if side==0 else 'r'
                r.run((px,py),d,*((W(7),P(net,d)) if net in('+5V','GND') else (W(2),L(net))))
        o.append(f'(instances (project "{PROJ}" (path "/{ROOT}" (page "{pg}")))))'); extra.append(' '.join(o)); pg+=1
    r.text(40,20,'USB-C PD HUB  24 V / 6 A in, 2 x USB-C PD 45 W, 2 x USB-A 5 V 1.5 A CDP, SD card reader',3,True)
    r.text(40,330,'5 Gb/s polarity: LINK_UP and LINK_DN are swapped P/N between the hubs, and both lanes of a USB-C PD port are inverted in its CC2 orientation (computer port: TX2 and RX lanes).\nUSB 3.2 receivers detect and correct inverted lanes during link training. USB 2.0 pairs are never inverted.',2)
    return r.render(PROJ,root=True,pages=pages,extra='\n'.join(extra))
