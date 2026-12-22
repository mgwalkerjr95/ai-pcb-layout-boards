import re,os,subprocess
HUB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','hub')
def load(fresh=True):
    f=os.environ['TMPDIR']+'/n.net'
    if fresh: subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadsexpr','-o',f,HUB+'/usb_pd_hub.kicad_sch'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    t=open(f).read(); i=t.index('(nets'); comps={}; nets={}
    for b in re.split(r'\(comp\s',t[:t.index('(libparts')])[1:]:
        g=lambda k: (re.search(r'\(%s "([^"]*)"'%k,b) or [None,''])[1]
        fl={m[0]:m[1] for m in re.findall(r'\(field\s+\(name "([^"]+)"\)\s+"([^"]*)"\)',b)}
        sp=re.search(r'\(sheetpath\s+\(names "([^"]*)"\)\s+\(tstamps "([^"]*)"\)',b)
        ts=re.search(r'\(tstamps "([^"]*)"\)\s*(?:\(units|\)|$)',b[sp.end():])
        comps[g('ref')]=dict(value=g('value'),fp=g('footprint'),fields=fl,sheet=sp[1],path=sp[2]+ts[1])
    for b in re.split(r'\(net\s+\(code',t[i:])[1:]:
        nm=re.search(r'\(name "([^"]*)"',b).group(1)
        nets[nm]=re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',b)
    return comps,nets
