from mfg import *
import xml.etree.ElementTree as ET,sys
from collections import Counter,defaultdict
from zipfile import ZipFile,ZIP_DEFLATED
base=Path('..')
check=base/'Checks'
fab=base/'Fabrication'
def table(fn,header,rows):
 with open(fn,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(header.split('|'));w.writerows(rows)
def num(r):return (r[0],int(r[1:]))
report=[]
def ok(s):report.append(s);print(s)
source=check/'Atlas.xml'
xml=ET.parse(source)
nets={e.get('name'):{t.get('ref')+'.'+t.get('pin') for t in e.findall('node')} for e in xml.findall('nets/net')}
comps={i.get('ref'):i for i in xml.findall('components/comp')}
pcb=(out/'Atlas.kicad_pcb').read_text()
assert set(parts)==set(comps)==set(re.findall(r'\(property "Reference" "(\w+)"',pcb))
sn={p.r+'.'+p.i:p.n for p in pads if p.i and p.n!='-'}
for n,nds in nets.items():
 if n.startswith('unconnected-'):continue
 assert nds=={i for i,j in sn.items() if j==n},(n,nds)
assert set(sn.values())=={n for n in nets if not n.startswith('unconnected-')}
ok('302 schematic and PCB references agree. This includes four M3 hole footprints.')
b=json.load(open('brand.json'))
def compval(c,k):
 return next(t.text for t in c.findall('.//field') if t.get('name')==k)
buckets=defaultdict(list);pos=[]
for r,o in sorted(parts.items(),key=lambda it:num(it[0])):
 if r.startswith('H'):continue
 assert o.lc==compval(comps[r],'LCSC') and o.mpn==compval(comps[r],'MPN')==b[o.lc]['componentModelEn'],r
 buckets[o.lc].append(o)
 pos.append([r,f'{o.x:.4f}',f'{80-o.y:.4f}',('Top','Bottom')[o.z],o.a%360,o.mpn,o.lc,o.fp,'Mixed / through' if any(p.i and p.d for p in o.ps) else 'SMD'])
bom=[]
for lc,oset in buckets.items():
 o=oset[0];q=len(oset);t=b[lc];ns=t['stockCount']
 assert all(a.fp==o.fp for a in oset)
 v=sorted(set(a.v for a in oset))
 if lc=='C1525':v=['100n 16V']
 if lc=='C99548':v=['7A']
 if lc=='C3911753':v=['6.8uH']
 row=[', '.join(k.r for k in oset),q,' / '.join(v),o.fp,t['componentBrandEn'],o.mpn,lc,ns,('SOURCE SEPARATELY' if ns<q else 'In stock'),t['componentSpecificationEn'],'https://jlcpcb.com/partdetail/'+lc]
 bom.append(row)
bom.sort(key=lambda row:(row[8]=='In stock',num(row[0].split(',')[0])))
header='Designator|Quantity|Value|Footprint|Manufacturer|Manufacturer part number|LCSC Part #|JLCPCB count 2026-12-18|Status for 1 PCB|Catalog package|Catalog link'
table(base/'Atlas-BOM.csv',header,bom)
table(check/'Sourcing-exceptions.csv',header,[r for r in bom if r[8]!='In stock'])
table(base/'Atlas-Placement.csv','Designator|Mid X|Mid Y|Layer|Rotation|MPN|LCSC Part #|Footprint|Mount',pos)
ok(f'{len(pos)} placements and {len(bom)} BOM items checked against the schematic and catalog. {sum(r[8]!="In stock" for r in bom)} shortages for one board.')
assert nets['PC_VBUS']=={'J2.A4','J2.A9','J2.B4','J2.B9','C21.1','D5.1','R11.1','R12.1'}
assert nets['PC_DET']=={'R11.2','U4.5'} and nets['PC_VALID']=={'R12.2','R13.1','U5.37'}
assert {'D5.2','C21.2','R13.2','U4.4'}<=nets['GND']
ok('PC_VBUS has no local supply or port-source connection. U4 PORT is grounded for UFP mode.')
for n in ['PC_VBUS','PC_DET','PC_VALID']:ok('  '+n+'     '+' '.join(sorted(nets[n])))
for j in [1,2]:
 c='C'+str(j);a='A'+str(j)
 assert {f'J{j+4}.'+i for i in ['A4','A9','B4','B9']}<=nets[c+'_BUS']
 assert {f'J{j+2}.1',f'U{j+8}.1'}<=nets[a+'_5V']
 for n in [c+'_BUS',a+'_5V']:
  ok('  '+n+'     '+' '.join(sorted(nets[n])))
for n in ('PCD','CASD','C1D','C2D','SDD','A1D','A2D'):
 for s in ('_P','_N'):
  assert all(p.name.endswith('+' if s=='_P' else '-') for p in pads if p.n==n+s and p.r[0]!='D')
ok('All seven USB 2.0 links have straight D+ and D- polarity. The four external VBUS supplies are distinct.')
for r in range(123,141):
 p=parts['C'+str(r)]
 assert p.v.startswith('100n') and p.ps[0].n[:-3]==p.ps[1].n[:-2] and p.ps[0].n[-2:]==p.ps[1].n[-2:]
ok('18 transmitter coupling capacitors C123 through C140 connect nine P/N pairs in series.')
track=[];vias=[]
for s in re.findall(r'\n\t\(segment\n(.*?)\n\t\)',pcb,flags=re.S):
 x,y,X,Y,w,z,n=re.search(r'\(start (\S+) ([^\)]+)\)\s+\(end (\S+) ([^\)]+)\)\s+\(width ([^\)]+)\)\s+\(layer "(.*?)"\)\s+\(net "(.*?)"\)',s).groups()
 track.append((n,z,float(w),float(x),float(y),float(X),float(Y)))
for s in re.findall(r'\n\t\(via\n(.*?)\n\t\)',pcb,flags=re.S):
 assert '(capping yes)' in s and '(filling yes)' in s and '(drill 0.2)' in s
 vias.append(re.search(r'\(net "(.*?)"\)',s).group(1))
assert len(track)==len(fix) and len(vias)==len(vfix)
ok(f'Saved layout contains {len(track)} straight copper segments and {len(vias)} filled and capped vias specified at 0.20 mm drill.')
rows=[];usb2=[]
for n in sorted({m[:-2] for m,z,*_ in track if m.endswith('_P')}):
 lengths=[];counts=[];pts=[];layers=set();widths=set();is2=n.endswith('D')
 for sign in ('_P','_N'):
  nn=n+sign
  counts.append(vias.count(nn))
  lengths.append(sum(hypot(X-x,Y-y) for m,z,w,x,y,X,Y in track if m==nn))
  pts.append(' / '.join(f'{p.r}.{p.i} {p.name}' for p in pads if p.n==nn and not p.r.startswith('D')))
  for m,z,w,x,y,X,Y in track:
   if m==nn:layers.add(z);widths.add(w)
 if not is2:assert layers<={'F.Cu','B.Cu'} and counts[0]==counts[1] and all(w in (.246,.19,.23) for w in widths)
 kind='USB 2.0' if is2 else ('SS pre-cap' if n.endswith('C') else 'SS')
 row=[n,kind,*(round(x,4) for x in lengths),round(abs(lengths[0]-lengths[1]),4),*counts,' + '.join(sorted(layers)),', '.join(f'{w:.3f}' for w in sorted(widths)),('Inverted' if n in swaps else 'Straight'),*pts]
 (usb2 if is2 else rows).append(row)
assert len(rows)==35 and len(usb2)==7
table(check/'USB-pairs.csv','Net stem|Section|P track mm|N track mm|Difference mm|P vias|N vias|Layers|Widths mm|Section polarity|P connections excluding ESD|N connections excluding ESD',rows+usb2)
ok('35 SuperSpeed paired sections including nine transmitter launches. Equal P/N via counts in each section.')
ok(f'Maximum SuperSpeed section mismatch is {max(a[4] for a in rows):.4f} mm. Lengths are track centerlines, excluding components and via barrels.')
ok('Intentional SuperSpeed section polarity reversals are '+', '.join(sorted(swaps))+'.')
ok('USB 2.0 trace lengths count all copper branches. They are not flight times. See USB-pairs.csv for via asymmetries.')
assert min(w for m,z,w,*_ in track)>=.1
minimum=lambda p:round(min(p),4)
a=minimum(hole(p).distance(hole(q)) for i,p in enumerate(th) for q in th[i+1:] if hypot(p.x-q.x,p.y-q.y)<7)
c=minimum(hole(p).distance(viaholes[tr.nearest(hole(p))]) for p in th)
d=minimum(padshape(p).distance(padshape(q)) for i,p in enumerate(smd) for q in smd[i+1:] if p.z==q.z and p.n!=q.n and hypot(p.x-q.x,p.y-q.y)<7)
e=minimum(hole(p).distance(geo[i][2]) for p in th if p.i for i in tree.query(hole(p),predicate='dwithin',distance=.5) if geo[i][0]!=p.n and geo[i][1]>1)
f=minimum(hole(p).distance(geo[i][2]) for p in th if p.i for i in tree.query(hole(p),predicate='dwithin',distance=.5) if geo[i][0]!=p.n and geo[i][1]<=1)
assert a>=.45 and c>=.45 and d>=.15 and e>=.30 and f>=.28
ok(f'Approximate minimum clearances in mm from geometry before pour fill\n  component holes {a:.3f}, component hole to via drill {c:.3f}, different-net SMD pads {d:.3f}.\n  PTH to different-net outer track {f:.3f} and to inner track or via copper {e:.3f}.')
job=json.loads((fab/'Atlas-job.gbrjob').read_text())
assert len(job['FilesAttributes'])==11 and job['GeneralSpecs']['LayerNumber']==4
for item in job['FilesAttributes']:
 g=(fab/item['Path']).read_text()
 assert g.strip().endswith('M02*') and '%TF.FileFunction,' in g and '%MOMM*%' in g
g=(fab/'Atlas-Edge_Cuts.gm1').read_text()
assert re.findall('X(\\d+)Y-(\\d+)D0[12]',g)==[(str(x*10**6),str(y*10**6)) for x,y in [(50,45),(150,45),(150,125),(50,125),(50,45)]]
dr=(fab/'Atlas-NPTH.drl').read_text()
assert 'T5C3.200' in dr and all(f'X{x}.0Y-{y}.0' in dr for x in (54,146) for y in (49,121))
assert 'M15' not in dr and (fab/'Atlas-PTH.drl').read_text().count('M15')==24
ok('Eleven metric Gerbers match the job file and include end markers. The closed profile measures 100 x 80 mm on the route centerline.')
ok('Drill exports specify four 3.2 mm unplated M3 holes on a 92 x 72 mm rectangle. 24 plated slots and zero unplated slots.')
ok('These static checks do not establish fabrication acceptance, connector fit, isolation under faults, or electrical or thermal performance.')
(check/'Audit.txt').write_text('ATLAS A0    |    Connectivity and fabrication file checks    |    2026-12-18\n\n'+'\n'.join(report)+'\n')
