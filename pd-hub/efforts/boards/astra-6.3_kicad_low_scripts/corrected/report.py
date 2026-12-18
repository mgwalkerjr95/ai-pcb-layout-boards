import csv,math,json,collections,os
from pathlib import Path
path=Path('Hub')
src=list(csv.reader(open(path/'BOM.csv')))
codes={'HD3SS3220RNH':('C165155','HD3SS3220RNHR'),'INA180A1':('C122228','INA180A1IDBVR'),'USB5744/2G':('C633621','USB5744-I/2G alternate, confirm grade'),'HD3SS3212RKS':('C2868401','HD3SS3212RKST'),'TCPP02-M18':('C3662929','TCPP02-M18'),'TPS55289RYQ':('C5942077','TPS55289RYQR'),'STM32G0B1CBT6':('C2847904','STM32G0B1CBT6')}
with open(path/'BOM.csv','w') as f:
 w=csv.writer(f);w.writerow(src[0]+['Order candidate or note','Catalog lookup'])
 for row in src[1:]:
  refs,q,v,l,c,status=row
  if v in codes:
   c,mpn=codes[v];status='catalog match, check JLC assembly stock'
  else:mpn=''
  if v=='GL3224-OIY04':mpn=v
  if v=='100n':mpn='Check working voltage per circuit, X7R preferred'
  w.writerow([refs,q,v,l,c,status,mpn,'https://jlcpcb.com/partdetail/'+c if c else ''])
print(sum(int(r[1]) for r in src[1:]))
groups=collections.defaultdict(list)
for row in list(csv.reader(open(path/'Pair-review.csv')))[1:]:
 k=row[0]
 if k.endswith('T0'):k=k[0]+'TX'
 if k in ('XRT','SRT'):k=k[0]+'RX'
 groups[k].append(row)
with open(path/'Link-review.csv','w') as f:
 w=csv.writer(f);w.writerow(['Path','Net prefixes','Class','P total mm incl via proxy','N total mm incl via proxy','Estimated difference mm','P vias','N vias'])
 for k,rows in sorted(groups.items()):
  a,b,_,c,d=map(sum,zip(*[list(map(float,r[1:])) for r in rows]));a+=c*1.6;b+=d*1.6
  w.writerow([k,' '.join(r[0] for r in rows),'USB2' if k.endswith('D') else 'SS',round(a,3),round(b,3),round(abs(a-b),3),int(c),int(d)])
print(len(groups))
length=collections.Counter()
for row in open('lines'):
 n,i,j,w=row.split();i=int(i);j=int(j)
 if n[:-2] in [r[0] for k in groups if not k.endswith('D') for r in groups[k]]:
  length[float(w)]+=math.hypot(i%2000-j%2000,(i%3200000)//2000-(j%3200000)//2000)*.05
print(sum(length.values()),length[.1],max(length),sum(v for k,v in length.items() if k<.2))
for f in (path/'Draft-fabrication').iterdir():
 if f.suffix=='.gbrjob':json.loads(f.read_text())
 elif f.suffix=='.drl':assert f.read_text().strip().endswith('M30')
 else:assert f.read_text().strip().endswith('M02*')
