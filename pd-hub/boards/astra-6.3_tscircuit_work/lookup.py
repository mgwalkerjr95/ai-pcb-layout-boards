import subprocess as sp,json,concurrent.futures,sys,os
def query(k):
 p='ref/'+k+'.json'
 if not os.path.exists(p):
  r=sp.run(['tsci','search','--jlcpcb',k,'--json'],capture_output=True)
  if b'"results"' not in r.stdout: print(k,r.stderr[:100]);return
  open(p,'wb').write(r.stdout)
 a=json.load(open(p))['results']
 print(k,*['%s C%s %s %s'%(i['mfr'],i['lcsc'],i['stock'],i['package']) for i in a[:4]],flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as e:list(e.map(query,sys.argv[1:]))
