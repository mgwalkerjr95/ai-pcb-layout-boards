from engine import *
import engine
import xml.etree.ElementTree as ET
from collections import Counter
from shapely.geometry import LineString
import shapely as sh
import numpy as np
load(['usb','mcu','rails','pd','hubs'])
pcb=Path('Orbit.kicad_pcb').read_text()
vias=[]
for block in re.findall(r'^\t\(via\n.*?^\t\)',pcb,re.M|re.S):
    t=sex.loads(block);at=get(t,'at');dr=get(t,'drill')[1]
    vias.append((str(get(t,'net')[1]),at[1],at[2],dr,dr))
def near(aa,bb,same=False):
    def geo(t):
        _,x,y,w,h=t
        dx=max(0,w-h)/2;dy=max(0,h-w)/2
        return sh.Point(x,y) if w==h else LineString([(x-dx,y-dy),(x+dx,y+dy)])
    a=np.array([geo(t)for t in aa]);b=np.array([geo(t)for t in bb])
    i,j=sh.STRtree(a).query(b,predicate='dwithin',distance=12)
    if same:i,j=i[i<j],j[i<j]
    return min((round(m-.5*min(aa[v][3:])-.5*min(bb[u][3:]),6),aa[v],bb[u]) for u,v,m in zip(i,j,sh.distance(a[j],b[i])))
drills=[]
for p in parts.values():
    for b in lst(readfp(p),'pad'):
        d=get(b,'drill')
        if not d:continue
        a=get(b,'at');x,y=xy(p,*a[1:3]);rot=p.rot+(a[3] if len(a)>3 else 0)
        if len(d)==2:w=h=d[1]
        else:w,h=d[2:4]
        if rot%180:w,h=h,w
        drills.append((p.ref+'.'+str(b[1]),x,y,w,h))
drills+=[('Hole',x,y,3.2,3.2)for x,y in corners]
for a,b,minimum,lbl in [(drills,drills,.45,'Pad hole to pad hole'),(vias,vias,.20,'Via drill to via drill'),(vias,drills,.45,'Via drill to component or mounting hole')]:
    actual=near(a,b,a is b)
    print(lbl,actual,'mm')
    assert actual[0]>=minimum
print('Via drill counts',Counter(t[3]for t in vias))
assert len(vias)==732
root=ET.parse('Checks/Netlist.xml').getroot()
components={c.attrib['ref'] for c in root.findall('./components/comp')}
def rows(fn):return list(csv.DictReader(open(fn,encoding='utf-8-sig')))
assert components=={r['Ref']for r in rows('Parts.csv')}=={r['Ref']for r in rows('Placement.csv')}=={ref for row in rows('Stock.csv')for ref in row['References'].split(', ')}==set(parts)
print('Schematic, parts list, stock list and placement reference sets match',len(components))
nets={n.attrib['name']:{(t.attrib['ref'],t.attrib['pin'])for t in n.findall('node')} for n in root.findall('./nets/net') if not n.attrib['name'].startswith('unconnected-')}
assert len(nets)==230
for n,pins in nets.items():assert pins=={(b.p.ref,b.num)for b in pads if b.net==n},n
print('All 230 connected nets agree between design pin map and exported netlist')
print('Host VBUS connections',sorted(nets['H_VBUS']))
p=Path('Fabrication');job=json.load(open(p/'Orbit-job.gbrjob'))
assert job['GeneralSpecs']['LayerNumber']==4
assert len(list(p.glob('*.gbr')))==11 and len(list(p.glob('*.drl')))==2
for file in sorted(p.glob('*.gbr')):
    s=file.read_text();assert s.strip().endswith('M02*')
    print(file.name,re.search(r'%TF.FileFunction,(.*?)\*%',s)[1])
for f in p.glob('*.drl'):
    assert f.read_text().strip().endswith('M30')
assert 'X100000000Y-80000000D01*' in (p/'Orbit-Edge_Cuts.gbr').read_text()
assert 'X96.0Y-76.0' in (p/'Orbit-NPTH.drl').read_text()
print('100 x 80 mm outline, 4 x 3.2 mm corner holes, 2 drill files')
assert 'Found 0 DRC violations' in Path('DRC.rpt').read_text() and 'Found 0 unconnected' in Path('DRC.rpt').read_text() and 'Found 0 Footprint errors' in Path('DRC.rpt').read_text()
assert 'Errors 0  Warnings 0' in Path('ERC.rpt').read_text()
print('KiCad reports checked')
print('Maximum pair length difference (mm)',max(float(t['Absolute skew mm']) for t in rows('Pairs.csv')))
