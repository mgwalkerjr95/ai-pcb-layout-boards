#!/bin/bash
# Fabrication outputs from hw/usbpd_hub.kicad_pcb (JLCPCB conventions)
set -e
P=hw/usbpd_hub.kicad_pcb; G=fab/gerbers; mkdir -p $G; find $G -type f \( -name '*.g*' -o -name '*.drl' -o -name '*.pdf' \) -delete
kicad-cli pcb export gerbers --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask --no-x2 --no-netlist -o $G/ $P >/dev/null &
kicad-cli pcb export drill --format excellon --drill-origin absolute --excellon-separate-th --excellon-units mm --generate-map --map-format gerberx2 -o $G/ $P >/dev/null &
kicad-cli pcb export pos --format csv --units mm --side both --exclude-dnp -o fab/pos_raw.csv $P >/dev/null &
kicad-cli sch export pdf -o docs/schematic.pdf hw/usbpd_hub.kicad_sch >/dev/null 2>&1 &
wait
python3 -I design/tools/bom.py
(cd fab && rm -f usbpd_hub_gerbers.zip && zip -q -j usbpd_hub_gerbers.zip gerbers/*)
ls -la fab $G
