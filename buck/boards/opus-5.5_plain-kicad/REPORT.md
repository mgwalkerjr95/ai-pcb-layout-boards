# Layout report: LM5146 24 V → 5 V / 5 A buck

## What I did

The whole layout is done in KiCad 10 through its own `pcbnew` Python API. `scripts/layout.py` takes the board as
it was handed over (`scripts/start_board.kicad_pcb.orig`, an untouched copy) and places the parts, draws the tracks,
vias and zones, fills the zones and saves `buck.kicad_pcb`. `scripts/run.sh` rebuilds the board and runs every check
listed below. No other layout tool was used. The circuit, land patterns, outline, layer count and J1/J2 are unchanged.

### Placement (KiCad coordinates, y down)

The power path runs left to right through the middle band: J1 → C2/C1/C3 → Q1/Q2 → L1 → C5/C6 → J2.
- **Input loop.** Q1 (rot 90) and Q2 (rot 270) are stacked so that Q1's drain (VIN) and Q2's sources (GND) both
  face left, and Q1's sources and Q2's drain (SW) both face right. C3 (100 nF) sits in the 1.4 mm gap between Q1's
  drain and Q2's source pins, 0.5 mm from each. C1 and C2 (10 µF) are placed next to it, further left. The loop
  C3 → Q1 → SW → Q2 → C3 is on F.Cu and measures about 3 × 4 mm. The solid GND plane on In1 is 0.21 mm below it.
- **SW node.** The SW node is a small pour from Q1's sources and Q2's drain straight into L1 pad 1, about 1 mm
  away. A narrow arm of it reaches up to C7 and R2. I kept the pour no bigger than that, to keep its area and
  capacitance down.
- **Controller.** U1 (rot 270) sits right above Q1, with its driver pins facing down. HO (pin 18) runs about 3 mm
  straight down to Q1's gate, passing between the two pads of C7. Its return runs alongside it: Q1's sources, the
  SW pour, C7 pad 2 and pin 19. C8 (VCC) is directly under pins 12–14 and C7 (boot) under pins 17–19.
- **Analog parts.** These are placed above U1 on the side where the FB, COMP, SS and RT pins are, well away from SW.
  FB is sensed at the quiet top-left corner of the VOUT pour, near the output capacitors.
- **Output.** L1 pad 2, C5/C6 and J2 share one VOUT pour.

### Layers
- **F.Cu:** parts, the VIN, SW and VOUT pours, a GND pour filling the rest of the board, and short signal tracks.
- **In1:** solid GND plane, with no tracks at all.
- **In2:** GND plane. Its only track is a VCC link of about 7.6 mm under U1 (pin 14/C8 to pin 8, the SYNCIN tie).
- **B.Cu:** a VIN pour and a VOUT pour that carry current in parallel with F.Cu, and a GND pour. It also carries
  three tracks: LG (0.8 mm wide, directly under the In2 ground, so its return path is close), the ILIM line, and the
  VIN feed to U1/C4.
- **Vias:** 207 vias (0.6/0.3 mm). They include 6 in U1's exposed pad, ground stitching across the board, a VOUT via
  array between L1, C5/C6 and J2, and VIN/GND vias at the input capacitors.
- **Pad connections:** all zones connect to pads solid (no thermal spokes), for the lowest resistance at 5 A.

## What I checked (final board)

| Check | Result |
|---|---|
| `python3 judge/referee.py --kicad buck.kicad_pcb --finished` | **PASS**: parts, pads, nets, outline, layers, J1/J2 and side all match; every part inside the outline; no courtyard overlap; 0 unrouted |
| `python3 judge/same_rules_drc.py --kicad buck.kicad_pcb` | **TOTAL: 0 violations + 0 unconnected = 0**, nothing set aside by the filters |
| `kicad-cli pcb drc --schematic-parity --severity-all buck.kicad_pcb` (the project's own rules) | 0 violations, 0 unconnected, 0 parity issues |

The project's own net class (`buck.kicad_pro`) is stricter than `test_rules`: 0.2 mm clearance and 0.2 mm minimum
track width. The board meets those values too, so it passes under both rule sets. I did not edit the project file.

## Unfinished, or what I'm unsure of

- **No electrical simulation.** I did not run any simulation, so I cannot give numbers for loop inductance, SW
  ringing or copper temperature rise. The layout follows the usual rules for each, but they are not measured.
- **LG gate loop is the weak spot.** Q1's gate and Q2's gate end up at opposite corners of the FET pair, and that is
  inherent to this footprint and topology. I put U1 next to the high-side gate, because the HG loop returns through
  SW and has no plane to lean on. That leaves LG about 10 mm long: pin 13, a via, B.Cu over the In2 ground, a via,
  then Q2's gate. Its return runs through the ground planes right under the track, but the loop is still longer than
  the HG loop.
- **C1 and C2 have bigger loops than C3.** Their centres are 2.4 mm and 5.6 mm further from the FETs than C3's.
- **ILIM runs about 10 mm on B.Cu.** It goes from R2, which sits at the SW pour next to C7, to C10 at U1 pin 11. It
  carries a SW-like waveform, shielded by the In2 ground. R2 senses SW on a branch of the pour that carries no load
  current, not right at Q2's drain pad.
- **VIN feed to U1 is long.** It is a 0.3 mm, about 30 mm track on B.Cu around the analog area. That is fine for
  U1's few mA average draw, and C4 at the pins supplies the pulses.
- **Manufacturing points to know.**
  - There are vias inside pads: U1's exposed pad (TI's land pattern shows vias there), Q1's drain and L1 pad 2. They
    may need plugging or tenting if solder wicking is a concern.
  - J1/J2 connect solid to the planes, which makes them harder to hand-solder.
- **Some references are on F.Fab.** There was no room for legible silk next to C7, C8, C13 and R3, so their
  references are on F.Fab. Every other reference is on silk, clear of pads.
- **Unused board area.** The lower third of the board holds only stitched ground copper. I kept the power stage near
  the connectors and the analog parts near U1 rather than spreading them out.
