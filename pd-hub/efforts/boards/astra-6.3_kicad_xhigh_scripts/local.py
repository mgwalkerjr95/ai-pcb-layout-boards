from pcb import *
from access import dump
import sys,subprocess
nets=set(sys.argv[1:]); lines=open('sol2').readlines();open('tmpnets','w').writelines(s for s in lines if s.split()[1] not in nets)
loadtracks('tmpnets');dump()
lines=open('input').read().splitlines();f=open('ninput','w');active=True
for l in lines:
 if l.startswith('n '):active=l.split()[1] in nets
 if active:print(l,file=f)
f.close()
subprocess.run('./local <ninput 2>local-log',shell=True)
print(open('local-log').read()[-300:])
loadtracks('reroute')
for n in nets:
 print(n,round(sum(hypot(x-X,y-Y) for m,z,w,x,y,X,Y in fix if m==n),2),sum(1 for a in vfix if a[0]==n))
open('solution','w').write(open('tmpnets').read()+open('reroute').read())
