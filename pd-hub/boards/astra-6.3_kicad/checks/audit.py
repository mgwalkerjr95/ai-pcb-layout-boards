"""Run from anywhere with Python 3.10+. Check saved KiCad 10 tracks and CAM exports."""
import csv, collections, math, json, re
from pathlib import Path
checks=Path(__file__).resolve().parent
root=checks.parent
pcb=(root/'Strait.kicad_pcb').read_text()
segments=collections.defaultdict(list)
vias=collections.Counter()
for kind,block in re.findall(r'\n\t(segment|via)\n(.*?)\n\t\)',pcb.replace('(segment\n','segment\n').replace('(via\n','via\n'),re.S):
 def field(k):return re.search(r'\('+k+r' ([^)]*)\)',block)[1].strip('"')
 net=field('net')
 if kind=='via':
  assert field('drill')=='0.15' and field('size')=='0.35' and field('capping')==field('filling')=='yes'
  vias[net]+=1
 else:
  a,b=[tuple(map(float,field(k).split())) for k in ('start','end')]
  segments[net].append((math.dist(a,b),float(field('width')),field('layer')))
assert sum(vias.values())==841
print(sum(map(len,segments.values())),'track segments,',sum(vias.values()),'filled and capped vias')
hs='HD SDD XD A1D A2D C1D C2D'.split()
stems=sorted(n[:-2] for n in segments if n.endswith('_P'))
assert {i[:-2] for i in segments if i.endswith('_N')}==set(stems)
tot=regular=back=0
ss=[]
with open(checks/'Pairs.csv','w',newline='') as f:
 out=csv.writer(f)
 out.writerow(['Link','Section','P mm','N mm','Abs difference mm','P vias','N vias','Front both mm','Back both mm','Min width mm','Both at 0.245 mm (%)'])
 for stem in stems:
  p,n=stem+'_P',stem+'_N'
  a,b=segments[p],segments[n]
  length=lambda items:sum(i[0] for i in items)
  dp,dn=length(a),length(b)
  delta=abs(dp-dn)
  wide=length(i for i in a+b if i[1]==.245)
  top,bot=[length(i for i in a+b if i[2]==layer+'.Cu') for layer in 'FB']
  usb2=stem in hs
  if not usb2:
   assert abs(top+bot-dp-dn)<.0001 and vias[p]==vias[n]
   tot+=dp+dn
   regular+=wide
   back+=bot
   ss.append((delta,stem))
  out.writerow(['USB 2.0' if usb2 else '5 Gb/s',stem,*[round(x,4) for x in (dp,dn,delta)],vias[p],vias[n],round(top,4),round(bot,4),min(i[1] for i in a+b),round(100*wide/(dp+dn),3)])
print(len(ss),'SuperSpeed sections, max planar delta %.4f mm on %s'%max(ss))
print('SuperSpeed planar length %.3f mm, %.2f%% at nominal width, %.2f%% on bottom'%(tot,100*regular/tot,100*back/tot))
fab=root/'Fab'
job=json.loads((fab/'Strait-job.gbrjob').read_text())
assert job['GeneralSpecs']['LayerNumber']==4
assert len(job['FilesAttributes'])==11
for item in job['FilesAttributes']:
 file=fab/item['Path']
 s=file.read_text()
 assert s.strip().endswith('M02*') and 'D01*' in s or s.strip().endswith('M02*') and 'D03*' in s
 print(file.name,item['FileFunction'],file.stat().st_size,'bytes')
assert re.findall(r'^X(-?\d+)Y(-?\d+)D0[12]',(fab/'Strait-Edge_Cuts.gm1').read_text(),re.M)==[('0','0'),('100000000','0'),('100000000','-80000000'),('0','-80000000'),('0','0')]
print('Closed 100 x 80 mm profile, coordinates in 1 nm units')
for name in ('PTH','NPTH'):
 s=(fab/('Strait-'+name+'.drl')).read_text()
 assert s.strip().endswith('M30') and 'METRIC' in s
 print(name,'metric Excellon end marker OK')
assert 'T4C3.200' in s and 'T4\nX4.0Y-4.0\nX4.0Y-76.0\nX96.0Y-4.0\nX96.0Y-76.0' in s
print('Four 3.2 mm unplated holes 4 mm from edges')
bom=list(csv.DictReader((root/'BOM.csv').open(encoding='utf-8-sig')))
refs=[r for line in bom for r in line['Designator'].split(',')]
assert len(set(refs))==len(refs)==sum(int(r['Qty']) for r in bom)
assert set(refs)|{'H1','H2','H3','H4'}==set(re.findall(r'\(property "Reference" "([^"]+)"',pcb))
print(len(bom),'BOM lines,',len(refs),'placements plus H1 to H4')
