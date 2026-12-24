#!/bin/bash
# floorplan -> board -> overlap check + picture
K=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
python3 design/tools/floorplan.py; $K design/tools/build_board.py || exit 1
($K design/tools/check_place.py | grep -v -E "EDGE (J|D20[4-7])") & design/tools/view.sh work/placed.kicad_pcb work/pl.png ${1:-F.Cu,F.Courtyard,F.Silkscreen,Edge.Cuts} 330 & wait
