from routes import *
import re
readrouting('work/base')
exec(open('work/patch.py').read())
# probe available GPIO escapes 
def repin(pin):
 u=pa['U17.19'];l=u['n']
 if pin!=19:
  v=pa['U17.'+str(pin)];assert v['n']=='-'
  npads[l].remove(u);npads[l].append(v);v['n']=l;u['n']='-'
 generate()
 data=open('work/data').read().split('route ')
 jobs=[j for j in data[1:] if j.split()[1]=='LED_C1'];print(len(data),len(jobs))
 res=subprocess.run(['work/router3'],input=(data[0]+''.join('route '+j for j in jobs)).encode(),capture_output=True)
 print(pin,res.stderr,len(res.stdout))
 if pin!=19:npads[l].remove(v);npads[l].append(u);u['n']=l;v['n']='-'
 if '0 failures' in res.stderr.decode():
  open('work/LED'+str(pin),'wb').write(res.stdout)
for pin in [19,29,32,3]:repin(pin)
