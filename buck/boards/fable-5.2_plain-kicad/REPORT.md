# REPORT: layout of the 24 V to 5 V, 5 A buck (`buck.kicad_pcb`)

The board is finished: all 25 parts placed, every connection routed, 0 rule violations, referee passes.

## What I did

The layout was made with KiCad's `pcbnew` Python API. The scripts are in `work/` (`place.py`, `route.py`,
`silk.py`, run by `build.py`); `work/check.sh` rebuilds the board and runs every check below.

**Placement** (KiCad coordinates, y down)

- **Power stage, left to right:** J1, input capacitors, Q1 over Q2, L1, output capacitors, J2.
- **Input loop:** Q1 (rotated 90°) sits directly above Q2 (rotated 270°), so Q1's drain and Q2's source pins face
  the same side. C3 bridges them about 0.6 mm away. C1 is in the next column and C2 is mirrored above the VIN strip.
  VIN and GND run as two adjacent strips on the top layer.
- **Switch node:** Q1 source and Q2 drain face L1. The SW copper is one small pour, 0.6 mm from Q2's drain to L1 pad 1.
- **Controller:** U1 is above Q1 with its driver edge towards the FETs.
  - C7 is centred on the HO pin, so HO runs straight under C7 to Q1's gate (3.2 mm), beside the SW return.
  - C8 is at the VCC and PGND pins.
  - The analog parts are on the far side of U1, away from SW and L1.
- **Output:** C5 and C6 are between L1 and J2, with their VOUT pads on the direct L1-to-J2 path.

**Layers**

| Layer | Use |
|---|---|
| F.Cu | parts, VIN / SW / VOUT pours, GND pour elsewhere |
| In1.Cu | unbroken GND plane, 0.21 mm under the power loop |
| In2.Cu | GND, plus a VOUT patch under the output path |
| B.Cu | GND, a VOUT patch, the LO gate trace (1.2 to 1.6 mm wide), and three thin links: VCC to SYNCIN, VIN to U1/C4, SW to R2 |

There are 83 track segments, 200 vias and 9 pours. All pours connect solidly to pads (no thermal reliefs). GND is
stitched on a 2.5 mm grid, with extra vias at the capacitor GND pads, Q2's source, U1's thermal pad (4 vias in the
pad) and under L1.

**Silkscreen:** reference designators (1.0 mm high), terminal names (+VIN, +5V, GND), a pin 1 dot for U1 and a
title line.

## What I checked

| Check | Result |
|---|---|
| `judge/referee.py --kicad buck.kicad_pcb --finished` | PASS, 0 unrouted |
| `judge/same_rules_drc.py --kicad buck.kicad_pcb` | 0 violations + 0 unconnected, nothing set aside by the filters |
| `kicad-cli pcb drc --schematic-parity --severity-all` | 0 violations, 0 unconnected, 0 parity issues |
| J1, J2 | still locked, not moved |
| `buck.kicad_pro` | byte-identical to the delivered file |

I also made a rough DC estimate of the copper with my own grid solver (`work/dcsolve.py`, 0.25 mm grid). It is not
the judge's simulation.

| Path | Current | Resistance | Drop |
|---|---|---|---|
| VIN: J1 to Q1 drain | 1.5 A | 1.3 mΩ | 1.9 mV |
| SW: Q2 drain to L1 | 5 A | 0.35 mΩ | 1.8 mV |
| SW: Q1 source to L1 | 5 A | 0.50 mΩ | 2.5 mV |
| VOUT: L1 to J2 | 5 A | 0.55 mΩ | 2.8 mV |
| GND: J2 to Q2 source | 5 A | 0.74 mΩ | 3.7 mV |

Copper loss is about 45 mW in total at 5 A.

## Not done, or unsure

- **Inductances are not simulated.** The loop and gate-loop inductances were designed by geometry only; I have no
  field-solver numbers for them.
- **The low-side gate path is the weak one.** LO leaves U1 on a 0.15 mm track between the thermal pad and the pin
  row (about 2 mm), then runs about 15 mm in total to Q2's gate, mostly on B.Cu over the In2 ground plane. I
  accepted this to keep the HO/SW loop and the power loop tight.
- **No thermal vias under the FETs.** Q2's drain is cooled only by the top SW copper and L1's pad. I kept the SW
  node small and In1 unbroken instead.
- **ILIM sense point.** R2 picks up SW from a via beside Q1's source and C7, not a Kelvin tap at Q2's drain.
- **Feedback sense.** VOUT is sensed in the pour beside J2 and runs about 36 mm along the top board edge to R3/R6.
- **Soldering.** The terminal pins connect solidly to four layers, which makes hand soldering harder. The vias in
  U1's thermal pad and under C1, C2 and L1 are tented but not plugged.
- **Silkscreen.** Some designators could not sit beside their part: R6 and C13 are below their row, R3, R4, C11
  and R5 above it, and Q1 and C8 are rotated. The F.Fab value texts were left as delivered and overlap.
- **Project file.** My first build script overwrote `buck.kicad_pro` with KiCad defaults. I restored it from the
  session snapshot in `.pcb-timelapse/` and it now compares byte-identical to the delivered file. The build no
  longer writes to it.
- **Unused area.** The lower third of the board holds only ground copper and stitching vias.
