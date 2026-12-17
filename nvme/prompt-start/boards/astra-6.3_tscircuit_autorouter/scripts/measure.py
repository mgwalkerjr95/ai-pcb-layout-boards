"""Measure actual tscircuit centerlines. No modifications to copper."""
import sys, json, math, csv, collections
from pathlib import Path
def measure(file,export=False):
 data=json.load(open(file))
 def records(t):return [a for a in data if a["type"]==t]
 nets={a['source_net_id']:a['name'] for a in records('source_net')}
 lengths=collections.Counter()
 vias=collections.Counter()
 widths=collections.defaultdict(set)
 layers=collections.defaultdict(set)
 segments=[]
 for t in records('pcb_trace'):
  n=nets[t['connection_name']]
  r=t['route']
  for a,b in zip(r,r[1:]):
   if a['route_type']=='via':vias[n]+=1
   if a['route_type']!='wire' or b['route_type']!='wire':continue
   length=math.hypot(b['x']-a['x'],b['y']-a['y'])
   if length<1e-6:continue
   layers[n].add(a['layer'])
   widths[n].add(round(a['width'],4))
   lengths[n]+=length
   segments.append([n,t['pcb_trace_id'],a['layer'],a['width'],round(length,5),a['x'],a['y'],b['x'],b['y']])
 result=[]
 for name,legs in [('USB TX1',['UT1','TX1']),('USB TX2',['UT2','TX2']),('USB RX1',['UR1']),('USB RX2',['UR2']),('PCIe TX0',['PT0','PET0']),('PCIe TX1',['PT1','PET1']),('PCIe RX0',['PR0']),('PCIe RX1',['PR1']),('Reference',['CLK'])]:
  lens=[];counts=[];sides=[]
  for sign in 'PN':
   lens.append(sum(lengths[p+sign] for p in legs))
   counts.append(sum(vias[p+sign] for p in legs))
   sides.append('/'.join(sorted(set().union(*(layers[p+sign] for p in legs)))))
  result.append([name,*map(lambda x:round(x,3),lens),round(abs(lens[0]-lens[1]),3),*counts,*sides])
 print(file, len(records('pcb_trace')),len(records('pcb_via')),collections.Counter(a['type'] for a in data if a['type'].endswith('_error')))
 print('skew',*[r[3] for r in result], 'IS vias',sum(r[4]+r[5] for r in result),'inner1 length (non-return)',round(sum(r[4] for r in segments if r[2]=='inner1' and r[0]!='GND'),2))
 print('power',[(n,round(lengths[n],1),vias[n],min(widths[n],default=0),max(widths[n],default=0)) for n in ['VBUS','V3V3','SW']])
 if export:
  for filename,header,rows in [('pairs','Pair,P planar mm,N planar mm,Abs delta mm,P vias,N vias,P layers,N layers',result),('segments','Net,Trace,Layer,Width mm,Length mm,X1,Y1,X2,Y2',segments)]:
   with open('release/'+filename+'.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(header.split(','));w.writerows(rows)
if __name__=='__main__':
 for path in sys.argv[1:]:measure(path)
 if len(sys.argv)==1:measure('dist/index/circuit.json',True)
