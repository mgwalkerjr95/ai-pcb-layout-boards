#!/bin/zsh
cd ./work
cp ../gen/rules.kicad_dru ../hub/usb_pd_hub.kicad_dru
./kp.sh ../gen/mkboard.py -n | grep -o 'stdout.*' ; ../.venv/bin/python crt.py; ../.venv/bin/python ../gen/plan.py && ./kp.sh ../gen/apply.py $1 && ./drc.sh 7 silk_edge_clearance,silk_overlap,silk_over_copper
