# Review: the KiCad board ("Strait" A0)

> An AI review (Claude), written on 2026-12-17 from the files in `../boards/astra-6.3_kicad/` to the brief in `REVIEW_BRIEF.md`. No person has checked it line by line.
> Datasheets it names as `ref/...` were downloaded copies and are not in this repository.

**Verdict: WORKS, with risk. No fatal fault found.** If it is built exactly as delivered, with the right fab options and competent firmware, I expect every requested function to run. Confidence: about 80 %.
The main doubt is the layout around the two 45 W converters (S1), which I could not settle without a simulation or a real board.

How it was reviewed: the circuit was taken from `checks/Nets.xml`. I re-exported the netlist from the schematic with kicad-cli on a scratch copy, and the 278 nets have identical pins. Re-run ERC and DRC both gave 0 errors, 0 unconnected and 0 parity differences. Gerbers re-plotted from the `.kicad_pcb` match `Fab/`. The PTH drill file differs only in how slots are written. Pad positions and copper were read from the `.kicad_pcb`.

## The 13 items

| # | Item | Result | Notes |
|---|---|---|---|
| 1 | 24 V input | OK, weak protection | J1 PJ-063AH is 24 V / 8 A, pin 1 = centre = +24 V (Same Sky drawing p.2). F1 is 7 A, 125 V. Input caps are 35 V or 50 V. There is no reverse blocking (M2), and the TVS clamps above chip limits (M3). |
| 2 | 5 V, 3.3 V, 1.2 V | OK | U1: 0.8 V × (1 + 100/19.1) = 4.99 V. RT open = 500 kHz, EN to VIN is allowed, 6.8 µH, 4 × 22 µF. Estimated full load is about 4.1 A of 5 A. U2 gives 1.20 V and U3 gives 3.33 V (0.6 V reference), both 2 A parts. The two hubs need about 1.4 A at 1.2 V (DS00001855 Table 10-3). 1.2 V starts before 3.3 V, as §10.6.1 asks. |
| 3 | PD ports | OK on circuit, layout risk | All pins of U12/U15, U11/U14 and Q1–Q4 are right. Addresses are 0x74 and 0x75. UCPD pins are PA8/PB15 and PD0/PD2, through the correct TCPP02 pins. 5/9/15/20 V are in range. See S1, M1, M4, M5, M6. |
| 4 | USB5744 ×2 | OK | All supply, ground, RBIAS 12 kΩ, ATEST, crystal and reset pins are right. The U6 strap means no charging and the U7 strap (10 kΩ down) means charging on ports 1 and 2 (Table 3-13). VBUS_DET is 50k/100k as specified. One AC capacitor per cascade line. U7 ports 3 and 4 are strapped off through 10 kΩ (M7). |
| 5 | SuperSpeed muxes | OK | U5, U10 and U13 were checked pin by pin. SEL high = CC1 side, low = CC2 side (HD3SS3212 Table 1), and TX/RX lanes are right for both plug ways on all three ports. Coupling capacitors are present once, on TX only. Some pairs are swapped P/N, which USB 3 receivers must correct. |
| 6 | USB-C receptacles | OK | All 24 contacts are right on J3, J5 and J6. D+ and D− are tied across rows. |
| 7 | USB-A ports | OK | Contacts 1–9 are right, including SuperSpeed. U7 does the CDP handshake and is strapped for it. TPS25221 with 30.9 kΩ: 1.64 A minimum, 1.79 A nominal. |
| 8 | Card reader, SD | OK | U8 pins match Table 3.2. 5 V comes through U9, card supply from pin 26, 680 Ω on RTERM, 25 MHz crystal. Card-detect and write-protect polarity are right (note N1). |
| 9 | STM32 | OK | Power, NRST, SWD and I2C pull-ups are right, with no pin conflict. PA14/BOOT0 relies on the factory option bits. All nine LEDs are present with the right function. |
| 10 | Computer port power | OK | VBUS_PC reaches only J3, D16, the 900 kΩ chain and the 49.9k/100k divider. U5 is fixed as UFP, so it presents only Rd and never sources VCONN. No supply path into VBUS was found. |
| 11 | Parts | OK | Part numbers exist at LCSC where I looked, and values and ratings fit. U11/U14 (TCPP02-M18) show zero JLCPCB stock, which the BOM states. L4/L5 had 17 in stock. |
| 12 | Footprints | OK | Every chip is numbered counter-clockwise on the top side (not mirrored). J1, J4 and the TPS55289 match the makers' drawings. J3/J5/J6 and J7/J8 match KiCad's official footprints for those part numbers. |
| 13 | Mechanics | OK | 100 × 80 mm. Jack and computer port are on one long edge, four outputs on the other, SD on a short edge. All face outward and reach the edge. Four 3.2 mm corner holes. No connector or inductor body covers another part's pads. Each port LED is beside its port. |

## FATAL

None.

## SERIOUS

**S1. TPS55289 stages U12 and U15: hot-loop and heat-path layout is well below the datasheet's guidance.**
*Confidence: high on the facts, about 50 % that it causes trouble at 45 W.*

- No 0.1 µF capacitor sits at VIN (pin 7) or VOUT (pin 11) of either chip. SLVSGA9A §8.2.2.4, §8.2.2.5 and §10.1 all ask for one at each.
- The VIN pad does not touch the VIN24 copper under C99/C100 (C118/C119 on U15). Pulsed input current goes from the capacitors down three 0.15 mm vias to layer 3, then up three more at the pin. Each input capacitor has one ground via.
- C102 and C103 (C121 and C122) share a single 0.15 mm ground via.
- The VCC capacitor C108 (C127) connects through a 0.1 mm trace and one ground via. TI asks for a wide, short trace and three to four vias.
- There is no ground copper on the outer layers. PGND has three 0.15 mm vias in its pad on U12 and five on U15. The EVM figure of 27.5 °C/W used 2 oz outer copper (§6.4).
- Possible result: ringing towards the limits of 35 V on VIN/SW1 and 25 V on VOUT/SW2 (§6.1), noise, and a hot chip. My rough estimate is a junction near 130 °C at room temperature with all ports loaded, against 125 °C recommended and 175 °C shutdown. That is hand arithmetic, not a measurement.

## MINOR

- **M1. C1 over-current margin at 3 A (R47, U11).** The TCPP02 trips at 35 mV minimum, 42 mV typical (DS13787 Table 6). The VBUSc tap is taken near D30, not at R47, so about 2.3 mΩ of copper adds to the 10 mΩ. The trip point is then about 2.85 A worst case and 3.4 A typical. C2 (R59, U14) has about 1.2 mΩ extra, giving 3.1 A worst case. A typical unit delivers 3 A, but an unlucky C1 may not. *Calculated from the copper, about ±15 %.*
- **M2. No reverse-polarity protection.** A centre-negative supply drives current through D1 (SMF24A) forward. A 6 A supply may not blow the 7 A fuse, so D1 and the three 24 V converters would probably be damaged. This matters only with the wrong supply. *High.*
- **M3. Input TVS clamps too high.** SMF24A clamps at 38.9 V at 5.1 A. TPS55289 VIN is rated 35 V maximum and LMR51450 38 V. C1 (100 µF) helps. *High.*
- **M4. VCONN is limited to 40 mA** (TCPP02 Table 8), about 0.2 W. The USB-C specification asks for 1 W on SuperSpeed ports, so some active or e-marked cables may not work. Ordinary passive cables are fine. *High on the limit; the 1 W figure is from memory.*
- **M5. U12 MODE and U12/U15 EXTVCC are tied straight to 3.3 V.** These pins are limited to VCC + 0.3 V (§6.1), and VCC is off while the converter is disabled. The logic levels are right (EXTVCC high selects the internal LDO). Current may leak in whenever EN is low. *Medium.*
- **M6. No capacitors on the CC lines.** USB PD expects roughly 200–600 pF at a port, and the TCPP02 adds only 40–100 pF. PD will probably work with less noise margin. *Medium; the PD figure is from memory.*
- **M7. U7 port-disable straps are weak.** R27–R30 are 10 kΩ, working against 15 kΩ internal pull-downs in reset (Table 3-2), which gives about 2.0 V. The datasheet says the pins "must be tied to 3.3 V". If the strap is missed, firmware can disable the ports over SMBus. *Low.*
- **M8. Converter current limit reads early.** ISP is joined at the chip instead of at R48/R60, adding about 5 mΩ. The default 50 mV limit becomes roughly 3.3 A instead of 5 A. The register allows 63.5 mV, so 3 A is still reachable. *Medium.*
- **M9. LED polarity can be misread.** The Kento datasheet numbers the anode as 1. The design and LCSC's own symbol number the cathode as 1. There is no polarity mark on the silkscreen. LCSC-based assembly should be right, but hand assembly from the maker's sheet would reverse all nine. *High on the mismatch.*
- **M10. USB-A voltage is tight in the worst case.** A 110 mΩ switch, the shunt and copper drop about 0.2 V at 1.5 A. Typical output is about 4.8 V, and the worst case is slightly under 4.75 V. *Medium.*
- **M11. Fab option needed.** There are 841 vias with 0.15 mm holes, many in pads, so filled and capped vias must be ordered. The report says so, but the Gerbers do not. Plain vias would wick solder from fine-pitch pads. *High.*
- **N1. Harmless naming slip on J4.** In the Hirose drawing the switch common is the pad 20.75 mm from the locating holes. The design calls that pad SW (card detect) and grounds the real card-detect pad. With a card in, both signals still read correctly.

## Depends on firmware

- U6 and U7 stay in reset until PC13 and PC14 go high.
- U7 is strapped for SMBus and waits for an attach command, so both USB-A ports are dead without firmware.
- The USB-A "device connected" LEDs need U7 port status over SMBus. The current monitors alone miss low-current devices.
- PC15, PA9 and PA10 must not be driven high against the hub's power-control pins.

## Not checked

- Molex 105450 and Würth 692122030100 drawings could not be downloaded, so KiCad's official footprints were the reference.
- HD3SS3220, USB5744, GL3224 and TCPP02 pad sizes against their drawings (numbering only was checked).
- Signal quality, impedance, EMI, loop stability and real temperatures. No simulation was run.
- Effective capacitance of the 22 µF 35 V parts at 20 V. I estimate about 20 µF per port against a 10 µF minimum.
- AN1903 register details beyond the attach commands.
- Stock figures and the GL3224 pull-ups on the SD data lines.
