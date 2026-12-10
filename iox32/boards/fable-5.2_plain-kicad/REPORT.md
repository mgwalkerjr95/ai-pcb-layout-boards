# IOX-32 layout report

## Result

`iox32.kicad_pcb` is placed and fully routed.

| Check | Result |
|---|---|
| `judge/referee.py --kicad iox32.kicad_pcb --finished` | PASS |
| `judge/same_rules_drc.py --kicad iox32.kicad_pcb` | 0 violations, 0 unconnected |
| `kicad-cli pcb drc --severity-all --schematic-parity` (with and without `--refill-zones`) | 0 violations, 0 unconnected, 0 parity issues |
| `judge/score.py` | 524.304 mm of track, 58 vias, 2 copper pours |

Track length by group: I/O lines 261.8 mm, I2C 112.9, interrupts 79.2, RESET 35.2, expander-to-resistor 16.6, LED-to-resistor 15.5, address straps 2.8, GND 0.5.

## What was done

- All 111 free parts are placed on the top side inside the 68 x 34 mm outline. J1-J4 and H1-H4 were not moved; circuit, land patterns, outline and layer count are unchanged.
- The two MCP23017 sit as low as the J1 courtyard allows, rotated 180 degrees so their pin order matches the header order.
  - Seven series resistors per chip sit directly under the chip; the rest are stacked beside it.
  - Each I/O line leaves its series resistor through a via in the pad and runs on the bottom layer straight to its J1 pin.
  - Most LEDs sit right next to their series resistor. Five per chip had no room there and are fed by a longer track (4.7-9 mm each).
- SDA, SCL and RESET run on the bottom layer; the four interrupt lines run on the top layer to J4.
- Power is on copper pours, not tracks: GND is a top-layer pour, VDD a bottom-layer pour. VDD pads reach the bottom pour through a via in the pad.
- The layout was produced by scripts in `work/` that drive KiCad's own `pcbnew` Python API (`work/design2.py` describes the layout, `work/build_kicad.py` writes the board, `work/run.sh` rebuilds and checks). Zones were filled and the board saved by `kicad-cli`. No other design tool was used.

## Things to know

- **Power pours carry GND and VDD.** `score.py` counts tracks and vias only, so the pours add no track length. If pours were not meant to be used this way, the two power nets would need roughly 60-80 mm of extra track.
- **Reference designators of the free parts were moved from the silkscreen to the F.Fab layer** (and values hidden). The parts are packed too tightly for 1 mm silk text without silk-over-pad warnings. Footprint pads and courtyards are untouched.
- **Vias in pads** are used throughout (resistor, LED, capacitor, Qwiic and QFN pads). The rules given do not forbid it, but an assembler may want them tented or filled.
- **The GND pin and centre pad of each MCP23017 reach the GND pour through a strip of pour about 0.3 mm wide** beside the chip. DRC reports it connected; it is the thinnest power connection on the board.
- Tracks are 0.15 mm, and many clearances and courtyard gaps sit at or within 0.01 mm of the minimum allowed.
- `iox32.kicad_pro` and `iox32.kicad_dru` are byte-identical to the originals. `iox32.kicad_prl` is a KiCad local-settings file that `kicad-cli` may have written.
- An earlier valid version (584.6 mm, 86 vias) is kept in `work/v1/`.

## Not done / unsure

- Nothing is left unrouted or in violation.
- The track length is not proven minimal. The I2C, interrupt and RESET lengths are close to straight-line distances; the remaining slack is mainly the ten LED feed tracks (about 70 mm in total).
