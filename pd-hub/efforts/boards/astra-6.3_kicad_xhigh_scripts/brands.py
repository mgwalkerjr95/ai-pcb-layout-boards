from stock import api,subprocess,json,ThreadPoolExecutor
from book import *
def query(k):
 try:
  s=json.loads(subprocess.check_output(['curl','-sL','--max-time','16',api,'-H','Content-Type: application/json','-d',json.dumps(dict(keyword=k,pageSize=12,currentPage=1))]))
  return next(t for t in s['data']['componentPageInfo']['list'] if t['componentCode']==k)
 except: return {}
ks=list(dict.fromkeys(o.lc for o in parts.values() if o.lc))
if __name__=='__main__':
 b={}
 for k,v in zip(ks,ThreadPoolExecutor(4).map(query,ks)):
  b[k]=v
  print(k,v.get('componentModelEn'),v.get('stockCount'),v.get('componentBrandEn'),flush=True)
  json.dump(b,open('brand.json','w'))
