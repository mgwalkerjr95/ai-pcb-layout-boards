# NVMe 2280 adapter  /  A0 review

**Engineering prototype. Hold fabrication pending signal-integrity, power and assembly review.** The board is fully autorouted. USB 10 Gb/s, PCIe Gen3 x2 and continuous 3 A are design targets. No hardware, eye-diagram, thermal or load testing has been performed.

## What passed

- tscircuit 0.0.3366 built the 110 × 28 mm, 1.6 mm, four-layer board with its local built-in autorouter. High-speed nets went first, then all remaining nets. No hand-routed copper traces. Source, netlist, schematic placement, PCB placement and routing passed. The 45 placements match the BOM.
- All 50 nets have a continuous path in a separate geometric check of the exported Circuit JSON. The board has 166 trace records and 98 through vias. Gerber-derived shorts checks at default resolution and 80 pixels/mm found no shorts. The trace-style check passed.
- Checked the [JMS583 pin table](https://snapeda.s3.amazonaws.com/datasheets/2115-PDS-17001_JMS583_Datasheet_%28Rev._2.1%29_20190716.pdf), both Type-C mappings, CC resistors, lane assignments, clock, reset and 100 nF USB / 220 nF PCIe transmit capacitors. The [Socket 3 platform pinout](https://myriad.splitkb.com/assets/pdf/m2_spec.pdf) puts host TX on 47/49 and 35/37. The SSD mounting hole is 80 mm from the seating plane.
- The fabrication archive has four copper layers, two masks, two legends, two paste layers, an outline and two Excellon files. Checked outline size, four plated slots and five nonplated holes. Via drills are 0.20 mm in 0.42 mm pads. Closest drill edges are 0.200 mm apart. Independent copper spacing was 0.110 mm minimum. Obtain a factory DFM check against [JLCPCB capabilities](https://jlcpcb.com/capabilities/Capabilities).

## Electrical limits

| Pair family | Worst planar P/N mismatch | Via transitions per conductor |
|---|---:|---|
| USB SuperSpeed | 2.289 mm on RX1 | TX1 and RX2 use zero, TX2 and RX1 use two |
| PCIe data | 0.258 mm on RX1 | Zero |
| PCIe REFCLK | 0.058 mm | Zero |

[Pair measurements](pairs.csv) sum both sides of each coupling capacitor. They exclude package, capacitor and via delays. The router varied spacing and width and ran some signals through the reference pours. A [projection check](checks/reference.txt) showed continuous ground fill under the PCIe data and clock centerlines and gaps under USB traces. Check 90 Ω USB and 85 Ω PCIe data targets, return paths, skew and both plug orientations before release. The routing checks do not establish controlled impedance.

Select [JLC04161H-7628](https://jlcpcb.com/features/4-layer-pcb) at order time. Gerber files do not specify dielectric construction. L1 carries components and signals, L2 ground and signals, L3 split VBUS / 3.3 V and signals, L4 components, signals and local power pours. The nominal stack in mm is 0.035 Cu / 0.2104 prepreg / 0.0152 Cu / 1.065 core / 0.0152 Cu / 0.2104 prepreg / 0.035 Cu.

The [TPS563201](https://www.ti.com/lit/ds/symlink/tps563201.pdf) divider gives 0.768 × (1 + 33.2/10) = 3.318 V nominal. The **3 A total** includes bridge I/O, flash and SSD. The JMS583 uses its own 1 V converter. At 90% assumed efficiency the 3.3 V rail alone needs about 2.2 A from 5 V at full load. Require a source advertising 5 V / 3 A. The design has no independent current enforcement, inrush limiter or external ESD protection. Verify plug-in current, low-current host behavior, 3 A drop and heating, transient response and effective capacitance with the selected SSD. Some supply branches narrow to 0.131 mm despite the pours.

## Before assembly

Confirm the [USB connector](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/c12401610_c.pdf) and [M-key socket](https://www.te.com/en/product-1-2199230-6.html) land patterns, peg fit and spacer height. Review QFN stencil windowing, solder mask, legend and component rotations. The USB locating holes use the circular 0.65 and 0.95 mm option. Obtain compatible JMS583 firmware for U3 separately. Verify flash support, boot straps, rail sequencing, oscillator load and reset timing on the bench.

The CLI flagged the passive crystal's lack of a power input, generic symbols for connectors and crystal, and the large sheet size. No mechanical fit or 3D model validation was performed. A separate route-cache export failed, but the routed board and both autorouter stage outputs were saved. The schematic PDF is a pin-by-pin rendering of the same tscircuit netlist. The editable TSX and original SVG are included.
