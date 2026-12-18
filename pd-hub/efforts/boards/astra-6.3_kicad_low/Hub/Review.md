# USB-C hub • revision A

**Engineering draft. Hold fabrication and power-up.** The routed design passes KiCad connectivity checks. It still needs signal-integrity, power and protection verification before release.

## Checks performed

- KiCad 10.0.8 reported zero ERC and DRC violations, zero unrouted items and zero schematic parity issues. See ERC.txt and DRC.txt. The embedded symbols use passive pins, so ERC cannot check driver conflicts or missing power sources.
- Board-stats.txt and Drill-report.txt confirm 100 × 80 mm, four copper layers, four 3.2 mm mounting holes, 0.10 mm minimum track and clearance, and 0.20 mm minimum drill. The board uses 0.40 mm vias with filled and copper-capped via-in-pad. Specify POFV and confirm DFM with JLCPCB. The Gerber set includes paste, mask, silk, profile and all copper layers. PTH and NPTH drills are separate. File termination and job JSON were checked.
- The [JLC04161H-7628 stack](https://jlcpcb.com/features/4-layer-pcb) uses 35 / 15.2 / 15.2 / 35 µm copper, 0.2104 mm prepregs and a 1.065 mm core. L2 is ground and L3 is fused 24 V. The [fabricator’s POFV process](https://jlcpcb.com/news/free-via-in-pad-6-20-layer-pcbs-pofv) is important for the fine-pitch lands.

## Interfaces and power

J1 assumes a center-positive PJ-063AH. J2 uses U1 in UFP mode. HOST VBUS connects only to a detector resistor and a sensing divider. No local supply or output switch drives HOST. Test reverse current with either supply absent, during hot plug, reset and faults before connecting a computer.

U3 ports 1–4 feed the reader, U4, J3 and J4. U4 ports 1–2 feed J6 and J7 with the [USB5744](https://ww1.microchip.com/downloads/en/DeviceDoc/00001855E.pdf) BC strap pulled down through 10 kΩ. All data shares one 5 Gb/s uplink.

Each [TPS55289](https://www.ti.com/lit/ds/symlink/tps55289.pdf) and [TCPP02](https://www.st.com/resource/en/datasheet/tcpp02-m18.pdf) pair requires firmware for attach, VCONN, switch control, discharge and negotiation. Target fixed PDOs are 5, 9 and 15 V at 3 A and 20 V at 2.25 A. The outputs total 105 W. At an assumed 90% conversion efficiency they draw 4.86 A at 24 V before internal loads. This arithmetic does not verify simultaneous output. Check switch-node layout, current bottlenecks, converter compensation, rail sequencing, thermal rise, DC plug transients, short circuits, CC faults, VBUS discharge and connector voltage under load. The input assumes correct polarity. The TVS alone cannot guarantee the converter absolute maximum during a surge.

D4–D12 indicate power, fault, host, A1, A2, C1 attach, C1 contract, C2 attach and C2 contract. USB-A attach uses current sensing and can miss low-current or self-powered devices. Host indication uses VBUS presence. Confirm CDP behavior and all indications on hardware. Firmware is excluded.

## Signal integrity and sourcing

**90 Ω is unverified.** A simplified 2D odd-mode calculation estimated 90 Ω near 0.23 mm width and 0.17 mm gap with nominal FR4. Routes vary from 0.10 to 0.39 mm with uncoupled sections, ESD branches and reference-plane changes. Rework escapes and return paths, obtain a fabricator field solution and verify TDR and eyes in both orientations. Link-review.csv sums each conductor across series capacitors and adds 1.6 mm per via. It includes branches, so the largest estimated mismatch of 0.737 mm is a screening metric, not measured delay. Pair-review.csv separates copper totals by net.

BOM.csv flags unconfirmed sourcing and lists catalog candidates. Live JLC inventory was unavailable. Check the [hub grade alternate](https://jlcpcb.com/partdetail/MicrochipTech-USB5744_I2G/C633621), [PD converter](https://jlcpcb.com/partdetail/TPS55289RYQR/C5942077) and [MCU](https://jlcpcb.com/partdetail/STMicroelectronics-STM32G0B1CBT6/C2847904). Qualify exact order codes, capacitor derating, magnetics, shunts, connector fit, custom land patterns, paste apertures and placement rotations. Preview.png omits components without 3D models.
