from power import *
from concurrent.futures import ThreadPoolExecutor
import subprocess
api='https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList'
def get(k):
 try:
  s=json.loads(subprocess.check_output(['curl','-sL','--max-time','18',api,'-H','Content-Type: application/json','-d',json.dumps(dict(keyword=k,pageSize=30,currentPage=1))]))
  return [dict(name=t.get('componentModelEn'),lc=t.get('componentCode'),package=t.get('componentSpecificationEn'),stock=t.get('stockCount'),desc=t.get('describe')) for t in s['data']['componentPageInfo']['list']]
 except: return []
if __name__=='__main__':
 import sys
 ks=sys.argv[1:] or sorted(set(o.mpn for o in parts.values() if o.r[0] in 'UJLFQDY' or o.mpn!=o.v))
 st=json.load(open('stock.json')) if os.path.isfile('stock.json') else {}
 for key,ls in zip(ks,ThreadPoolExecutor(4).map(get,ks)):
  print(key,[(t['lc'],t['name'],t['stock']) for t in ls[:2]],flush=True)
  st[key]=ls
  json.dump(st,open('stock.json','w'))
