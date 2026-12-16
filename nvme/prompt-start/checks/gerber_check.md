# Gerber check of both boards, one checker

Checked on 2026-12-16 with `judge_gerber/judge.py`: the same script, the same limits and the same kinds of input for both boards (Gerber copper, mask, paste and profile layers, Excellon drills, and the pad-to-net list from each design's own file). Neither tool's rule checker is used.

Limits: JLCPCB, https://jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-16. 4-layer (multilayer) FR-4, 1 oz outer copper, 0.5 oz inner copper (JLC04161H-7628).

| Measure | Limit | A: tscircuit (NVMe-A1) | B: KiCad (Kestrel A1) |
|---|---|---|---|
| **Connectivity (copper from Gerbers + plated holes, against the intended netlist)** | | | |
| Intended nets with 2+ pads / pads checked |  | 51 / 279 | 52 / 290 |
| Opens | 0 | 0 pass | 0 pass |
| Shorts | 0 | 0 pass | 0 pass |
| Through-hole pads with no plated hole | 0 | 0 pass | 0 pass |
| Nets that open if copper narrower than 0.09 mm is removed | 0 | 0 pass | 0 pass |
| Copper pieces touching no pad |  | 0 | 0 |
| **Geometry (mm; worst layer shown; position is x, y from the lower-left board corner)** | | | |
| Copper spacing, different nets | >= 0.09 | 0.100 pass at L1 (10.18, 13.27) | 0.100 pass at L1 (11.64, 11.45) |
| SMD pad to SMD pad, different nets | >= 0.15 | 0.100 **FAIL** at L4 (12.84, 17.19) (3 pairs under) | 0.150 pass at L4 (4.75, 22.95) (0 pairs under) |
| SMD pad to other-net copper | >= 0.10 | 0.100 pass at L4 (12.84, 17.19) | 0.100 pass at L1 (11.64, 11.45) |
| Track width (narrowest drawn track) | >= 0.09 | 0.140 pass at L2 (10.11, 8.38) | 0.150 pass at L1 (7.80, 16.40) |
| Copper pieces narrower than the track limit | 0 | 0 pass | 0 pass |
| Via annular ring | >= 0.05 (0.075 preferred) | 0.100 pass at L1 (14.00, 20.90) | 0.125 pass at L1 (11.42, 10.54) |
| Via pad diameter (smallest) | >= 0.25 | 0.400 pass at (14.00, 20.90) | 0.450 pass at (11.42, 10.54) |
| Component-hole annular ring | >= 0.15 (0.20 recommended) | 0.125 **FAIL** at L1 (15.49, 1.14) (16 holes under) | 0.250 pass at L1 (2.52, 10.72) (0 holes under) |
| Smallest via drill | >= 0.15 | 0.200 pass at (8.12, 20.60) | 0.200 pass at (1.23, 23.25) |
| Smallest component plated drill | 0.15 to 6.3 | 0.400 pass at (13.80, 7.69) | 0.600 pass at (2.52, 10.72) |
| Smallest non-plated drill | >= 0.50 | 0.650 pass at (7.40, 8.34) | 1.100 pass at (28.25, 4.00) |
| Plated slot width | >= 0.35, length >= 2 x width | not present | 0.600 pass at (2.52, 10.72) |
| Hole to hole, via to via | >= 0.20 | 0.326 pass at (11.46, 20.86) (0 pairs under) | 0.352 pass at (15.68, 17.76) (0 pairs under) |
| Hole to hole, component or non-plated hole involved | >= 0.45 | 0.333 **FAIL** at (14.87, 7.71) (19 pairs under) | 0.824 pass at (6.57, 10.48) (0 pairs under) |
| Via hole wall to other-net copper, outer | >= 0.20 | 0.200 pass at L4 (10.22, 8.27) (0 holes under) | 0.225 pass at L4 (9.02, 5.12) (0 holes under) |
| Via hole wall to other-net copper, inner | >= 0.20 | 0.201 pass at L2 (11.20, 20.90) (0 holes under) | 0.227 pass at L2 (15.45, 17.60) (0 holes under) |
| Component hole wall to other-net copper, outer | >= 0.28 (0.35 recommended) | 0.248 **FAIL** at L4 (13.80, 7.69) (12 holes under) | 0.395 pass at L4 (7.63, 10.72) (0 holes under) |
| Component hole wall to other-net copper, inner | >= 0.30 | 0.275 **FAIL** at L2 (12.60, 6.99) (16 holes under) | 0.396 pass at L3 (7.63, 10.72) (0 holes under) |
| Non-plated hole wall to copper, outer | >= 0.20 | 0.208 pass at L1 (14.60, 8.34) (0 holes under) | 0.952 pass at L1 (28.25, 24.00) (0 holes under) |
| Non-plated hole wall to copper, inner | >= 0.20 | 0.208 pass at L2 (14.60, 8.34) (0 holes under) | 0.180 **FAIL** at L3 (28.25, 4.00) (2 holes under) |
| Copper to board edge | >= 0.20 | 0.385 pass at L1 (0.39, 10.95) | 0.300 pass at L1 (109.21, 27.47) |
| Geometry measures failed |  | 8 | 1 |
| **Plain facts** | | | |
| Outline from the profile layer | 110 x 28 | 110.00 x 28.00 mm, 3080.0 mm2 | 110.00 x 28.00 mm, 3078.1 mm2 |
| Copper area L1 |  | 184 mm2 (6.0 %), 209 pieces | 2220 mm2 (72.1 %), 209 pieces |
| Copper area L2 |  | 2928 mm2 (95.1 %), 84 pieces | 2967 mm2 (96.4 %), 93 pieces |
| Copper area L3 |  | 2895 mm2 (94.0 %), 108 pieces | 2932 mm2 (95.3 %), 143 pieces |
| Copper area L4 |  | 120 mm2 (3.9 %), 129 pieces | 2156 mm2 (70.0 %), 135 pieces |
| Plated holes by size (mm: count) |  | 0.2: 103, 0.25: 19, 0.27: 4, 0.3: 10, 0.4: 12, 1.1: 4 (total 152) | 0.2: 199, 0.6 slot: 4, 2.2: 1 (total 204) |
| Non-plated holes by size |  | 0.65: 1, 0.95: 1, 1.1: 1, 1.6: 1, 2.3: 1 | 1.1: 1, 1.6: 1 |
| Vias (plated holes with no component pad) |  | 136 (design file: 136) | 199 (design file: 199) |
| Via sizes, hole/pad |  | 0.2/0.40: 34, 0.2/0.45: 69, 0.25/0.50: 4, 0.25/0.55: 15, 0.27/0.57: 4, 0.3/0.60: 8, 0.3/0.65: 2 | 0.2/0.45: 199 |
| Vias in the extra-cost size class | hole 0.2-0.25 with pad < 0.45, or hole < 0.2 | 34 | 0 |
| Via in pad: hole centre inside an SMD pad |  | 0 | 89 |
| Via in pad: hole overlapping a pad edge |  | 0 | 7 |
| Needs filled and capped vias | an option to select on 4 layers | no | yes |
| Via holes with a solder-mask opening, top / bottom |  | 0 / 0 | 68 / 32 |
| Parts top / bottom (design file) |  | 28 / 27 (total 55) | 28 / 30 (total 58, of which mechanical: H1) |

## Per layer

| Layer | Board | Spacing, different nets | Between | Narrowest track | Copper to edge |
|---|---|---|---|---|---|
| L1 | A | 0.100 pass at L1 (10.18, 13.27) | T1N / T2N | 0.150 pass at L1 (6.58, 20.20) | 0.385 pass at L1 (0.39, 10.95) |
| L1 | B | 0.100 pass at L1 (11.64, 11.45) | USB_N / USB_P | 0.150 pass at L1 (7.80, 16.40) | 0.300 pass at L1 (109.21, 27.47) |
| L2 | A | 0.101 pass at L2 (11.45, 20.86) | GND / V3V3 | 0.140 pass at L2 (10.11, 8.38) | 0.385 pass at L2 (0.39, 10.95) |
| L2 | B | 0.102 pass at L2 (15.67, 17.77) | PERST_N / +1V0 | no drawn track stands alone on this layer pass | 0.300 pass at L2 (0.53, 27.21) |
| L3 | A | 0.101 pass at L3 (11.45, 20.86) | V3V3 / GND | no drawn track stands alone on this layer pass | 0.385 pass at L3 (0.39, 10.95) |
| L3 | B | 0.102 pass at L3 (15.68, 17.75) | +1V0 / PERST_N | no drawn track stands alone on this layer pass | 0.300 pass at L3 (0.53, 27.21) |
| L4 | A | 0.100 pass at L4 (10.47, 8.27) | DM / CC1 | 0.140 pass at L4 (3.44, 6.76) | 0.385 pass at L4 (0.39, 10.95) |
| L4 | B | 0.100 pass at L4 (9.02, 4.84) | TX2_N / GND | 0.150 pass at L4 (2.95, 15.95) | 0.300 pass at L4 (109.21, 27.47) |

## Failures on the unaltered files, checked by hand

Every failure on the unaltered files was re-derived by hand from the raw file text (awk/grep on coordinates and aperture sizes), without the checker's geometry code. All were real; none was a reader artefact. One artefact was found and fixed during development: an early version took a via pad lying inside a component pad for the pad itself, which gave board B a false pad-to-pad failure of 0.114 mm. Pads are now taken as the flash centred on the pad position.

**A tscircuit (NVMe-A1)**

- SMD pad to pad 0.100 mm (limit 0.15): real. L4-Bottom.GBL lines 115 and 121 flash aperture D16 (rectangle 0.57 x 0.54) at (12.55, 17.51) and (12.55, 16.87). Facing edges at y = 17.51 - 0.27 = 17.24 and 16.87 + 0.27 = 17.14: gap 0.10 mm. Pads C25.1 (V1V0) and C26.2 (GND). Two more pairs: C23.2/C29.1 0.12 mm, C29.2/C30.1 0.135 mm.
- Component-hole annular ring 0.125 mm (absolute minimum 0.15, recommended 0.20): real. PLATED.drl tool T05 = 0.40 mm (12 holes, J1 pins) lands are C,0.65 flashes: (0.65 - 0.40)/2 = 0.125. Tool T06 = 1.10 mm (4 holes, J1 shell) lands are C,1.35 flashes: (1.35 - 1.10)/2 = 0.125. Same on all four layers. 16 holes.
- Component hole wall to other-net copper, outer layer 0.248 mm (limit 0.28): real. L4-Bottom.GBL lines 196-199: track with aperture D22 (0.207 mm) turns at (13.40, 7.31). J1 pin hole 0.40 mm at (13.80, 7.69). Distance centre to corner = sqrt(0.40^2 + 0.38^2) = 0.5517; minus half track 0.1035, minus hole radius 0.20 = 0.248 mm. 12 holes are under the limit.
- Component hole wall to other-net copper, inner layers 0.275 mm (limit 0.30): real. J1 pins sit at 0.80 mm pitch in a row (for example (12.60, 6.99) and (13.40, 6.99)) with 0.40 mm holes and 0.65 mm pads on L2 and L3: 0.80 - 0.20 - 0.325 = 0.275 mm from one pin's hole to the next pin's pad. All 16 J1 holes are under the limit on an inner layer.
- Hole to hole 0.333 mm where a component hole is involved (limit 0.45); 19 pairs: real. Plated 1.10 mm at (15.13, 7.09) and non-plated 0.95 mm at (14.60, 8.34): sqrt(0.53^2 + 1.25^2) = 1.3577; minus 0.55 and 0.475 = 0.333 mm. J1 pins 0.40 mm at 0.80 mm pitch give 0.40 mm. Every one of the 19 pairs includes a J1 hole; one pair is via (10.22, 8.27) to pin (10.60, 7.69) at 0.393 mm.

**B KiCad (Kestrel A1)**

- Non-plated hole wall to copper on inner layers 0.1805 mm (limit 0.20): real. Kestrel-NPTH.drl: 1.10 mm hole at (118.25, -109.0). Kestrel-In2_Cu.gbr line 2114 has pour vertex (118.392513, -109.716464): distance to the hole centre 0.7305; minus radius 0.55 = 0.1805 mm. Kestrel-In1_Cu.gbr line 402 gives the same 0.1805. Around the 1.60 mm hole at (118.25, -89.0) the nearest pour vertices (In1 line 4021, In2 line 5543) are 0.9808 from the centre: 0.1808 mm from the wall. 2 holes under the limit.
- Via in pad (89 vias with the hole centre inside an SMD pad, 7 more overlapping a pad edge): real (one example checked). Kestrel-F_Cu.gbr line 269 flashes pad U3.5 (rounded rectangle 1.95 x 0.60) at (91.875, -94.745); line 901 flashes a via pad at (91.90, -94.75); Kestrel-PTH.drl has a 0.20 mm hole there; Kestrel-F_Paste.gbr line 105 has a paste opening over it. The count of 96 matches the separate count of via holes under paste openings (96).

## Seeded faults (altered copies in a scratch folder)

Each fault is chosen by a fixed rule and applied once (`seed_faults.py`).

| Fault | Board | What was changed | Must report | Caught | What the checker said |
|---|---|---|---|---|---|
| a_cut_track | A | L1-Top.GTL line 945: `X10180000Y4250000D01*` -> `X6935000Y4250000D01* X7295000Y4250000D02* X10180000Y4250000D01*` | an open on the net of that track, located at the cut | yes | {"opens_reported": 1, "open_at_the_cut": [{"net": "CC2", "gap_mm": 0.2, "at": [7.115, 4.25], "layer": "L1"}]} |
| b_bridge | A | L1-Top.GTL: added `%LPD*% G01* D37* X7130000Y21000000D02* X7130000Y20600000D01*` | a short between VBUS and V1V0 | yes | {"shorts_reported": 1, "short_between": [["V1V0", "VBUS"]], "place": ["U1.2", "U1.1"]} |
| c_spacing | A | L1-Top.GTL line 339: `X20475000Y13180000D03*` -> `X20475000Y13290000D03*` | a copper spacing failure on L1 of about 0.05 mm at that spot | yes | {"L1_min_spacing": 0.05, "limit": 0.09, "L1_violations": 1, "violation_at_the_spot": [{"value": 0.05, "between": ["PT1N", "PT1P"], "at": [20.225, 13.555]}], "smd_pad_to_pad": {"value": 0.05, "ok": false}} |
| d_remove_hole | A | PLATED.drl line 48: `X8.47000Y13.06000` removed | an open on net DP (its only via has no hole) | yes | {"opens_reported": 1, "open_nets": ["DP"], "stacked_pads_without_hole_reported_at": [[8.47, 13.06]], "plated_holes_counted": 151} |
| e_plane_short | A | L2-Ground.G2: added `%LPD*% G01* D10* X51730000Y4369810D02* X51720958Y4913680D01*` | a short between V3V3 and the net of the L2 plane | yes | {"shorts_reported": 1, "short_between": [["GND", "V3V3"]]} |
| a_cut_track | B | Kestrel-F_Cu.gbr line 1566: `X97540000Y-109100000D01*` -> `X100595000Y-109100000D01* X100105000Y-109100000D02* X97540000Y-109100000D01*` | an open on the net of that track, located at the cut | yes | {"opens_reported": 1, "open_at_the_cut": [{"net": "RX2_P", "gap_mm": 0.2, "at": [100.35, -109.1], "layer": "L1"}]} |
| b_bridge | B | Kestrel-F_Cu.gbr: added `%LPD*% G01* D36* X100650000Y-95900000D02* X100650000Y-96300000D01*` | a short between SPI_MISO and SPI_SCK | yes | {"shorts_reported": 1, "short_between": [["SPI_MISO", "SPI_SCK"]], "place": ["U3.2", "U1.4"]} |
| c_spacing | B | Kestrel-F_Cu.gbr line 143: `X97540000Y-103600000D03*` -> `X97540000Y-103750000D03*` | a copper spacing failure on L1 of about 0.05 mm at that spot | yes | {"L1_min_spacing": 0.05, "limit": 0.09, "L1_violations": 1, "violation_at_the_spot": [{"value": 0.05, "between": ["TX1_P", "GND"], "at": [97.265, -103.925]}], "smd_pad_to_pad": {"value": 0.05, "ok": false}} |
| d_remove_hole | B | Kestrel-PTH.drl line 71: `X99.75Y-100.25` removed | an open on net RESET_N (its only via has no hole) | yes | {"opens_reported": 1, "open_nets": ["RESET_N"], "stacked_pads_without_hole_reported_at": [[99.75, -100.25]], "plated_holes_counted": 203} |
| e_plane_short | B | Kestrel-In1_Cu.gbr: added `%LPD*% G01* D13* X123200000Y-94542642D02* X123319933Y-94095038D01*` | a short between +3V3 and the net of the L2 plane | yes | {"shorts_reported": 1, "short_between": [["+3V3", "GND"]]} |

## Second reader

Each copper layer was also rendered with gerbonara, an independent Gerber parser, and compared with the checker's own reader.

| Board | Layer | Area, checker (mm2) | Area, gerbonara (mm2) | Area that differs (mm2) | Pieces |
|---|---|---|---|---|---|
| A | L1 | 183.7049 | 183.7049 | 0.00000 | 209 / 209 |
| A | L2 | 2928.1626 | 2928.1626 | 0.00000 | 84 / 84 |
| A | L3 | 2894.7009 | 2894.7009 | 0.00000 | 108 / 108 |
| A | L4 | 119.7777 | 119.7777 | 0.00000 | 129 / 129 |
| B | L1 | 2220.0547 | 2220.0547 | 0.00000 | 209 / 209 |
| B | L2 | 2967.0228 | 2967.0228 | 0.00000 | 93 / 93 |
| B | L3 | 2932.3111 | 2932.3111 | 0.00000 | 143 / 143 |
| B | L4 | 2155.8837 | 2155.8837 | 0.00000 | 135 / 135 |

## Limits used

- Min. track width and spacing (1 oz): Multilayer: 0.09 / 0.09 mm (3.5 / 3.5 mil). 3 mil is acceptable in BGA fan-outs.
- Min. Via hole size/diameter: Multilayer: 0.15 mm hole size / 0.25 mm via diameter (0.1mm hole size / 0.2mm via diameter only available for board thickness <=1mm; ENIG/OSP surface finish required). (1) Via diameter should be 0.1mm(0.15mm preferred) larger than Via hole size. (2) Preferred Min. Via hole size: 0.2mm. (3) 0.1mm or 0.15mm hole size with any size via diameter, and 0.2mm or 0.25mm hole size with via diameter less than 0.45mm, will cost more. Please select corresponding via size option when placing order.
- PTH annular ring: >=0.20mm. Multilayer: 1 oz: Recommended 0.20 mm or above; absolute minimum 0.15 mm
- Drill Diameter: Multilayer: 0.15 - 6.3 mm
- Min. Non-plated holes: 0.50mm
- Min. Plated Slots Width: 2-layer: 0.5mm; Multi-layer: 0.35mm. The length of the slot should be at least 2 times of the width.
- Via Hole-to-Hole Spacing: 0.2mm
- Pad Hole-to-Hole Spacing: 0.45mm
- Via hole to Track: 0.2mm
- PTH to Track: 0.28mm. 0.35mm is recommended, minimum 0.28mm
- NPTH to Track: 0.2mm
- Inner layer via hole to copper clearance: 0.2mm
- Inner layer PTH pad hole to copper clearance: 0.3mm
- Pad to track clearance (1oz): 0.1mm. Min. 0.1 mm (stay well above if possible). Min. 0.09 mm locally for BGA pads
- SMD pad to pad clearance (different nets): 0.15mm
- Outline, Routed: Copper clearance from routed board edges: >=0.2 mm
- BGA: Vias can be placed within BGA pads using filled and plated-over vias
- JLCPCB Via-in-Pad Process: Epoxy Filled & Capped / Copper paste Filled&Capped. Vias are filled with epoxy resin or copper paste and then plated over. This process is the default for 6-layer and above multilayer boards. Compatible with via diameters from 0.15 to 0.55 mm.
- Plugged vias (soldermask): Filled vias must not have soldermask openings on either side; >= 0.35 mm clearance from other soldermask openings (e.g. pads); no wider than 0.5 mm diameter

Extra cost or special option:

- Via hole 0.15 mm (or 0.1 mm) with any pad: costs more.
- Via hole 0.2 or 0.25 mm with via (pad) diameter under 0.45 mm: costs more; pick the matching via size option when ordering.
- Via-in-pad needs filled and capped vias (epoxy or copper paste, plated over). The page calls this the default for 6-layer and above, so on a 4-layer board it is an option to select.
- 0.1 mm drills: only for boards up to 1 mm thick with ENIG/OSP, more costly.

Derived:

- via_annular_ring_min: from 'Via diameter should be 0.1mm (0.15mm preferred) larger than Via hole size': ring 0.05 mm minimum, 0.075 mm preferred
- min_track_width: the page gives no separate figure for 0.5 oz inner copper; the 1 oz multilayer figure is used on all four layers

## Handled differently between the boards

**A tscircuit (NVMe-A1)**

- Layer files named by the board's README: L1-Top.GTL, L2-Ground.G2, L3-Power.G3, L4-Bottom.GBL.
- Netlist coordinates (Circuit JSON, board-centred) shifted by (+55, +14) mm to the Gerber origin at the lower-left corner.
- Inner layers use clear polarity (LPC) regions cut out of dark pours, then further dark objects; applied in file order.
- Pads without a net in Circuit JSON (42) are treated as one-pad nets, like KiCad's 'unconnected-(...)' nets.

**B KiCad (Kestrel A1)**

- Layer files named by KiCad: F_Cu, In1_Cu, In2_Cu, B_Cu (order confirmed by the .gbrjob file and the drill report).
- Netlist coordinates (KiCad board file, Y down) have Y negated to match KiCad's Gerber export; no offset.
- Pours are single dark regions whose holes are cut in with zero-width slits; made into proper polygons with shapely make_valid.
- Pads use aperture macros (RoundRect etc.); profile uses arcs; the plated drill file has four routed slots (G00/M15/G01/M16).
- Gerber X2 net attributes (%TO.N) are present in these files and are ignored.
- 11 paste-only pads with no copper layer (U1 x9, U4 x2) are left out of the netlist.

Both: Gerber format 4.6, millimetres, leading zeros omitted; drill files metric with explicit decimal points (A's header says `METRIC,TZ`, B's `METRIC`; with decimal points zero suppression does not matter). Each board's Gerber zip was compared byte for byte with its folder: identical.

## Not covered

- Whether the netlist itself is right (schematic errors, wrong pin numbers, wrong footprints): the intended nets come from each design's own file.
- Solder mask (slivers, bridges between pads, openings over tracks), silkscreen over pads, paste volume. Mask and paste are read only to find vias in pads and untented vias.
- Impedance, stack-up, return paths, current capacity, thermal relief quality, acid traps, copper balance.
- Same-net spacing (JLCPCB lists 0.25 mm) and narrow copper smaller in area than limit x limit (sharp corners are not told apart from tiny slivers).
- Annular rings and hole clearances use the finished hole size in the drill file, with no drill or registration tolerance added.
- Pads are found as the copper flash centred on the pad position; a pad drawn as a polygon is taken from the polygon under its centre. Pad-to-pad figures cover SMD pads only.
- Hole to board edge is reported as a fact; JLCPCB's page gives no general limit for it.
- Blind or buried vias, back-drilling, castellated holes, panelisation, assembly (courtyards, part spacing, fiducials).
- Gerber features neither board uses: step-and-repeat, block apertures, mirrored or rotated objects. The reader stops with an error on these and on drill coordinates without a decimal point, so nothing is skipped silently.
- Round shapes are 96-sided polygons and pass/fail uses a 0.001 mm tolerance, so a value within 0.001 mm of a limit counts as meeting it.
