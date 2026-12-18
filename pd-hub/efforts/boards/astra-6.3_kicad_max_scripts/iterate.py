import json,os,subprocess,sys,collections
subprocess.run(['python3','work/routes.py'],check=True)
base=open('work/data').read().split('route ')
jobs=base[1:]
prio=collections.defaultdict(float)
best=10000
for it in range(15):
 ids=sorted(range(len(jobs)),key=lambda i:i-prio[i])
 r=subprocess.run(['work/router'],input=(base[0]+''.join('route '+jobs[i] for i in ids)).encode(),capture_output=True)
 err=r.stderr.decode()
 fails=[ids[int(l.split()[1])] for l in err.splitlines() if l.startswith('fail ')]
 print(it,len(fails),[jobs[i].split()[1] for i in fails],flush=True)
 if len(fails)<best:
  best=len(fails);open('work/result','wb').write(r.stdout);open('work/errors','w').write(err);json.dump(dict(prio),open('work/order','w'))
 if not fails:break
 for i in fails:prio[i]=min(i-5,prio[i]+(260 if it<3 else 130)+it*.4)
