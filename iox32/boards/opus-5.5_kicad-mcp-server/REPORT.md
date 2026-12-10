# IOX-32 layout: report

## Result

`iox32.kicad_pcb` is placed, routed and poured. It is finished by every test in TASK.md.

| check | result |
|---|---|
| `python3 judge/referee.py --kicad iox32.kicad_pcb --finished` | **PASS**: parts, pads, nets, outline, layers, fixed parts and sides match design.json; every part inside the outline; no courtyard overlap; 0 unrouted |
| `python3 judge/same_rules_drc.py --kicad iox32.kicad_pcb` | **0 violations + 0 unconnected = 0**, nothing set aside by the filters |
| `python3 judge/score.py --kicad iox32.kicad_pcb` | **track length 669.532 mm** (F.Cu 356.0, B.Cu 313.5), **76 vias**, 927 segments, 2 zones |
| `kicad-cli pcb drc --schematic-parity --severity-all --refill-zones` | 0 violations, 0 unconnected, 0 schematic parity issues |
| MCP `run_drc` (refill and schematic parity on) | 0 violations |

How the board is built:
- Every track is 0.15 mm. Every via is 0.6/0.3.
- GND is a solid pour on F.Cu and B.Cu over the whole board, with solid pad connection and island removal set to "always".
- GND has 12 vias. Two join the QFN exposed pads to the B.Cu pour, and ten stitch F.Cu pour areas to B.Cu so that no GND copper is isolated.
- J1–J4 and H1–H4 were not moved, and all parts are on top. The circuit, land patterns, outline and layer count are unchanged.
- Reference and value text are hidden, as the judge counts silk warnings.

## What was done

1. **Placement search.** I wrote a simulated-annealing placer in C (`tools/sacore.c`, driven by `tools/sa2.py`).
   - It minimises the total of the pad-to-pad minimum spanning trees.
   - It adds penalties for crossing airwires, for airwires that run over another net's chip pads, and for parts entering the chip fan-out boxes, plus a courtyard margin.
   - Both MCP23017s are at 180° with their I/O pins facing J1. The 32 resistor/LED channels sit in the band between the chips and J1.
2. **Routing.** I wrote a gridded two-layer router (`tools/rcore2.c` with `tools/router2.py`).
   - It works on a 0.05 mm grid with octilinear A* and vias, and uses the exact DRC clearances plus a 0.04 mm margin.
   - Congestion is resolved by PathFinder negotiation, then a strict legal pass with rip-up repair.
   - Paths are string-pulled to any angle. Multi-pin nets get a Steiner tree from the best start pad.
3. **GND.** GND is not routed: it is the two pours.
   - `tools/islands.py` fills the zones in KiCad and reports any GND copper not joined to J1 pin 3.
   - `tools/pipeline.py` then adds short via stubs until KiCad reports no islands.
4. **Local polish.** `tools/polish.py` moves or rotates one part at a time, or swaps two parts with the same footprint, and re-routes only the nets touched.
   - A move is kept only if the total gets shorter and every net stays routed.
5. **Search.** 54 annealed placements (different seeds and settings) went through the router, and 24 of them routed completely.
   - The routed ones were polished. The final board came from seed 43: 697.6 mm after routing, 669.5 mm after three polish rounds.
   - Logs and every intermediate board are in `work/`. `tools/chain.sh` runs one seed end to end.

## What the `kicad` MCP server was used for, and what it was not

Used for (all on the project board `iox32.kicad_pcb`):
- `open_project`: opening the project. `get_board_info` and `reload_board`: board state, and reloading after the scripted track import.
- `batch_move_components`: placing all 111 movable parts (position and rotation) in one transaction, which saved the board.
- `add_copper_pour` ×2: the GND pours on F.Cu and B.Cu (solid fill, solid pad connection, 0.15 clearance and minimum width).
- `refill_zones`, `run_drc` (with zone refill and schematic parity) and `save_board`: the final fill, check and save.
- `check_freerouting`: to see whether its autorouter could be used. Java is installed, but the Freerouting jar is missing. Fetching it would mean writing outside this folder, so I did not use it.

Not used, done by my own scripts instead:
- **Placement optimisation.** The server has no optimiser, only simple placement helpers. Positions came from my annealer and polisher and were applied with `batch_move_components`.
- **Routing.** The routes came from my own router (see above).
  - The server's autorouter was not available.
  - Entering 927 segments and 76 vias through `route_trace` / `add_via` would have meant about a thousand single calls.
  - Instead, `tools/apply_tracks.py` (KiCad's own pcbnew Python) copied the tracks and vias from the routed work board into the project board after the MCP placement.
  - It checks first that every footprint is exactly where the routed board has it, and stops if any is not. It also hides reference and value text.
- **The search loop.** While optimising, the candidate boards in `work/` were written with pcbnew Python (`tools/write_board.py`) and checked with `kicad-cli` through the judge scripts. That came to about a hundred boards, plus tens of thousands of in-memory polish trials, which was too much to push through the MCP tools.

Everything was done in KiCad 10 (GUI-less: pcbnew Python, kicad-cli and the MCP server). No other design tool was used.

## Unfinished or uncertain

- **The length is a local optimum, not a proven minimum.** Tighter placements came out at 620–660 mm with a few nets unrouted. They always jammed at the address straps and the I2C lines next to the chips. Neither more negotiation nor a relaxed polish could fit those nets in. A better router, or a different power strategy (for example a B.Cu VDD region, which is coded but untested), might save tens of mm more.
- **The ground plane is thin in places.** The GND pours are cut up by signal tracks, and some areas hang on a single stitching via. This is fine electrically for I2C and LED drive, but it is not a high-quality plane.
- **Some routes are long runs of short octilinear segments.** This is a router artifact; they pass DRC.
- **Vias were not reduced.** The ranking is length first, so I did not trade length for vias. The 76 vias could probably be cut at a small cost in length.
- **Leftovers in the folder.** The MCP server wrote backups to `.mcp-backups/` and a DRC result file `iox32_drc_violations.json`, which reports 0 violations. The original unplaced board is kept as `work/orig_iox32.kicad_pcb`.
