# IOX-32 PCB layout

Placed all 119 footprints on the top side of the original 68 × 34 mm, two-layer, 1.6 mm board. J1–J4 and H1–H4 stayed locked in their original positions. The two expanders fan out through nearby 100 Ω resistors; the 32 LEDs are arranged in channel order. Most channel routing is on the front, with selected runs on the back to avoid loops around J1. Both sides have ground pours, with vias where isolated ground regions need a return. The circuit and land patterns are unchanged.

Cathode's KiCad tools handled all placement, routing, vias, zone filling, silkscreen and visual review. No external layout or routing script was used. The supplied `tools/kicad-v10 install` converted the final PCB. Cathode's schematic downgrade changed only the schematic's format version so KiCad 10.0.8 could check parity.

- Finished referee: **PASS** — all parts, pads, nets, fixed locations and board geometry match; no courtyard overlap.
- Common-rule DRC: **0 violations, 0 unconnected**.
- KiCad 10.0.8 DRC with schematic parity: **0 violations, 0 unconnected, 0 parity issues**.
- Score: **954.353 mm of tracks, 35 vias**.

No layout work remains under the supplied checks. No physical board was built or electrically tested.
