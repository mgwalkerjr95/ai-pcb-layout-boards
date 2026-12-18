# Delta D01  /  USB-C PD hub

**Engineering review only. Hold fabrication.** Connectivity passes KiCad checks. The layout still needs signal-integrity and power validation. The Gerbers document this revision.

## What was checked

| Check | Result |
|---|---|
| KiCad 10.0.8 | ERC and refilled-board DRC both returned zero errors and warnings. Zero unconnected pads and zero schematic parity differences. Custom symbol pins use passive electrical types, so ERC does not check driver conflicts or supply directions. |
| Computer port | J2 VBUS connects only to its four contacts, R40 (900 kΩ to U1 detection) and R41 (49.9 kΩ to U2 detection with R42 to ground). U1 PORT is grounded for UFP. There is no board supply or source switch on this net. Check leakage and backfeed during power sequencing and faults on hardware. |
| Fabrication export | Four copper layers, two masks, two legends, front paste, profile and separate PTH/NPTH files. The profile centerline is 100 × 80 mm. The job file includes the 0.05 mm outline stroke in its bounds. Four Ø3.2 mm NPTH centers sit 4 mm from adjacent edges. |
| Parts | The 242 parts in 63 BOM rows agree with the schematic and position list. H1–H4 are mechanical holes. Verify vendor rotations and pin 1 before assembly. |
| USB routing | All 42 P/N net groups route on the outer layers. Of 35 SuperSpeed groups, 14 have unequal via counts. Maximum planar copper difference is 2.26 mm on SDTX. These totals include branches and exclude barrel lengths. They are not flight-time measurements. |

## Release blockers

- **90 Ω remains a target.** Widths were estimated from local spacing with a first-order coupled microstrip calculation. The nominal project setting is 0.26 mm width and 0.16 mm gap. Actual widths vary from 0.10 to 0.40 mm, with uncoupled sections, ESD branches and reference discontinuities over In2. Rework and field-solve the pairs, match electrical delay through the muxes and capacitors, then check TDR and 5 Gb/s eyes in both plug orientations. See Checks/pairs.csv and widths.csv.
- **Simultaneous load is unproven.** The adapter provides 144 W. Two 45 W outputs plus two 7.5 W outputs need 105 W. At an assumed 90% efficiency this draws 116.7 W before housekeeping. The shared 5.07 V, 5 A stage has 2 A left after both CDPs for all other loads including VCONN. Validate DC drop, current density at narrow escapes, hot loops, loop compensation, MLCC bias derating, input hot-plug, OVP, OCP and temperatures with all four ports loaded. Check regulator sequencing, hub straps, reader rails and all imported land patterns against ordering codes.
- **USB-A attachment is inferred from current.** U26/U30 sense 30 mΩ shunts. Low-draw, self-powered or suspended devices can be missed. A reliable connection indication needs explicit port status or insertion sensing.
- **Fabrication and stock.** Use the [JLC04161H-7628 stack](https://jlcpcb.com/impedance), 1.6 mm nominal, ENIG, 1 oz outer and 0.5 oz inner copper. In1 is ground. In2 carries split supplies, ground and some signals. Specify resin-filled, copper-capped vias in pads. Minimum drawn trace/clearance is 0.10/0.10 mm and vias are 0.45/0.20 mm. Confirm [JLCPCB DFM](https://jlcpcb.com/capabilities/Capabilities?type=1) and impedance with the factory. No factory acceptance or prototype test has been performed.
- Catalog snapshots showed no stock for [USB5744](https://jlcpcb.com/partdetail/C626713), [HD3SS3212](https://jlcpcb.com/partdetail/C129320) and [TCPP02](https://jlcpcb.com/partdetail/C3662929). HD3SS3220 availability was ambiguous. BOM.csv marks the 20 pieces without confirmed catalog matches and every line requiring a fresh stock check. Catalog candidates require rating and package review.

## Hardware handoff

Open Delta.kicad_pro with both library tables and Delta.pretty beside it. Delta.pdf is the schematic. Layout.pdf starts with assembly and legend views. Positions.csv uses the KiCad origin at top left and negative Y below it. The fab folder contains plot data.

U2 ports 1–4 feed the GL3224, U3, J3 and J4 respectively. U3 ports 1 and 2 feed J5 and J6 with the [USB5744](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB5744-Data-Sheet-DS00001855.pdf) battery charging strap set for both. Verify CDP behavior and configure unused ports at bring-up. The [GL3224](https://datasheet.lcsc.com/lcsc/1808301211_Genesys-Logic-GL3224-OIY04_C157357.pdf) uses the QFN32 pin table.

Firmware is excluded. Each PD source requires 5/9/15 V at 3 A and 20 V at 2.25 A. U5 must coordinate UCPD, [TPS55289](https://www.ti.com/lit/ds/symlink/tps55289.pdf) at 0x75/0x74 and [TCPP02](https://www.st.com/resource/en/datasheet/tcpp02-m18.pdf) at 0x34/0x35 for source switching, protection, VCONN and discharge. SEL high selects lane 1 and low selects lane 2. Read U1 at 0x47. D8 indicates 3.3 V. D1–D5 indicate host, A1, A2, C1 and C2. D6/D7 indicate contracts and D9 indicates fault. All except D8 depend on firmware. J8 provides SWD.
