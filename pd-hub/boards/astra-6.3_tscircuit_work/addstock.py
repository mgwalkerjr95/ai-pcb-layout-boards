import re,csv,subprocess,concurrent.futures
def stock(r):
 k=r['JLCPCB']
 if not k:return
 s=subprocess.run(['curl','-Ls','--max-time','22','https://jlcpcb.com/partdetail/'+k],capture_output=True).stdout.decode(errors='ignore').replace('\\"','"')
 q=re.search('"overseasStockCount":(\\d+)',s)
 m=re.search('og:title" content="(.*?) [|]',s)
 if q and m and k in s: print(k,q[1],m[1],flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(stock,[{'JLCPCB':k} for k in __import__('sys').argv[1:]]))
