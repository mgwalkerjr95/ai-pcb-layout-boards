# Orbit A0  |  USB-C PD hub

**Engineering prototype. Hold fabrication pending the USB-C fit and impedance reviews below.** Open `Orbit.kicad_pro` in KiCad 10. The schematic has nine sheets. `Locator.html` is a searchable assembly and trace map. It omits planes. Firmware is outside this release.

## Design and checks

| Check | Result |
|---|---|
| KiCad 10.0.8 | Zero ERC or DRC errors or warnings, zero unrouted items, zero schematic parity issues. Custom symbols use passive pins, so ERC does not validate driver compatibility. |
| Connectivity | 230 connected nets matched the exported netlist. Checked both USB-C orientations, TX coupling, seven USB 3 and USB 2 paths, CDP straps and SD pin mapping. All ports share the 5 Gb/s upstream link. |
| Computer VBUS | J400 is fixed UFP. VBUS ends at a capacitor, ESD clamp and two high-impedance sense paths. No local source is connected. Reverse current has not been measured. |
| Mechanics | Gerber outline centreline 100 × 80 mm. Four 3.2 mm M3 holes, 4 mm from adjacent edges. Allow 5.7 mm plus clearance under the USB-A ports. |
| Manufacturing | Four copper layers, 11 Gerbers, separate metric PTH and NPTH files. Minimum trace and clearance 0.10 mm. Measured minimum hole gaps were 0.45 mm pad to pad, 0.366 mm via to via and 0.507 mm via to pad. |

Each PD output targets 5, 9 or 15 V at 3 A and 20 V at 2.25 A. Two 45 W outputs plus two 5 V, 1.5 A CDPs total **105 W**. At an assumed 90% conversion efficiency, the [power budget](Notes/rails.md) estimates 130 W input, or 5.41 A at 24 V. The 5 V rail allowance is 4.54 A of 5 A. A 60 °C copper model estimated 27 and 48 mV to the two USB-A switch inputs. The low-side voltage margin at A2 can fall to 53 mV before return and connector losses. Validate current limits, voltage drop and temperatures at simultaneous full load.

## Fabrication and qualification

- Use [JLC04161H-7628](https://jlcpcb.com/impedance), 1.6 mm, ENIG, 1 oz outer and 0.5 oz inner copper. L2 is ground. L3 carries power, ground and short CC escapes. Use epoxy-filled, copper-capped vias on the 0.20 and 0.30 mm via drills. Leave component holes open.
- **J400, J500 and J510 require fit qualification.** The [Würth drawing](https://www.mouser.com/datasheet/2/445/632723300011-3088165.pdf) calls for 0.40 mm holes. A0 uses 0.35 mm on 0.80 mm pitch to meet [JLCPCB drill spacing](https://jlcpcb.com/capabilities/pcb-capabilities). Nominal tails fit, but tolerance is unproven. Confirm finished-hole tolerance and the 1.41 mm additional overhang on a sample.
- Specify 90 Ω differential control for all SuperSpeed routes. An idealized 2D calculation gives about 90 Ω at 0.25/0.15 mm width/gap and 91 Ω at 0.26/0.164 mm. Width and spacing vary at breakouts and obstacles. About 86% of SS trace length is at least 0.25 mm wide. Maximum routed P/N length difference is 0.497 mm. Require fabricator review and verify discontinuities, return paths and eyes. These figures do not establish USB compliance.
- Resolve the [TCPP02 GATE rating](Notes/pd.md) with ST before 20 V testing. Verify no upstream backfeed powered and unpowered, startup, discharge, VCONN, short circuits, PD transitions, CDP and SD operation. No boards were built or tested.

## Assembly and firmware dependencies

JLCPCB listed **290 of 293 placements** in stock on 21 December 2026. Source J300, Kyocera 145638009211859+ (C5872100), and U601/U701, ST TCPP02-M18 (C3662929), separately. `BOM.csv` includes links and the inventory snapshot. Recheck quantities and assembly rotations before ordering.

The MCU must configure PD, select orientation, issue the second hub's SMBus attach command, and drive eight LEDs. Power indication is hardware driven. Host detection uses VBUS, and Type-A indication uses USB link status. See [control](Notes/mcu.md), [USB](Notes/usb.md) and [hub](Notes/hubs.md) notes.
