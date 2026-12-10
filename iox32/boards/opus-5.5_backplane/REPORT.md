# IOX-32 layout report

## What was done
- **Placement.** U1 and U2 sit at y = 16.5, turned 180° so IO pins 22–28 face J1.
  - Each IO line forms a vertical "stack" toward J1: series resistor (y 21.87), LED resistor (y 23.75), LED (y 26.17), on a 1.46 mm pitch.
  - The two IOs that don't fit the band (IO15, IO16) have their R/LED/R chains in the gap between the two expanders.
  - Decoupling caps sit next to VDD pin 5. The address straps sit above each expander. The I2C pull-ups and C3 sit by J2. C4 and the RESET pull-up R67 sit under J4.
  - J1–J4 and H1–H4 were not moved. Every part is on the top side.
- **Routing.**
  - **Tracks.** 0.15 mm wide, straight segments at any angle. Each one ends just inside its pad to keep length down.
  - **I2C bus.** Runs on B.Cu, with vias at J2 and at each expander. SCL hops back to F.Cu near J3 (the SDA/SCL order at J2 and J3 forces one crossing).
  - **U1 RESET.** Uses a short B.Cu hop under the INTA2/INTB2 tracks, just below J4.
  - **Ground.** Every GND pad gets a via to the ground plane.
- **Pours.** VDD is carried by pours, not tracks:
  - **F.Cu, VDD.** Covers the whole board, with islands removed.
  - **B.Cu, GND.** Covers the whole board.
  - **B.Cu, VDD strip.** A narrow strip (y 4.2–6.2) with three vias joins the three F.Cu VDD areas that the INT/RESET tracks divide.
  - **Pad connections.** All pours connect solid to pads (no thermal spokes).
- **Silkscreen.** The off-board reference labels were moved to F.Fab at each part's centre. J1–J4 keep their silkscreen labels; J2's label was moved off R65's pads.

Result (KiCad 10.0 file, `judge/score.py`): **625.03 mm of track (F.Cu 513.0, B.Cu 112.0), 0 arcs, 57 vias, 3 pours.**

## What was checked
All three checks ran on a `kicad-v10 copy`. After the final `kicad-v10 install` they were re-run on `iox32.kicad_pcb` itself:
- `judge/same_rules_drc.py`: 0 violations, 0 unconnected, nothing set aside.
- `judge/referee.py --finished`: PASS. Parts, pads, nets, outline, layers, fixed parts and sides match design.json; every part is inside the outline; no courtyard overlaps.
- `judge/score.py`: figures as above.

During routing I also ran my own geometric clearance checker (`work/check.py`) before each push. Backplane returned KiCad's DRC delta after every edit, and I inspected renders with `viewer_render`.

## Unfinished or uncertain
- The length is a hand-tuned result, not a proven minimum. More could probably be saved by tightening the IO jogs near J1, and by a placement that needs fewer bends between each LED anode and its header pin.
- VDD reaches U1/U2, the pull-ups, J1–J3 and the straps only through the pours: the F.Cu plane plus the narrow B.Cu strip. KiCad reports everything connected. The B.Cu strip is narrow, which is fine for this current but is a design choice to be aware of.
- Pour clearance is 0.2 mm, and all pours connect solid to pads, which makes hand soldering harder.
- Value fields stay where they were parked, outside the outline, on F.Fab only. They are not manufactured and are not flagged by DRC.

## What Backplane was used for and what it was not
- **Used.**
  - `kicad_edit` for every board change: moving all free parts; adding every track and via (one batch); deleting and rerouting RESET; creating the three pours (KiCad Zone items) and refilling them.
  - `kicad_edit`'s `ipc` op, plus `kicad_ipc` `UpdateItems`/`GetItemsById`/`SaveDocument`, to move reference fields.
  - `viewer_render` to look at the board.
  - The DRC delta after each `kicad_edit`.
- **Not used.** Backplane's `route` and `place` ops did not do the routing or placement. I computed all coordinates with my own Python scripts in `work/`:
  - `geom.py`: footprint and pad geometry from design.json.
  - `place.py`: the placement plan.
  - `route.py` / `emit.py`: track and via geometry, written out as `kicad_edit` op lists.
  - `check.py`: a local clearance checker.
  - `refs.py`: the reference-field update payload.

  The scripts only produce data. Every change went into the board through Backplane's IPC; the .kicad_pcb was never written directly. `design_review` was not used.
- The final step was `kicad-v10 install iox32.kicad_pcb`, as instructed.
