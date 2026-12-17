# USB-C to M.2 NVMe  /  A0

Start with [the review report](release/report.md). Open [the schematic](release/schematic.pdf) and the offline [copper viewer](release/board.html) locally. Choose a layer and click a pad or select a net. All layers are shown from the component side. The viewer is for inspecting geometry. Use the Gerber and drill files for CAM review.

- [Routed Circuit JSON](release/board.circuit.json) is the fixed layout corresponding to [the manufacturing archive](release/Gerbers-A0-review.zip).
- [Parts list](release/parts.csv) includes hardware and generic passive ratings. [Pin map](release/pins.csv), [pair lengths](release/pairs.csv) and [routed segments](release/segments.csv) are generated from the design.
- The tscircuit source is [index.circuit.tsx](index.circuit.tsx) with [custom footprints](footprints.tsx). The CLI schematic and PCB SVGs are in release. The local solver stage files are in release/autorouter. No router paths were drawn or edited by hand.
- Footprint references include the [KiCad Amphenol pattern](https://github.com/KiCad/kicad-footprints/blob/master/Connector_USB.pretty/USB_C_Receptacle_Amphenol_12401610E4-2A.kicad_mod), its [circular locator variant](https://github.com/KiCad/kicad-footprints/blob/master/Connector_USB.pretty/USB_C_Receptacle_Amphenol_12401610E4-2A_CircularHoles.kicad_mod), [Coilcraft XAL40xx](https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf), [Epson TSX-3225](https://www.digikey.com/en/products/detail/epson/TSX-3225-25-0000MF10Z-K3/17107907) and the [Winbond SN package](https://www.winbond-electronics.com/pdf-c9/w25q16jvssiq.pdf).

## Rebuild

Use the tscircuit CLI 0.0.3366 and Bun. From this folder, run the following with tsci on PATH. A new solve may change the routing. Recheck any new output before replacing the reviewed snapshot.

```sh
tsci check netlist index.circuit.tsx
tsci check schematic-placement index.circuit.tsx
tsci check placement index.circuit.tsx
tsci build index.circuit.tsx --disable-parts-engine --autorouter-timeout 400s --autorouter-dump-srj all --pcb-png --schematic-png --svgs
tsci check shorts dist/index/circuit.json --pixels-per-mm 80
tsci check pcb-style dist/index/circuit.json
tsci export dist/index/circuit.json -f gerbers -o factory.zip
```

The optional reporting scripts use Python 3, ReportLab and Shapely 2. Run from the project root after a passing build and export. The verification script checks the supplied parts list against the design and extracts the CAM files unchanged, omitting the CLI's unverified assembly CSVs.

```sh
cp dist/index/circuit.json release/board.circuit.json
cp dist/index/pcb.svg dist/index/schematic.svg release/
python3 scripts/sheets.py
python3 scripts/viewer.py
python3 scripts/measure.py
python3 scripts/copper.py
python3 scripts/reference.py
python3 scripts/verify.py
```
