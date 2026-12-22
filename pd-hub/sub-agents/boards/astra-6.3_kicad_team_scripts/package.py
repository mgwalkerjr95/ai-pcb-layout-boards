from pathlib import Path
import csv,collections,zipfile,shutil,json
parts=list(csv.DictReader(open('Stock.csv',encoding='utf-8-sig')))
groups=collections.defaultdict(list)
for r in parts:groups[r['JLCPCB ID']].append(r)
with open('BOM.csv','w',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['Designator','Quantity','Comment','Manufacturer','MPN','Footprint','LCSC Part #','JLCPCB listing','Checked UTC','Source'])
    for k,g in groups.items():
        r=g[0]
        refs=sorted(v for t in g for v in t['References'].split(', '))
        assert len(refs)==sum(int(t['Qty'])for t in g)
        assert len(set(t['Design MPN'] for t in g))==1
        val={'C2830802':'USB-C','C2880618':'USB-A'}.get(k,max([t['Value']for t in g],key=len))
        maker=r['Catalog manufacturer']if k!='C5872100' else 'Kyocera'
        w.writerow([', '.join(refs),len(refs),val,maker,r['Design MPN'],r['Footprint'].split(':')[1],k,r['Availability']if r['Availability']=='InStock' else 'Source separately',r['Checked UTC'],r['Source']])
print(len(groups),'codes,',sum(int(r['Qty']) for r in parts),'placements')
def pack(fn,files,root=None):
    with zipfile.ZipFile(fn,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(set(files)):
            if p.is_file():z.write(p,root+'/'+str(p) if root else p.name)
    with zipfile.ZipFile(fn) as z:
        assert z.testzip() is None
        print(fn,len(z.namelist()),'files',Path(fn).stat().st_size)
pack('Orbit-Gerbers-Drills.zip',Path('Fabrication').glob('*'))
base='Orbit.kicad_pcb Orbit.kicad_pro Orbit.kicad_sym sym-lib-table fp-lib-table Report.md Schematic.pdf Locator.html BOM.csv Parts.csv Placement.csv'.split()
files=[Path(a)for a in base]+list(Path().glob('*.kicad_sch'))
for k in ('Notes','Fabrication','Checks','Orbit.pretty'):files+=list(Path(k).glob('*'))
assert all(f.exists() for f in files)
pack('Orbit-A0.zip',files,'Orbit')
work=Path('.work');work.mkdir(exist_ok=True)
keep=set([str(p).split('/')[0] for p in files]+['Orbit-Gerbers-Drills.zip','Orbit-A0.zip','org.kicad.kicad'])
for p in list(Path().iterdir()):
    if p.name not in keep and not p.name.startswith('.'):
        shutil.move(str(p),str(work/p.name))
