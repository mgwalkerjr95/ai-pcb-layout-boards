import gzip,json,sys,glob,re
if not sys.argv[1:]:
 out=open('work/simple','w')
 for f in glob.glob('work/cat*.gz'):
  try:
   with gzip.open(f,'rt') as db:
    next(db)
    for s in db:
     a=json.loads(s);print(f[8:-3],a[9],a[0],a[1],a[3],file=out)
  except:pass
else:
 ss=open('work/simple').read().splitlines()
 for r in sys.argv[1:]:
  a=[s for s in ss if re.search(r,s,re.I)]
  print('-----',r,len(a))
  for s in sorted(a,key=lambda s:-int(s.split()[1]))[:4]:print(s[:145])
