#!/bin/zsh
# final.sh  rebuild from the scripts and saved routing, prune dangling vias, finish, DRC
cd ./work
rm -f ../gen/prune.json ../gen/prune_t.json
./all.sh noauto >/dev/null
for k in 1 2; do
./kp.sh ../gen/apply.py >/dev/null 2>&1; ./drc.sh 0 >/dev/null
python3 - <<'P'
import json,os
d=json.load(open(os.environ['TMPDIR']+'/drc.json')); p=lambda v:(v['items'][0]['pos']['x'],v['items'][0]['pos']['y'])
for f,k in(('prune','via_dangling'),('prune_t','track_dangling')):
    fn=f'../gen/{f}.json'; L=(json.load(open(fn)) if os.path.exists(fn) else [])+[p(v) for v in d['violations'] if v['type']==k]; json.dump(L,open(fn,'w')); print(f,len(L))
P
done
./kp.sh ../gen/apply.py >/dev/null 2>&1; ./kp.sh ../gen/finish.py 2>&1 | grep -v "swig\|(0.0, 0.0)"; python3 ../gen/stackup.py; ./drc.sh 12 | cut -c1-250
