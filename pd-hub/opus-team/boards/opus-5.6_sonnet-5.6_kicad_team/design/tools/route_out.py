"""python3: route_out.py route.in paths out.json : router output ('P n m ... flag', 'PATH ...' or checkpoint lines) -> track/via json used by design/routes/auto.py"""
import sys,json
N=[l.split()[1:4] for l in open(sys.argv[1]) if l.startswith("NET ")]; res=[]; seen=set()
def via(n,q):
    if (n,q) not in seen: seen.add((n,q)); res.append(dict(net=N[n][0],via=list(q)))
for ln in open(sys.argv[2]):
    t=ln.split(); k=1 if t[0] in("P","PATH") else 0; n=int(t[k]); m=int(t[k+1]); v=t[k+2:]; P=[(int(v[3*i]),float(v[3*i+1]),float(v[3*i+2])) for i in range(m)]
    segs=[]; cur=[P[0]]
    for p,q in zip(P,P[1:]):
        if q[0]!=p[0]: via(n,p[1:]); segs.append(cur); cur=[q]
        else: cur.append(q)
    segs.append(cur)
    if m==1 or (len(v)>3*m and v[-1]=="1"): via(n,P[-1][1:])
    for s in segs:
        if len(s)<2: continue
        c=[s[0]]
        for a,u,w in zip(s,s[1:],s[2:]):
            if abs((u[1]-a[1])*(w[2]-u[2])-(u[2]-a[2])*(w[1]-u[1]))>1e-6: c.append(u)
        c.append(s[-1]); res.append(dict(net=N[n][0],layer=("F","B","L3")[s[0][0]],w=[0.15,0.3][int(N[n][1])],pts=[[x,y] for _,x,y in c]))
json.dump(res,open(sys.argv[3],"w"),indent=0); print(len(res),"items, points",sum(len(r.get("pts",[])) for r in res),"vias",sum("via" in r for r in res))
