#!/bin/bash
# final_auto.sh dir outfile : router result -> straightened, close same-net vias merged -> design/routes/auto.json -> pruned build in dir/f.kicad_pcb
K=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3; export PYTHONUNBUFFERED=1; d=$1
[ -n "$2" ] && python3 design/tools/route_out.py $d/route.in $d/$2 design/routes/auto.json
mkdir -p $d/s $d/p; cp work/lead/s0/b0.kicad_p* $d/s/
$K design/tools/route_io.py $d/s/b0.kicad_pcb --smooth --l3core --out $d/s/auto.json 2>&1 | grep "smooth\|points"
python3 - $d/s/auto.json <<'P'
import json,math,sys
R=json.load(open(sys.argv[1])); V=[r for r in R if "via" in r]; drop=[]
for i,a in enumerate(V):
    for b in V[i+1:]:
        d=math.dist(a["via"],b["via"])
        if a["net"]==b["net"] and d<0.46 and b not in drop and a not in drop:
            L={r["layer"] for r in R if "pts" in r and r["net"]==b["net"] and any(math.dist(p,b["via"])<.01 for p in (r["pts"][0],r["pts"][-1]))}
            print("merged",a,b,L); drop.append(b); R+=[dict(net=a["net"],layer=l,w=0.15,pts=[a["via"],b["via"]]) for l in L]
json.dump([r for r in R if r not in drop],open("design/routes/auto.json","w"),indent=0)
P
$K design/tools/assemble.py --out $d/p/f.kicad_pcb --prune --drc --un --silk --max 40 2>&1 | grep -v Debug | sed -n '/prune/,$p'
