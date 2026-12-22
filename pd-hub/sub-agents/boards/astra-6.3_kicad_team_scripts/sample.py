from design import *
passive('R100','10k','0402',10,10,'+5V','GND')
passive('C100','1u','0402',10,12,'+5V','GND',90,'B')
part('U800','cpu','Package_QFP:LQFP-48_7x7mm_P0.5mm',20,20,{1:'GND',4:'+5V'},rot=90)
