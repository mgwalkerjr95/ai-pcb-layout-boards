# USB-C to NVMe adapter: layout report

The board is finished: all 58 parts are placed, every connection is routed, and all the required checks pass.
Nothing has been built or measured. Read "What I am unsure of" before ordering, above all the heat in U2 at 3 A.

## What I did

Everything is in `index.circuit.tsx`. The layout is one block of tables: part positions, tracks, vias, copper areas.
The circuit, footprints, outline, layer count and J1, J2, H1 are unchanged.

- **Placement.** The USB bridge (U1) sits between the two connectors, so its USB pins face J1 and its PCIe pins face J2.
  The 3.3 V converter (U2, L2) is below it, next to the 3.3 V pins of the socket. All parts are on the top, and none are
  under the SSD.
- **Layers.**

| Layer | Use |
|---|---|
| top | parts, fast pairs, power copper around the converters, ground |
| inner1 | unbroken ground plane |
| inner2 | ground, with areas for VBUS, 1.0 V and 3.3 V |
| bottom | slow signals, parts of two USB pairs, ground, a second 3.3 V path to the socket |

- **Fast pairs.** Drawn at the widths and gaps in `design.json` (USB 0.19/0.10 mm, PCIe 0.23/0.10 mm). All PCIe pairs stay
  on the top layer with no vias. Lengths, summed along the tracks and across the series capacitors:

| Pair | P / N length (mm) | Difference (mm) |
|---|---|---|
| USB TX1 | 8.12 / 8.40 | 0.28 |
| USB RX1 | 16.43 / 16.45 | 0.01 |
| USB RX2 | 14.08 / 14.08 | 0.00 |
| USB TX2 | 17.73 / 17.72 | 0.01 |
| PCIe RX (N / P) | 13.25 / 13.13 | 0.12 |
| PCIe TX (N / P) | 11.55 / 11.57 | 0.02 |
| PCIe clock (N / P) | 11.53 / 11.37 | 0.16 |

- **Power.** VBUS and 3.3 V run in copper areas, not thin tracks, with several vias at each layer change. There are 336 vias
  in total, mostly ground.

## What I checked

| Check | Result |
|---|---|
| `judge/referee.py --tscircuit . --finished` | PASS |
| `judge/same_rules_drc.py --tscircuit .` | 0 violations, 0 unconnected |
| `tsci check`, and its `netlist`, `source`, `pin_specification`, `placement`, `shorts` and `pcb-style` checks | all exit 0; no shorts, no style issues |
| `tsci build` | no errors; warnings remain about unnamed tracks, schematic label overlaps and pin attributes |

`placement` gives one warning: J2 does not face a board edge. J2 is a locked part and faces the SSD, so this is expected.
I also looked at pictures of the copper on the layers.

Two settings to know about:

- tscircuit limits capacitor tracks to 1 mm by default. I raised that limit, because some are longer (up to about 3 mm).
- tscircuit left no gap between copper areas and some track pieces next to vias, which shorted them. The KiCad-based check
  does not show this, because it refills the areas. The `Route` helper adds extra points that avoid it. Keep them, and run
  `tsci check shorts` after any edit.

## What I am unsure of

1. **Heat in U2 at a steady 3 A.** At the 88 % efficiency in `design.json` it and L2 lose about 1.3 W, most of it in a very
   small package. I gave it wide copper and ground vias but did no thermal simulation. Measure it under a long write.
2. **USB TX2 near J1.** On the bottom layer this pair crosses the VBUS area on inner2 for roughly 1.5 mm, instead of running
   over ground. The VBUS current has to get out of the connector there. This is the weakest spot for 10 Gb/s signals.
   It affects one of the two plug directions.
3. **VBUS at the same spot** narrows to about 0.9 mm on inner2 (thin 0.5 oz copper) and carries up to 2.3 A. The narrow part
   is very short, so I expect little heating, but I did not simulate it.
4. **Impedance** is the value calculated in `design.json`, not measured. Order the stated stackup (JLC04161H-7628) with
   impedance control. The length-matching bends and the vias are small disturbances that I did not simulate.
5. **Ground vias for the USB pairs' layer changes** are 1 to 3 mm away in places, because there was no room closer.
6. **Vias in the pad under U1.** There are 16 open 0.2 mm vias, which can draw solder away. Ask for filled and capped vias, or
   accept some loss. A few other vias touch the edge of a pad, with the hole outside the pad.
7. **USB 2.0 D+ and D-** differ by about 4 mm. That is small at 480 Mb/s.
8. **No silkscreen.** The supplied footprints have no reference names or pin 1 marks. Check the orientation of U1 to U6, D1
   and Y1 in the assembler's preview.
