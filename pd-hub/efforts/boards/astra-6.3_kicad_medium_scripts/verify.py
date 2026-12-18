import csv,glob,json,pathlib as p,xml.etree.ElementTree as ET,re,collections
def rows(f):return list(csv.DictReader(open(f)))
refs={ref for t in rows('BOM.csv') for ref in t['References'].split()}
xml=ET.parse('test.xml');comps={n.get('ref') for n in xml.findall('./components/comp')};holes={'H1','H2','H3','H4'}
assert comps-holes==refs
assert len(refs)==sum(int(r['Qty']) for r in rows('BOM.csv'))==242
ps=[row for row in rows('Positions.csv') if row['Ref'] not in holes]
assert refs=={row['Ref'] for row in ps}
with open('Positions.csv','w') as o:
 w=csv.DictWriter(o,fieldnames=list(ps[0]));w.writeheader();w.writerows(ps)
links={k.get('name'):{n.get('ref')+'.'+n.get('pin') for n in k} for k in xml.findall('.//nets/net')}
assert links['VBUS_IN']=={'J2.A4','J2.B4','J2.A9','J2.B9','R40.1','R41.1'}
assert links['HSENSE']=={'R40.2','U1.5'} and links['VBDET']=={'R41.2','R42.1','U2.37'}
for s in ['A1','A2','PD1','PD2','C1','C2','HOST','FAULT']:
 assert len(links['LED_'+s])==2
for n in rows('pairs.csv'):
 for k in 'PN':
  name=n['Segment']+'_'+k
  assert name in links and len(links[name])>=2
  tr=[r for r in rows('widths.csv') if r['Net']==name]
  assert tr and all(r['Layer'] in ('F.Cu','B.Cu') for r in tr)
a=json.load(open('fab/Delta-job.gbrjob'))
assert a['GeneralSpecs']['LayerNumber']==4
for f in a['FilesAttributes']:
 path=p.Path('fab')/f['Path'];assert path.exists() and path.read_text().strip().endswith('M02*'),path
for f in glob.glob('fab/*.drl'):assert open(f).read().strip().endswith('M30')
assert len(glob.glob('fab/*'))==13
s=open('fab/Delta-NPTH.drl').read();assert 'T5C3.200' in s and all('X%d.0Y-%d.0'%(x,y) in s for x in [4,96] for y in [4,76])
assert 'X100000000Y-80000000D01*' in open('fab/Delta-Edge_Cuts.gm1').read()
print('Passed BOM / XML / centroid comparison, VBUS sensing, control LED net counts, USB outer layer and Gerber / drill file checks.')
