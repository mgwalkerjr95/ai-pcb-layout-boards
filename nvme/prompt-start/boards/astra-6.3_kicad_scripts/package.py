from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import csv,json,collections
B=list(csv.DictReader(open('BOM.csv')))
assert sum(int(i['Quantity']) for i in B)==58
for k in B:
 if k['Manufacturer']=='Murata':
  assert {'GRM155':'0402','GRM188':'0603','GRM21B':'0805'}[k['Part number'][:6]] in k['Footprint']
for p in ('Kestrel.pdf','Review.pdf','Assembly/Placement.pdf'):
 t=Path(p).read_bytes()
 assert t.startswith(b'%PDF') and t.rstrip().endswith(b'%%EOF')
for p in ['Assembly/Front.png','Assembly/Back.png']:assert Path(p).read_bytes()[-8:-4]==b'IEND'
files=[Path(n) for n in ['Kestrel.kicad_pro','Kestrel.kicad_sch','Kestrel.kicad_pcb','Kestrel.kicad_sym','sym-lib-table','fp-lib-table','BOM.csv','README.md','Review.pdf','Kestrel.pdf']]
for d in ['Models','Kestrel.pretty','Checks','Assembly','Fabrication']:files+=list(Path(d).glob('*'))
for title,items in [('Kestrel-A1-Gerbers.zip',list(Path('Fabrication').glob('*'))),('Kestrel-A1.zip',files)]:
 with ZipFile(title,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
  for p in sorted(items):
   assert p.stat().st_size>0,p
   z.write(p,p.name if 'Gerbers' in title else 'Kestrel-A1/'+str(p))
 with ZipFile(title) as z:assert z.testzip()==None
 print(title,len(items),Path(title).stat().st_size)
