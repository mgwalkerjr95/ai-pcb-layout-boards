from layout import *
import sys,zipfile
folder=sys.argv[1]
out='output/Hub-R0-REVIEW-ONLY-Gerbers.zip'
raw=zipfile.ZipFile(folder+'/Manufacturing.zip')
drilled=[(p['x'],p['y']) for p in pads.values() if p['drill']]
drills={(round(x*1e6),round(y*1e6)) for x,y in drilled}
slots={k for k,p in pads.items() if p['slot']}
board=json.load(open(folder+'/Hub.circuit.json'))
via=[i for i in board if i['type']=='pcb_via']
print('Drilled lands',len(drilled),'slots',len(slots),'vias',len(via))
assert not json.load(open(folder+'/audit.json'))['shorts']
assert not json.load(open(folder+'/audit.json'))['open']
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
 for name in raw.namelist():
  if not name.endswith(('.gbr','.drl')):continue
  s=raw.read(name).decode()
  if name.endswith('_Paste.gbr'):
   def omit(m):
    return '' if tuple(map(int,m.groups())) in drills else m[0]
   s=re.sub(r'X(-?\d+)Y(-?\d+)D03\*\n?',omit,s)
   assert s.count('D03*')==(len(pads)-len(drilled) if name=='F_Paste.gbr' else 0)
  if name.endswith('.gbr'):
   assert 'M02*' in s and '%MOMM*%' in s
   print(name,'flashes',s.count('D03*'),'regions',s.count('G36*'))
   if name.endswith('_Cu.gbr'):
    assert s.count('G36*')>0 and s.count('G36*')==s.count('G37*')
    assert s.count('D03*')==len(via)+(len(pads) if name=='F_Cu.gbr' else len(drilled))+len(of('pcb_hole'))
   if name=='Edge_Cuts.gbr':
    assert set(re.findall(r'X(-?\d+)Y(-?\d+)D0[12]',s))=={(x,y) for x in ('-50000000','050000000') for y in ('-40000000','040000000')}
  if name.endswith('.drl'):
   lines=[r for r in s.splitlines() if r.startswith('X')]
   print(name,len(lines),'slots',s.count('G85'))
   if 'npth' in name:assert len(lines)==7 and 'C3.200000' in s
   else:assert len(lines)==len(via)+len(drilled) and s.count('G85')==len(slots)
  z.writestr(name,s)
assert zipfile.ZipFile(out).testzip() is None
