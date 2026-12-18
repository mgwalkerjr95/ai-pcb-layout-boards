import os,subprocess,json,sys,concurrent.futures
def data(c):
 f='ref/C'+c
 if not os.path.exists(f):subprocess.run(['curl','--retry','2','-sL','https://easyeda.com/api/products/C'+c+'/components?version=6.4.19.5','-o',f])
 return json.load(open(f))['result']
def show(c):
 try:
  a=data(c)
  pins=' '.join(i.split('~')[3]+':'+i.split('^^')[3].split('~')[4] for i in a['dataStr']['shape'] if i.startswith('P~'))
  pads=' '.join(i.split('~')[8] for i in a['packageDetail']['dataStr']['shape'] if i.startswith('PAD'))
  print(c,a['title'],pins,'|',pads,flush=True)
 except Exception as e:print(c,e)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(6) as e:list(e.map(show,sys.argv[1:]))
