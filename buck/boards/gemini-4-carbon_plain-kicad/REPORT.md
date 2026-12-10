# Layout Report: 24 V to 5 V, 5 A Synchronous Buck (`buck.kicad_pcb`)

## What Was Done

### 1. Stackup & Return-Plane Architecture
Using the 4-layer 1.6 mm stackup (`F.Cu` 1 oz / **0.2104 mm** prepreg / `In1.Cu` 0.5 oz / 1.065 mm core / `In2.Cu` 0.5 oz / **0.2104 mm** prepreg / `B.Cu` 1 oz):
- **`In1.Cu` (L2)** is dedicated as a **100% unbroken full-board solid `GND` plane** (`0.2104 mm` beneath `F.Cu`, ~`0.264 nH/square`), providing immediate low-inductance mirror-image return paths underneath the input switching loop, both gate-drive loops, and all controller analog references.
- **`F.Cu` (L1, 1 oz)** holds all 25 components on the top side, the primary straight-line power pours (`VIN`, `SW`, `VOUT`, `GND`), the zero-via high-side gate/Kelvin pair (`HG` + `SW`), and all sensitive analog traces (`FB`, `COMP`, `COMP_RC`, `FB_RC`, `SS`, `RT`, `ILIM`) with zero vias.
- **`In2.Cu` (L3, 0.5 oz)** provides parallel `VIN`, `VOUT`, and `GND` copper pours, a shielded `VOUT` Kelvin feedback sense trace tapped directly at `C5.1` (sandwiched between `In1.Cu` and `B.Cu` `GND`), and the short (`~3.0 mm`) `LG` cross-under over `B.Cu` `GND`.
- **`B.Cu` (L4, 1 oz)** is free of signal traces and provides parallel heavy 1 oz `VIN` and `VOUT` copper pours, a compact `SW` thermal/current doubler under the `Q2.5`–`L1.1` junction (outside the `Q1`–`Q2` hot loop), and a full-board 1 oz `GND` plane for return current and heat spreading.

### 2. Placement & Loop Optimization
- **Straight-Line 5 A Power Path (`y ≈ 14–16 mm`)**: Flows directly left-to-right from locked `J1` (`VIN`/`GND`) through the symmetrical input capacitor bank (`C1`, `C2` 10 µF 1210 and `C3` 100 nF 0603 placed `0.8 mm` from `Q1` drain) into `Q1` (`90°`), `Q2` (`180°`), `L1` (`0°`), output capacitors `C5` & `C6` (47 µF 1210), and locked `J2` (`VOUT`/`GND`).
- **Input Switching Loop & `SW` Node**: `Q1` source (`SW`), `Q2` drain (`SW`), and `L1.1` meet on a single compact `F.Cu` polygon with zero vias in the `Q1`–`Q2` switching path. A 5-via `GND` wall immediately adjacent to `Q2` source and a 3-via `GND` wall at `C3.2` (plus 7 vias across `C1.2`/`C2.2`) couple the pulsed return current straight across the `0.21 mm` prepreg on `In1.Cu`.
- **Gate-Drive Loops**: `U1` (`270°`) sits immediately above `Q1`/`Q2` (`y = 8.40 mm`). `HG` and its dedicated `SW` Kelvin return from `Q1.3` route side-by-side (`0.34 mm` wide, zero vias) directly to `U1.18`/`U1.19` with `C7` adjacent, eliminating common-source inductance with the 5.8 A power path. `C8` (2.2 µF `VCC` decoupling) sits directly below `U1.14`/`U1.12`, feeding `LG` (`~3.6 mm` total length) over the `0.21 mm` `B.Cu` `GND` reference plane.
- **Analog & Thermal Design**: `FB`, Type-III compensation (`R3`–`R6`, `C11`–`C13`), `C9` (`SS`), and `R1` (`RT`) are clustered on the quiet north edge of `U1` (`y = 1.45–6.00 mm`) away from `SW` and `L1`. All copper zones use solid pad connections (`ZONE_CONNECTION_FULL`) and 112 vias (`0.6 mm / 0.3 mm`) stitch `GND`, `VIN`, `SW`, `VOUT`, and `U1`'s exposed pad across layers.

## What Was Checked

1. **Referee Check (`python3 judge/referee.py --kicad buck.kicad_pcb --finished`)**:
   - **PASS** — 25 parts, 75 pads, 15 nets, 4 copper layers, `45.000 × 33.000 mm` outline, `J1`/`J2` locked at exact positions, all parts on top side, all courtyards inside outline with zero courtyard overlaps, `0` unrouted connections, and zero extra DRC findings.
2. **Same-Rules DRC (`python3 judge/same_rules_drc.py --kicad buck.kicad_pcb`)**:
   - **PASS (`TOTAL: 0 violations + 0 unconnected = 0`)** — zero violations across all clearance (`0.15 mm`), track width (`0.15 mm`), via (`0.6/0.3 mm`), edge (`0.2 mm`), custom `.kicad_dru` hole-clearance/hole-to-hole rules, mask, and silkscreen checks, with nothing needing filter exclusion.
3. **KiCad Schematic Parity & Full-Severity DRC (`kicad-cli pcb drc --schematic-parity --severity-all`)**:
   - **PASS** — `0` violations, `0` unconnected items, `0` schematic parity issues.
4. **Visual Inspection**:
   - Exported and inspected full-page copper plots for `F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu` and 3D top/bottom renders to verify continuous plane webs, clean antipad spacing, and readable silkscreen labels.

## Unfinished Items & Design Tradeoffs / Uncertainties

- **Nothing was left unfinished**: every net is routed, all zones are filled, and all checks pass with zero violations.
- **Layout tradeoffs**:
  - Because `VQFN-20` (`U1`) and `TSON Advance` (`Q1`, `Q2`) have opposite pin-order chirality when facing each other on a single layer, one of `HG`, `LG`, or `SW` must cross once. Keeping `SW` (`Q1`–`Q2`–`L1`) and `HG`+`SW` Kelvin 100% planar on `F.Cu` (zero vias) and giving `LG` a short (`~3.0 mm`), `0.45 mm`-wide stripline segment on `In2.Cu` (`0.21 mm` above solid `B.Cu` `GND` and beneath solid `In1.Cu` `GND`) was chosen to avoid vias in the slewing high-side gate and 5.8 A switching paths.
  - A small `B.Cu` `SW` copper island (`6.8 × 3.6 mm`) with thermal/current vias on the `Q2.5`–`L1.1` side was included to lower `Q2`/`L1` temperature rise and copper drop; it adds ~`4 pF` of switch-node capacitance (< 2% of MOSFET $C_{oss}$), a deliberate thermal vs. capacitive balance.
