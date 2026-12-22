#!/bin/zsh
cd ./hub
kicad-cli pcb drc --schematic-parity --severity-all --units mm --format json -o $TMPDIR/drc.json usb_pd_hub.kicad_pcb 2>/dev/null | grep -i found
python3 - "$@" <<'P'
import json,os,collections,sys
d=json.load(open(os.environ['TMPDIR']+'/drc.json')); N=int(sys.argv[1]) if len(sys.argv)>1 else 6; skip=sys.argv[2].split(',') if len(sys.argv)>2 else []
for k in('violations','unconnected_items','schematic_parity'):
    c=collections.Counter(); 
    for v in d[k]:
        c[(v['type'],v['severity'])]+=1
        if c[(v['type'],v['severity'])]<=N and v['type'] not in skip and k!='unconnected_items' or (k=='unconnected_items' and 'unc' in sys.argv): print(v['type'],'|',v['description'][:110],'|',' || '.join(i['description'][:75]+' @%.2f,%.2f'%(i['pos']['x'],i['pos']['y']) for i in v['items'][:2]))
    print('==',k,dict(c))
P
