# USB-C to NVMe • Rev A1

Open [the check record](output/Checks.pdf) before using this prototype. The [schematic](output/Schematic.pdf) and [board drawings](output/Board.pdf) cover 55 fitted parts. Use the [parts list](output/Parts.csv) and [pin schedule](output/Pin-map.csv) together. The [routed Circuit JSON](output/adapter.circuit.json) contains all four copper layers. The [Gerber archive](output/Gerbers.zip) contains eleven RS-274X layers and two metric Excellon files. No firmware or production approval is included.

## Board setup

Select [JLC04161H-7628](https://jlcpcb.com/features/4-layer-pcb), 1.6 mm, 110 × 28 mm. Read all layers in the same top-view coordinates. Use L1-Top.GTL, L2-Ground.G2, L3-Power.G3 and L4-Bottom.GBL in that order. The profile follows the centre of the 0.05 mm stroke. PLATED.drl includes vias and connector pins. NON_PLATED.drl includes the M2 clearance hole and connector locators. Specify tented vias, review controlled impedance and confirm CAM layer order. The PDF assembly views and pin schedule use the upper left corner as origin with Y increasing downwards. Gerber and Excellon coordinates use the lower left, Y increasing upwards.

The long-edge USB-C socket requires a 5 V source advertising 3 A for full load. The two Rd resistors request sink attachment. The circuit does not limit loading to the advertised current. The 3 A rail budget includes U1 I/O, U3, U4 and the SSD. Use an SSD that leaves margin for these loads and transients. Inrush, port protection and cooling need testing.

Before procurement, confirm [J1 availability](https://www.digikey.com/en/products/detail/amphenol-cs-commercial-products/12401548E4-2A/5318158), [flash sourcing](https://www.digikey.com/en/products/detail/winbond-electronics/W25X40CLSSIG/3524598), the JMS583 mask revision and a permitted matching SPI image. The parts list gives candidate order codes. No substitutions have been qualified. Check first-article fit, including J1 stake drills and the screw spacer. The [TE socket](https://www.te.com/en/product-1-2199230-6.html) faces the SSD extending along +X. The 78.25 mm dimension from peg line to screw uses the [2280 mounting convention](https://taoic.oss-cn-hangzhou.aliyuncs.com/9251/product/HLZWB002_1671618284000.pdf#page=3).

## Rebuild

Use Node.js, npm, Bash and Python 3.11 or newer in the project directory.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
npm install
npm run typecheck
npm run build
```

Edit the pin, footprint and hand-routing data in `design/layout.py`. It generates `design/board.json`, consumed by `index.circuit.tsx`. The TSX creates tscircuit components with physical lands, labelled nets, schematic sheets, explicit PCB traces, vias and holes. The CLI runs netlist, schematic placement and board placement checks. The raw `dist/index` preview is an intermediate file. Standalone `tsci build` does not complete the board.

The tscircuit version used here emits low-level `pcbtrace` segments without their source trace IDs. Before linking it reports contacts with their own pads as accidental and calls some endpoints dangling. `design/link.py` checks pad and route geometry, binds each segment to its schematic net and adds the L2 and L3 polygon pours from `planes.py`. Raw diagnostics remain in `dist/index`. The final design is checked from scratch using `@tscircuit/checks`, `tsci check shorts` and `tsci check pcb-style`. See `debug/linked-drc.json` after a build. The separate copper check uses polygon unions to test each layer, then joins regions only at plated barrels.

`design/cam.py` emits Gerbers from the linked board with tented vias, a windowed exposed-pad stencil and separate manufacturing legends. `design/readback.py` compares reparsed copper to the checked geometry and verifies drill data, mask, paste and silk. The manufacturing artwork and assembly PDF supersede the simple TSX preview for legend and paste. `documents.py` renders the PDFs from verified pin data and Gerber readback. The A1 report in `design/report.py` records this revision's results. Update it after circuit changes.

## Electrical references

- The [JMS583 pin tables](https://snapeda.s3.amazonaws.com/datasheets/2115-PDS-17001_JMS583_Datasheet_%28Rev._2.1%29_20190716.pdf) define the USB and PCIe pairs, capacitors, internal converter and reset timing. [Raspberry Pi's socket schematic](https://pip-assets.raspberrypi.com/categories/1268-raspberry-pi-m-2-hat-compact/documents/RP-008218-DS-1-raspberry-pi-m2-hat-plus-schematics.pdf) provides a host versus module direction cross-check.
- The [TPS563201 design table](https://www.ti.com/lit/ds/symlink/tps563201.pdf) supplies the feedback and filter values. The [TPS3839](https://www.ti.com/lit/ds/symlink/tps3839.pdf) holds reset during startup. Coilcraft specifies [L1](https://www.coilcraft.com/en-us/products/power/high-voltage-inductors/xal/xal50xx/xal5030-222/) and [L2](https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf).
- Land dimensions were cross-checked against KiCad 9.0.2 footprint data for the circular-hole Amphenol receptacle and Coilcraft XAL inductors, plus the [TE footprint reference](https://wiki.adom.inc/adom/1-2199230-6/files). Validate all land patterns against the exact purchased parts.
- [Pairs.csv](output/Pairs.csv) sums planar centreline lengths across the transmit coupling capacitors. It omits component lengths and vertical travel. The impedance model uses a 5 µm grid for representative uniform sections only. The DC model uses the principal L3 regions, equipotential via groups, 15.2 µm inner copper and a 58 mm crop. Both models are estimates.
