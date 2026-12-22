#!/bin/zsh
cd ./hub
kicad-cli sch erc --severity-all --format json -o $TMPDIR/erc.json usb_pd_hub.kicad_sch 2>/dev/null | grep Found
python3 -c "
import json,os,collections
d=json.load(open(os.environ['TMPDIR']+'/erc.json')); c=collections.Counter()
for s in d['sheets']:
    for v in s['violations']:
        c[v['type']]+=1
        if c[v['type']]<=12: print(s['path'],v['type'],v['severity'],v['description'],[ (i['description'][:90],i['pos']) for i in v['items']][:2])
print(c)"
