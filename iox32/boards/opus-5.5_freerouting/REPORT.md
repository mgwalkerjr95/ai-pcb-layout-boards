# IOX-32 layout report

## Result

`iox32.kicad_pcb` is placed and fully routed.

| Check | Result |
|---|---|
| `judge/referee.py --kicad iox32.kicad_pcb --finished` | **PASS**: every part inside the outline, no courtyard overlap, 0 unrouted |
| `judge/same_rules_drc.py --kicad iox32.kicad_pcb` | **0 violations + 0 unconnected = 0** (warnings included; nothing set aside by the filters) |
| `kicad-cli pcb drc --schematic-parity --severity-all` | 0 violations, 0 unconnected, 0 schematic parity issues |
| `judge/score.py --kicad iox32.kicad_pcb` | **813.03 mm** of track (F.Cu 559.3, B.Cu 253.7), 561 segments, **51 vias**, 3 pours |

**Connections I routed by hand: 0.** Freerouting routed every track and via.

Nothing that must stay fixed was changed. J1–J4 and H1–H4 were not moved, no land pattern was edited, and the outline, the 2 layers, the stackup and the project rules are as I found them (`iox32.kicad_pro` is byte-identical to the original). Every part is on the top side.

## What I did

1. **Placement (my own script, `work/sa.c` + `work/gen_problem.py`).** A simulated-annealing placer moves, rotates (in 90° steps) and swaps identical footprints for the 111 free parts. It minimises:
   - an estimate of track length: each net's minimum spanning tree in 45° (octilinear) distance. GND costs nothing because it goes to pours. VDD is costed as the distance from each pad to the VDD pour region.
   - a small penalty for every crossing between the straight-line connections of different nets.
   - the overlap of courtyards, with a 0.05 mm gap between small parts and 0.6 mm around the QFNs so their pins can escape.

   I added two engineering constraints that no rule checks:
   - C1 and C2 are pulled onto the VDD/VSS pins of U1 and U2. Each pad ends up 1.8–2.4 mm from its pin.
   - C3, the bulk capacitor, is pulled to J2's 3.3 V pin (2.4 mm away).

   The final placement is `work/pl_dz51.txt`, from `./sa prob_dz.txt pl_dz51.txt 10000000 51 0.3 10 0 11.5`. `work/apply.py` writes it into the board. The result has both expanders at 180°, with the series resistor, LED and LED resistor of each channel packed between the expander and J1.

2. **Pours (`work/zones2.py`, spec `work/zspec_V1.txt`).**
   - GND over the whole top layer.
   - On the bottom, VDD in a Π-shaped region: a band along the J4 edge (y < 9.5 mm) plus strips down both sides, reaching J1's VDD pins 1/2 and 39/40.
   - GND on the rest of the bottom: the centre, under the expanders and the channel parts.

   All pours use solid pad connections (no thermal spokes, so no starved-thermal errors) and remove islands. Adding the VDD pour took the routed length from 910 mm to about 830 mm on the same placement.

3. **Routing: Freerouting 2.6.0**, through `kicad-dsn export` / `import` (`work/route.sh`, `work/sweep.sh`). Settings:
   - `--router.fanout.enabled=false`: the fanout stage put a stub and via on every SMD pin. Turning it off saved about 140 mm.
   - `--router.automatic_neckdown=false`: neckdown had produced a 0.11 mm track.
   - `--router.optimizer.patience=EXHAUSTIVE --router.optimizer.max_passes=60`
   - `--router.autorouter.max_passes=100 --router.scoring.via_costs=30 --router.trace_pull_tight_accuracy=50`

   The board is that run, imported unchanged with its zones refilled (`work/z2.*`). I deleted nothing from it and added nothing to it.

4. **Silkscreen.** I hid the reference designators. In this dense placement they would sit over neighbouring pads, and the judged DRC counts silk warnings. Values remain on the Fab layer, and footprint silk graphics are untouched.

## How I chose it

I ran about 40 Freerouting runs over roughly a dozen placements:

| Variant | Length | Vias | Clean? |
|---|---|---|---|
| First placement, default router settings | 1176 mm | 50 | 1 width violation |
| Fanout off | 1032 mm | 84 | yes |
| EXHAUSTIVE optimizer | ~980 mm | | yes |
| GND pour on both layers | ~910–946 mm | | yes |
| Plus the VDD pour (best placement, five runs) | 813–828 mm | | yes |

- On the same board, results vary by about ±1 % with the router seed and via cost.
- Tighter placements (larger keep-clear around the QFN, or other seeds) came out at 787–815 mm, but each left 1–6 connections open at the expander pin escapes. I didn't use them: finishing them would have meant hand routing.
- Placements with a 1.5 mm keep-clear around the QFNs route cleanly at 815–819 mm with fewer vias (41–47), but none beat 813 mm.

## Unfinished or uncertain

- **Not proven optimal.** The router is non-deterministic, so more seeds or placements might find a few millimetres more. The best routings so far are all within about 1 % of each other.
- **VDD on the bottom.** The VDD pour takes over the bottom layer along the J4 edge and both side strips, so the bottom GND pour only covers the centre. Top-layer GND covers everything else, and both expanders' exposed pads sit over bottom GND. For DC and 100–400 kHz I2C at a few mA I see no problem, but it is a compromise against a solid ground plane.
- **Pours are part of the circuit.** Freerouting treats the GND and VDD pours as planes, so some pads are joined only through pour copper. The fills shown by KiCad (and refilled by the judged DRC) connect everything (0 unconnected). If the pours are edited or removed, those connections must be checked again.
- **Solid pad connections** to the pours are fine for reflow but make hand soldering of the GND pads harder.
- **Silkscreen** carries no reference designators; assembly would rely on the Fab layer or the placement file.
