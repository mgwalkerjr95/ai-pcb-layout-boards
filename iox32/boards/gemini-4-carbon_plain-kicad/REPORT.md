# IOX-32 PCB Layout Report

## 1. What Was Done

### Component Placement (`F.Cu` Only, `68 × 34 mm`)
- **Locked elements preserved**: `J1`–`J4`, `H1`–`H4`, board outline (`68.000 × 34.000 mm`), 2-layer stackup, footprints, and schematic netlist were kept untouched. All 111 free parts were placed on the top side (`F.Cu`) with zero courtyard overlaps.
- **Planar `180°` QFN-28 orientation (`U1`, `U2`)**: Placing `U1` at `(23.38, 15.40)` and `U2` at `(44.62, 15.40)` rotated `180°` orders all 16 I/O pins of each MCP23017 strictly monotonically left-to-right around the left, bottom, and right edges (`IO0`..`IO15` on `U1`, `IO16`..`IO31` on `U2`) facing `J1`, while orienting `INTA`/`INTB`, `RESET`, `A0`..`A2`, `SDA`, `SCL`, `VSS`, and `VDD` upward toward `J4`, `J2`, and `J3`.
- **Tight `4.57 mm` passive halos**: Series resistors `R1`–`R32` sit immediately adjacent to their corresponding expander pins (`43.40 mm` total across all 32 `IO_EXP` nets). Decoupling capacitors `C1`/`C3` (`U1`) and `C2` (`U2`) sit directly beside the `VDD`/`VSS` pin pairs (`U1.5/6`, `U2.5/6`). Address straps `R68`–`R73`, reset network `R67`/`C4`, and I2C pull-ups `R65`/`R66` sit directly above/beside `U1` and `U2`.
- **2-Row `2.81 mm` column-aligned LED/resistor array**: Status LEDs `D1`–`D32` (`0603`) and current-limiting resistors `R33`–`R64` (`0402`) are arranged in 16 compact 2-channel cells (`2.81 mm` pitch, `x ≈ 11.4`–`56.6 mm`, `y ≈ 21.5`–`27.5 mm`) directly above `J1`. Odd channels occupy the upper sub-row (`-90°`) and even channels occupy the lower sub-row (`+90°`) with mirrored `(D, R)` pairing so that `IO_{2c}` remains strictly left of `IO_{2c+1}` from the expanders through both LED rows into `J1`, and adjacent `R33`–`R64` `GND` pads share common ground pockets.
- **Silkscreen**: Dense `0402`/`0603` reference designators were hidden (`SetVisible(False)`) while `U1`, `U2`, and `J1`–`J4` designators remain visible in copper-clear areas, preventing `silk_over_copper` and `silk_overlap` violations.

### Routing & Power/Ground Planes
- **Zero-via planar I/O fanout (`F.Cu`)**: Using KiCad 10's `pcbnew` API alongside a custom Dolev–Siegel topological river router and continuous Euclidean taut-string optimizer (`0.15 mm` tracks), all 32 `IO_EXP`, all 32 `IO`, all 32 `IO_LED`, all 6 address straps, and `SDA` were routed 100% on `F.Cu` with **0 vias**.
- **Control & I2C routing**: `SDA` runs continuously on `F.Cu` (`0` vias) from `J2.3` through `U1.9`, `U2.9`, and `R65.2` to `J3.3`. `SCL` (`4` vias), `RESET` (`2` vias, Steiner T-topology), and `INTA1`/`INTB1`/`INTA2`/`INTB2` (`1` via each into `B.Cu` straight to `J4.1`–`J4.4` PTH) complete the top-half buses cleanly without detours.
- **Copper zones (`4` pours)**:
  1. `F.Cu` full-board `GND` pour (`0.15 mm` clearance and min thickness, solid pad connections, island removal enabled).
  2. `B.Cu` top `GND` pour (`y ≤ 11.20 mm`), stitched to `F.Cu` `GND` through `J4.6` PTH.
  3. `B.Cu` `/VDD` pour spanning the central band and outer legs down to `J1.1/2` and `J1.39/40` PTH, reducing `/VDD` routing to `14.96 mm` of short local stubs and `5` vias.
  4. `B.Cu` bottom `GND` pour (`y ≥ 19.65 mm` across all LED resistors plus upward fingers directly beneath `U1.29` and `U2.29`), stitched to `F.Cu` `GND` via `J1.3/4`, `J1.37/38` PTH and `17` zero-track-length `GND` stitching vias (`0.60 mm` / `0.30 mm`).

---

## 2. What Was Checked

All required checks were run against `iox32.kicad_pcb`:

1. **Referee check** (`python3 judge/referee.py --kicad iox32.kicad_pcb --finished`):
   - **Result**: `PASS` — 119 parts, 338 pads, 111 nets, 2 copper layers, `68.000 × 34.000 mm` outline, fixed parts unchanged, all parts on top inside outline, 0 courtyard overlaps, `unrouted connections (KiCad DRC): 0`, and no other DRC findings.
2. **Same-rules DRC** (`python3 judge/same_rules_drc.py --kicad iox32.kicad_pcb`):
   - **Result**: `TOTAL: 0 violations + 0 unconnected = 0` (`violations by type: none`, `set aside by the filters: nothing`).
3. **KiCad 10 CLI DRC with schematic parity** (`kicad-cli pcb drc --schematic-parity --severity-all iox32.kicad_pcb`):
   - **Result**: `Found 0 violations`, `Found 0 unconnected items`, `Found 0 schematic parity issues`.
4. **Score measurement** (`python3 judge/score.py --kicad iox32.kicad_pcb`):
   - **Total track length**: **`772.520 mm`** (`F.Cu`: `648.941 mm`, `B.Cu`: `123.579 mm`)
     - `IO0`–`IO31`: `450.711 mm` | `I2C` (`SDA`, `SCL`): `125.410 mm` | `CTRL` (`RESET`, `INTA/B`): `90.782 mm` | `IO_EXP`: `43.397 mm` | `IO_LED`: `39.680 mm` | `VDD`: `14.956 mm` | `Straps`: `7.584 mm`
   - **Tracks**: `668` segments (`0` arcs)
   - **Vias**: **`32`** (`15` signal/power vias + `17` zero-length `GND` pour-stitching vias)
   - **Copper zones**: `4`

---

## 3. Unfinished Items or Uncertainties

- **Nothing left unfinished**: Every net is routed, all zones are filled, and all referee, DRC, and schematic-parity checks pass with zero errors and zero warnings.
- **Design trade-off noted**: Hiding dense `0402`/`0603` silkscreen reference labels was chosen deliberately so that `F.SilkS` never overlaps exposed pads or adjacent ink under `--severity-all` DRC; assembly identification for passives is available via the `F.Fab` layer in KiCad. Similarly, prioritizing the compact 2-row `2.81 mm` LED/resistor cell reduced total track length by over `152 mm` (primary metric) at the cost of `17` zero-track-length `GND` stitching vias (secondary metric).
