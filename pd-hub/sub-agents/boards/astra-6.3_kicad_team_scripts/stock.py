"""Refresh JLCPCB stock snapshot from the same parts as the KiCad generator.
Run python3 stock.py with all design modules present, or specify module names.
Only successful catalog responses are cached in .stock-cache for 12 hours.
The JLCPCB product-page indication may lag the order or component library UI.
"""
import argparse,collections,csv,datetime,importlib,json,re,subprocess,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from design import parts
CACHE = Path('.stock-cache')
BASE='https://jlcpcb.com/partdetail/'

def parse(code, html):
    for payload in re.findall(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>',html,re.S):
        try:
            data=json.loads(payload)
        except ValueError:
            continue
        if data.get('@type') != 'Product' or data.get('sku') != code: continue
        avail = (data.get('offers') or {}).get('availability','').rsplit('/',1)[-1]
        if not avail: avail='Unverified'
        desc=data.get('description','').split('. Check prices,')[0]
        return {'status':avail,'mpn':data.get('mpn',''),'maker':(data.get('brand') or {}).get('name',''),
                'detail':desc,'UTC':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M')}

def check(code, fresh=False):
    file=CACHE/(code+'.json')
    if not fresh and file.exists() and time.time()-file.stat().st_mtime<43200:
        return json.loads(file.read_text())
    for attempt in range(3):
        if attempt: time.sleep(attempt*2)
        res=subprocess.run(['curl','-fLs','--max-time','15',BASE+code],capture_output=True)
        row=parse(code,res.stdout.decode('utf8','replace')) if res.returncode==0 else None
        if row:
            file.write_text(json.dumps(row))
            return row
    print('Unavailable listing', code)
    return {}

def make_report(filename='Stock.csv',fresh=False):
    CACHE.mkdir(exist_ok=True)
    groups=collections.defaultdict(list)
    for p in parts.values():
        code=(p.lcsc or '').strip().upper()
        groups[code,p.mpn or '',p.footprint,p.value].append(p.ref)
    codes=sorted({k[0] for k in groups if re.fullmatch(r'C[0-9]+',k[0])})
    print('Reading',len(codes),'JLCPCB codes for',len(parts),'parts',flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        info=dict(zip(codes,pool.map(lambda code:check(code,fresh),codes)))
    counts=collections.Counter()
    with open(filename,'w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['References','Qty','Value','Footprint','Design MPN','JLCPCB ID','Catalog MPN','Catalog manufacturer','Availability','Review','Checked UTC','Source','Catalog description'])
        for (code,mpn,fp,value),refs in sorted(groups.items(),key=lambda r:r[1][0]):
            row=info.get(code,{})
            name=row.get('mpn','')
            stat=row.get('status','Unverified')
            reason=[]
            if not code: reason.append('No JLCPCB ID')
            elif not row: reason.append('Check listing')
            elif stat=='OutOfStock': reason.append('Source separately')
            elif stat!='InStock': reason.append('Check availability')
            if not mpn: reason.append('Check MPN')
            elif name and name.casefold()!=mpn.casefold(): reason.append('Check MPN match')
            if reason: print(','.join(refs),code,mpn,'/',name,' | '.join(reason))
            counts[stat]+=len(refs)
            writer.writerow([', '.join(sorted(refs)),len(refs),value,fp,mpn,code,name,row.get('maker',''),stat,' | '.join(reason),row.get('UTC',''),BASE+code if code in info else '',row.get('detail','')])
    print('Units by product-page status',dict(counts))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('-o','--output',default='Stock.csv')
    ap.add_argument('--refresh',action='store_true')
    ap.add_argument('modules',nargs='*',default=['rails','hubs','usb','pd','mcu'])
    args=ap.parse_args()
    for module in args.modules: importlib.import_module(module.removesuffix('.py'))
    make_report(args.output,args.refresh)
