# Buck converter layout: report

## Result

- All 25 parts are placed on top, inside the 45 × 33 mm outline, with no courtyard overlaps. J1 and J2 have not moved.
- Every connection is routed.
- `kicad-cli pcb drc --schematic-parity` (KiCad 10.0.8, run on the delivered file): 0 violations, 0 unconnected items, 0 parity issues.
- `judge/referee.py --kicad buck.kicad_pcb --finished`: PASS.
- `judge/same_rules_drc.py --kicad buck.kicad_pcb`: 0 violations + 0 unconnected = 0.
- The board was converted with `kicad-v10 install buck.kicad_pcb` as the last change, and the three checks above were run on that file.

## Placement

Power flows in one row along y ≈ 14–19 mm: J1 → input caps → FETs → L1 → J2. J1's VIN pin is at the top and its GND pin at the bottom, so the stage lines up with them.

- **Input loop (C1, C2, C3, Q1, Q2).**
  - The three caps stand vertically in columns just left of the FETs: VIN pad up, GND pad down. The order outward from the FETs is C3 (100 nF), C1, C2.
  - Q1 (rotated 90°) sits above Q2 (rotated 270°). Q1's drain faces the caps' VIN pads; Q2's source pins face the caps' GND pads.
  - So the loop is C3/C1 VIN pad → Q1 drain → Q1 source → SW → Q2 drain → Q2 source → cap GND pad. It is about 4 × 3.5 mm on the top layer, with the solid GND plane on In1 0.21 mm below it.
  - GND vias sit at the cap GND pads and beside Q2's source pins.
- **Switch node.** SW is one compact top-layer pour joining Q1's source pins, Q2's drain pad and L1 pad 1, with a narrow neck up to U1's SW pin and C7. In a second pass I trimmed it so it covers little more than those pads.
- **Output.** L1 lies horizontally between the FETs and J2. A VOUT pour runs from L1 pad 2 to J2 pin 2 on top and bottom, joined by 7 vias. C5 and C6 sit just above J2, with VOUT pads facing the pour and GND vias at their other pads.
- **Controller.** U1 is rotated 270° and sits directly above Q1:
  - **HG** is placed so U1's HO pin is right above Q1's gate. HG is a straight 0.3 mm track about 3 mm long, and the SW pour runs along its side back to U1's SW pin. That keeps the high-side gate loop small.
  - **C8 (VCC)** straddles the LO pin: VCC pad under pin 14, GND pad under pin 12, LO passing between them.
  - **LG** then drops through a via and runs 0.5 mm wide on B.Cu, with In2 GND just above it, to a via at Q2's gate. Q2's gate pin is on the cap side of the stage, so LG could not stay on the top layer without cutting the input loop.
  - **BST** drops through a via to C7, which sits to the right of U1 with its SW pad next to U1's SW pin.
- **Analog parts** are on the quiet side of U1 (away from SW):
  - RT and SS (R1, C9) at the upper right.
  - Feedback and compensation (R3, R4, R5, R6, C11, C12, C13) at the upper left, on a short FB bus from pin 5. All of these are routed on top without vias.
  - The VOUT sense for R3 and R6 is a 0.25 mm track on B.Cu from the VOUT pour.
  - The ILIM parts (R2, C10) are at U1's ILIM pin. R2's SW end is sensed through a 0.2 mm track on In2 that lands in the SW pour next to Q1 and Q2.

## Layers

| Layer | Use |
|---|---|
| F.Cu | VIN, SW and VOUT pours; GND pour everywhere else; all part connections |
| In1.Cu | solid GND plane (only via antipads) |
| In2.Cu | GND plane, crossed only by two thin tracks near U1 (VCC to SYNCIN, ILIM's SW sense) |
| B.Cu | GND pour plus a VOUT pour under the output path; tracks for LG, BST, the U1 VIN feed and the VOUT sense |

There are about 75 GND stitching vias: in the empty lower third of the board, along the edges, under L1, and around J1/J2's GND pins and the controller. U1's exposed pad has 3 vias. All vias are 0.6 mm diameter with a 0.3 mm drill.

## What I used Backplane for, and what I did not

- **Backplane `kicad_edit`** did all the work on the board: every part move, every track and via, the eight zones (added as KiCad `Zone` items through `add`), net classes, refills, the router, and the DRC result after each edit.
  - The `place` op made a first pass on the analog parts. I then placed them by hand because its result was scattered.
  - The `route` op routed the analog nets: FB, COMP, COMP_RC, FB_RC, RT, SS, ILIM.
  - It would not route the VOUT sense through the pours, so I drew that track by hand. I also drew the gate-drive, BST, VCC and VIN-feed tracks by hand, because their exact paths matter.
- **Backplane `kicad_ipc`** (`UpdateItems`): used once, to move J1's reference text off C2's pad. That was the last DRC finding. J1's position, rotation and lock did not change.
- **`viewer_render`**: to inspect placement and the copper layers.
- **My own scripts** only produced data for `kicad_edit`: a short Python script using kipy's protobuf classes to write the zone definitions, and lists of track and via coordinates. No script wrote the board file.
- **`kicad-v10`** for the 10.0 copies and the final install. **KiCad 10.0.8 `kicad-cli`** and the judge scripts for the checks.

## Not checked, or uncertain

- I did not simulate loop inductance, ringing or copper heating. The layout follows the usual practice: smallest input loop on top over a GND plane 0.21 mm below, short gate loops, wide pours for the 5 A path.
- **LG is the weaker gate loop.** It is about 11 mm long including two vias (HG is about 3 mm), because Q2's gate pin ends up on the input-cap side in this arrangement. Its return is the In2 GND plane directly above the B.Cu track.
- C2 is the input cap farthest from the FETs (about 8 mm), so it contributes less at high frequency than C3 and C1.
- The net classes I added (Power, Drive, Signal) only guided my own routing. The judge applies its own rule set.
- No Q1 drain thermal vias were added (no via-in-pad on the FETs). Heat from Q1 and Q2 spreads only through the top pours.
