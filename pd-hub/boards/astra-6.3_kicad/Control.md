# Strait A0  ·  Hardware control notes

Firmware is required before normal operation. See the [schematic](Schematic.pdf) and [netlist](checks/Nets.xml) for pin assignments. J2 from pin 1 carries VTref 3.3 V, SWDIO, ground, SWCLK and NRST. Power the board separately during programming.

## Data path

| Interface | USB path | Indicator |
|---|---|---|
| J3 computer | U5 fixed UFP and orientation switch to U6 upstream | D17 green, HOST_OK with valid attachment |
| J4 full-size SD | U6 port 1 through U8 [GL3224-OIY04](https://datasheet.lcsc.com/lcsc/1808301211_Genesys-Logic-GL3224-OIY04_C157357.pdf#page=14), supply switched by U9 | None |
| J5 C1 | U6 port 2 through U10 | D28 green attach, D29 blue explicit PD contract |
| J6 C2 | U6 port 3 through U13 | D41 green attach, D42 blue explicit PD contract |
| U7 cascade | U6 port 4 to U7 upstream, XEN drives VBUS_DET | None |
| J7 and J8 | U7 ports 1 and 2, U16 and U18 load switches | D50 and D58 green attach |
| Global | D2 powered from V33, D3 driven by U4 | Green power, red fault |

U4 drives the eight logic LEDs active high. Set the power stage controls low during startup. Release H1RST and H2RST after both rails and clocks stabilize. SD_EN, CTL1 and CTL2 are hub control lines. Avoid push-pull contention with U6. Observe or signal faults as appropriate for the [USB5744](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB5744-Data-Sheet-DS00001855.pdf) combined port-control interface. Both hubs start with removable-port straps. Use OTP configuration if internal port descriptors need correction.

U7 has a 10 kΩ CFG_BC_EN pulldown to enable charging on ports 1 and 2. Ports 3 and 4 are disabled. Configure CDP operation when the data uplink is active. PB10 and PB11 provide U7 SMBus. Per [Microchip AN1903, pages 1–4 and 37](https://ww1.microchip.com/downloads/en/AppNotes/AN1903-Config-Options-for-USB5734-USB5744-USB5742.pdf), address 0x2D requires the attach command after configuration. Use 0xAA56 with BYPASS_UDC_SUSPEND set for runtime access. Verify port status access for the actual hub revision. U17 and U19 also monitor 10 mΩ shunts at about 1 V/A. Current alone can miss suspended or self-powered devices. Reliable per-port USB-A link indication remains to be proven.

The SuperSpeed nets include intentional polarity reversals at muxes and on the cascade. Account for receiver polarity detection in link testing. D+ and D− stay straight through. Test both plug orientations on all three Type-C ports.

## Source policy

| Function | C1 | C2 |
|---|---|---|
| [STM32G0B1CBT6](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) UCPD CC1 / CC2 | PA8 / PB15 | PD0 / PD2 |
| TPS55289 at 7-bit I²C address | U12 at 0x74 | U15 at 0x75 |
| TCPP02-M18 at 7-bit I²C address | U11 at 0x34 | U14 at 0x35 |
| Common-source blocking switches | Q1 and Q2 | Q3 and Q4 |
| Orientation switch | U10 | U13 |

Use PB6 and PB7 for the PD control bus. Implement independent source-only policies. Advertise fixed PDOs of **5 V, 9 V and 15 V at 3 A, plus 20 V at 2.25 A** on both ports. Disable dead-battery behavior for the source interfaces. Check permission from the hub, monitor CC, and route the [HD3SS3212](https://www.ti.com/lit/ds/symlink/hd3ss3212.pdf) with SEL high for CC1 and low for CC2. The switches have active-low OE tied low.

Start at safe 5 V after valid attachment. Set converter limits and verify VBUS before enabling the source path. Change voltage only under the PD state machine. Monitor VMON, IMON and IRQ. Drive each blue LED from explicit contract state. Use controlled gate opening and VBUS and VCONN discharge on detach or faults. Verify safe voltage before reconnecting. The [TCPP02-M18, table 8](https://www.st.com/resource/en/datasheet/tcpp02-m18.pdf) limits operating VCONN current to **40 mA**. Higher-power active cables are outside this implementation.
