import sys,json,concurrent.futures,subprocess,os
def get(x):
 if os.path.exists(x+'.json'):return
 subprocess.run(['curl','-sL','https://easyeda.com/api/products/'+x+'/components','-o',x+'.json'])
 try:
  a=json.load(open(x+'.json'))['result'];print(x,a['packageDetail']['title'])
 except:print('error',x)
with concurrent.futures.ThreadPoolExecutor(6) as e:list(e.map(get,sys.argv[1:]))
