import sys
sys.path.insert(0,'design')
from layout import *
d=json.load(open('dist/autorouter-debug/phase-0.input.simple-route.json'))
d.update(minViaPadDiameter=.4,min_via_pad_diameter=.4,minViaDiameter=.4,nominalTraceWidth=.105)
d['obstacles']=[];d['connections']=[]
for k,p in pads.items():
 d['obstacles'].append(dict(type='rect',layers=layers if p['drill'] else ['top'],center=dict(x=p['x'],y=p['y']),width=p['w'],height=p['h'],connectedTo=[p['net']]))
for h in of('pcb_hole'):
 r=h['hole_diameter']+.4
 d['obstacles'].append(dict(type='rect',layers=layers,center=dict(x=h['x'],y=h['y']),width=r,height=r,connectedTo=[]))
for n,ps in sorted(term.items(),key=lambda x:(not hs(x[0]),len(x[1]))):
 w={'default':.1,'power':.16,'gnd':.12,'feed':1.8,'ss':.19}[category(n)]
 d['connections'].append(dict(name=n,width=w,nominalTraceWidth=w,pointsToConnect=[dict(x=pads[p]['x'],y=pads[p]['y'],layer='top',pointId=pads[p]['id'],pcb_port_id=pads[p]['id']) for p in ps]))
json.dump(d,open('work/krt.json','w'))
