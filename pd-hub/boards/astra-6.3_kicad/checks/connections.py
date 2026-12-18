"""Audit the schematic netlist with Python 3 after a KiCad XML export."""
from pathlib import Path
import xml.etree.ElementTree as ET
root=ET.parse(Path(__file__).with_name('Nets.xml'))
nets={n.get('name'):{p.get('ref')+'.'+p.get('pin') for p in n} for n in root.findall('nets/net')}
values={c.get('ref'):c.findtext('value') for c in root.findall('components/comp')}
def check(net,pins,exact=False):
 want=set(pins.split())
 assert want<=nets[net] and (not exact or want==nets[net]),(net,want,nets[net])
check('VBUS_PC','J3.A4 J3.A9 J3.B4 J3.B9 D16.1 R16.1 R21.1',True)
check('GND','D16.2 R22.2 U5.4')
check('HOST_OK','R21.2 R22.1 U4.17 U6.37',True)
for i,name in enumerate(('DETMID','DET2','DET3','DET4','DET')):
 check(name,'R%d.2 '%(16+i)+('R%d.1'%(17+i) if i<4 else 'U5.5'),True)
assert [values['R'+str(i)] for i in range(16,23)]==['200kΩ']*4+['100kΩ','49.9kΩ','100kΩ']
print('J3 VBUS pin set, D16, both sense networks, U5 role strap OK')
for i in [1,2]:
 check('VBUS'+str(i),' '.join('J%d.%s'%(4+i,k) for k in ['A4','A9','B4','B9'])+' U%d.8'%(8+i*3))
 check('A%dV'%i,'J%d.1 U%d.4'%(6+i,15+i*2))
 for m,p in enumerate([(28,27),(38,40)][i-1]):
  check('CC%d%s'%(i,'AB'[m]),'U4.%d U%d.%d'%(p,8+i*3,[2,4][m]))
  check('C%dCC%d'%(i,m+1),'J%d.%s5 U%d.%d'%(4+i,'AB'[m],8+i*3,[13,11][m]))
print('Four distinct VBUS outputs and two protected UCPD channels OK')
for idx,sign in enumerate('PN'):
 def pair(name,ref,pin,step=1):check(name+'_'+sign,ref+'.'+str(pin+idx*step))
 for a,b,c,d,port,ref in [('HD','HT','HR','U6',45,'J3'),('SDD','SDT','SDRC','U6',1,'U8'),('C1D','C1T','C1R','U6',8,'J5'),('C2D','C2T','C2R','U6',17,'J6'),('XD','XT','XRC','U6',24,'U7'),('A1D','A1T','A1R','U7',1,'J7'),('A2D','A2T','A2R','U7',8,'J8')]:
  pair(a,d,port)
  pair(b,d,port+2)
  pair(c,d,port+(6 if a=='XD' else 5),-1 if a=='XD' else 1)
  if ref in ('J3','J5','J6'):
   for k in 'AB':check(a+'_'+sign,ref+'.'+k+str(6+idx))
  elif ref in ('J7','J8'):
   pair(a,ref,3,-1);pair(b+'C',ref,9,-1);pair(c,ref,6,-1)
 for name,ref,pin,step in [('SDD','U8',32,-1),('SDR','U8',2,-1),('SDTC','U8',5,-1),('XD','U7',45,1),('XR','U7',47,1),('XTC','U7',51,-1)]:pair(name,ref,pin,step)
 for stem,ic,j in [('H','U5','J3'),('C1','U10','J5'),('C2','U13','J6')]:
  for name,pin,step in [('T',7 if stem=='H' else 8,-1),('R',10 if stem=='H' else 4,-1),('T1',16 if stem=='H' else 12,1),('R1',14,1),('T2',21 if stem=='H' else 17,-1),('R2',19,-1)]:pair(stem+name,ic,pin,step)
  for t,k in enumerate('AB'):
   check(stem+'T'+str(t+1)+'C_'+sign,j+'.'+k+str(2+idx))
   check(stem+'R'+str(2-t)+'_'+sign,j+'.'+k+str(11-idx))
 for stem in 'HT1 HT2 C1T1 C1T2 C2T1 C2T2 SDT SDR XT XR A1T A2T'.split():
  one,two=[{p.split('.')[0] for p in nets[stem+x+'_'+sign] if p.startswith('C')} for x in ('','C')]
  assert len(one)==1 and one==two and values[next(iter(one))]=='100nF 16V'
print('Seven USB 2.0 and SuperSpeed links, orientation branches, 24 series capacitors match expected pin lists')
print('Static pin-set checks only. Does not model component internals, firmware states, leakage or analog performance.')
