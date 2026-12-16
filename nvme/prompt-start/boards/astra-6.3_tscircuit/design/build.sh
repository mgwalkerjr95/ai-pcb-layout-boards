set -eu
mkdir -p debug output
python design/layout.py
tsci check netlist index.circuit.tsx >debug/netlist 2>debug/netlist.log
grep -q '^Errors: 0$' debug/netlist
tsci check schematic-placement index.circuit.tsx >debug/schematic-placement 2>debug/schematic.log
if grep -q SchematicPlacementIssues debug/schematic-placement; then exit 1; fi
tsci check placement index.circuit.tsx >debug/placement 2>debug/placement.log || grep -q '^Errors: 0$' debug/placement
grep -q '^Errors: 0$' debug/placement
tsci build --pcb-png --schematic-png --disable-parts-engine --ignore-errors index.circuit.tsx >debug/build 2>debug/build.log
