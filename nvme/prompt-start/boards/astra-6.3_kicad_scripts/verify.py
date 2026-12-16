from inspectlib import *
import math,re,collections,csv,xml.etree.ElementTree as ET,json,zipfile
from pathlib import Path
P=Path('..')
sch=ET.parse('../Checks/Kestrel.xml')
pcb=s.loads((P/'Kestrel.kicad_pcb').read_text())
bom=collections.defaultdict(list)
components={};nodes={};pinmap={}
for c in sch.findall('components/comp'):
 ref=c.get('ref')
 part=c.findtext("fields/field[@name='Manufacturer part']")
 value=c.findtext('value');key=c.findtext('footprint').split(':')[-1]
 bom[(value,part,key)].append(ref);components[ref]=value
for n in sch.findall('nets/net'):
 for a in n.findall('node'):nodes[a.get('ref')+'.'+a.get('pin')]=n.get('name')
length=collections.Counter();holes=collections.Counter()
for seg in many(pcb,'segment'):
 length[one(seg,'net')[1]]+=math.dist(one(seg,'start')[1:],one(seg,'end')[1:])
for v in many(pcb,'via'):
 assert str(one(v,'filling')[1])=='yes' and str(one(v,'capping')[1])=='yes'
 holes[one(v,'net')[1]]+=1
for fp in many(pcb,'footprint'):
 ref=one(fp,'property')[2]
 for pad in many(fp,'pad'):
  if pad[1]:
   tag=ref+'.'+pad[1]
   pinmap[tag]=one(pad,'net')[1].replace('{slash}',chr(47))
   assert nodes[tag]==pinmap[tag],tag
assert nodes==pinmap
for k in [2,4,12,14,16,18,70,72,74]:assert nodes['J2.'+str(k)]=='+3V3'
for k in [1,3,9,15,21,27,33,39,45,51,57,71,73,75]:assert nodes['J2.'+str(k)]=='GND'
for k in [2,20,25,30,31,33,36,40,43,46,49,53]:assert nodes['U1.'+str(k)]=='+1V0'
for k in [6,11,32,52,56]:assert nodes['U1.'+str(k)]=='+3V3'
for k in ['A4','A9','B4','B9']:assert nodes['J1.'+k]=='VBUS'
for k,v in [(54,50),(55,52)]:assert nodes['U1.'+str(k)]==nodes['J2.'+str(v)]
print(f'{len(components)} references, {len(nodes)} unique numbered pins, {sum(holes.values())} filled/capped vias. All schematic and board assignments agree.')
print('Verified 9 power and 14 ground contacts on J2, 12 core and 5 I/O + oscillator pins on U1, four J1 VBUS contacts, PERST and CLKREQ.')
with open('../Checks/Pair-lengths.csv','w') as out:
 a=csv.writer(out);a.writerow(['Link','Bridge + / -','Socket + / -','Series caps + / -','P copper mm','N copper mm','Absolute skew mm','Vias per leg'])
 for name,p,q,u,v,c1,c2 in [('TX1',21,22,'A2','A3',10,11),('RX1',26,27,'B11','B10',0,0),('TX2',24,23,'B2','B3',13,12),('RX2',29,28,'A11','A10',0,0),('PTX0',45,44,49,47,6,7),('PRX0',42,41,43,41,0,0),('PTX1',38,37,37,35,8,9),('PRX1',35,34,31,29,0,0),('REF',48,47,55,53,0,0)]:
  j='J1.' if isinstance(u,str) else 'J2.'
  ll=[];hh=[]
  for side,k,m,c in [('P',p,u,c1),('N',q,v,c2)]:
   nk=nodes['U1.'+str(k)];nm=nodes[j+str(m)]
   assert nm==name+'_'+side
   if c:
    assert {nk,nm}=={nodes[f'C{c}.1'],nodes[f'C{c}.2']} and components['C'+str(c)]==('220n' if j=='J2.' else '100n')
   else:assert nm==nk
   ll.append(sum(length[r] for r in {nk,nm}));hh.append(sum(holes[r] for r in {nk,nm}))
  assert hh[0]==hh[1]
  if j=='J2.':assert not hh[0]
  row=[name,f'U1.{p} / U1.{q}',f'{j}{u} / {j}{v}',f'C{c1} / C{c2}' if c1 else 'Direct',*(f'{t:.3f}' for t in ll),f'{abs(ll[0]-ll[1]):.3f}',hh[0]]
  a.writerow(row);print('   '.join(map(str,row)))
pos=list(csv.DictReader(open('../Assembly/Positions.csv')))
assert set(t['Ref'] for t in pos)==set(components)-{'H1'}
print(len(pos),'placements,',sum(t['Side']=='top' for t in pos),'top.')
notes={'U1':'Confirm silicon and ROM revision with JMicron before order','U2':'3 A total output, DDC','U3':'16 Mbit, 150 mil. Program with vendor-approved image','U4':'6 A load switch, CT programmed ramp','J1':'24 contacts, four plated shield slots','J2':'4.2 mm height, M key','Y1':'10 pF load. Fit and tune C32/C33','L1':'Shielded, 5.6 A typical saturation','L2':'JMS583 internal regulator output','H1':'M2 x 8 mm pan head, 2.5 mm spacer, washer and low nut. Verify fitted stack.'}
with open('../BOM.csv','w') as out:
 a=csv.writer(out);a.writerow(['References','Quantity','Value','Manufacturer','Part number','Footprint','Top count','Bottom count','Specification or action'])
 for (v,mp,fo),refs in sorted(bom.items(),key=lambda k:('UJLCRYH'.index(k[1][0][0]),int(k[1][0][1:]))):
  ref=refs[0];r=ref[0]
  vendor=next((s for s in ['TE Connectivity','Texas Instruments','JMicron','Winbond','Molex','Coilcraft','Murata','Kyocera','Yageo'] if mp.startswith(s)),'Mechanical')
  num=mp[len(vendor):].strip() if r!='H' else 'M2 hardware set'
  detail=notes.get(ref,'1% thick film' if r=='R' else {'15p':'C0G 50 V','1n':'X7R 50 V','100n':'X7R 16 V'}.get(v,'X5R 10 V'))
  a.writerow([' '.join(refs),len(refs),v,vendor,num,fo,*[sum(t['Side']==j and t['Ref'] in refs for t in pos) for j in ['top','bottom']],detail])
fab=P/'Fabrication';gerbers=list(fab.glob('*.gbr'));assert len(gerbers)==11
for path in gerbers:
 txt=path.read_text().strip()
 assert '%TF.FileFunction,' in txt and txt.endswith('M02*') and '%MOMM*%' in txt
profile=(fab/'Kestrel-Edge_Cuts.gbr').read_text()
a,b=zip(*[(int(x),int(y)) for x,y in re.findall(r'^X(-?\d+)Y(-?\d+)',profile,re.M)])
assert tuple(max(t)-min(t) for t in (a,b))==(110000000,28000000)
dr=(fab/'Kestrel-PTH.drl').read_text()
assert dr.count('M15')==4 and dr.count('M16')==4 and dr.count('\nX')==sum(holes.values())+1
assert (fab/'Kestrel-NPTH.drl').read_text().count('\nX')==2
print('Gerber X2, 11 metric plots. Profile centerline spans 110 x 28 mm. Excellon counts match 199 vias, one plated mount, four shield slots and two locating holes.')
