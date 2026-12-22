#!/bin/zsh
# route.sh [iterations]  maze route, apply, DRC
cd ./work
rm -f ../gen/prune.json ../gen/prune_t.json; ../.venv/bin/python ../gen/router.py ${1:-60} | awk '!/s conflicts/ || /^[0-9]*[05] /'; ./kp.sh ../gen/apply.py >/dev/null 2>&1; ./drc.sh 6 silk_edge_clearance,silk_overlap,silk_over_copper unc | cut -c1-240 | head -70
