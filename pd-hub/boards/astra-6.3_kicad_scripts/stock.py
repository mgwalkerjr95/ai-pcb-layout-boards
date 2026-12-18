import sys,concurrent.futures,json,os
sys.path.append('../../../tools/kicad/venv/lib/python3.14/site-packages')
from easyeda2kicad.easyeda.easyeda_api import EasyedaApi
a=EasyedaApi()
os.makedirs('stock',exist_ok=True)
def check(x):
 f='stock/'+x
 if os.path.exists(f):return
 r=a.search_jlcpcb_components(x,page_size=20)['results']
 print(x,[(i['model'],i['lcsc'],i['stock']) for i in r[:4]],flush=True)
 if r:json.dump(r,open(f,'w'))
with concurrent.futures.ThreadPoolExecutor(6) as e:list(e.map(check,sys.argv[1:]))
