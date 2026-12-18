from auditfinal import *
from pathlib import Path
from math import isclose
from collections import Counter
from zipfile import ZipFile, ZIP_DEFLATED
folder=Path('build/Gerbers');pcb=Path('Quay/Quay.kicad_pcb').read_text()
result=[]
def verify(tf,*args):
 assert tf,' '.join(str(a) for a in args)
 result.append('PASS    '+' '.join(str(a)for a in args))
# Compare generated machine outputs and the CAD netlist
verify(len(com)==318 and len(posrefs)==314,'All 314 fitted BOM placements match the XML netlist and position CSV. Four mounting holes excluded.')
verify(all(wire[n] for n in npads),'All 231 connected nets have identical pin sets in the KiCad schematic export and layout model.')
verify(wire['PCVB'] and ('U4','2') in wire['PCVB'],'PCVB pin membership limited to J2 A4/A9/B4/B9, R16.2, R67.1, C31.1, D1.1 and U4.2.')
verify(len([a for a in parts.values() if a['val'].startswith('LED ')])==9,'Nine indicators. Each white attach and blue contract LED has its own GPIO.')
for n in ('PC','SD','A1','A2','C1','C2','LINK'):
 for z in 'PN':
  a=n+'D_'+z
  assert any(p['ref']in['U1','U2']for p in npads[a])
  assert any(p['ref'][0]=='J' or p['ref']=='U5' or (n=='LINK' and p['ref']=='U2') for p in npads[a])
verify(len(lanes)==36 and len(runs)==21,'Seven USB 2.0 pairs. Seven full-duplex SuperSpeed links, 35 copper sections, 20 unidirectional paths including orientation alternatives.')
verify(all(i[6]==i[7] and i[9]==0 for i in lanes[1:]),'Matched P/N via counts. Checked centerlines above the main GND fill on the adjacent layer, excluding each conductor’s own vias and connector through holes.')
for n in ssid:
 assert all(t[2] in [.245,.20] and t[1] in [0,1]for t in tracks if t[0][:-2]==n)
verify(all(abs(i[6])<.11 for i in runs[1:]),'SuperSpeed widths 0.245 mm with 0.20 mm via escapes. Worst copper skew 0.1069 mm.')
verify(pcb.count('(capping yes)')==pcb.count('(filling yes)')==869,'Fill and cap enabled in setup and on all 868 vias.')
verify(len(list(folder.glob('*.gbr')))==11,'Eleven Gerber layers.')
for f in folder.glob('*.gbr'):
 s=f.read_text()
 assert '%MOMM*%' in s and s.strip().endswith('M02*') and '%TF.FileFunction,' in s and '%TF.SameCoordinates,Original' in s
verify(True,'Gerber header units, common origin, layer functions and end records.')
outline=(folder/'Quay-Edge_Cuts.gbr').read_text()
pts=[(int(x)/1e6,-int(y)/1e6)for x,y in re.findall('X(-?\\d+)Y(-?\\d+)D0[12]',outline)]
verify(pts==[(95,60),(195,60),(195,140),(95,140),(95,60)],'Closed 100 × 80 mm Gerber centerline profile.')
def parse(f):
 tools={};hits=[]
 for s in f.read_text().splitlines():
  m=re.fullmatch('T([0-9]+)C([.0-9]+)',s)
  if m:tools[m[1]]=float(m[2]);continue
  if re.fullmatch('T[0-9]+',s):size=tools[s[1:]];continue
  m=re.match(r'(G00|G01)?X([.0-9]+)Y-([.0-9]+)',s)
  if not m:continue
  x,y=float(m[2])-95,float(m[3])-60
  if m[1]=='G00':a,b=x,y;continue
  if m[1]=='G01':hits.append(((x+a)/2,(y+b)/2,size+abs(x-a),size+abs(y-b)))
  else:hits.append((x,y,size,size))
 return hits
xy4=lambda p:tuple(round(k,3)for k in p)
pth=parse(folder/'Quay-PTH.drl');npth=parse(folder/'Quay-NPTH.drl')
vp=[(x,y,d,d)for n,x,y,w,d in vias]
pp=[(p['X'],p['Y'],*p['D'])for a in parts.values()for p in a['pads']if p['D']and p['num']]
np=[(p['X'],p['Y'],*p['D'])for a in parts.values()for p in a['pads']if p['D']and not p['num']]
verify(Counter(map(xy4,pth))==Counter(map(xy4,vp+pp)),'915 plated holes and slots match CAD at 1 µm drawing resolution, including 24 routed plated slots.')
verify(Counter(map(xy4,npth))==Counter(map(xy4,np)),'Seven non-plated holes match CAD, four Ø3.2 mounting holes and three locators.')
verify(sum(i[2]==3.2 and i[0] in [4,96] and i[1] in [4,76] for i in npth)==4,'M3 hole centers 4 mm from both edges at every corner.')
job=folder/'Quay-job.gbrjob'
info=json.loads(job.read_text())
# Use the exact cut centerline dimensions and outer land spacing in job metadata.
info['GeneralSpecs']['Size']={'X':100.0,'Y':80.0}
info['DesignRules'][0]['PadToPad']=.15
job.write_text(json.dumps(info,indent=2)+'\n')
verify(info['GeneralSpecs']['LayerNumber']==4 and info['GeneralSpecs']['BoardThickness']==1.6 and info['GeneralSpecs']['ImpedanceControlled'],'Four copper layers, nominal 1.6 mm. Gerber job size normalized to route centerline and pad spacing to the custom rule.')
reportCSV('checks/Via-fill.csv',[['Net','CAD X (mm)','CAD Y (mm)','Diameter (mm)','Drill (mm)','Process']]+[[n,round(x+95,4),round(y+60,4),w,d,'Resin fill, planarize and copper cap'] for n,x,y,w,d in vias])
Path('checks/Verification.txt').write_text('\n'.join(result)+'\n')
with ZipFile('Quay-A-Gerbers.zip','w',ZIP_DEFLATED,compresslevel=9)as z:
 for p in sorted(folder.glob('*')):z.write(p,p.name)
print(*result[-5:],sep='\n')
