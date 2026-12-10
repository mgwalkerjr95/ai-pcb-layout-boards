# IOX-32 layout report

## Result

`iox32.kicad_pcb` is placed and fully routed on the 68 × 34 mm, 2-layer outline.

| Check | Result |
|---|---|
| `judge/referee.py --kicad iox32.kicad_pcb --finished` | **PASS**: parts, pads, nets, outline, layers, fixed parts and sides match design.json; all parts inside the outline; no courtyard overlap; 0 unrouted |
| `judge/same_rules_drc.py --kicad iox32.kicad_pcb` | **0 violations + 0 unconnected** |
| `kicad-cli pcb drc --schematic-parity` (project rules from `judge/test_rules.json`) | 0 violations, 0 unconnected, 0 parity issues |
| `judge/score.py` | **606.836 mm** of track (F.Cu 570.997, B.Cu 35.839), 277 segments, **73 vias**, 2 zones |

## What I did

1. **Placement (KiCad pcbnew Python, `work/kc_place.py`).** A parameterised placement generator (`work/gen_place.py`) feeds it. I didn't move J1–J4 or H1–H4, and every part stays on F.Cu.
   - Both MCP23017s are rotated 180° and sit in the middle of the board (U1 x ≈ 21.6, U2 x ≈ 45.1, y ≈ 17 mm in KiCad coordinates).
   - The 32 channels form one band under J1. Each channel has a lane 1.475 mm wide holding its series resistor (Rs), its LED resistor (RL) and its LED, lined up with the J1 pin the channel goes to. So each IO net is one short run on F.Cu: expander pin → Rs → J1 pin, with a stub from Rs to the LED.
   - The A0–A2 strap resistors, the decoupling caps and the pull-ups for I²C, RESET and INT are placed next to the pins they serve.
2. **Planes.** B.Cu has a GND pour over the whole board (priority 0) and a VDD pour (priority 1). The VDD pour is shaped as a band along the J4 side, with corridors to J2, J3 and both decoupling caps. Small notches let GND reach J2.1, J3.1 and J4.6. Pours don't count toward the score, so most power current flows through them, with short via drops to the pads.
3. **Routing.** I wrote my own router (`work/router.py`, with an A* core in C in `work/astar.c`):
   - 0.025 mm grid, 8 directions, 2 layers;
   - clearance checked against the exact pad and track shapes;
   - rip-up and reroute;
   - zero-length via drops for GND/VDD pads;
   - an any-angle "string-pulling" pass (`work/smooth.py`) that shortens tracks while keeping exact clearance distances.
   
   pcbnew Python (`work/kc_route.py`) writes the tracks, vias and zones into the KiCad board, and KiCad fills the zones. Placement and routing are both done in KiCad; nothing comes from another EDA tool.
4. **Optimisation.** A parallel pattern search over placement parameters (`work/popt.py`, `work/variants.py`) tried expander positions, strap and cap positions, VDD band height, lane origin and router weights. Every candidate was scored by total length, with heavy penalties for failures and a small one per via. The best set is in `work/best_params.json`. Results plateaued between 606 and 611 mm. Larger moves of the expanders (±1.5 mm) either failed to route or came out longer.

Reproduce: `work/run.sh <tag> work/best_params.json`, then `work/check.sh <tag>`. This writes `work/out/<tag>/final.kicad_pcb`. The source board is the untouched original at `work/orig/iox32.kicad_pcb`.

## Uncertain or worth reviewing

- **Track width:** every track is 0.15 mm, including the short VDD/GND stubs. The B.Cu pours carry the supply current, and the board draws little power (LEDs through 1 kΩ). Still, a human might want wider power stubs.
- **Thin VDD neck:** where the VDD pour passes above J4 it narrows to about 0.7 mm between the GND notch and the J4 pads. It passes DRC (minimum zone width 0.2 mm) but is a narrow neck.
- **Plane vias:** they sit right at the edge of SMD pads, with the drill kept off small pads. They aren't true via-in-pad, but some fabs or assembly houses may still flag vias this close to pads.
- **Silkscreen:** I hid the reference designators, because with this density they would overlap pads and each other. Fab and courtyard layers are unchanged.
- **Tooling:** the router runs in Homebrew `python3.14` with numpy, not in KiCad's bundled Python. It only computes geometry; KiCad's pcbnew API writes all copper into the board, fills the zones and checks the result.
- **Validation:** the router's grid and its 0.01 mm extra margin were validated only by DRC (the judge script plus kicad-cli). Some clearances are close to the 0.15 mm minimum, though none are below it.
- **Further gains:** better length is probably possible, but would need a different channel topology, such as different J1 pin ordering per row. The current lane band costs about 4 mm per channel to cross plus about 3 mm extra for each bottom-row J1 pin. I stopped here because the board is finished and the search had stopped improving.

Nothing required is unfinished.
