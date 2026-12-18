from design import *
from xml.etree import ElementTree as et
groups=collections.defaultdict(list)
for sec,r,val,fn,f,n,nm,ps,x,y,a,b,c in parts:
 if r.startswith('H'):continue
 groups[val,fn,f].append(r)
codes={'PJ-063AH':22434582,'12401548E4-2A':5189618,'Red':2286,'Green':2289,'Blue':2288,'AO4406A-VB':693290,'SMBJ24A':47345830,'PESD24VS1UB':85382,'PESD5V0S1UB':330097,'8A 32V':206974,'2.2uH':49340442,'25MHz 10pF':516567,'100n':1525,'1u':52923,'4.7n':1538,'47p':1567,'15p':1548,'10u 10V':15850,'10u 35V':597580,'22u 16V':100086,'150u 10V':242018,'22u 10V':98190,'4.7u':19666,'1u 10V':15849,'1u 35V':28323,'1k':11702,'10k':25744,'100k':25741,'200k':25764,'20k':25765,'22':25092,'680':25130,'12k':25752,'15k':25756,'2.2k':25879,'10m 1% 0.5W':601085,'30m 1% 0.25W':2908325}
mpn={22434582:'PJ-063AH',5189618:'12401548E4#2A',2289:'KT-0603YG',2286:'KT-0603R',2288:'KT-0603B',206974:'0440008.WR',49340442:'ZBJTC322512-2R2MT',516567:'3S25000068',1525:'CL05B104KO5NNNC',52923:'CL05A105KA5NQNC',1538:'0402B472K500NT',1567:'0402CG470J500NT',1548:'0402CG150J500NT',15850:'CL21A106KAYNNNE',597580:'12105C106KAT2A',100086:'CL32A226MOJNNNE',242018:'10CE150AX',98190:'CL21A226MOQNNNE',19666:'CL10A475KO8NNNC',15849:'CL10A105KB8NNNC',28323:'CL21B105KBFNNNE',960916:'CL05B104KB5NNNC',14663:'CC0603KRX7R9BB104',601085:'HoYH1206-1W-10mR-1%',2908325:'HoLR1206-1W-30mR-1%-15ppm'}
inv={}
for l in open('stock'):
 a=l.split()
 if a[-2] in ('InStock','OutOfStock'):inv[int(a[0])]=a[-2]
o=open('BOM.csv','w');wr=csv.writer(o);wr.writerow(['References','Qty','Value or minimum rating','Footprint','MPN or selection spec','JLCPCB','Availability check','Catalog URL'])
count=collections.Counter()
for (v,fn,f),rr in sorted(groups.items(),key=lambda z:z[1][0]):
 i=f if type(f)==int else codes.get(v)
 if v=='100n 50V':i=960916 if '0402' in fn else 14663
 part=mpn.get(i,v)
 if fn.startswith('R_0402'):part=v+' ohm 1% thick film'
 if v.startswith('22u 35V'):part='22 uF >=35 V X5R/X7R verify effective C'
 if v=='Cortex SWD':part='2x5 vertical 1.27 mm male'
 if v.startswith('6.8uH'):part='XAL7030-682MEC'
 if v.startswith('4.7uH'):part='XAL7030-472MEC'
 status={626713:'Zero stock in catalog snapshot',165155:'Listed, availability ambiguous',601085:'Stock indicated',49340442:'Stock indicated'}.get(i,{'InStock':'Stock indicated','OutOfStock':'Out of stock'}.get(inv.get(i),'Catalog / recheck' if i else 'External / unverified'))
 count[status]+=len(rr)
 wr.writerow([' '.join(rr),len(rr),v,fn,part,'C'+str(i) if i else '',status,'https://jlcpcb.com/partdetail/C'+str(i) if i else ''])
print(len(groups),count,sum(count.values()))
with open('pin-map.csv','w') as o:
 wr=csv.writer(o);wr.writerow(['Ref','Pin','Function','Net'])
 for t in parts:
  if t[1][0] in 'UJQ':
   for k,s in t[5].items():wr.writerow([t[1],k,t[6].get(k,''),s])
xml=et.parse('test.xml')
for nt in xml.findall('.//nets/net'):
 s=nt.get('name')
 if s.startswith('unconnected-'):continue
 pads={(r,k) for _,r,_,_,_,n,*_ in parts for k,v in n.items() if v==s}
 assert pads=={(nd.get('ref'),nd.get('pin')) for nd in nt},s
print('Netlist cross-check passed')
