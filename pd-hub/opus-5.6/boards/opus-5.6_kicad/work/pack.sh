#!/bin/zsh
# pack.sh  every deliverable into output/
cd ./work
B=../hub/usb_pd_hub.kicad_pcb; O=../output; mkdir -p $O/gerber
kicad-cli pcb export gerbers -o $O/gerber/ -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts --subtract-soldermask --use-drill-file-origin $B | tail -1
kicad-cli pcb export drill -o $O/gerber/ --format excellon --excellon-units mm --excellon-separate-th --drill-origin plot --generate-map --map-format gerberx2 $B | tail -1
kicad-cli sch export pdf -o $O/schematic.pdf ../hub/usb_pd_hub.kicad_sch | tail -1
kicad-cli pcb export pdf -o $O/board_layers.pdf --mode-multipage -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Silkscreen,F.Fab --cl Edge.Cuts $B | tail -1
kicad-cli pcb export step -f -o $O/usb_pd_hub.step $B 2>&1 | tail -1
python3 ../gen/export.py | tail -1; ./kp.sh dumpfp.py 2>&1 | tail -1; python3 ../gen/fab.py
ls -la $O $O/gerber
