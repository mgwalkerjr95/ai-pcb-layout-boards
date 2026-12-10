# IOX-32 PCB Layout Report

## 1. What Was Done

The 2-layer, 68 × 34 mm IOX-32 board (`iox32.kicad_pcb`) was laid out in KiCad 10 with all 111 free components placed on the top side (`F.Cu`), all fixed parts (`J1`–`J4`, `H1`–`H4`) preserved at their exact original positions, and all 111 nets (338 pads) fully routed.

### Placement Architecture
- **Expanders (`U1`, `U2`)**: Placed symmetrically at `(23.55, 15.35)` and `(44.45, 15.35)` (design coordinates, origin bottom-left) rotated `180°`. This orients `IO0`–`IO15` / `IO16`–`IO31` in monotonic left-to-right planar order toward the 40-pin header `J1`, while `SCL`/`SDA`/`RESET`/address straps face upward and `INTA`/`INTB` face upper-left toward `J4`.
- **Two-row merged channel stacks**:
  - Twelve inner LED pairs per board (`D3`–`D14` for `U1`, `D19`–`D30` for `U2`, vertical at `y = 7.82 mm`) sit directly above `J1` with anodes facing `J1` and cathodes facing up toward their paired `1 kΩ` `0402` resistors (`y = 10.25 mm`). Each `R_led` pair shares a single `0.60 / 0.30 mm` `GND` via centered between their ground pads.
  - The 7 inner `100 Ω` series resistors per expander (`R6`–`R12`, `R22`–`R28`) tuck into the gaps between `R_led` pairs at `y = 10.25 mm`, while the side-exiting series resistors (`R1`–`R5`, `R13`–`R16`, `R17`–`R21`, `R29`–`R32`) flank `U1`/`U2` directly beside their QFN pads.
  - Four outer LED + `R_led` pairs (`D1`/`D2`, `D15`/`D16`, `D17`/`D18`, `D31`/`D32`) are lifted to `y = 13.25 / 15.70 mm` to keep all 32 channels compact within `J1`'s span.
- **Decoupling, pull-ups, and straps**:
  - `C1` and `C2` (`0402`, rotated `180°`) sit immediately adjacent to `U1`/`U2` pins 5 (`VDD`) and 6 (`VSS`/`GND`).
  - `C3` (`0603`) sits beside `J2` (`VDD`/`GND`) with full clearance to `J2`'s silkscreen; `C4` (`0402`) sits directly beneath `J4` pins 5 (`RESET`) and 6 (`GND`).
  - Address strap resistors (`R68`–`R73`) and pull-ups (`R65`–`R67`) sit directly above the upper edges of `U1` and `U2`.

### Routing & Ground Plane Strategy
- **Copper-aware 2-layer routing (`0.025 mm` grid with line-of-sight smoothing)**:
  - **29 of 32 `IO` nets**, all **32 `IO_EXP` nets**, all **32 `IO_LED` nets**, and all **6 address strap nets** route entirely on `F.Cu` with **0 vias**. Routing odd `J1` pins (top row) before even pins (bottom row) prevents wrap-around detours underneath `J1`.
  - **`VDD` (`0.18`–`0.20 mm`)**: Runs as a continuous 0-via `F.Cu` spine across the upper bus (`J1.1/2` -> `J2.2` -> `C3` -> `R65`/`R66` -> `R67`/`R71`) and right wing (`C2` -> `J3.2` -> `J1.39/40`), needing only **2 vias** total (`99.57 mm`).
  - **`SCL` (`0.16 mm`, 3 vias, `58.54 mm`) and `SDA` (`0.16 mm`, 5 vias, `59.89 mm`)**: Run cleanly between `J2`, `U1`, `U2`, and `J3` with minimal detours.
  - **Interrupts & `RESET` (`0.15 mm`)**: `INTA1`, `INTB1`, `INTA2`, and `INTB2` each use **1 via** with direct diagonal `B.Cu` runs into through-hole `J4.1`–`J4.4`; `RESET` uses 3 vias (`38.59 mm`) with an `F.Cu` hop over the `B.Cu` interrupt diagonals to keep the bottom ground plane continuous.
- **Ground pours**: Full-board `GND` copper zones on `B.Cu` and `F.Cu` (`0.30 mm` board-edge inset, `0.17 mm` clearance, `0.20 mm` minimum thickness, solid pad connections, island removal enabled), leaving `B.Cu` as a nearly unbroken single ground polygon and requiring only `1.10 mm` of explicit `GND` tracks (`U1.6`/`U2.6` to their exposed pads) and 19 `GND` vias (including 1 per QFN exposed pad and 1 per `R_led` pair).
- **Iterative optimization**: Tightening the two-row stack, ordering odd-before-even `J1` fanout, moving `VDD` onto an `F.Cu` top spine, straightening `SDA`/`SCL`/`INT`/`RESET`, and pruning redundant `GND` vias reduced the passing 0-violation layout from `885.304 mm / 42 vias` (`v10`) -> `857.895 mm / 42 vias` (`v13`) -> `828.059 mm / 38 vias` (`v21`) -> `821.14 mm / 38 vias` (`v24`) -> **`816.806 mm / 40 vias`** (final).

## 2. Verification Results

All checks were run on the final `iox32.kicad_pcb` (with `iox32.kicad_pro` verified identical to `judge/test_rules.json`):

1. **Referee (`python3 judge/referee.py --kicad iox32.kicad_pcb --finished`)**:
   - `PASS`
   - `119 parts, 338 pads, 111 nets, 2 copper layers, outline 68.000 x 34.000 mm`
   - `unrouted connections (KiCad DRC): 0`, no other KiCad DRC findings.
2. **Same-rules DRC (`python3 judge/same_rules_drc.py --kicad iox32.kicad_pcb`)**:
   - `violations by type: none`
   - `unconnected items: 0`
   - `set aside by the filters: nothing`
   - **`TOTAL: 0 violations + 0 unconnected = 0`**
3. **KiCad DRC with schematic parity (`kicad-cli pcb drc --schematic-parity --severity-all --refill-zones iox32.kicad_pcb`)**:
   - `Found 0 violations`
   - `Found 0 unconnected items`
   - `Found 0 schematic parity issues`
   - `Found 0 Footprint errors`
4. **Score (`python3 judge/score.py --kicad iox32.kicad_pcb`)**:
   - **Total track length**: **`816.806 mm`** (`F.Cu`: `626.062 mm`, `B.Cu`: `190.744 mm`)
   - **Tracks**: `461` segments (`0` arcs)
   - **Vias**: **`40`** (`0.60 mm` diameter / `0.30 mm` drill)
   - **Copper zones/pours**: `2` (`F.Cu` and `B.Cu` `GND`)
5. **Visual inspection**: Rendered top and bottom 3D views via `kicad-cli pcb render` and confirmed clean component spacing, readable connector silkscreen (`J1`–`J4`), solid bottom ground plane, and clean trace geometry.

## 3. Notes & Trade-offs

- **Silkscreen visibility**: Because the 0402 resistor and 0603 LED arrays are tightly packed for minimum wirelength, reference designator text on `F.SilkS` was hidden for the 111 non-fixed footprints (matching standard high-density assembly practice and ensuring zero `silk_overlap` / `silk_over_copper` warnings under `--severity-all`). All fixed connector labels (`J1`, `J2`, `J3`, `J4`) remain visible and unobstructed.
- **Solid zone connections**: Both `GND` zones use direct (solid) pad connections rather than thermal reliefs to avoid `starved_thermal` DRC errors on small `0402` pads and provide lower ground impedance; reflow soldering handles `0402` solid-plane connections normally, though hand rework of `GND` pads requires slightly more heat.
- **Nothing unfinished**: All required checks pass with 0 violations, 0 unconnected items, and 0 schematic parity issues.
