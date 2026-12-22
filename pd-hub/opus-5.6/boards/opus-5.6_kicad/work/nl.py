import sys; sys.path.insert(0,'../gen')
import net,collections
c,n=net.load(False); pn={(r,p):k for k,v in n.items() for r,p in v}
S=sys.argv[1:]
for r in sorted(c,key=lambda r:(r[0],int(''.join(x for x in r if x.isdigit()) or 0))):
    if not any(r.startswith(s) or r==s for s in S): continue
    ps=sorted([p for q,p in pn if q==r],key=lambda p:(len(p),p)); print(r,c[r]['value'],' '.join(f"{p}={pn[(r,p)].replace('/PD1/','').replace('unconnected-','NC')[:22]}" for p in ps))
