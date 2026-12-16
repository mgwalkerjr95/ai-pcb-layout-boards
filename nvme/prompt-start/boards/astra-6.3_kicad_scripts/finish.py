from route import *
import ctypes as ct
run=ct.CDLL('./auto.dylib').run
def auto(k,m=None,w=.16,verbose=False):
 n=pads[k][3]
 def grid(t):
  a=pads[t] if type(t)==str else t
  return round(a[0]*20),round(a[1]*20),a[2]
 if m and type(m)==str:assert pads[m][3]==n
 mode=0 if m else [None,G,V,U,T].index(n)
 data=[j for t,*b in obs for j in [int(n==t),*b]]
 out=(ct.c_int*20000)()
 for wd in dict.fromkeys([w,min(w,.16),.125,.105]):
  length=run(len(obs),(ct.c_double*len(data))(*data),ct.c_double(wd),*grid(k),*grid(m or (0,0,0)),out,mode)
  if length:break
 if not length:print('FAIL',k,m,n);return
 path=out[1:length]
 if out[0]:via(n,path[0]%750/20,path[0]//750%560/20)
 path=[r for j,r in enumerate(path) if j in (0,len(path)-1) or r-path[j-1]!=path[j+1]-r]
 for r,t in zip(path,path[1:]):
  x,y,z=r%750/20,r//750%560/20,r//420000
  if t//420000!=z:via(n,x,y)
  else:wire(n,z,wd,(x,y),(t%750/20,t//750%560/20))
 if verbose or wd<.125:print(k,m,wd,[(i%750/20,i//750%560/20,i//420000) for i in path])
for k,m in [('C24.1',(11.5,10.5,1)),('C25.1',(12.7,16.15,1)),('C26.1',(16.7,16.15,1)),('C27.1',(17.6,14.9,1)),('C28.1',(17.6,12.1,1)),('C29.1','C36.1'),('C36.1',(11.5,10.5,1)),('U1.6','C18.1'),('U1.11','C19.1'),('U1.52','C21.1'),('U1.56','C20.1'),('U1.32','C22.1'),('U1.16','C17.1'),('U3.7','U3.8'),('U3.8','C23.1'),('C35.1','J2.4')]:auto(k,m,.21)
for k,m in [('U1.19','C16.1'),('U1.50','Y1.1'),('U1.51','Y1.3'),('C32.1','Y1.1'),('C33.1','Y1.3')]:auto(k,m,.16,True)
#for k,m in [('J1.A6','J1.B6'),('J1.A7','J1.B7'),('U1.17','J1.A7'),('U1.18','J1.A6')]:auto(k,m,.19,True)
for k in ['C30.1','C31.1','U1.60','U1.63','U2.5','R1.1','R2.2','C2.2','C14.1','C14.2','C15.2','C16.2','C17.1','C17.2','C18.1','C19.1','C20.1','C21.1','C22.1','R6.1']:auto(k,None,.21,True)
for k,m in [('U1.54','J2.50'),('U1.55','J2.52'),('U1.3','U3.2'),('U1.5','U3.5'),('U1.4','U3.6'),('U1.7','U3.1'),('U3.1','R10.1'),('R6.2','R7.2'),('R8.2','C34.1'),('U1.10','R7.2'),('U1.15','R8.2'),('J1.A5','R4.1'),('J1.B5','R5.1'),('U1.62','R4.1'),('U1.61','R5.1'),('J2.52','R9.1')]:auto(k,m,.15,True)
for k in ['U3.3','U3.8','R8.1','R9.2','R10.2']:auto(k,None,.19)
for k,(_,_,z,n,*_) in pads.items():
 if n==G and z!=2 and k not in ['U4.9','C37.2','U1.65','U1.60','U1.63','U2.1','C1.2','C2.2','C4.2','C5.2','R2.2','C14.2','C15.2','C16.2','C17.2']:auto(k,None,.21)
if __name__=='__main__':check()
