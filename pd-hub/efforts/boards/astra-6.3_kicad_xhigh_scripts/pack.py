import re,os,csv,zipfile,json,hashlib
from pathlib import Path
from xml.etree import ElementTree as ET
base=Path('..')
lib=base/'Atlas'
xml=base/'Checks/Atlas.xml'
xml.write_text(xml.read_text().replace(str(base.resolve())+'/', ''))
pcb=(lib/'Atlas.kicad_pcb').read_text()
for m in re.findall(r'\(model "\$\{KIPRJMOD\}/([^"]+)"',pcb):assert (lib/m).is_file(),m
for fp in re.findall(r'\(footprint "Atlas:([^"]+)"',pcb):assert (lib/'Atlas.pretty'/(fp+'.kicad_mod')).is_file()
assert len(list(lib.glob('*.kicad_sch')))==8
assert len(re.findall(r'\(footprint "Atlas:',pcb))==302
assert len(re.findall(r'\(model "\$\{KIPRJMOD\}',pcb))==298
assert len(ET.parse(xml).findall('components/comp'))==302
files=sorted((base/'Fabrication').glob('Atlas-*'))
assert len(files)==14
def archive(fn,plist,root):
 with zipfile.ZipFile(base/fn,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
  for p in plist:
   assert p.stat().st_size>0
   z.write(p,str(p.relative_to(root)))
 with zipfile.ZipFile(base/fn) as z:
  assert z.testzip()==None
  for p in plist:assert hashlib.sha256(z.read(str(p.relative_to(root)))).digest()==hashlib.sha256(p.read_bytes()).digest()
  print(fn,len(z.namelist()),(base/fn).stat().st_size)
  if fn=='Atlas-A0.zip':z.extractall('unpack')
archive('Atlas-Gerbers.zip',files,base/'Fabrication')
deliver=[base/p for p in ['Atlas-Schematic.pdf','Atlas-Report.pdf','Atlas-BOM.csv','Atlas-Placement.csv','README.md','Atlas-Gerbers.zip']]+[p for d in ['Atlas','Checks','Fabrication'] for p in sorted((base/d).rglob('*')) if p.is_file() and not p.name.startswith('.') and 'prl' not in p.suffix]
archive('Atlas-A0.zip',deliver,base)
