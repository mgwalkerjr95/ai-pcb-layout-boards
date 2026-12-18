from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
import hashlib
paths=[]
for name in ['Quay','checks','build']:
 for f in Path(name).rglob('*'):
  if f.is_file() and not any(x.startswith('.') for x in f.parts) and not f.name.endswith(('.kicad_prl','.lck')) and f.name!='F_1812.kicad_mod':paths.append(f)
paths.extend(Path(f)for f in ['Quay-A-Gerbers.zip','BOM.csv','Stock-exceptions.csv','Report.pdf','Engineering.md','Fabrication.md','README.md'])
def h(f):return hashlib.sha256(f.read_bytes()).hexdigest()
with ZipFile('Quay-A-KiCad.zip','w',ZIP_DEFLATED,compresslevel=9) as z:
 for f in sorted(paths):z.write(f,'Quay-A/'+str(f))
 z.writestr('Quay-A/SHA256SUMS.txt',''.join(h(f)+'  '+str(f)+'\n' for f in sorted(paths)))
for fn in ['Quay-A-Gerbers.zip','Quay-A-KiCad.zip']:
 with ZipFile(fn) as z:
  assert z.testzip()==None
  print(fn,Path(fn).stat().st_size,len(z.namelist()))
  if 'KiCad' in fn:z.extractall('work/review')
