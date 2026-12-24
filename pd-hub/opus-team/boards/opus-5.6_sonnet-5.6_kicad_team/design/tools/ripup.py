#!/usr/bin/env python3
"""ripup.py out.json x1 y1 x2 y2 [layers] : removes every autorouted net with copper in the box from design/routes/auto*.json (they are routed again in the next pass)"""
import json,sys,glob,os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); x1,y1,x2,y2=map(float,sys.argv[1:5]); L=sys.argv[5].split(",") if len(sys.argv)>5 else ["F","B","L3"]
F=sorted(glob.glob(R+"/design/routes/auto*.json")); bad=set()
def seg(a,b):
    n=int(max(abs(a[0]-b[0]),abs(a[1]-b[1]))/.05)+1
    return any(x1<=a[0]+(b[0]-a[0])*k/n<=x2 and y1<=a[1]+(b[1]-a[1])*k/n<=y2 for k in range(n+1))
D={f:json.load(open(f)) for f in F}
for d in D.values():
    for r in d:
        if "via" in r: bad|={r["net"]} if x1<=r["via"][0]<=x2 and y1<=r["via"][1]<=y2 else set()
        elif r["layer"] in L and any(seg(a,b) for a,b in zip(r["pts"],r["pts"][1:])): bad.add(r["net"])
print("ripped:",sorted(bad))
for f,d in D.items(): json.dump([r for r in d if r["net"] not in bad],open(f,"w"),indent=0)
