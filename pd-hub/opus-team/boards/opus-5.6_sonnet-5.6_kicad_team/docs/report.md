# USB-C PD hub, rev A: design check report

100 × 80 mm, 4 layers, JLC04161H-7628, all parts on the top side. KiCad 10 project in `hw/`.
**Nothing has been built or measured.** Every result below is a calculation, a rule check or a datasheet comparison.

## How it is built

| Block | What was used |
|---|---|
| 24 V input | Jack → 10 A fuse → TVS → LM74502 with two 60 V FETs (reverse polarity, over-voltage cut-off about 28 V, soft start). Turns on at about 18 V |
| Rails | LMR51450: 5.08 V, 5 A. LMR33630: 1.22 V for the hubs, taken from 24 V. TPS62A03: 3.3 V |
| PD ports (×2) | TPS55289 → back-to-back FETs driven by a TCPP03-M20 → connector. The TCPP03 handles over-current, over-voltage, CC protection and discharge. A separate 1 W VCONN switch on each CC line. HD3SS3212 for plug orientation |
| USB-A ports (×2) | TPS2557 current-limited switch and current sensing per port. CDP charging comes from the second USB5744 |
| Computer port | HD3SS3220 fixed as a device. Its VBUS pins go only to a TVS, a 4.7 µF capacitor and high-value sense resistors, so the board has no supply path into the computer |
| Data | Computer → hub 1 → C1, C2 and hub 2. Hub 2 → A1, A2 and the SD reader. The unused port on each hub is disabled |

The hubs start from resistor straps, without the MCU. PD outputs stay off until firmware enables them.

## What was checked

| Check | Result |
|---|---|
| Schematic electrical rules | 0 errors, 4 harmless warnings (data pins of the disabled hub ports tied to 3.3 V, as Microchip specifies) |
| Schematic against design source | 260 nets, 1321 pins, 0 differences |
| Board design rules, JLCPCB limits | @@DRC@@ |
| Board against schematic | @@PARITY@@ |
| 90 Ω pairs | 0.20 mm wide, 0.127 mm gap: 90.5 Ω by field solver, 88–90 Ω with ground alongside. Scaling to JLCPCB's own 50 Ω table entry gives about 84 Ω, still inside ±10 % |
| Pair routing | Solid ground under every 5 Gb/s pair. Length mismatch inside a pair is at most 0.55 mm (about 4 ps) |
| Voltage drop in the copper, full load | @@DROP@@ |
| Second-person reviews | Separate reviewers checked the schematic and the layout. The layout review found three faults that the rule check cannot see (ground vias cutting the 5 V switch node, a PD current-sense error of about 8 %, vias inside solder pads). All three are fixed and re-checked |
| Outputs | Gerbers, drill files, parts list and placement file were generated from the final board; all @@PARTS@@ parts have an LCSC number |

## Limits to know about

- **5 V rail:** 4.4 A in normal full load with a 400 mA SD card, 4.98 A with an 800 mA card, from a 5 A converter. There is almost no margin in the second case.
- **24 V input:** 5.1–5.3 A of the 6 A supply at full load.
- **Heat:** about 13 W is lost on the board. The estimate is a 50–70 °C rise in still air. The hubs and card reader are rated to 70 °C ambient, so plan airflow or a metal case.
- **1.2 V rail:** the lowest calculated voltage leaves about 77 mV for load steps; the estimated step is about 60 mV. Measure this first.

## Not verified

- No signal-integrity simulation of the 5 Gb/s links. Measure eye diagrams on the first boards.
- Regulator stability is calculated only.
- GL3224 regulator pins follow public reference designs, because no full datasheet was available.
- The unused TCPP03 gate pins follow an ST forum answer, not the datasheet.
- PD-port receive pairs have ESD parts but no series capacitors. A damaged plug shorting VBUS to a receive pin could harm the mux.
- LED polarity and part rotations need a look in JLCPCB's placement viewer before you approve assembly.

## Ordering

- Stackup JLC04161H-7628, 1.6 mm, **impedance control on** (90 Ω differential on L1 and L4).
- Vias in the TPS55289 and PD-FET power pads are open 0.2–0.3 mm holes. Filled and capped vias are safer. Ask JLCPCB whether they offer them on 4 layers.
- The three USB-C connectors overhang the board edge by 1.25 mm. Put panel rails on the short edges.

## Parts exceptions

Every part has an LCSC number (one-off parts cost @@COST@@ per board). Most ICs and connectors are JLCPCB "extended" parts. These had low stock when checked on 23 December 2026:

| Part | LCSC | Stock | Needed per board |
|---|---|---|---|
| TCPP03-M20 PD protection | C3662955 | 69 | 2 |
| PJ-063AH barrel jack | C22434582 | 150 | 1 |
| EEHZK1V101XP 100 µF capacitor | C454360 | 207 | 5 |
| USB5744-I/2G hub | C633621 | 359 | 2 |
| MWSA0804S-4R7MT inductor | C17700167 | 528 | 3 |

Parts you did not name were chosen by the design team; the reasons, calculations and firmware requirements are in `design/notes/`.

## Firmware must

- Apply the USB-C dead-battery release on both PD controllers before enabling the TCPP03s.
- Set the TPS55289 current limit for each contract (3 A up to 15 V, 2.25 A at 20 V).
- Turn on the hub 2 I²C pull-ups before releasing the hub reset.
- Keep MCU pin PB5 (computer VBUS sense) an input.
