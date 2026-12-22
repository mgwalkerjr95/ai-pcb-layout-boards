# Check files

DRC.rpt includes board to schematic parity. ERC.rpt covers all nine sheets. Verification.txt records independent export and drill checks. Port-map.txt covers signal assignments at component pins. Netlist.xml is KiCad's schematic export.

DC-model.py reproduces the positive-rail estimates in Power-analysis.txt. Run it from the project root with DENSITY=20, the included Checks/pads.txt, and Python with numpy, scipy, sexpdata and Pillow. Field.py needs numpy and scipy. See Pair-method.md for assumptions.
