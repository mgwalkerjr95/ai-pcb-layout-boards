# REPORT — LM5146 buck layout (buck.kicad_pcb)

## Result

| Check | Result |
|---|---|
| `python3 judge/referee.py --kicad buck.kicad_pcb --finished` | **PASS** (parts, pads, nets, outline, layers, J1/J2, top side; all parts inside, no courtyard overlap; 0 unrouted) |
| `python3 judge/same_rules_drc.py --kicad buck.kicad_pcb` | **0 violations + 0 unconnected = 0** (nothing set aside by the filters) |
| `kicad-cli pcb drc --schematic-parity --severity-all` | 0 violations, 0 unconnected, 0 parity issues |

The board has 62 track segments, 84 vias (0.6/0.3 mm) and 8 zones. The zones are filled and saved, and each fills as a single piece with no islands.

## Placement (KiCad coordinates, y down)

Power flows left to right: J1, input caps, FETs, L1, output caps, J2.

- **Hot loop.** Q2 sits on top (rot 270) and Q1 below it (rot 90), 3.9 mm apart. The input caps are in a column to the west and bridge Q1's drain to Q2's source pins. C3 (100 nF) is closest; C1 and C2 come next. The loop is C3 → Q1 drain → Q1 source pins (east side) → SW copper → Q2 drain → Q2 source pins (west side) → GND copper → C3, all on top. In1 is a solid GND plane 0.21 mm underneath. The cap GND pads and Q2's source have 8 GND vias next to them.
- **SW node.** One compact top-layer pour covers Q1's source pins, Q2's drain, L1 pad 1 and C7/U1 SW. It is about 33 mm², and L1 pad 1 touches the FETs directly.
- **U1 (rot 270)** sits just north of Q2, with its drive pins (PGND, LO, VCC, BST, HO, SW) facing the FETs.
  - C8 (VCC) is directly under pins 12 to 14, with PGND stubbed straight to its GND pad.
  - C7 (BST) is directly under pins 17 to 19.
  - LO and HO run down between the pads of their capacitors to vias.
- **Gate drive.** Each gate pin has a via right beside it. LG and HG each run as a straight 0.4 mm track on In2, 3.7 mm and 4.0 mm long, from the via at U1 to the via at the FET.
  - LG runs 0.21 mm above the B.Cu GND pour.
  - HG runs 0.21 mm above a small B.Cu SW pour, tied to the SW node by vias at each end, so the HO-to-SW loop is a stacked pair.
- **Output.** L1 lies horizontally (rot 0). C5 and C6 sit above J2 on a VOUT pour that joins L1 pad 2 straight to J2 pin 2. Their GND pads have 4 vias to the planes.
- **Analog parts.** RT and SS are north-east of U1. The compensation and feedback network is north-west, on one FB track that touches every FB pad. ILIM: C10 is at U1 pin 11, R2 is next to the SW node, and the ILIM track between them runs on B.Cu.
- **Small feeds.** U1's VIN and EN (pins 20 and 1, decoupled by C4) are fed by a 0.4 mm VIN track on In2. The VOUT sense for R3 and R6 is a 0.2 mm track on In2 along the top edge.

## Copper

- **Top:** pours for VIN (J1 to the caps and Q1 drain), SW and VOUT, plus a GND fill over the rest of the board.
- **In1:** solid GND.
- **In2:** GND with the gate, VCC, VIN and VOUT-sense tracks cut in.
- **B.Cu:** GND, the small SW strip under HG, and the ILIM track.
- **Zones:** all pads connect solid (no thermal spokes). Clearance is 0.2 mm and minimum width 0.2 mm.
- **Vias:** about 60 GND stitching vias tie the four GND layers together, mostly in the free south half and around U1, C5 and C6.

## What the KiCad MCP server did, and what it did not

**Done through the server:**
- `open_project` and `batch_move_components` for all 23 placements.
- `add_via` for every via.
- `route_trace` for every track.
- `query_traces` and `delete_trace` to remove one wrong segment.
- `add_copper_pour` for all 8 zones.
- `move_footprint_text` to hide the silkscreen reference texts, which were the only DRC warnings.
- `refill_zones`, `save_board` and `run_drc`.
- `get_board_2d_view` for a visual check.

**Not done through the server:**
- I tried `add_gnd_stitching_vias` as a dry run and rejected it, because it does not avoid the top-layer VIN, SW and VOUT pours. I placed the stitching vias by hand with `add_via`.
- I planned coordinates with my own KiCad-Python (`pcbnew`) script. It worked on a throwaway in-memory copy: it computed rotated pad positions and checked courtyard overlap before I placed anything. A second script read back the zone fills. Neither script ever wrote the board.
- I ran the checks with the judge scripts and `kicad-cli`.

The server also left backup copies in `.mcp-backups/` and created `buck.kicad_prl`.

## Unsure or left as is

- **Hot loop.** Q1's gate pad and the HG via sit in the gap between the FETs, so the SW current detours about 1 mm east around them. The cyclic 2×2 loop still encloses both FET bodies (about 4 × 4.5 mm). I have not simulated it.
- **Gate loops.** Both pass through two vias (top to In2 and back). I judged that better than a long top-layer detour around the hot loop, but did not measure either option.
- **Via-in-pad.** The four GND vias in U1's exposed pad are untented, so solder may wick into them.
- **Silkscreen.** The reference designators are hidden, because they overlapped pads at this density. The board has no visible refdes; the land patterns are unchanged.
- **Copper under parts.** The GND fill runs under L1's body between its pads.
