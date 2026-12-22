import re,sys,json; sys.path.insert(0,'.')
from jlc import q
import importlib.util
from concurrent.futures import ThreadPoolExecutor
t=open('../gen/design.py').read()
ids=sorted(set(re.findall(r"'(C\d{4,})'",t)))
def f(i):
    for _ in range(3):
        r=[c for c in q(i,5) if c['componentCode']==i]
        if r: return i,r[0]
    return i,None
out={}
with ThreadPoolExecutor(4) as ex:
    for i,c in ex.map(f,ids):
        if not c: print(i,'NOT FOUND'); continue
        out[i]=dict(mpn=c['componentModelEn'],mfr=c['componentBrandEn'],pkg=c['componentSpecificationEn'],stk=c['stockCount'],lib=c['componentLibraryType'],price=(c.get('componentPrices') or [{}])[0].get('productPrice'),desc=(c.get('describe') or '')[:110])
        o=out[i]; print(i,o['mpn'],'|',o['mfr'],'|',o['pkg'],'|',o['stk'],o['lib'],o['price'],'|',o['desc'][:80])
json.dump(out,open('../gen/stock.json','w'),indent=0)
