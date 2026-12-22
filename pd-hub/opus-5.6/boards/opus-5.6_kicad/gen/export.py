# export.py  BOM rows from the netlist -> $TMPDIR/bom.json (grouped by LCSC number)
import json,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import net
c,n=net.load(True)
k=lambda r:(re.match(r'[A-Z]+',r)[0],int(re.search(r'\d+',r)[0]))
g={}
for r in sorted(c,key=k):
    f=c[r]['fields']; g.setdefault((f.get('LCSC',''),),[]).append(r)
o=[dict(lcsc=q[0],refs=v,value=c[v[0]]['value'],fp=c[v[0]]['fp'],fields=c[v[0]]['fields']) for q,v in g.items()]
json.dump(o,open(os.environ['TMPDIR']+'/bom.json','w'))
for x in o: print(x['lcsc'],len(x['refs']),x['refs'][:4],x['value'],x['fp'],{a:b for a,b in x['fields'].items() if a not in('LCSC','Footprint','Datasheet','Description')})
print(len(c),len(o))
