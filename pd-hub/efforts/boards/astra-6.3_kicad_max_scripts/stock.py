import subprocess,re,concurrent.futures,json,os,sys
def ck(c):
 f='work/stock/'+c; link='https://jlcpcb.com/partdetail/'+c
 if not os.path.exists(f):
  a=subprocess.run(['curl','--max-time','22','-LsS',link],stdout=subprocess.PIPE).stdout.decode(errors='ignore').replace('\\"','"')
  if not len(a)>18000:
   a=subprocess.run(['curl','--max-time','22','-LsS',link.replace('/'+c,'/JLCPCB/'+c)],stdout=subprocess.PIPE).stdout.decode(errors='ignore').replace('\\"','"')
  k=a.find('"componentCode":"'+c+'","componentModelEn":')
  data=[c,link]
  for field in ['componentModelEn','componentSpecificationEn','canPresaleNumber','overseasStockCount','componentLibraryType']:
   m=re.search('"'+field+'":("[^"]*"|[.0-9]+|null)',a[max(0,k):k+5000] if k!=-1 else a)
   data.append(m[1].strip('"') if m else '?')
  print(*data,flush=True)
  if data[2]!='?':json.dump(data,open(f,'w'))
os.makedirs('work/stock',exist_ok=True)
with concurrent.futures.ThreadPoolExecutor(6) as pool:list(pool.map(ck,set(sys.argv[1:])))
