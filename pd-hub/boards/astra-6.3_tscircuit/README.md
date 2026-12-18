# USB-C hub R0

**Review only. Do not fabricate or energize.** Read Checks.pdf for the power bottlenecks, SuperSpeed limitations, assembly requirements and validation gaps. The hardware assumes regulated 24 V DC, centre positive. No firmware is included.

## Using the files

- Open Schematic.pdf for the interconnect overview and thirteen pin-level sheets. All occurrences of a given net name are connected. Pin-map.csv cross-references tscircuit pin ordinals to physical pads. For example J6 pin8 is A4. A dash in the net column means no connection.
- Board.pdf has a placement key, all four copper layers viewed from above and a combined view of the high-speed nets. The coloured body outlines are guides. The connector labels in the copper view are on a separate silkscreen Gerber.
- Hub.circuit.json contains the routed design. The TSX entry builds the netlist and component placement. Route data are stored separately in design/routes.json. Running the TSX alone in the editor shows the placement stage. The project uses tscircuit with saved pair geometry, Specctra interchange with Freerouting 2.6, manual edits, and polygon pours. The schematic PDF and layer drawings use the same pad table and net assignments as the circuit JSON.
- The Gerber ZIP has four copper layers, two mask, two paste, two legend, the profile and metric plated and non-plated drills. The bottom paste and legend are empty. Shell slots are excluded from paste. Automatic pick and place was excluded because the pads are already rotated in footprint coordinates. Use vendor orientation data before assembly.
- BOM.csv is grouped by function and component. Supplier numbers and inventory are a snapshot from tscircuit search and JLCPCB part details. They do not reserve stock. Confirm component voltage, DC bias, surge, ripple, thermal ratings and package fit.
- In SuperSpeed-pairs.csv, width and length refer to planar centre lines and the fixed length is the mean per leg of nominally coupled sections. A channel may span multiple rows. Power-paths.csv uses tscircuit pin ordinals and tests the continuity of conductor polygons after shrinking each side by half the indicated width. This simplified screen treats via and pad contacts as ideal junctions. It cannot predict ampacity.
- In verification, v0 and t0 refer to the first via and trace in design/routes.json. Drill intersections are recorded separately from annular land overlaps.

## Rebuilding the review data

Run these commands from the extracted project directory. The saved placement is included in dist/index/circuit.json so the Python geometry steps also work independently. Install the matching tscircuit CLI and React from package.json with Bun, and the Python packages from requirements.txt. Run the TSX checks before rebuilding after any edits.

```sh
bun install
bunx tsci check netlist index.circuit.tsx
bunx tsci check schematic-placement index.circuit.tsx
bunx tsci check placement index.circuit.tsx
bunx tsci build index.circuit.tsx --disable-parts-engine --routing-disabled --pcb-png --schematic-png
python3 -m pip install -r requirements.txt
mkdir -p output
python3 design/copper.py design/routes.json review
python3 design/dfm.py review
python3 design/feeds.py review
python3 design/draw.py
python3 design/layers.py review output/Board.pdf
bunx tsci check shorts review/Hub.circuit.json
bunx tsci check pcb-style review/Hub.circuit.json
bunx tsci export review/Hub.circuit.json -f gerbers -o Manufacturing.zip
python3 design/fabrication.py review
```

Use design/hub.json for the part, pad and net table, design/positions.json for schematic positions and design/sourcing.json for supplier references. All geometry is in millimetres with Y increasing towards the computer edge. The saved copper depends on those exact pad coordinates. Routing must be revisited after edits. The BOM and Checks.pdf are revision-specific snapshots.
