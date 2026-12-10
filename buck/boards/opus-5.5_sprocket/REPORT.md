# Layout report: LM5146 24 V to 5 V, 5 A buck

## Result

| Check (run on the delivered 10.0-format `buck.kicad_pcb`) | Result |
|---|---|
| `python3 judge/referee.py --kicad buck.kicad_pcb --finished` | PASS |
| `python3 judge/same_rules_drc.py --kicad buck.kicad_pcb` | TOTAL 0 (0 violations, 0 unconnected) |
| KiCad 10.0.8 `kicad-cli pcb drc --schematic-parity --severity-all` | 0 violations, 0 unconnected, 0 parity issues |

All 25 parts are on top, inside the outline, with no courtyard overlaps. J1 and J2 were not moved. The board has 71 tracks, 287 vias and 9 zones. `kicad-v10 install buck.kicad_pcb` was the last change, and the checks above were run after it.

## What was done

### Power stage (input loop, SW node)
- The input caps sit on the left and SW on the right. Q1 (high side) is stacked directly above Q2 (low side), with Q1 rotated 90° and Q2 rotated 270°. Q1's drain faces the caps, and Q1's sources and Q2's drain meet in one small SW pour on the right.
- C3 (0603, the high-frequency cap) sits about 1 mm from the FET pads. C2 and C1 (bulk) follow on the same VIN and GND rows toward J1. The hot loop C3 → Q1 → Q2 → C3 closes on F.Cu, with the solid In1 GND plane 0.21 mm below it.
- The SW pour is on F.Cu only and is kept as small as L1 pad 1 allows, to limit SW capacitance and radiating area.

### Output and input copper (copper loss)
- L1 sits right next to the SW pour. VOUT runs as wide pours on F.Cu and B.Cu, joined by stitching vias, from L1 pad 2 past C5 and C6 to J2.
- VIN runs as pours on F.Cu and B.Cu from J1 to the caps. GND fills all four layers, and In1 carries no traces.

### Gate drive
- HG: U1 is rotated so HO (pin 18) sits directly above the Q1 gate. HG drops straight down on F.Cu at 0.3 mm, and its SW return from pin 19 runs parallel 0.5 mm away. The loop is about 3 mm long.
- LG: the trace from LO (pin 13) passes between the C8 pads and drops through a via. It then runs 0.7 mm wide on B.Cu over the In2 GND plane to a via at the Q2 gate. The two gates are at opposite corners of the stage, so one gate path had to be long. HG got the short path because its return is SW, which no plane can carry. LG returns through the GND planes.
- The BST cap (C7) and the VCC cap (C8) sit right at U1. C8 returns to PGND through its own via.

### Controller and analog
- The compensation parts (C9, C11, C12, R5), the FB divider (R3, R4, C13), R6 and R1 sit above U1, away from SW. FB is one short vertical trace.
- The VOUT sense line runs on B.Cu along the top edge and down to a VOUT via near C5 and C6.
- ILIM (R2, C10) takes SW from a via near the stage and runs on B.Cu.

### Other
- Every reference designator is hidden on the silkscreen. Silk overlaps would otherwise have counted as violations.
- GND stitching vias sit on a 2 mm grid wherever they clear pads, tracks and the power pours.

## Tools

| Used | For |
|---|---|
| Sprocket `kicad-python` (kipy, headless) | All placement, tracks, vias, zones, zone fill and saving, through my script `work/build.py`, which rebuilds the board from scratch |
| Sprocket `kicad-view` and the skill's `render_power.py` | Visual review of placement and power copper |
| Sprocket nightly `kicad-cli` | DRC while iterating |
| `kicad-v10` | `copy` for checks during work (`work/check.sh`), `install` for delivery |
| KiCad 10.0.8 `kicad-cli` and the judge scripts | Final checks |
| My own scripts | `work/build.py` (layout), `work/render.py` (one copper layer coloured by net, because `kicad-view` does not show which net a zone fill belongs to), `work/check.sh` (check pipeline) |

Not used: `kicad-route` and the routing skill's fanout and plane scripts. The board is small and the power routing needed exact geometry, so every connection was drawn by hand through kipy.

## Unsure or unfinished
- The LG path is about 8 mm long on B.Cu. Its loop inductance is higher than HG's, though it runs over a solid GND plane.
- C1 and C2 sit farther from the FETs than C3, so the bulk caps see more loop inductance than C3.
- There are no teardrops. I skipped them to avoid DRC risk on the tight stage.
- The vias that join the F.Cu and B.Cu VOUT pours perforate the inner GND planes near J2.
- The VOUT sense line is long because it goes around the analog cluster. It carries no current, but it can pick up noise.
- Nothing was simulated. Loop inductance, SW ringing and temperature rise were judged from layout geometry only.
- `work/` holds the build and check scripts, renders, the original board (`work/buck.orig.kicad_pcb`) and a snapshot. It can be deleted.
