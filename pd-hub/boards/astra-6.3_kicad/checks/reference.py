"""Compare SuperSpeed trace centerlines with saved inner zone fills. Requires Shapely 2."""
from pathlib import Path
import re,collections,csv
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
checks=Path(__file__).resolve().parent
pcb=(checks.parent/'Strait.kicad_pcb').read_text()
fills=collections.defaultdict(list)
for zone in pcb.split('\n\t(zone\n')[1:]:
 net,layer=re.search(r'\(net "(.*?)"\)\s+\(layer "(.*?)"\)',zone).groups()
 if layer not in ('In1.Cu','In2.Cu'):continue
 for block in zone.split('(filled_polygon')[1:]:
  pts=re.findall(r'\(xy ([-.0-9]+) ([-.0-9]+)\)',block.split('\n\t\t)')[0])
  if len(pts)>2:fills[layer,net].append(Polygon([(float(x),float(y)) for x,y in pts]).buffer(0))
planes={k:unary_union(v) for k,v in fills.items()}
traces=collections.defaultdict(list)
for block in pcb.split('\n\t(segment\n')[1:]:
 def field(k):return re.search(r'\('+k+r' ([^)]*)\)',block)[1].strip('"')
 net=field('net')
 if not net.endswith(('_P','_N')) or net[:-2] in 'HD SDD XD A1D A2D C1D C2D'.split():continue
 traces[field('layer'),net].append(LineString([tuple(map(float,field(k).split())) for k in ('start','end')]))
with open(checks/'PlaneCoverage.csv','w',newline='') as f:
 out=csv.writer(f)
 out.writerow(['Signal layer','Net','Total mm','In1 GND mm','In2 V5 mm','In2 VIN24 mm','In2 V12 mm','No adjacent fill mm incl antipads'])
 for (layer,net),lines in sorted(traces.items()):
  line=unary_union(lines)
  coverage=[planes[l,n].intersection(line).length if layer==s else 0 for l,n,s in [('In1.Cu','GND','F.Cu'),('In2.Cu','V5','B.Cu'),('In2.Cu','VIN24','B.Cu'),('In2.Cu','V12','B.Cu')]]
  out.writerow([layer,net,*[round(a,3) for a in (line.length,*coverage,line.length-sum(coverage))]])
