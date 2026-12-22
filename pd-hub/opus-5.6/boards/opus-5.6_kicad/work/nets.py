import re,os,sys,collections
t=open(os.environ['TMPDIR']+'/n.net').read()
nets={}
i=t.index('(nets')
for b in re.split(r'\(net\s+\(code',t[i:])[1:]:
    nm=re.search(r'\(name "([^"]*)"',b).group(1)
    nets[nm]=[(r,p,(f or '')) for r,p,f in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)(?:\s+\(pinfunction "([^"]*)"\))?',b)]
if __name__=='__main__':
    print(len(nets),'nets')
    for n,v in sorted(nets.items()):
        if 'unconnected' in n: continue
        if re.search(r'^/PD2|USBA2|_2$',n) and len(sys.argv)<2: continue
        if n=='GND': print('GND',len(v)); continue
        print(n,':',' '.join(f"{r}.{p}"+(f"({f.split('_'+p)[0]})" if f and r[0] in 'UJQ' and f!=p else '') for r,p,f in v))
