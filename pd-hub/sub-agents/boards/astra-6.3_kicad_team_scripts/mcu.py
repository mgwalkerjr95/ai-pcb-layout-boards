"""Dual UCPD source and status interface. See mcu.md for usage."""
from design import *

# DS13560 Rev 6 figure 5, GP pinout (no N suffix).
labels = """
 PC13 PC14 PC15 VBAT VREF+ VDD/VDDA VSS/VSSA PF0 PF1 PF2/NRST PA0/IN0 PA1/IN1
 PA2 PA3 PA4 PA5 PA6/I2C3_SDA PA7/I2C3_SCL PB0/IN8 PB1/IN9 PB2 PB10/I2C2_SCL PB11/I2C2_SDA PB12
 PB13 PB14 PB15/UCPD1_CC2 PA8/UCPD1_CC1 PA9/UCPD1_DBCC1 PC6 PC7 PA10/UCPD1_DBCC2 PA11 PA12 PA13/SWDIO PA14/SWCLK
 PA15 PD0/UCPD2_CC1 PD1/UCPD2_DBCC1 PD2/UCPD2_CC2 PD3/UCPD2_DBCC2 PB3 PB4 PB5 PB6 PB7 PB8 PB9
""".split()
mcu_pins = [
 None, None, None, '+3V3', '+3V3', '+3V3', 'GND', None, 'LED_A1', 'NRST', 'C1_VSENSE', 'C1_ISENSE',
 'C1_SEL','C1_OEn','LED_C1','LED_PD1','HUB_SDA','HUB_SCL','C2_VSENSE','C2_ISENSE','LED_A2','PD_SCL','PD_SDA','LED_PD2',
 'LED_C2','C2_SEL','C2_UCC2','C2_UCC1','GND','C2_OEn','C2_EN','GND','C2_FLTn',None,'SWDIO','SWCLK',
 None,'C1_UCC1','GND','C1_UCC2','GND',None,None,'C1_EN','C1_FLTn','LED_FAULT','LED_HOST','HOST_DET'
]
assert len(labels)==len(mcu_pins)==48
part('U800','STM32G0B1CBT6','Package_QFP:LQFP-48_7x7mm_P0.5mm',58.5,13,mcu_pins,
     mpn='STM32G0B1CBT6',lcsc='C2847904',names=labels,desc='Dual UCPD source and indicator controller',
     url='https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf')

part('J800','SWD','Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical',61.5,2.5,
     ['+3V3','SWDIO','GND','SWCLK','GND',None,None,None,'GND','NRST'],rot=-90,
     names=['VTref','SWDIO','GND','SWCLK','GND','NC','KEY','NC','GNDdet','NRST'],
     mpn='127PZ-2x5P-V-H1.0-PA3.8-PC2.3',lcsc='C54930110',
     desc='SWD 2x5 1.27 mm vertical male header, remove pin 7 for keyed cable',url='https://jlcpcb.com/partdetail/C54930110')

for ref,x,y,rail,side,desc in [
 ('C800',52.85,13,'+3V3','F','VDD bypass'),('C801',54.35,12.3,'+3V3','B','VREF+ bypass'),
 ('C802',52.85,15.5,'NRST','F','Reset filter')]:
    passive(ref,'100n 16V','0402',x,y,rail,'GND',-90,side,mpn='CL05B104KO5NNNC',lcsc='C1525',desc=desc)
passive('C803','4.7u 16V','0603',56.2,12.5,'+3V3','GND',-90,'B',mpn='CL10A475KO8NNNC',lcsc='C19666',desc='VDD bypass')
passive('C804','1u 25V','0402',53.05,12.3,'+3V3','GND',-90,'B',mpn='CL05A105KA5NQNC',lcsc='C52923',desc='VREF+ bypass')
for i,n in enumerate(['PD_SCL','PD_SDA']):
    passive('R'+str(810+i),'2.2k','0402',60.25+i*1.25,17,n,'+3V3',90,'B',mpn='0402WGF2201TCE',lcsc='C25879',desc='UCPD peripherals pull-up')

indicators=[
 ('+3V3',52.6,'Green','Power'),
 ('LED_FAULT',54.5,'Red','Fault'),
 ('LED_HOST',38,'Green','Host present'),
 ('LED_C1',21,'Green','C1 attached'),
 ('LED_PD1',23,'Yellow','C1 PD contract'),
 ('LED_A1',30,'Green','A1 link'),
 ('LED_A2',70,'Green','A2 link'),
 ('LED_PD2',77,'Yellow','C2 PD contract'),
 ('LED_C2',79,'Green','C2 attached')]
colors={'Green':('KT-0603YG','C2289'),'Yellow':('KT-0603Y','C2287'),'Red':('KT-0603R','C2286')}
for i,(source,x,color,legend) in enumerate(indicators):
    y,dy,rot=(2.15,2.65,-90) if i<3 else (77.85,-2.65,90)
    mpn,lcsc=colors[color]
    anode=f'D{800+i}_A'
    passive(f'D{800+i}',color,'0603',x,y,'GND',anode,rot,mpn=mpn,lcsc=lcsc,desc=legend,url='https://jlcpcb.com/partdetail/'+lcsc)
    passive(f'R{800+i}','1k','0402',x,y+dy,anode,source,rot,mpn='0402WGF1001TCE',lcsc='C11702',desc=legend+' LED ballast')
