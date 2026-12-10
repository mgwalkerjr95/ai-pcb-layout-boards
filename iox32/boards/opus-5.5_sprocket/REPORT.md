# IOX-32 layout report

## Result

`iox32.kicad_pcb` is fully placed and routed and saved in KiCad 10.0 format (`kicad-v10 install` was the last change).

| Measure | Value |
|---|---|
| Track length | 645.653 mm (F.Cu 495.4, B.Cu 150.3) |
| Track segments | 365, all straight, 0.15 mm wide |
| Vias | 63 (0.6 / 0.3 mm), 45 of them GND stitching at pads |
| Zones | GND pour on F.Cu and on B.Cu, full board |

## What I did

1. Placement (`work/layout.py`, `work/place.py`, through kipy). J1–J4 and H1–H4 were left untouched. U1 and U2 sit
   side by side at y = 17.2 mm, above a row of 32 series resistors (R1–R32). Below them is a row of LED resistors
   (R33–R64) and then the LEDs, each column lined up with its J1 pin. A sweep showed track length grows about
   25 mm for every 1 mm the expanders move up. 17.2 mm is the lowest height where the QFN fan-outs still route.
   Pull-ups, decoupling caps and address straps sit right next to the pins they serve.
2. Routing with my own any-angle router (`work/vrouter.py`, `work/route_all.py`). It is a visibility-graph A*
   with clearance margins and a per-layer cost. It routes the GND vias, the 32 resistor channels and the straps
   first. Then it tries many orders for VDD, SDA, SCL, RESET and the INT lines, and does a rip-up local search.
   `work/polish.py` then reroutes each non-GND net from every possible start pad and keeps any shorter result.
   I ran 10 seeds; all ended between 645.7 and 648.2 mm, so the result looks converged for this placement.
3. Finishing (`work/finish.py`, through kipy). It writes the copper, adds the two GND pours (0.15 mm clearance,
   solid connection, islands removed), hides reference text and refills the zones.

GND connects through the pours plus one via next to each GND pad. VDD is routed as tracks. I did not add a VDD
pour or signal-shaped zones: zones are not counted in the length metric, so using them for signals would game it.

## What I checked (on the installed 10.0 board)

| Check | Result |
|---|---|
| `python3 judge/referee.py --kicad iox32.kicad_pcb --finished` | PASS |
| `python3 judge/same_rules_drc.py --kicad iox32.kicad_pcb` | 0 violations, 0 unconnected |
| `python3 judge/score.py --kicad iox32.kicad_pcb` | 645.653 mm, 63 vias |
| KiCad 10.0.8 `kicad-cli pcb drc --schematic-parity --severity-all` | 0 violations, 0 unconnected, 0 parity issues |
| Sprocket `check_weird.py` | no dangling ends, islands or stacked copper; findings below |
| Sprocket `check_drc.py` | only via-in-pad findings, below |

## Unsure or worth a second look

- Vias in pads. `check_drc.py` reports 57 vias whose copper reaches into a pad's paste opening. 45 are the GND vias:
  the hole sits just outside the pad, but the annular ring overlaps it. The vias at R48.2 and R49.2 sit fully inside
  the pad, and the U1/U2 exposed-pad vias are in the EP. The other 12 are VDD, SDA, SCL and RESET layer-change vias
  touching pads (U1/U2 pins 5, 8, 9, 14, R65–R67, C4, J3.4). For assembly, order these vias plugged or tented, or
  move them out by about 0.3 mm (a little more track length).
- Track ends stop just inside pad edges. `check_weird.py` reports 106 "narrow-pad-joint" items, where the track joins
  the pad through a web about 0.149 mm wide. KiCad's DRC accepts these. A fab could widen them with teardrops.
- 7 track ends stop up to 0.29 mm off a via centre but are still on the via copper. KiCad does not flag this.
- Some IO tracks run through the LED anode pad of the same net, so that pad carries the signal on to J1.
- SDA, SCL, VDD, RESET and INT must cross, so about 150 mm of track runs on B.Cu and splits the bottom GND pour
  into larger pieces. Each piece still connects, and this is fine for 100/400 kHz I2C and DC lines.
- Reference designators are hidden. Visible text overlapped pads, and the judge's check counts silk warnings. The
  board has no silkscreen labels; the references remain in the file.

## Sprocket KiCad tools

Used:
- `kicad-python` with kipy, through a headless `kicad-cli api-server`: placement, writing tracks, vias and zones,
  zone refill, saving.
- `kicad-view`: renders while placing and routing.
- `kicad-v10`: 10.0 copies for the judge and KiCad 10.0.8 checks, and the final `install`.
- `py_router/copy_board.py`: scratch copies; `py_router/check_drc.py` and `py_router/check_weird.py`: review.

Not used:
- `kicad-route`, the grid router. My any-angle router made shorter tracks, and track length is the first ranking
  key.
- The `py_placer` placement tools. Placement here is a regular array dictated by J1's pin order, so a short script
  was simpler.

The scripts are in `work/`. Rerunning the pipeline:
`place.py`, `export_geom.py`, `route_all.py`, `polish.py` (×3), `finish.py`, then `kicad-v10 install`.
