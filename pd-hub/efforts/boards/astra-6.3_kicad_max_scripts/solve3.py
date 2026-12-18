import json,os,subprocess,sys,collections,random
subprocess.run(['python3','work/routes.py'],check=True)
base=open('work/data').read().split('route ')
jobs=base[1:];prio=collections.defaultdict(float)
for i,j in enumerate(jobs):
 name=j.split()[1]
 if name in ['C1_EN','C2_REQ','C1_MID','C2_EN','C1_FLG','C2_CC2','C2CC2','C2_SEL']:prio[i]=i-55.25
best=10000
if len(sys.argv)>1:prio.update({int(i):x for i,x in json.load(open(sys.argv[1])).items()})
for it in range(14):
 ids=sorted(range(len(jobs)),key=lambda i:i-prio[i])
 r=subprocess.run(['work/router3'],input=(base[0]+''.join('route '+jobs[i] for i in ids)).encode(),capture_output=True,check=True)
 err=r.stderr.decode()
 fails=[ids[int(l.split('fail ')[1].split()[0])] for l in err.splitlines() if 'fail ' in l]
 print(it,len(fails),[jobs[i].split()[1] for i in fails],flush=True)
 if len(fails)<best:
  best=len(fails);open('work/dd','wb').write(r.stdout);open('work/errs','w').write(err);json.dump(dict(prio),open('work/ddorder','w'))
 if not fails:break
 for i in fails:prio[i]=min(i-4,prio[i]+(.3*(i-prio[i])+17)+.01*it)
