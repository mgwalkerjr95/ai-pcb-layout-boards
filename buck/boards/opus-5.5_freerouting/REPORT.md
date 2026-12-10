# Layout report: LM5146 buck, 45 × 33 mm, 4 layers

`buck.kicad_pcb` is finished. All 25 parts are placed and every connection is routed by Freerouting 2.6.0. The board passes all three checks:

- KiCad's DRC with schematic parity (all severities): 0 findings, 0 unconnected, 0 parity errors.
- The referee (`--finished`): PASS.
- `same_rules_drc.py`: 0 violations + 0 unconnected = 0.

I routed **0 connections myself**.

## Placement (design frame, y up)

- **Input loop.** C2, C1 and C3 stand in a column just right of J1, VIN pad up. C3 (100 nF) is nearest the FETs. Q1 (rotation 90) sits above Q2 (rotation 270). Q1's drain faces the caps' VIN pads and Q2's sources face the caps' GND pads. Q1's source and Q2's drain share the right-hand side, which is the switch node. The loop runs cap → Q1 → SW → Q2 → cap around a 3.8 × 4 mm FET pair. A solid GND plane on In1 sits 0.21 mm below it.
- **Switch node.** The SW pour covers Q1's sources, Q2's drain and L1 pad 1, which sits 0.5 mm from the FETs. The pour is about 7 × 8 mm.
- **U1** sits directly above Q1 (rotation 270). HO is straight above Q1's gate: HG is a 3.3 mm, 0.35 mm trace. Its return (U1 SW pin 19) is a pour tab 0.2 mm beside it, which ties pin 19 to the SW copper.
- **C8 (VCC)** sits right under U1 VCC (pin 14) and PGND (pin 12). LO passes between C8's pads, drops through a via, and runs 0.8 mm wide on B.Cu straight to Q2's gate, with the In2 GND plane 0.21 mm above it.
- **Other U1 parts.** C7 (bootstrap) and R2 sit right of U1 on the SW pour. C4 is at U1's VIN pin. The compensation, RT and SS parts are in one row above U1.
- **Output.** L1 pad 2 connects to J2 through VOUT pours on F.Cu and B.Cu, joined by 20 vias. C5 and C6 sit above J2.

## Copper
- **In1, In2:** solid GND.
- **F.Cu:** pours for VIN (J1 to caps to Q1 drain), SW, VOUT, and GND everywhere else.
- **B.Cu:** VIN near J1, VOUT between L1 and J2, GND elsewhere.
- **Fixed vias:** 117 vias I placed myself, all locked:
  - 6 thermal vias in U1's exposed pad;
  - 16 GND vias at the input caps and Q2's source, including 5 inside the caps' GND pads;
  - 1 at C8's GND pad;
  - 8 joining the F.Cu and B.Cu VIN pours;
  - 20 joining the F.Cu and B.Cu VOUT pours;
  - 6 at C5/C6 GND;
  - 60 GND stitching vias.

  None of these sets a trace path. The other 16 vias and all 103 track segments are Freerouting's.

## Router setup
The scripts are in `work/`. To rebuild: `./run.sh r14 40 ko.json`, then `silk.py`.
- `place.py`: placement, pours and fixed vias.
- `fixdsn.py`: edits KiCad's DSN export before routing:
  - In1 and In2 are marked as power layers, so no signals run on the GND planes.
  - Net classes with 0.17 mm clearance:
    - HG, BST, VCC: 0.35 mm;
    - LG: 0.3 mm with 0.16 mm clearance on F.Cu, 0.8 mm on B.Cu;
    - power nets: 0.4 mm;
    - analog nets: 0.2 mm.
  - The full-board GND pours on F.Cu and B.Cu are left out, so every GND pad gets its own via to the planes.
  - F.Cu keepouts over the VIN pour and over the input-cap GND area.
  - Two via-only keepouts: one keeps the BST via off the HG path, one keeps vias off U1's VIN/EN pins.
- `silk.py`: moves reference labels off the copper.

## Checks run
I checked the routing in net-coloured renders of each layer (`work/draw.py`), then ran the three checks above. The figures I can't compute here are the five the board is judged on: loop inductances, SW ringing, and copper heating and voltage drop. The layout choices are reasoned, not simulated.

## Compromises and uncertainties
- **The LG loop is the weak one** (about 2.6 mm on F.Cu, 7.9 mm on B.Cu, two vias). U1's HO/LO pin order against the two FET gates forces one gate trace to cross the other. I kept HG short, because its return is the SW copper, and let LG take the longer path over a GND plane.
- **BST** is routed through a via and 3.4 mm of B.Cu, because HO sits between BST and SW on U1.
- **Vias inside the C1, C2 and C3 GND pads** need plugging or tenting, or they may wick solder.
- **Thin low-current traces.** The VCC link to U1 pin 8 (SYNCIN) and the U1 VIN feed from Q1's drain to C4 and pin 20 are 0.15 mm wide and longer than needed. The VIN feed is about 10 mm with one B.Cu hop. Both carry only milliamps.
- **Labels.** The reference labels of C3, Q1 and U1 had no free spot and are hidden.
