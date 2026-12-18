#!/bin/bash
set -e
python3 design/exchange.py work/$1
sed -i '' -e 's/layer inner2 (type power)/layer inner2 (type signal)/' -e '/(plane VIN/d' -e '/(plane V5/d' -e 's/(circle \([^ ]*\) 450)/(circle \1 400)/g' -e 's/width 110/width 100/g;s/width 215/width 135/g;s/width 140/width 110/g;s/width 190/width 120/g;s/clearance 105/clearance 100/g' work/$1.dsn
bash work/route $1 $2 
