# Strait A0  ·  USB-C PD hub
**Engineering review  /  17 December 2026  /  KiCad 10.0.8**

The design is routed. Fabrication files are for prototype review. No board has been built or tested. Firmware is outside this delivery. Open [Strait.kicad_pro](Strait.kicad_pro) with the accompanying sheets and local libraries in place.

## Checks completed

| Check | Result |
|---|---|
| [ERC](checks/ERC.rpt) and [DRC](checks/DRC.rpt) | 0 reported violations, 0 unconnected pads, 0 schematic parity errors after zone refill, save and reload. Reports list inactive checks. |
| [Connectivity](checks/Connections.txt) | Checked pin lists for 7 USB links, both orientations on 3 USB-C connectors, 24 TX coupling capacitors, two UCPD channels and separate VBUS nets. |
| [Fabrication export](checks/Audit.txt) | Closed 100 × 80 mm outline. Four Ø3.2 mm mounting holes 4 mm from both adjacent edges. Checked 11 Gerbers against the job file and both metric drill files. [Drill counts](checks/Drills.rpt) include 866 plated and 11 nonplated holes. |
| [Routing](checks/Pairs.csv) | 38 SuperSpeed sections on the outer layers with equal P/N via counts. Largest planar length difference 0.561 mm on HR1. Lengths stop at components and exclude via barrels and package delay. USB 2.0 totals include Type-C contact branches. |
| [BOM](BOM.csv) | 301 populated references, 58 catalog numbers. Matched references to the PCB. [Placement](Placement.pdf) shows both sides. |

**Computer port.** J3 has fixed UFP mode through U5 PORT tied low per the [HD3SS3220 data sheet](https://www.ti.com/lit/ds/symlink/hd3ss3220.pdf). VBUS_PC connects only to the four J3 power pads, D16 protection, a 900 kΩ detection chain and the 49.9 kΩ / 100 kΩ divider. No supply switch or rail feeds J3. Keep PA6 high impedance with pulls disabled. Test reverse current, including leakage through sensing circuitry, with either side off, during reset, hot plug and output faults before connecting a computer.

**Power.** Use a regulated center-positive 24 V, 6 A source and matching rated plug. The external load is 2 × 45 W + 2 × 7.5 W = **105 W**. At assumed efficiencies of 90% for both [TPS55289](https://www.ti.com/lit/ds/symlink/tps55289.pdf) stages and 88% for the [LMR51450](https://www.ti.com/lit/ds/symlink/lmr51450.pdf), 90 / 0.90 + 25 / 0.88 = **128.4 W or 5.35 A**. This budgets the full 5 A rail, leaving 2 A for internal loads after USB-A. The 15.6 W input margin must also cover distribution losses and tolerances. V12 denotes 1.2 V, V33 denotes 3.3 V.

**90 Ω target.** For [JLC04161H-7628](https://jlcpcb.com/impedance), the [2D model](checks/impedance_model.py) estimates **89.7 Ω differential** at 0.245 mm width, 0.155 mm gap, 35 µm copper, 0.2104 mm dielectric and Dk 4.4 with mask. 99.37% of SuperSpeed track length uses this width. Coupling varies at escapes and tuning bends. HR1 and both C-port R1 sections have local necks. [Centerline checks](checks/PlaneCoverage.csv) show L1 referenced to L2 ground and L4 to one L3 rail per section, with local voids near vias. Bottom traces account for 27.9% of length. Review return currents at reference changes. Obtain fab impedance confirmation and coupon TDR. Check eyes and error rates through both orientations under full load. These estimates exclude etch profile, connectors, muxes and via discontinuities.

## Fabrication and sourcing

Use 1.6 mm, four layers, ENIG, 1 oz outer and 0.5 oz nominal inner copper. Order **epoxy-filled, copper-capped vias in pad (POFV)** for the 841 Ø0.15 mm holes with Ø0.35 mm lands. Check against [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) and request CAM review of 0.10 mm traces and spaces, 0.30 mm copper-to-edge clearance, slots, mask dams and paste windows. Recheck land patterns, mating depth, polarity and assembly rotation against vendor drawings. Footprints encode rotation in their pad geometry. Raw KiCad placement angles need conversion for assembly.

The [JLCPCB parts library](https://jlcpcb.com/parts) snapshot showed zero stock for **U11 and U14, TCPP02-M18, C3662929**. Procure two separately or pre-order. L4 and L5, XAL7070-472MEC, C3911513, had 17 in stock. Recheck availability before ordering. No parts were reserved.

## Before release

1. Start with current limiting. Check input surge and inrush at F1 and D1. The SMF24A alone does not establish safe peak voltage at the converters. Validate rail sequencing, compensation, effective capacitance at DC bias, shunt accuracy, short protection, discharge and connector voltage drop. Thermal-soak both 15 V / 3 A and 20 V / 2.25 A cases with both CDPs at 1.5 A, SD active and data flowing.
2. Implement and verify the [control requirements](Control.md). Confirm attach, detach, dead-battery and fault behavior with a PD analyzer. Check CDP signatures, suspend, wake, simultaneous enumeration, SD read/write and all nine LEDs. The USB-A indicators need verification with self-powered and low-current devices.
3. Verify EMI, ESD and USB compliance on hardware. The ports support a shared upstream bandwidth target of 5 Gb/s plus USB 2.0. Independent 5 Gb/s throughput on all ports simultaneously is unavailable through a single uplink.
