# Quay A hardware notes

The [one-page report](Report.pdf) summarizes the checks. The project opens in [KiCad 10](Quay/Quay.kicad_pro). The [schematic PDF](Quay/Quay.pdf) has a system index and ten circuit sheets. Global labels connect the sheets. The symbol and footprint tables point to the supplied project libraries.

## Interface map

| Connector | Data path | Power and indication |
|---|---|---|
| J1 | DC input on the rear long edge | Regulated 24 V, 6 A, center positive. White D58 follows 3.3 V. Red D59 is the fault indicator. |
| J2 | Computer ↔ U3 ↔ U1 upstream | Data only. D60 indicates Type-C attach. |
| J3, J4 | U1 physical ports 2, 3 | 5 V at 1.5 A each through U7. D61 and D62 indicate a USB device. |
| J5 | U2 port 3 ↔ U8 | U13 with U15. D63 indicates attach and D64 an explicit PD contract. |
| J6 | U2 port 4 ↔ U9 | U14 with U16. D65 indicates attach and D66 an explicit PD contract. |
| J7 | U1 port 1 ↔ U5 ↔ full-size SD | U6 switches GL5. The reader controls card power, detect and write protection. |
| J8 | 2.54 mm SWD header, square pad first | 1 VTref 3.3 V, 2 SWDIO, 3 GND, 4 SWCLK, 5 nRST. Use VTref for sensing. |

U1 port 4 feeds U2 upstream. U2 ports 1 and 2 have 4.7 kΩ disable straps on both USB 2.0 pins. All seven USB links carry SuperSpeed and USB 2.0. They share one upstream 5 Gb/s link. The SD card bus itself has a lower rate. See the [USB5744 data sheet](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB5744-Data-Sheet-DS00001855.pdf) and [GL3224 QFN32 pin table](https://datasheet.lcsc.com/lcsc/1808301211_Genesys-Logic-GL3224-OIY04_C157357.pdf#page=14).

### Host isolation

U3 PORT is hard strapped to GND for UFP operation. J2 VBUS is the separate PCVB net. It terminates at D1, C31, the 10 kΩ bleed R67, U4's high-impedance input and the R16 + R66 detector path of 899 kΩ to U3. U4 drives U1 VBUS_DET from the local 3.3 V domain. There is no load switch, power converter, pull-up to a local supply or connection to downstream VBUS on PCVB. The board and computer share ground. The [HD3SS3220](https://www.ti.com/lit/ds/symlink/hd3ss3220.pdf) handles orientation. The [SN74LVC1G17-Q1](https://www.ti.com/product/SN74LVC1G17-Q1/part-details/SN74LVC1G17QDBVRQ1) has a 5.5 V tolerant input and partial-power-down protection.

The netlist check establishes topology. It cannot establish zero leakage, powered-off behavior or fault behavior. Verify absence of sourcing into an unpowered host substitute, then repeat with VBUS driven, DC input removed, hot-plug and power-down. Measure reverse current with an isolated instrument before using an actual computer.

## Power and protection

Use the [Kycon KLDHCX-8-0202-B drawing](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/4572/KLDHCX-8-0202-x.pdf) to match the 2.5 mm center pin and plug geometry. Use a mating plug and lead rated for at least 6 A. The jack is rated 8 A at 24 V. F1 is an 8 A series fuse for fault protection. Q1 blocks reverse polarity, D54 limits gate stress and D55 suppresses input transients. Use a regulated, current-limited adapter. The TVS alone cannot guarantee that every hot-plug transient stays within the converter limits. Check the input overshoot and inrush with the actual cable and adapter.

| Simultaneous load assumption | Power at the input |
|---|---:|
| Two 45 W outputs plus 2.5 W in downstream power paths, 90% conversion efficiency | 102.8 W |
| 5.08 V at 4.0 A, 87% efficiency | 23.4 W |
| 1.2 V and 3.3 V rails, 4.6 W combined at 82% efficiency | 5.6 W |
| Allowance for jack, fuse, Q1 and input copper | 2.5 W |
| **Estimated total** | **134.3 W / 5.60 A at 24 V** |

The input rating is 144 W. The difference of about 10 W is a budget margin under these assumptions. Simultaneous operation at temperature requires a prototype test. The 4 A load case includes 3 A for the CDPs, 0.5 A for the reader, 0.42 A for two VCONN loads and 0.08 A for upstream logic. No sharing between the two PD output ratings is assumed.

- U10, the [LMR51450](https://www.ti.com/lit/ds/symlink/lmr51450.pdf), uses the open RT default of 500 kHz and a 0.1% divider targeting 5.078 V. U7 is the dual [TPS2561A](https://www.ti.com/lit/ds/symlink/tps2561a.pdf). R19 sets a typical 1.81 A trip per channel, with a stated minimum of 1.617 A. A1_CTL and A2_CTL combine switch enable with open-drain fault feedback. U11 and U12 use [AP63200 and AP63203](https://www.diodes.com/assets/Datasheets/AP63200-AP63201-AP63203-AP63205.pdf) regulators for 1.2 V and delayed 3.3 V.
- U13 and U14 are independently addressed [TPS55289 converters](https://www.ti.com/lit/ds/symlink/tps55289.pdf). Each has a 4.7 µH inductor, 10 mΩ current-limit shunt, internal feedback, local decoupling and compensation. The nominal switching rate is 400 kHz. Check loop response and effective MLCC capacitance under bias against the [TI evaluation design](https://www.ti.com/lit/ug/slvucf2/slvucf2.pdf).
- Each [TCPP02-M18](https://www.st.com/resource/en/datasheet/tcpp02-m18.pdf) controls common-source back-to-back NMOS devices, protected CC lines, VCONN, discharge and overcurrent cutoff. The second shunt is 9 mΩ. Its ideal 35–45 mV OCP window corresponds to 3.89–5.00 A before tolerance and copper drop. Use the converter's programmed limit for the contract. The TCPP threshold is backup protection. A gated 1 kΩ, 1 W discharge path supplements internal discharge. Each 100 kΩ / 15 kΩ ADC divider produces 2.61 V at 20 V. Verify inrush and shutoff timing against [ST's reference circuit](https://www.st.com/resource/en/data_brief/x-nucleo-src1m1.pdf#page=2).
- D1, the Type-A and PD VBUS TVS parts, and the individual low-capacitance data-line protectors are included. ESD, EMI, short-circuit behavior and thermal limits remain untested.

## Firmware interface

Firmware is outside the deliverables. The board requires programmed control to release the hubs, advertise supplies and drive indicators. Use the [STM32G0B1CBT6 pin table](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) and the full [pin map](checks/Pin-map.csv). Use internal clocks because PF0 and PF1 are allocated as GPIO.

1. Hold PC13 HUB_RSTn low until both hub rails and clocks settle. Confirm the 1.2 V rail precedes or tracks 3.3 V at cold start. Keep converter enables, source gates and bleeds off during initialization. Disable the UCPD dead-battery pull-downs and use source-only policy.
2. U1 has 10 kΩ SMBus straps on PB10/PB11. U2 uses hardware straps. Follow [Microchip AN1903](https://ww1.microchip.com/downloads/en/AppNotes/AN1903-Config-Options-for-USB5734-USB5744-USB5742.pdf). Configure U1 before attach. Enable BC_CFG bit 0 on physical ports 2 and 3 at 413Dh and 413Eh and clear it at 413Ch and 413Fh. Mark the reader and cascade ports non-removable in both hub descriptors, preserving the internal port and reserved bits. Set 411Dh bit 3 for runtime SMBus access and issue AA56h for attach. Verify CDP mode with data active.
3. PB6/PB7 carry I²C1. The 7-bit addresses are 47h for U3, 74h/75h for U13/U14 and 34h/35h for U15/U16. Monitor PC14 for the PC port interrupt. Use UCPD1 on PA8/PB15 and UCPD2 on PD0/PD2. C1_REQ and C2_REQ convey the secondary hub's port requests. Apply the [HD3SS3212](https://www.ti.com/lit/ds/symlink/hd3ss3212.pdf) selection high for CC1 and low for CC2. Supply VCONN on the unused CC contact when required.
4. Establish a valid attach and safe 5 V before switching VBUS to the device. Offer **5 V / 3 A, 9 V / 3 A, 15 V / 3 A and 20 V / 2.25 A** independently. Program current limiting and hiccup protection, calibrate voltage-drop compensation and verify voltage at the port before reporting supply ready. Never raise voltage without a negotiated change. On detach or fault isolate the source, discharge and verify safe VBUS before re-enabling.
5. D58 is wired directly. Drive the other eight LEDs active low. Read attach from U3 for J2 and UCPD for J5/J6. Drive the blue indicators only while an explicit contract is valid. For J3/J4 combine U1 USB 2.0 link state at 3100h with the SuperSpeed states at 69C0h and 6DC0h. Preserve presence during suspend, debounce transitions and clear on disconnect. Do not infer presence from port power. A charge-only load with no USB attachment has no separate Type-A plug sensor. Latch and report port and regulator faults on D59.

## Acceptance tests

Start on a current-limited supply without downstream devices. Verify input polarity, rail order, reset, ripple and the host isolation test. Program via J8 and verify clock startup, USB enumeration, suspend, resume and SD read/write including card removal. Exercise both orientations at all Type-C sockets, high-speed and SuperSpeed traffic on every path, CDP detection, VCONN, PD transitions, detach, discharge, short and fault recovery. Check 5 Gb/s eyes and a 90 Ω coupon. Test both 45 W channels at 15 V and 20 V with both Type-A loads at 1.5 A, then repeat at the other PDOs with data traffic. Measure port voltage, adapter current, converter stability and temperatures of the jack, fuse, MOSFETs, inductors, switches and regulators after thermal soak in the intended enclosure.

## Calculation scope and evidence

[ERC](checks/erc.txt), [DRC](checks/drc.txt) and [parity](checks/parity.txt) were run with KiCad 10.0.8. The rule reports include their ignored categories. Some custom pins are modeled as passive, so ERC has limited coverage of supply sequencing and electrical pin behavior. [Verification](checks/Verification.txt) records the additional netlist and output checks. [Fabrication notes](Fabrication.md) list measured geometry and order requirements.

**Signal integrity.** [Sections](checks/SuperSpeed.csv) split at AC capacitors and orientation switches. [Paths](checks/Paths.csv) combine the sections and account for intentional pair polarity swaps. USB SuperSpeed training handles polarity inversion. Each transmitter on the board has two 100 nF series capacitors. The lengths sum centerline segments and omit vertical barrels and package, switch and connector delays. Via counts match within every pair. The ground check projects each trace centerline onto the largest connected GND fill on its adjacent layer, excluding the conductor's own launch clearances. It does not measure return current, fringe fields, crosstalk or skew due to dielectric weave.

[Impedance calculation](checks/Impedance.py) and [results](checks/Impedance.txt) use a 2.5 µm mesh, 35 µm outer copper, 210 µm spacing to the plane (210.4 µm nominal), assumed 7628 Dk 4.6 and mask Dk 3.8 with 10 µm above traces. The [JLC material table](https://cart.jlcpcb.com/client/template/placeOrder/impedance.html) supplies the nominal prepreg value. A uniform section gives 89.68 Ω. The model omits copper trapezoid, plating variation and discontinuities at pads, vias, turns, skew tuning and short 0.20 mm escapes. Only fabrication and measurement can establish achieved impedance.

**Copper loss.** [DC estimates](checks/Copper-loss.csv) use independent resistive grids of tracks, lands and filled zones at 0.05 mm pitch. The model uses 20 °C copper resistivity of 1.724 × 10⁻⁸ Ω·m, 35 / 15.2 µm outer / inner copper and assumed 20 µm via barrels. Current enters at component pad centers. Plane spreading and vias are included, while contact, solder, ground return and device resistances are excluded. The fixed-rail cases put 4 A on V5, 1.376 A on V1V2 and a conservative distributed 0.8 A on V3V3. The input case distributes 5.6 A. The PD and Type-A paths use 3 A and 1.5 A per output. Switch-node estimates use DC test currents. These scenarios test individual paths and are separate from the input budget.

At 3 A, the sum of copper drops from the converter output pad to J5 is about 91 mV and to J6 about 82 mV. The two shunts add 57 mV per path plus the separate drop across both source FETs. Characterize at temperature and set the converter reference and current-dependent compensation to maintain the specified voltage at the connector under load. At 1.5 A, J3/J4 estimate another 43–44 mV each after U7, excluding the switch itself. Verify voltage and current at all four receptacles simultaneously.
