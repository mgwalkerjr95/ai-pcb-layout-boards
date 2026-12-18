"""Interchange with local Specctra tools. Units in circuit JSON are mm."""
import json,math,re,collections,os
db=json.load(open('design/hub.json'))
parts=db['parts']
byref={m['ref']:m for m in parts}
cj=json.load(open(os.getenv('CJ','dist/index/circuit.json')))
def of(t):return [i for i in cj if i['type']==t]
def idx(t):return {i[t+'_id']:i for i in of(t)}
sources=idx('source_component')
ports=idx('source_port')
nets=idx('source_net')
traces={i['connected_source_port_ids'][0]:i for i in of('source_trace')}
netname=lambda t:nets[t['connected_source_net_ids'][0]]['name']
mapped={};pads={};term=collections.defaultdict(list)
for i in of('pcb_port'):
 p=ports[i['source_port_id']]; r=sources[p['source_component_id']]['name']
 m=byref[r];pin=m['pins'][p['pin_number']-1];name=r+'-'+str(p['pin_number'])
 n=netname(traces[i['source_port_id']]) if i['source_port_id'] in traces else '-'
 assert n==pin['net'] and abs(i['x']-m['x']-pin['x'])<.001 and abs(i['y']-m['y']-pin['y'])<.001,(name,n,pin,i)
 mapped[i['pcb_port_id']]=name
 pads[name]=dict(pin,x=i['x'],y=i['y'],id=i['pcb_port_id'])
 if n!='-':term[n].append(name)
assert len(mapped)==sum(len(m['pins']) for m in parts)
print('Matched source net and physical position for',len(pads),'pins,',len(term),'nets.')
layers=['top','inner1','inner2','bottom']
def hs(n):return re.search('(TX|RX|RAW|RET|T1|T2|R1|R2)[PN]$',n)!=None
planes={'GND':('inner1',-49.6,-39.6,49.6,39.6),'VIN':('inner2',8,-6,49.6,39.6),'V5':('inner2',-49.6,-39.6,7.55,39.6)}
def category(n):
 if hs(n):return 'ss'
 if n in ('JACK','FUSED'):return 'feed'
 if n in ('BUCK0','BUCK1','VIN','V5','V12','V33','CORE_SW') or re.fullmatch('[AC][12](BUS|SRC|OUT|SW1|SW2)',n):return 'power'
 if n=='GND':return 'gnd'
 return 'default'

def apply_stock():
 if not os.path.exists('design/sourcing.json'):return
 codes=json.load(open('design/sourcing.json'))
 for component in sources.values():
  if component['name'] in codes:component['supplier_part_numbers']={'jlcpcb':[codes[component['name']]]}
apply_stock()
