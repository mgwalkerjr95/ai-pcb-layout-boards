# fab.py  BOM.csv + CPL.csv in output/  (needs $TMPDIR/bom.json from export.py, $TMPDIR/fps.json from dumpfp.py)
import json,os,re,csv,math
T=os.environ['TMPDIR']; R=os.path.dirname(os.path.abspath(__file__))+'/..'; O=R+'/output'
bom=json.load(open(T+'/bom.json')); fps=json.load(open(T+'/fps.json')); stk=json.load(open(R+'/gen/stock.json'))
# vendor footprint fitted to ours: (extra rotation, local origin offset)
FIT={'J1':(0,0,0),'D600':(270,0,0),'U605':(270,0,0),'J70':(270,0,0),'U50':(270,0,0),'U10':(270,0,0),'J800':(0,0,0),'U601':(0,0,0),'U600':(0,0,0),'U1':(0,0,0)}
# public JLCKicadTools table, plus U31 by analogy with the other QFNs
TAB=[('SOT-23',270),('LQFP',270),('USON-10',270),('CP_E',180),('Texas_RUK',270),('Texas_RNH',270)]
rows=[]; src={'fit':[],'table':[],'unconfirmed':[]}; tot=0
bw=csv.writer(open(O+'/BOM.csv','w',newline='')); bw.writerow(['Comment','Designator','Footprint','LCSC Part #','Qty','Manufacturer Part','Manufacturer','JLCPCB type','JLCPCB stock 2026-12-21','Unit price USD'])
for x in bom:
    s=stk[x['lcsc']]; fp=x['fp'].split(':')[1]
    bw.writerow([x['value'],','.join(x['refs']),fp,x['lcsc'],len(x['refs']),x['fields']['MPN'],x['fields']['Manufacturer'],{'base':'Basic','expand':'Extended'}.get(s['lib'],s['lib']),s['stk'],s['price']]); tot+=len(x['refs'])*(s['price'] or 0)
    fit=next((FIT[r] for r in x['refs'] if r in FIT),None)
    if fit: d,ox,oy=fit; src['fit']+=x['refs']
    else:
        d=next((v for k,v in TAB if fp.startswith(k)),None); ox=oy=0
        if d is None:
            d=0
            if x['refs'][0][0] in 'DQJ': src['unconfirmed']+=x['refs']
        else: src['table']+=x['refs']
    for r in x['refs']:
        f=fps[r]; th=math.radians(f['r']); X=f['x']+ox*math.cos(th)+oy*math.sin(th); Y=f['y']-ox*math.sin(th)+oy*math.cos(th)
        rows.append([r,f'{X-50:.3f}mm',f'{130-Y:.3f}mm','Top' if f['side']=='T' else 'Bottom',f'{(f["r"]+d)%360:g}'])
cw=csv.writer(open(O+'/CPL.csv','w',newline='')); cw.writerow(['Designator','Mid X','Mid Y','Layer','Rotation']); cw.writerows(rows)
print(len(rows),'placed',len(bom),'lines',sum(1 for x in bom if stk[x['lcsc']]['lib']=='base'),'basic  cost/board',round(tot,2)); print({k:' '.join(v) for k,v in src.items()})
print('low',[(x['refs'],stk[x['lcsc']]['mpn'],stk[x['lcsc']]['stk']) for x in bom if stk[x['lcsc']]['stk']<1000])
