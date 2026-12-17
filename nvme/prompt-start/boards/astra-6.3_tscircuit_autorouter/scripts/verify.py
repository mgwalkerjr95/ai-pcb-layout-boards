import csv,math,json,zipfile,re
from itertools import combinations
from pathlib import Path
p=Path("release")
d=json.load(open(p/'board.circuit.json'))
def entries(t):return [a for a in d if a['type']==t]
assert not [a for a in d if a['type'].endswith('_error')]
b=entries('pcb_board')[0];assert (b["width"],b["height"],b["num_layers"],b["thickness"])==(110,28,4,1.6)
refs=[]
for row in csv.DictReader(open(p/'parts.csv')):
 if row['References']=='Mechanical':continue
 ns=row['References'].split(); assert len(ns)==int(row['Quantity'])
 refs+=ns
assert sorted(refs)==sorted(a['name'] for a in entries('source_component'))
pads={(row['Ref'],int(row['Pin'])):row['Net'] for row in csv.DictReader(open(p/'pins.csv'))}
def check(r,ns,names):
 for i,n in zip(ns,names.split(),strict=True):assert pads[r,i]==n,(r,i,n,pads[r,i])
check('J1',range(1,25),'GND TX1P TX1N VBUS CC1 DP DM NC VBUS UR2N UR2P GND GND TX2P TX2N VBUS CC2 DP DM NC VBUS UR1N UR1P GND')
check('J2',[29,31,35,37,41,43,47,49,50,52,53,55],'PR1N PR1P PET1N PET1P PR0N PR0P PET0N PET0P PERSTn CLKREQn CLKN CLKP')
check('J2',[2,4,12,14,16,18,70,72,74],'V3V3 '*9)
check('U2',range(1,7),'GND SW VBUS FB VBUS BST')
check('U1',[6,11,32,52,56],'V3V3 '*5)
check('U1',[2,20,25,30,31,33,36,40,43,46,49,53],'V1V0 '*12)
check('U1',[1,16,19,60,61,62,63,64,65],'VBUS VBUS LDO33 GND CC2 CC1 GND LX GND')
check('U1',[34,35,37,38,41,42,44,45,47,48,54,55],'PR1N PR1P PT1N PT1P PR0N PR0P PT0N PT0P CLKN CLKP PERSTn CLKREQn')
check('U1',[17,18,21,22,23,24,26,27,28,29],'DM DP UT1P UT1N UT2N UT2P UR1P UR1N UR2N UR2P')
for i,s in enumerate(['1P','1N','2N','2P']):check('C'+str(i+1),[1,2],'UT'+s+' TX'+s)
for i,s in enumerate(['1N','1P','0N','0P']):check('C'+str(i+5),[1,2],'PT'+s+' PET'+s)
print('BOM and pin checks passed.',len(refs),'placements,',len(entries('source_net')),'nets,',len(entries('pcb_trace')),'routed branches')
v=entries('pcb_via')
gap=min(math.hypot(a['x']-b['x'],a['y']-b['y'])-(a['hole_diameter']+b['hole_diameter'])/2 for a,b in combinations(v,2))
print('Minimum via drill edge spacing (mm)',round(gap,5))
print('Via count',len(v),'dimensions',set((a['outer_diameter'],a['hole_diameter']) for a in v))
assert gap>=.19999
assert all(len(a['layers'])==4 for a in v)
h=next(a for a in entries('pcb_hole') if a['hole_diameter']==2.2)
j=next(a for a in entries('source_component') if a['name']=='J2')
origin=next(a['footprint_origin'] for a in entries('pcb_component') if a['source_component_id']==j['source_component_id'])
assert h['x']-origin['x']==80 and h['y']==origin['y']==0
print('Card seating plane to retention axis 80 mm')
with zipfile.ZipFile('dist/index/factory.zip') as z,zipfile.ZipFile(p/'Gerbers-A0-review.zip','w',zipfile.ZIP_DEFLATED) as out:
 assert z.testzip() is None
 for n in z.namelist():
  if n.endswith(('.gbr','.drl')):out.writestr(n,z.read(n))
 assert len(out.namelist())==13
 for f in ['In1','In2','F','B']:assert len(z.read(f+'_Cu.gbr'))>10000
 edges=z.read('Edge_Cuts.gbr').decode()
 xy=re.findall(r'X(-?\d+)Y(-?\d+)D0[12]',edges)
 assert [(max(map(int,a))-min(map(int,a)))/1e6 for a in zip(*xy)]==[110,28]
 pth=z.read('drill-L1-L4.drl').decode()
 assert pth.count('G85')==4 and len(re.findall('^X',pth,re.M))==4+len(v)
 assert len(re.findall('^X',z.read('drill_npth.drl').decode(),re.M))==5
 print('Archive verified. 11 Gerber and 2 drill files, 110 x 28 mm profile, 4 plated slots and 5 NPTH.')
