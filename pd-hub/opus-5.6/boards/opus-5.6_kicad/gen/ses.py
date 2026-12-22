"""Reads r.ses, writes routed.json with only the autorouter's own tracks and vias."""
import re,os,json,sys
H=os.path.dirname(os.path.abspath(__file__)); t=open(os.environ['TMPDIR']+'/r.ses').read()
R=json.load(open(H+'/routes.json')); i=t.index('(network_out'); res=float(re.search(r'\(resolution um (\d+)\)',t[t.index('(routes'):]).group(1))*1000
COV=set(map(tuple,json.load(open(os.environ['TMPDIR']+'/cover.json')))); fix=set(); fv={(round(v[0],2),round(v[1],2)) for v in R['vias']}
for a in R['tracks']: fix.add((round(a[0],2),round(a[1],2),round(a[2],2),round(a[3],2),a[5])); fix.add((round(a[2],2),round(a[3],2),round(a[0],2),round(a[1],2),a[5]))
T=[];V=[]
for b in re.split(r'\(net\s',t[i:])[1:]:
    n=re.match(r'"([^"]*)"|(\S+)',b); n=n.group(1) or n.group(2)
    for w in re.finditer(r'\(path (\S+) (\S+)([^)]*)\)',b):
        c=[float(v)/res for v in w.group(3).split()]; p=[(c[k],-c[k+1]) for k in range(0,len(c),2)]
        for a,q in zip(p,p[1:]):
            if (round(a[0],2),round(a[1],2),round(q[0],2),round(q[1],2),w.group(1)) in fix or a==q or (round(a[0],2),round(a[1],2),round(q[0],2),round(q[1],2)) in COV or (round(q[0],2),round(q[1],2),round(a[0],2),round(a[1],2)) in COV: continue
            T.append((round(a[0],4),round(a[1],4),round(q[0],4),round(q[1],4),float(w.group(2))/res,w.group(1),n))
    for v in re.finditer(r'\(via "?([^\s"]+)"? (\S+) (\S+)',b):
        x,y=float(v.group(2))/res,-float(v.group(3))/res
        if (round(x,2),round(y,2)) in fv: continue
        m=re.search(r'_(\d+):(\d+)_um',v.group(1)); V.append((round(x,4),round(y,4),int(m.group(1))/1000,int(m.group(2))/1000,n))
json.dump(dict(tracks=T,vias=V),open(H+'/routed.json','w')); print(len(T),'tracks',len(V),'vias')
