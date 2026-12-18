from layout import *
import csv,glob
library={}
for path in glob.glob('ref/*.json'):
 for r in json.load(open(path))['results']:
  k='C'+str(r['lcsc'])
  if r.get('stock') or not k in library:library[k]=r
lookup={'10u 10V':'C15850','10u 6V3':'C19702','4u7':'C19666','1n':'C1523','4n7':'C1538','22u 10V':'C45783','green LED':'C965804','blue LED':'C2288','0451007.MRL 7A':'C99548'}
lookup.update({'10u 50V':'C380537','10u 35V':'C380537','SMBJ20A':'C5331104','SMBJ5.0A':'C83333','INA190A2IDCKR':'C2870223','25MHz CL10pF 20ppm':'C54561352','15p':'C1548','1uH 3A':'C17688895'})
library['C17688895']=dict(mfr='BWVF003030151R0M00',package='3030')
for row in open('design/store.txt'):
 k,q,mpn=row.split(maxsplit=2);mpn=mpn.strip()
 a=library.setdefault(k,dict(mfr=mpn,package=mpn[:4] if mpn[:4] in ('0402','0603') else '3030'))
 a['stock']=int(q)
lookup['47p']='C1567'
for k,a in library.items():
 z=re.fullmatch('0402WGF([0-9]{3})([0-9])TCE',a['mfr'])
 if z:
  value=int(z[1])*10**int(z[2])
  lookup[str(value) if value<1000 else '%gk'%(value/1000)]=k
bom=collections.defaultdict(list);codes={}
for m in parts:
 v=m['value'];c=m['code']
 if v in lookup and (m['pkg']=='0402' or m['ref'][0]!='R'):c=lookup[v]
 if m['ref']=='R1':c='C22809'
 custom={'22u 35V':'C49326801','47u 50V':'C445060','150u 10V':'C445077','0.010 1% 1W':'C20608707','0.030 1% 0.5W':'C2908325','330 1W':'C620880','80.6k':'C155698','909':'C321642','SWD 1x5 2.54mm':'C18213720'}
 if v in custom:c=custom[v]
 if c:codes[m['ref']]=c
 a=library.get(c,{})
 mpn=a.get('mfr',v if m['ref'][0] in 'UJQD' and 'LED' not in v else '')
 package=a.get('package',m['pkg'])
 if v in custom:package=m['pkg'] if m['pkg']!='E63' else 'D6.3 SMD'
 if m['ref']=='J1':package='PTH right angle 2.0mm'
 if m['ref'] in ('J2','J5','J6'):package='24 contacts SMT + 4 shell slots'
 if m['ref'] in ('J3','J4'):package='9 contacts PTH + 2 stakes'
 if m['ref']=='J7':package='Hirose DM1AA SMT'
 stock=a.get('stock')
 status='In stock' if stock else 'Out of stock' if stock==0 else 'Stock unconfirmed' if c else 'Select and verify'
 spec=''
 if m['ref'][0]=='R':spec='1% or better' if '1%' not in v else 'Kelvin layout required'
 if m['ref'][0]=='C':spec='C0G' if v.endswith('p') else 'Low ESR polarized' if m['pkg']=='E63' else 'X7R or X5R, verify effective C at bias'
 if not c and m['ref'][0]=='C' and 'V' not in v:spec+=', 50 V'
 if m['ref'][0]=='Y':spec='Fundamental mode, verify load vs board parasitics'
 if m['ref'][0]=='L':spec='Confirm RMS, saturation and core loss hot'
 if m['ref']=='J8':spec='2.54 mm single row, pin 1 VTREF'
 if m['ref'][0]=='D' and 'LED' in v:spec='0603, K to MCU, verify brightness at low current'
 if m['ref']=='Q1':spec='P-channel, verify pinout, VDS rating and hot Rds(on)'
 if m['ref'] in ('U21','U22'):spec='Confirm loop compensation and register settings'
 bom[(v,mpn,c,package,stock,status,spec)].append(m['ref'])
for exc in [False,True]:
 with open('output/'+('Sourcing-exceptions' if exc else 'BOM')+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['Refdes','Qty','Value / function','MPN or part family','JLCPCB','Package','Lookup quantity','Snapshot status','Engineering note','JLCPCB detail'])
  for (v,mpn,c,p,s,st,note),refs in bom.items():
   if exc and (s or 0)>=len(refs):continue
   w.writerow([' '.join(refs),len(refs),v,mpn,c,p,s,st,note,'https://jlcpcb.com/partdetail/'+c if c else ''])
print('BOM',len(bom),len(parts),'mapped',len(codes),'stock confirmed for',sum(len(v) for k,v in bom.items() if (k[4] or 0)>=len(v)))
json.dump(codes,open('design/sourcing.json','w'),indent=1)
with open('output/Pin-map.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['Refdes','tscircuit port','Physical terminal','Function','Net','x mm','y mm','Sheet'])
 for k,p in pads.items():
  r,no=k.split('-');w.writerow([r,'pin'+no,p['num'],p['label'],p['net'],round(p['x'],4),round(p['y'],4),byref[r]['section']+1])
