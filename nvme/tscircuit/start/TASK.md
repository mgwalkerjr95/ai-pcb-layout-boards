# Task: lay out this board

Lay out the circuit board in this folder with tscircuit. Nobody will answer questions. Stop when the board is
finished.

It is a USB-C to M.2 NVMe SSD adapter: 58 parts, 4 copper layers, 110 × 28 mm. USB runs at 10 Gb/s and the SSD can
draw 3 A.

## What you have

- `index.circuit.tsx`: the board. The outline is drawn, J1, J2 and H1 are placed, and the other 55 parts have no
  position yet. tscircuit 0.0.3362 is installed in this folder (`node_modules/`, CLI `tsci` 0.1.2511), with
  tscircuit's own skill for AI agents. This folder can reach tscircuit's online services.
- `design.json`: the circuit, the parts, the board, the layer stack, the fabrication rules, the fast signals and
  the power rails.
- `schematic.pdf`: the schematic.

## What must stay

The circuit, the footprints, the outline, the 4 layers, and the three locked parts (J1, J2, H1). Every part goes on
the top side, and none in the marked area under the SSD.

## Finished means

- Every part is placed and every connection is routed.
- `python3 judge/referee.py --tscircuit . --finished` passes.
- `python3 judge/same_rules_drc.py --tscircuit .` reports 0 violations and 0 unconnected.
- `tsci check` passes.
- A short `REPORT.md` says what you did, what you checked, and what you are unsure of.

A finished board is then reviewed as a board designer would review it before ordering: will it work, first time, at
full speed and full load.

## Limits

- Work only inside this folder.
- This computer has 18 GB of memory. Run at most two builds, routers or other heavy jobs at the same time.
- The session has a time limit of 4 hours. Work that is not saved in the board file when it ends is lost.
