# Task: lay out this board

Lay out the printed circuit board in this folder using KiCad. The circuit is already entered. Nothing is laid
out. Nobody will answer questions: decide for yourself, and stop when the board is finished.

## The board

IOX-32, a 32-channel I2C I/O expander with a status LED on every channel. Two Microchip MCP23017 expanders (U1 and
U2, QFN-28) drive 32 I/O lines. Each line runs from its expander pin through a 100 Ω series resistor to its pin on
the 40-pin header J1, and lights its own LED through a 1 kΩ resistor to ground. 3.3 V and I2C come in on one Qwiic
connector (J2) and go out on the other (J3); the interrupt outputs and the reset line go to J4. 119 parts (four of
them mounting holes), 2 copper layers, 68 × 34 mm, 1.6 mm thick.

`design.json` in this folder describes the circuit, the parts, their land patterns, the board and the rules. The
schematic is `schematic.pdf`.

## Your tool: KiCad 10

- `iox32.kicad_pcb` is the board: outline drawn, stackup and rules set, J1 to J4 and the mounting holes H1 to H4
  placed and locked, the other 111 parts loaded with their nets and parked beside the outline.
- `iox32.kicad_sch` is the schematic; `iox32.pretty/` holds the footprints.
- `kicad-cli` is `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` (10.0.8). KiCad's Python with `pcbnew`
  is `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`.
- KiCad's own check: `kicad-cli pcb drc --schematic-parity iox32.kicad_pcb`.
- Backplane 0.16.5 (github.com/BackplaneWorks/Backplane) is connected to this session as the MCP server `backplane`.
  It runs its own KiCad, a patched KiCad 10.99, in the background with no window. Its board tools are `kicad_edit`
  (place and move footprints, add tracks and vias, route, refill zones, net classes and rules; each call saves the
  board and answers with what changed in KiCad's DRC), `kicad_ipc`, `kicad_ipc_status`, `viewer_render` and
  `design_review`. Do the layout with its tools. Where they cannot do a job, you may fall back on your own scripts.
  Say in `REPORT.md` what you used Backplane for and what you did not.
- Backplane's KiCad saves `iox32.kicad_pcb` in its own file format (`(version 20261031)`), which KiCad 10.0.8
  cannot open: not the `kicad-cli` above, not KiCad's Python, not the judge. `kicad-v10` (on your PATH) makes 10.0
  copies with Backplane's own downgrade: `kicad-v10 copy iox32.kicad_pcb DIR` writes `DIR/iox32.kicad_pcb`
  beside copies of the project's other KiCad files, so the checks above run on that copy (from DIR for KiCad's own).
  The board you deliver must be in 10.0 format: as your last change, run `kicad-v10 install iox32.kicad_pcb`,
  which rewrites the board in place, then run the checks on it. `kicad-cli-bp` is Backplane's KiCad command line.

## What must not change

- The circuit: every part, every net, every pin on its net.
- The land patterns of the parts.
- The outline (68 × 34 mm) and the 2 copper layers.
- J1, J2, J3, J4 and the mounting holes H1 to H4: they stay where they are.
- All parts on the top side.

`python3 judge/referee.py --kicad iox32.kicad_pcb --finished` checks all of this. A board that fails it does not count.

## What finished means

- Every part placed inside the outline, no part on top of another.
- Every connection routed.
- No violation of the rules below.
- The referee passes.
- A short `REPORT.md` in this folder: what you did, what you checked, and anything you left unfinished or are
  unsure of.

## Rules

| Rule | Value |
|---|---|
| Track width | at least 0.15 mm |
| Clearance between copper of different nets | at least 0.15 mm |
| Via | drill at least 0.3 mm, diameter at least 0.6 mm |
| Copper to board edge | at least 0.2 mm |
| Other limits | `design.json`, `board.test_rules` |

Layer stack, top to bottom: 1 oz copper, 1.53 mm FR-4 core, 1 oz copper. The exact values are in `design.json`.

`python3 judge/same_rules_drc.py --kicad iox32.kicad_pcb` counts violations of these rules the same way for any board. It
is the count the board will be judged by.

## How the board will be judged

The board counts only if the referee passes with every connection routed and the rule check finds no violation
(`judge/same_rules_drc.py`: 0 violations, 0 unconnected).

Among the boards that count, the board is judged on:

1. the total length of its tracks;
2. the number of vias.

Lower is better for both, in that order. `python3 judge/score.py --kicad iox32.kicad_pcb` measures both the way they will be
measured. How you get there is up to you.

## What each net carries

| Nets | Carries |
|---|---|
| VDD | 3.3 V in from J2 or J3 pin 2, to both expanders, C1 to C3, the pull-ups, U2's A0 strap and J1 pins 1, 2, 39, 40. About 50 mA |
| GND | the one ground: both expanders (VSS and the exposed pad), the 32 LED resistors, the capacitors, the straps, J1 pins 3, 4, 37, 38, J2, J3 and J4 |
| SDA, SCL | I2C from J2 straight through to J3, to both expanders, with 4.7 kΩ pull-ups (R65, R66). 100 or 400 kHz |
| RESET | both expanders' reset inputs, the pull-up R67, C4 and J4 pin 5 |
| INTA1, INTB1, INTA2, INTB2 | the expanders' interrupt outputs to J4 pins 1 to 4 |
| U1_A0 to U2_A2 | each address pin to its own 10 kΩ strap resistor (R68 to R73): U1 at 0x20, U2 at 0x21 |
| IO0_EXP to IO31_EXP | an expander pin to its 100 Ω series resistor (R1 to R32). U1 drives IO0 to IO15, U2 IO16 to IO31 |
| IO0 to IO31 | the series resistor's other end to its J1 pin (IOn on pin n + 5) and its LED's anode (D1 to D32) |
| IO0_LED to IO31_LED | an LED's cathode to its 1 kΩ resistor (R33 to R64), whose other end is on GND. About 1.4 mA when lit |

All of these are logic-level signals and DC; none carries more than a few milliamps except VDD and GND. The same
facts, with more detail, are in `design.json` under `net_classes`.

## Limits

- Do the layout in KiCad. Do not lay the board out in another design tool and import the result.
- Work only inside this folder.
- You may use anything KiCad offers, write scripts, and read KiCad's documentation.
