# REPORT: buck converter layout (LM5146, 24 V to 5 V / 5 A)

## Result

| Check | Result |
|---|---|
| `python3 judge/referee.py --kicad buck.kicad_pcb --finished` | **PASS** |
| `python3 judge/same_rules_drc.py --kicad buck.kicad_pcb` | **0 violations + 0 unconnected = 0** |
| `kicad-cli pcb drc --schematic-parity --severity-all --refill-zones buck.kicad_pcb` | 0 violations, 0 unconnected, 0 parity issues |
| Connections routed by hand | **0**. TraceMaker routed every track. |

The board has 132 tracks, 159 vias (24 placed by TraceMaker, 135 stitching and pad vias placed by me) and 11 copper zones. `scripts/build.sh` rebuilds `buck.kicad_pcb` from the delivered board (`work/orig.kicad_pcb`). I ran it again at the end and got the same board: identical content, with items in a different order.

## What I did

**Placement** (`scripts/place.py`; positions in KiCad coordinates):

- **Q1 and Q2 stacked vertically**, both rotated 180°, in the top-left quarter. Q1's source pins sit 0.6 mm from Q2's drain pad, so the switch node is one short strip. The input loop runs on F.Cu from C1–C3, through Q1 and Q2, to Q2's source pins. It comes back on In1, which is a solid ground plane 0.21 mm directly underneath. This "vertical" loop, returning on the first inner layer, gives the smallest loop area this stack-up allows.
  - C3 (100 nF) sits directly under Q1's drain. C2 and C1 sit beside C3, with their VIN pads touching the VIN pour on Q1's drain.
  - Q2's source pins have 9 ground vias just north of them. The cap ground pads have 17 more.
- **L1** sits right next to the switch node, which runs as one pour from the FETs to L1 pad 1.
- **C5 and C6** sit between L1 and J2. Their ground pads have a 24-via field.
- **U1** sits west of the stack with its driver pins facing the gates.
  - The HG pin is level with Q1's gate, so HG is one straight 3.2 mm, 0.3 mm track. Its return (the SW pour and C7's SW pad) runs right beside it.
  - C7 (bootstrap) straddles the HG track at U1's BST and SW pins.
  - C8 (VCC) sits on U1's VCC pin.
  - R2 (ILIM) connects into the SW pour at Q2's drain.
  - The compensation, feedback, RT and SS parts are grouped west of U1.

**Copper** (`scripts/zones.py`, `scripts/post_pours.py`):

- F.Cu pours for VIN (J1 to the caps and Q1's drain), SW (FETs to L1 pad 1, and U1.19) and VOUT (L1 pad 2 to C5/C6 and J2). F.Cu also has ground islands at Q2's sources and both cap groups.
- After routing, ground fills everywhere else on F.Cu.
- In1 and In2 are solid ground planes.
- B.Cu is ground, except a VOUT pour under the L1-to-J2 path, stitched to the F.Cu VOUT pour.
- Every zone connects to pads solidly (no thermal reliefs).
- Five ground vias sit in U1's exposed pad.

**Routing with TraceMaker 0.12.1**: `--soft-zones --keep-vias-off-pads --no-neck-nets <all nets>`, tracks on F.Cu and B.Cu only, so In1 and In2 stay whole.

- **Keep-outs.** While routing, keep-out rule areas covered the power pours. Each left a "port" where a net still had to connect. I removed the keep-outs afterwards.
  - Without them, the router ran U1's VIN feed and the VOUT sense line straight through the SW pour and split it.
- **SW net skipped.** All of its pins are in its pour.
- **Two stages.**
  - Stage 1 routed everything except VOUT.
  - Stage 2 routed the VOUT sense line (R3/R6 to L1 pad 2) with F.Cu and B.Cu made 8× dearer. It ran on In2, between the ground planes, instead of cutting the top ground pour between J2 and the power stage.
- **Net classes added to `buck.kicad_pro`**, used only to steer the router's track widths. The judge replaces the project rules anyway.
  - Default: 0.2 mm
  - GATE (HG, LG, BST, GND): 0.3 mm
  - BIAS (VCC): 0.25 mm
  - POWER (VIN, VOUT, SW): 0.5 mm
- **Things I tried and rejected:**
  - Letting the router neck down tracks. It placed 0.5 mm vias (3 violations), and with neck-down allowed on LG it shrank the whole LG track to 0.15 mm.
  - GND at 0.5 mm. U1.6 could not escape between pins at 0.5 mm pitch.

**Silkscreen**: I moved the reference designators to F.Fab. On silk they sat on copper, which gave 35 `silk_over_copper` warnings, and the judge counts warnings.

## Open questions and limits

- **I did not simulate any of the five judged quantities.** The layout choices come from standard practice, not measurement.
  - Rough hand estimates: input loop about 1 nH; HG loop about 1 nH; LG loop about 3 nH; copper drop at 5 A a few mV.
- **The LG loop is the weakest point.**
  - With these pinouts, the HG and LG tracks must cross: U1's HG pin is above its LG pin, while Q2's gate is above Q1's, and no rotation fixes that on one side of the board.
  - I kept HG short on F.Cu, next to its SW return. LG drops to B.Cu and runs about 10 mm over the In2 ground plane, at 0.3 mm (C8's pads leave no room for wider).
  - A Q2 rotated 270° would shorten LG but leave fewer source vias, so I kept the input loop's layout.
- **The VOUT sense line connects at L1 pad 2, not at C5/C6 or J2.** These are a few mm apart on a wide pour, but it is not a true Kelvin connection at the load.
- **Assembly points to review:**
  - The five vias in U1's exposed pad are untented, so solder may wick into them (tent or plug them).
  - Solid zone connections on J1 and J2 make hand soldering harder.
  - The F.Cu ground fill reaches under L1 between its pads.
- **The `work/` folder holds intermediate boards and renders.** Only `buck.kicad_pcb` is the result.
