import json,subprocess,concurrent.futures,sys
d=json.load(open('work/github'))
def save(i):
 u=d[i]['download_url']
 f='work/cat'+str(i)+'.gz'
 for url in [u,u.replace('https://raw.githubusercontent.com/yaqwsx/jlcparts/gh-pages/','https://yaqwsx.github.io/jlcparts/')]:
  p=subprocess.run(['curl','-sSL','--max-time','25',url,'-o',f])
  if not p.returncode and open(f,'rb').read(2)==b'\x1f\x8b':return
 print(i,'failed')
with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(save,map(int,sys.argv[1:])))
