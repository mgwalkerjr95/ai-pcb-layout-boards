# Circuit review: the tscircuit board (USB-C PD hub)

> An AI review (Claude), written on 2026-12-17 from the files in `../boards/astra-6.3_tscircuit/` to the brief in `REVIEW_BRIEF.md`. No person has checked it line by line.
> Datasheets it names as `ref/...` were downloaded copies and are not in this repository.

## Verdict

**No. Built exactly from the delivered files, this board would not meet the request. Confidence: about 85 %.**

- The schematic is mostly right. Nearly every chip pin, strap and part value I checked matches the maker's datasheet. I found two schematic mistakes, and both leave the main function working.
- The copper is the problem. The 1.2 V supply for both hub chips runs through 0.11 mm traces and drops below the hub chip's minimum once several 5 Gb/s links run together. That is the one FATAL item.
- Grounding is very weak: 7 ground vias on the whole board, none at the power converters or under U1.
- I expect a built board to power up, run USB 2.0, negotiate PD, and possibly run one 5 Gb/s device. I do not expect "all outputs at full power at once" or "5 Gb/s on every port".
- The designer says the same in `README.md` and `Checks.pdf`: "Do not fabricate or energize", with the 90 Ω routing and full-load operation listed as unresolved. My findings come from the design data, not from that statement.

How I worked: the netlist in `output/Hub.circuit.json` matches `design/hub.json` on all 1,276 pads. Pins, straps and values were compared with datasheets. Copper was measured from the circuit JSON. Via count, ground-plane contacts and key trace widths were checked again from the Gerber and drill files. Voltage drops are resistance estimates (1 oz outer, 0.5 oz inner, 20 °C copper), not a simulation. Warm copper is worse.

## The 13 items

| # | Item | Result | Note |
|---|---|---|---|
| 1 | 24 V input | Pass, minor remarks | Jack 24 V / 8 A, centre pin positive. 7 A fuse, reverse-polarity FET the right way round, TVS fitted |
| 2 | 5 V, 3.3 V, 1.2 V | **FAIL** | Values are right. Copper for 1.2 V and 3.3 V is far too thin (F1, S3). Converters have almost no ground or heat path (S1, S2) |
| 3 | PD ports | Circuit pass, layout **fail** | Addresses, switches, VCONN, discharge and CC pins are right. 0.11 mm necks carry 3 A (S1, S4) |
| 4 | USB5744 ×2 | Circuit pass, supply **fail** | All pins and straps right. See F1 and S3 |
| 5 | HD3SS3220, HD3SS3212 | Pass | All pins, TX/RX direction, both plug orientations and AC capacitors are right |
| 6 | USB-C receptacles | Pass | Both rows right, D+/D− tied across rows, not mirrored. Maker drawing not obtained |
| 7 | USB-A ports | Partly | SuperSpeed contacts right and strapped for CDP. TPS2546 data pins are reversed (M1). USB-A 2 voltage is low (S5) |
| 8 | GL3224 and SD slot | Partly | Reader right. Card-detect and write-protect contacts are mixed up (S7) |
| 9 | STM32 | Pass | UCPD pins, reset, SWD, I²C and nine LEDs right, no pin conflicts |
| 10 | Power back into the computer | Pass | No path found |
| 11 | Parts | Pass with gaps | Two resistors have no part number, four other lines had zero stock |
| 12 | Footprints | Pass where checked | TPS55289, jack and SD pads match the drawings |
| 13 | Mechanics | Pass | Right edges, facing outward, corner holes, LEDs beside their ports |

## FATAL

### F1. The 1.2 V supply to both USB5744 hubs sags below the chip's minimum
- **Where:** net V12, from L3 pin 2 to the VDD12 pins of U1 and U2 (5, 12, 15, 21, 28, 33, 43, 49 on each).
- **What:** all hub core current goes through one chain of 0.11 mm traces on the half-ounce inner layers: 12.9 mm on L2, then 3.3 mm on L3 to reach U1, then another 5.9 mm on L2 and 5.2 mm on L3 to reach U2. There is no parallel wide copper. The feedback resistor R6 senses at L3, so the converter does not correct the drop.
- **Numbers:**

| Load | Total current | VDD12 at U1 | VDD12 at U2 |
|---|---|---|---|
| Each hub at the datasheet's 4-port figure (683 mA) | about 1.3 A | 0.91 to 0.98 V | 0.84 to 0.87 V |
| Each hub with its three used ports active (about 515 mA, interpolated) | about 1.0 A | 0.97 to 1.03 V | 0.91 to 0.94 V |
| Only the hub-to-hub link and the card reader at 5 Gb/s (about 200 mA each) | about 0.4 A | about 1.13 V | about 1.09 V |

- **Limit:** VDD12 must be 1.08 to 1.32 V (USB5744 DS00001855M, section 10.2, p. 32). Current is from table 10-3, p. 34.
- **Effect:** with several 5 Gb/s links active the hubs run below their guaranteed supply, worst at U2, which serves both USB-A ports and the card reader. "Every USB link at 5 Gb/s" is not met. Firmware cannot fix it, except by giving up 5 Gb/s links.
- **Rechecked:** by hand (12.9 mm ÷ 0.11 mm × 1.13 mΩ per square ≈ 133 mΩ for the first trace alone), and trace widths on three other parts of the route were confirmed in the Gerbers. The designer's `Power-paths.csv` also finds nothing wider than 0.1 mm on this net.
- **Sure:** 90 % that the voltage goes out of specification. About 75 % that links really drop; some chips tolerate low voltage.

## SERIOUS

### S1. TPS55289 power ground is one 0.11 mm trace with no via (U21, U22, pin 9)
- The PGND pad connects through a single 0.11 mm × 2 mm trace. No ground via lies within 2.5 mm of either chip. This pin carries the switching current, up to 3 to 4 A peak.
- TI asks for "multiple GND vias near PGND pin" for switching noise and heat (SLVSGA9A, section 10.1, p. 41).
- VIN of U21 (pin 7) also has a 1.3 mm neck of 0.11 mm carrying about 3 A at full load. U22 does not have that neck.
- Expect heavy ringing, ground bounce and poor cooling. Overheating, shutdown or unstable output at 3 A, or at 20 V and 2.25 A, is likely.
- **Sure:** 95 % of the geometry, 75 % that it fails at full load. Not called FATAL because I cannot prove failure at light load.

### S2. Hardly any connection to the ground plane, so almost no cooling
- Only 7 of 635 vias are ground. Five of them land on the main L2 ground plane; the plane's other contacts are connector pins. I counted this twice, from the JSON and from the drill file plus the L2 Gerber.
- The exposed pads of U5 (5 V converter), U1, U2, U3 and most other chips have no ground via. U5's pad sits on 3.6 mm² of copper and leaves through 0.11 mm traces. U6 has one via.
- TI asks for an array of heat-sinking vias on the LMR51450 (layout guidelines) and gives 47 °C/W on a standard board, 23 °C/W on its own board. Microchip asks for a via field under the USB5744 (figure 3-1, p. 8).
- U5 must deliver about 4 A. I estimate roughly 1.2 W in the chip and well over 100 °C rise with this copper. Shutdown is at 160 °C, so it may trip at full load.
- The return currents of U5 and U21 share two 0.11 mm traces near (8.7, 8.5) and (1.2, 13.6).
- **Sure:** 95 % of the geometry, 70 % that U5 overheats at full load.

### S3. The 3.3 V supply is marginal
- One 32 mm, 0.11 mm trace on L3 carries 3.3 V from L2 to the hubs, the MCU and the 1.2 V converter. A further 12 mm feeds U7.
- With several 5 Gb/s links active, the hubs see about 3.00 to 3.06 V and U7 about 2.94 to 3.00 V. USB5744 VDD33 minimum is 3.0 V (section 10.2, p. 32).
- **Sure:** 85 %.

### S4. 3 A through a 0.11 mm neck on PD port 1
- Net C1OUT, U21 pin 11 to R37 pin 1: about 3 mm of 0.11 mm trace is the only connection. The usual IPC-2221 estimate for this trace is about 0.65 A for a 20 °C rise. The nearby plane helps, but I still estimate 45 to 60 °C above the local board temperature.
- Both USB-C connectors also have short 0.11 mm necks (0.2 to 0.4 mm) carrying about 1.5 A on VBUS: C1BUS near (12.4, −31.7) and C2BUS near (34.5, −31.0).
- PD port 2 uses wide copper from U22 to R56.
- **Sure:** 90 % of the geometry, 60 % that it fails in service.

### S5. USB-A 2 delivers about 4.5 V at 1.5 A
- Estimated drops: 5 V feed to U27 about 140 mV, TPS2546 about 110 mV, A2OUT trace about 110 mV, R73 45 mV, A2BUS trace about 175 mV. Starting from 5.08 V this leaves about 4.50 V.
- A BC1.2 charging port is expected to hold 4.75 V. USB-A 1 uses wide copper and should hold about 4.9 V.
- **Sure:** 85 %.

### S6. The 5 Gb/s pairs are not 90 Ω pairs from end to end
- The long runs on L4 are real pairs (0.19 mm trace, 0.13 mm gap). The sections at the chips and connectors are not: all eight C1 and C2 connector-side pairs and all four computer-side pairs have 0 mm of coupled length.
- P and N lengths differ by up to 5.6 mm over a full path: computer TX2 5.6 mm, C2 RX1 5.4 mm, USB-A 2 TX 4.8 mm, C2 TX about 4.5 mm. That is roughly 30 ps of a 200 ps bit.
- P and N often use different via counts and layers, and there are no ground vias beside the layer changes. The L4 pairs run over split supply copper on L3.
- Short paths may link. The longest, C2 at up to 74 mm, is the most doubtful. This misses "route every 5 Gb/s pair as a 90 Ω differential pair" whatever the link result.
- USB 2.0 is also uneven: C2 D+ is 73.9 mm and D− is 62.5 mm, not routed as a pair.
- **Sure:** 95 % that the requirement is missed, 60 % that at least one port fails at 5 Gb/s.

### S7. A write-protected SD card is not detected
- **Where:** J7 pads 10, 11 and 12.
- Hirose's drawing (DM1 catalogue, p. C41) puts card detect between the pads at 9.20 and 20.75 mm, and write protect between 18.15 and 20.75 mm. So the 20.75 mm pad is common.
- The board puts WP on the 9.20 mm pad, GND on the 18.15 mm pad and CD on the common pad.
- With an unlocked card both switches close and everything reads correctly, by luck. With a locked card the common pad never reaches ground, so GL3224 pin 29 (SD_CDZ, low = card inserted) stays high.
- **Sure:** 85 %.

## MINOR

- **M1. TPS2546 data pins reversed (U26, U27).** The connector goes to DM_OUT and DP_OUT (pins 2, 3), and the hub goes to DP_IN and DM_IN (pins 10, 11). TI defines OUT as the host side and IN as the connector side (SLVSBJ2C, p. 3). In CDP mode the internal switches stay closed during the handshake (p. 27), so data and CDP should still work through the chip. It is a real wiring error, outside TI's intended use. Sure: 95 % of the error, 80 % that it still works.
- **M2. Less output capacitance than TI suggests on U5 and U6.** TI's table 9-2 gives 2×33 µF (5 V) and 2×47 µF (3.3 V) after derating, plus a 33 pF feed-forward capacitor. The board has 3×22 µF nominal per rail and no feed-forward capacitor. Expect more ripple and a weaker load response.
- **M3. Surge margin.** The SMBJ24A clamps at up to 38.9 V. The TPS55289 input limit is 35 V and the LMR51450 limit is 38 V. The bulk capacitors help.
- **M4. Compensation parts far from the chip.** C103 and C104 are about 10 mm from U21, beside the inductor. TI asks for them close to COMP.
- **M5. Vias in solder pads.** 83 via holes sit inside pads and 8 more overlap a pad edge. They need to be filled and capped or solder will drain away. The files only say so in `Checks.pdf`.
- **M6. Assembly files.** There is no pick-and-place file, and the only silkscreen text is 14 labels, with no part references. A part can easily be turned the wrong way.
- **M7. Parts list gaps.** R5 (32 kΩ) and R26 (900 kΩ) have no part number; 909 kΩ would suit R26 because TI allows 880 to 910 kΩ. L3, R41/R60 and C143/C147 had zero stock in the designer's snapshot.
- **M8. No 200 to 600 pF capacitor on the PD CC lines.** USB PD expects this capacitance at the receiver; the protection chip supplies only part of it.

## What I checked and found right

- **Input:** jack pads and 0.3 mm edge distance against the Same Sky drawing (p. 2). Q1 drain faces the input, source faces the load, with a 12 V gate clamp.
- **Supply values:** 5.08 V (100k/18.7k, 0.8 V reference), 3.30 V (100k/32k), 1.20 V (100k/100k, 0.6 V reference). The inductor and nominal output capacitor for 1.2 V are an allowed pair in TI's table 4.
- **PD supplies:** TPS55289 addresses 0x74 and 0x75 from MODE, external 5 V on VCC with EXTVCC low, switching at about 400 kHz, turn-on near 20 V. The output range covers 5 to 20 V.
- **VBUS switch:** TPS259470A rated to 23 V, overvoltage trip about 22.1 V, current limit about 3.7 A, reverse blocking. Discharge is 330 Ω through Q2/Q3.
- **VCONN and CC:** one TPS2553 per CC line, about 320 mA. CC1/CC2 reach PA8/PB15 and PD0/PD2, the correct UCPD pins, which tolerate 5 V. The TPD6S300 has the connector on the C_CC side, with its dead-battery pins grounded as TI allows.
- **Hubs:** VBUS_DET dividers, 12 kΩ bias, ATEST grounded, port 2 disabled on both data pins, battery charging off in the hub, port 1 non-removable, resets held low until the MCU releases them, combined enable/overcurrent on PRT_CTL.
- **SuperSpeed:** AC capacitors once in each transmit path. SEL low uses TX1/RX1 and SEL high uses TX2/RX2. The computer port is strapped as a device port.
- **Computer port:** its VBUS touches only J2, a 49.9 kΩ divider, the 900 kΩ detector resistor and a TVS. No local supply can drive it.
- **USB-A current limit:** 27.4 kΩ gives about 1.83 A, above the required 1.5 A.

## Not checked

- Molex 105450-0101 land pattern against Molex's own drawing: both download addresses failed. Contact order was checked against the USB Type-C pinout only.
- HC-USB3.0-L168-WP drawing: not obtained. Contact order follows the normal USB 3.0 Type-A layout.
- Control-loop stability of the TPS55289 and LMR51450: not calculated.
- Real temperatures, ringing and eye diagrams: estimates only, no simulation or measurement.
- Datasheets of the crystals, capacitors, VBsemi FET and L3. Live stock was not checked.
- Solder paste openings and exact body-to-body clearances. The design has no courtyards, so I only looked at the placement drawing.
- The Genesys datasheet I used is revision 1.04 (2015), from a copy on TI's support forum, not from Genesys.
