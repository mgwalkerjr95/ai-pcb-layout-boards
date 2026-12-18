from board import *
z=[(449,456),(661,667),(1315,1324),(2464,2477),(2777,2806)]
open('work/rires','w').writelines(a for i,a in enumerate(open('work/result'),1) if not any(lo<=i<=hi for lo,hi in z))
readrouting('work/rires')
exec(open('work/patch.py').read())
generate()
def protect():
 a=open('work/data').read().splitlines()
 extra=[]
 for n,b,w,x,y,X,Y in tracks:
  if n[:-2] in ssid and b==1:extra.append(f'tr -1 3 {x} {y} {X} {Y} {w+.35} 0')
 print([l for l in a if l.startswith('route')])
 open('work/dd1','w').write('\n'.join(extra+a)+'\n')
protect()
