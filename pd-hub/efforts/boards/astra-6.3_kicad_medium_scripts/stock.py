import os,glob,re,concurrent.futures as cf,subprocess as sp,sys
def check(i):
 f='research/stock/'+i
 if not os.path.exists(f):sp.run(['curl','-Ls','--max-time','12','https://jlcpcb.com/partdetail/C'+i,'-o',f])
 if not os.path.exists(f):return
 s=open(f).read().replace('\\','')
 def find(p):return next(iter(re.findall(p,s)), '?')
 print(i,find('<title>([^<|]+)'),find('schema.org/(InStock|OutOfStock|PreOrder)'),find('"canPresaleNumber":(\\d+)'))
with cf.ThreadPoolExecutor(6) as pool:list(pool.map(check,[os.path.basename(i)[:-5] for i in glob.glob('research/[0-9]*.json')]+sys.argv[1:]))
