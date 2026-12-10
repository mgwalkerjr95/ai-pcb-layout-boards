# Task: lay out this board

Lay out the printed circuit board in this folder using KiCad. The circuit is already entered. Nothing is laid
out. Nobody will answer questions: decide for yourself, and stop when the board is finished.

## The board

A synchronous buck converter: 24 V in (18 to 30 V), 5 V out at 5 A, 400 kHz. A TI LM5146 controller (U1) drives two
external N-channel FETs (Q1 high side, Q2 low side). 25 parts, 4 copper layers, 45 × 33 mm, 1.6 mm thick.

`design.json` in this folder describes the circuit, the parts, their land patterns, the board and the rules. The
schematic is `schematic.pdf`.

## Your tool: KiCad 10

- `buck.kicad_pcb` is the board: outline drawn, stackup and rules set, J1 and J2 placed and locked, the other 23
  parts loaded with their nets and parked beside the outline.
- `buck.kicad_sch` is the schematic; `buck.pretty/` holds the footprints.
- `kicad-cli` is `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` (10.0.8). KiCad's Python with `pcbnew`
  is `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`.
- KiCad's own check: `kicad-cli pcb drc --schematic-parity buck.kicad_pcb`.
- gpuroute, an open-source autorouter, placer and power-check kit for KiCad boards, is installed
  (github.com/mikehoyer/gpuroute, commit 7dc89bb of 2026-12-06, version 0.3.1; CPU only on this machine). On your
  PATH: `gpuroute`, `gpuroute-placer`, `gpuroute-placecheck`, `gpuroute-fanout`, `gpuroute-physroute`,
  `gpuroute-signoff`, `gpuroute-render`, and `gpuroute-export`, `gpuroute-import`, `gpuroute-drc-diff` (its
  `kicad/export.py`, `kicad/import_solution.py` and `kicad/drc_diff.py`, run with KiCad's Python). Its README, docs
  and examples are in the folder `$GPUROUTE_SRC` (read-only). It was written for KiCad 7 to 9. On KiCad 10 here:
  its export has three small fixes applied; `gpuroute-import` crashes in its own DRC step, so pass `--no-drc`; its
  zone-fill step can fail as well (`--no-fill`, then fill the zones yourself).
  Route the board with gpuroute. You place the parts, with your own scripts or with `gpuroute-placer`, you may
  set the router up as you like, and you may add copper pours yourself. Do not set the path of a trace by hand or
  with a router of your own, with one exception: a connection gpuroute still leaves open after you have tried
  its options and changed the placement may be routed by you. Say in `REPORT.md` how many connections that was.

## What must not change

- The circuit: every part, every net, every pin on its net.
- The land patterns of the parts.
- The outline (45 × 33 mm) and the 4 copper layers.
- J1 and J2: they stay where they are.
- All parts on the top side.

`python3 judge/referee.py --kicad buck.kicad_pcb --finished` checks all of this. A board that fails it does not count.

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

Layer stack, top to bottom: 1 oz copper, 0.21 mm prepreg, 0.5 oz copper, 1.065 mm core, 0.5 oz copper, 0.21 mm
prepreg, 1 oz copper. The exact values are in `design.json`.

`python3 judge/same_rules_drc.py --kicad buck.kicad_pcb` counts violations of these rules the same way for any board. It
is the count the board will be judged by.

## How the board will be judged

The finished board is simulated and measured on:

1. the inductance of the input switching loop (C1, C2, C3, Q1, Q2 and back);
2. the overshoot and ringing of the switch node SW at 24 V and 5 A;
3. the inductance of the two gate-drive loops;
4. the temperature rise and the voltage drop of the copper at 5 A output;
5. the rule violations and open connections left.

Lower is better for all five. How you get there is up to you: placement, track widths, copper shapes, layers and
vias are all your decisions.

## What each net carries

| Net | Carries | Current | Switching |
|---|---|---|---|
| VIN | input supply, 18 to 30 V | 1.5 A average, pulses of 0 to 5.8 A drawn by Q1 from C1 to C3 | current edges of about 3 to 7 ns, 400 kHz |
| SW | switch node: Q1 source, Q2 drain, L1 | 5 A through L1, 5.8 A peak | swings 0 to VIN in 3 to 7 ns, 400 kHz |
| VOUT | 5 V output: L1, C5, C6, J2 | 5 A, 5.8 A peak | DC with 1.4 A peak-to-peak ripple on the L1 side |
| GND | one ground: power return and the controller's reference | 5 A, 5.8 A peak | carries the input loop's pulsed return |
| HG | U1 HO to Q1 gate, rides on SW | 2.3 A source, 3.5 A sink peaks, 5 mA average | edges of 4 to 7 ns |
| LG | U1 LO to Q2 gate | 2.3 A source, 3.5 A sink peaks, 5 mA average | edges of 4 to 7 ns |
| BST | U1 BST to C7, the high-side gate supply | 2.3 A peaks, 5 mA average | rides on SW |
| VCC | U1's 7.5 V regulator, decoupled by C8 | 11 mA average, peaks to 3.5 A from C8 | pulses at each gate edge |
| FB, COMP, COMP_RC, FB_RC, RT, SS | the controller's analog nodes | under 1 mA | none; high impedance; FB sets the output voltage |
| ILIM | current-limit sense: R2 from SW, C10 to GND | under 10 mA | follows SW through R2 |

The same facts, with more detail, are in `design.json` under `net_classes`.

## Limits

- Do the layout in KiCad. Do not lay the board out in another design tool and import the result.
- Work only inside this folder.
- You may use anything KiCad offers, write scripts, and read KiCad's documentation.
