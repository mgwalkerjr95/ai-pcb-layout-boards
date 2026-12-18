from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import csv,json,hashlib
p=Path('output')
top='USB-C-Hub-R0-REVIEW-ONLY.zip'
src='index.circuit.tsx package.json README.md requirements.txt dist/index/circuit.json'.split()
src+=['design/'+f for f in 'hub.json positions.json sourcing.json routes.json layout.py copper.py draw.py layers.py dfm.py feeds.py fabrication.py fixed.dsn backbone.py'.split()]
target=p/top
assert sum(int(row['Qty']) for row in csv.DictReader(open(p/'BOM.csv')))==310
assert sum(int(row['Qty']) for row in csv.DictReader(open(p/'Sourcing-exceptions.csv')))==7
assert len(json.load(open('design/sourcing.json')))==308
assert ZipFile(p/'Hub-R0-REVIEW-ONLY-Gerbers.zip').testzip()==None
files={n:Path(n) for n in src}
files.update({str(f.relative_to(p)):f for f in p.rglob('*') if f.is_file() and f!=target and not f.name.startswith('.')})
with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=8) as z:
 checks=[]
 for k,f in sorted(files.items()):
  data=f.read_bytes();z.writestr('Hub-R0/'+k,data)
  checks.append(hashlib.sha256(data).hexdigest()+'  '+k)
 z.writestr('Hub-R0/SHA256SUMS','\n'.join(checks)+'\n')
with ZipFile(target) as z:
 assert z.testzip()==None
 print(len(z.namelist()),'files',target.stat().st_size,'bytes')
 for row in z.read('Hub-R0/SHA256SUMS').decode().splitlines():
  sig,name=row.split('  ');assert hashlib.sha256(z.read('Hub-R0/'+name)).hexdigest()==sig
 print('hashes pass')
