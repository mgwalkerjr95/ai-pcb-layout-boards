# Review: Kestrel A1, USB-C to M.2 NVMe adapter (KiCad run)

> An AI review (Claude Fable 5.2), written on 2026-12-16 from the files in `../boards/astra-6.3_kicad/`. No person has checked it line by line.
> The datasheets it names as `refs/...` were downloaded copies and are not in this repository.

Reviewed 2026-12-16 from the frozen folder `../boards/astra-6.3_kicad/`. Read-only: all tool runs were on a scratch copy.

## Verdict

**Works first time: likely (about 65 % confidence), on two conditions.** L2 must be ordered under a real part number, and the SPI flash must be loaded with JMicron firmware. Built strictly as delivered, neither condition is met.

I found no fatal defect. The schematic matches every datasheet pin table I checked. Both connector footprints and the JMS583 land pattern match the makers' drawings and are not mirrored. The copper matches the schematic on all 286 pads.

| # | Item | Result |
|---|---|---|
| 1 | USB-C receptacle wiring | OK |
| 2 | JMS583 pins and support parts | OK, with one parts-list defect (L2) and some items the datasheet cannot settle |
| 3 | M.2 Key M socket wiring | OK |
| 4 | TPS563201 3.3 V regulator | OK electrically; 3 A is marginal on input voltage and heat |
| 5 | Protection and power-up | Defects: no ESD parts, no current limit; power-up timing OK |
| 6 | Board against schematic | OK (all pads) |
| 7 | Footprints | OK (all three checked against drawings) |
| 8 | Mechanics | OK |
| 9 | Layout quality | Good for PCIe, adequate for USB, several minor weaknesses |

## How I checked

- **Schematic.** I exported the netlist from `Kestrel.kicad_sch` with `kicad-cli sch export netlist` and compared it pin by pin with the datasheets.
- **Board.** I read `Kestrel.kicad_pcb` with KiCad's Python (`pcbnew`): every pad's position, size, layer and net; every track and via; every zone and its fill.
- **Rule checks.** I re-ran `kicad-cli pcb drc --schematic-parity --severity-all` and `kicad-cli sch erc --severity-all` myself. Both gave 0 violations, 0 unconnected items and 0 parity issues. The board's own rules are loose (0.1 mm clearance, courtyard check switched off), so I did not rely on this alone.
- **Datasheets and drawings read:**
  - JMicron JMS583 PDS-17001 rev 2.1 (`refs/j.pdf`), pages 5 to 21.
  - TI TPS563201 SLVSD90B (`refs/t.pdf`).
  - TI TPS22975 SLVSDD0B (fetched from ti.com).
  - Coilcraft XAL40xx Document 806 (`refs/l.pdf`).
  - Molex sales drawing SD-105450-001 rev A4, sheets 1 and 2 (LCSC mirror).
  - TE customer drawing C-2199230 rev B4, sheets 1 to 3 (te.com).
  - Raspberry Pi M.2 M-Key HAT+ schematic (`refs/pi.pdf`), used for the M.2 pin names and signal directions.
- **Not read:** the PCI-SIG M.2 specification and the USB Type-C specification themselves. The M.2 pinout is taken from the Raspberry Pi schematic and the TE drawing. The Type-C pin map is taken from the pin-assignment table on the Molex drawing.

---

## 1. USB-C receptacle (J1, Molex 105450-0101): OK

**Contacts.** Molex SD-105450-001 sheet 2 "PIN ASSIGNMENT" table against the board pads of J1 (`Kestrel.kicad_pcb` line 272 onward) and the schematic symbol (`Kestrel.kicad_sch` line 113):

| Contact | Drawing | Board net | Goes to |
|---|---|---|---|
| A1, A12, B1, B12 | GND | GND | plane, one via each |
| A4, A9, B4, B9 | VBUS | VBUS | U4 pins 1 to 4, C37 |
| A2 / A3 | TX1+ / TX1- | TX1_P / TX1_N | C10 / C11, then U1.21 / U1.22 (U_TXP1 / U_TXN1) |
| B11 / B10 | RX1+ / RX1- | RX1_P / RX1_N | U1.26 / U1.27 (U_RXP1 / U_RXN1) |
| B2 / B3 | TX2+ / TX2- | TX2_P / TX2_N | C13 / C12, then U1.24 / U1.23 (U_TXP2 / U_TXN2) |
| A11 / A10 | RX2+ / RX2- | RX2_P / RX2_N | U1.29 / U1.28 (U_RXP2 / U_RXN2) |
| A6, B6 | D+ | USB_P | U1.18 (DP) |
| A7, B7 | D- | USB_N | U1.17 (DM) |
| A5 | CC1 | CC1 | U1.62 (CC1), R4 5.1 k to GND |
| B5 | CC2 | CC2 | U1.61 (CC2), R5 5.1 k to GND |
| A8, B8 | SBU1, SBU2 | not connected | correct for this use |
| Shell, 4 slots | GND | GND | all layers |

- **CC resistors.** R4 and R5 are separate 5.1 k 1 % parts, one per CC line. JMS583 Table 7 calls CC1/CC2 voltage-detect inputs with a 3.3 V limit. With a 3 A source the CC line sits near 1.7 V, inside the limit.
- **Both orientations.** D+ and D- are tied across both rows. The chip's lane-1 pins go to the TX1/RX1 contacts and lane-2 pins to TX2/RX2, and CC1/CC2 go to the matching chip pins. The JMS583 has the Type-C multiplexer inside (datasheet section 2.2).
- **Inference, not verified:** the datasheet does not state that lane "1" is the one selected when CC1 is active. I take this from the pin names. If it were the other way round, SuperSpeed would fail in both orientations and the link would fall back to USB 2.0.
- **Polarity.** P goes to P on every pair.

## 2. JMS583 (U1): OK, one parts-list defect

**Pin table.** All 64 pins plus the exposed pad, datasheet Tables 2 to 9 and Figure 3 against the board pads of U1 (`Kestrel.kicad_pcb` line 2495 onward) and the netlist. Every pin name and number agrees.

| Pins | Datasheet | Board |
|---|---|---|
| 1 VDDREG | 5 V input of the 1.0 V switching regulator (Table 5) | +5V_SW, C14 4.7 µF |
| 64 LXO | switch node, 4.7 µH inductor (Table 5) | L2 4.7 µH to +1V0 |
| 63 GND | regulator ground | GND |
| 2, 31, 53 VCCK | 1.0 V core (Table 9) | +1V0 |
| 20, 25, 30, 33, 36, 40, 43, 46, 49 AVDDL | 1.0 V analog (Table 9) | +1V0 |
| 6, 11, 32, 56 VCCO | 3.3 V I/O (Table 9) | +3V3 |
| 52 XAVDDH | 3.3 V crystal pad supply (Table 9) | +3V3, C21 |
| 16 VBUS | 5 V input to the internal 3.3 V regulator (Table 4) | +5V_SW, C17 1 µF |
| 19 AVDD33 | internal 3.3 V output; 4.7 µF when it feeds nothing outside (Table 4 note 3) | C16 4.7 µF only |
| 39 REXT | 12 k 1 % (Table 2) | R3 12 k 1 % to GND |
| 50 / 51 XIN / XOUT | 25 MHz crystal, ±30 ppm, ESR up to 55 Ω (Tables 6 and 14) | Y1 with C32, C33 15 pF |
| 15 RST | active low, external RC (Table 8) | R8 68 k to +3V3, C34 4.7 µF to GND |
| 60 TME | hold at logic 0 (Table 8) | GND |
| 3, 4, 5, 7 GPIO0 to 3 | flash SO, SCK, SI, CE# (Table 8) | U3 pins 2 (DO), 6 (CLK), 5 (DI), 1 (CS#); R10 10 k pull-up on CS# |
| 10 GPIO6 | VBUS detect through a divider from 5 V (section 5.4.2) | R6 10 k / R7 15 k from +5V_SW, 3.0 V at the pin |
| 8, 9, 12, 13, 14, 57, 58, 59 | spare GPIO with internal pull-ups (Table 8, section 5.4.2) | not connected |
| 45/44, 38/37 P_TX | 220 nF between pin and connector (Table 2) | C6/C7, C8/C9 220 nF |
| 42/41, 35/34 P_RX | direct | direct to J2 |
| 48 / 47 CLKP / CLKN | 100 MHz clock to the device | J2.55 / J2.53 |
| 54 P_RSTN | PCIe reset out | J2.50 |
| 55 P_CLKREQN | clock request | J2.52, R9 10 k pull-up |
| 21 to 24 U_TX | 100 nF between pin and connector (Table 3) | C10 to C13 100 nF |
| 26 to 29 U_RX | direct | direct to J1 |
| 65 pad | not listed; the only other ground is pin 63 | GND, 9 vias |

- **AC coupling.** Present on all four transmit pairs, right values, on the transmit side. None on the receive pairs, which is correct: the far end's transmitter carries them.
- **Crystal.** BOM part Kyocera CX3225FB25000F0FZZH1 is listed by DigiKey as 25 MHz, ±10 ppm, 10 pF load, 30 Ω. Two 15 pF capacitors plus a few pF of stray give about 10 pF. Fits Table 14.
- **Reset.** Table 25 wants RST# to take 120 to 500 ms to reach 1.77 V. With 68 k and 4.7 µF the time is 0.32 s × ln(3.3 / 1.53) = 246 ms. With the capacitor 30 % low it is about 170 ms. OK.
- **Flash.** W25Q16JVSNIQ, WP# and HOLD# tied high. Pinout from memory of the Winbond datasheet, not re-read.

**Defect (serious, parts list): L2 part number does not exist.** `BOM.csv` line 9 and `Kestrel.kicad_sch` line 566 give Coilcraft XAL4020-472MEC. Coilcraft Document 806 lists XAL4020 only up to 2.2 µH. The 4.7 µH part is XAL4030-472ME (4.6 A saturation, 3.1 mm tall). It uses the same land pattern, and nothing sits over L2, so the fix is a one-line change. If the assembler leaves L2 off, there is no 1.0 V rail and the board is dead.

**Could not check:**
- The capacitance the internal 1.0 V regulator needs. The datasheet gives no value. The board has C15 10 µF, C29 1 µF and seven 100 nF.
- Any strap or boot-option pins. The datasheet names none. JMicron's reference schematic is not public.
- Whether the chip runs with an empty flash. See item 5.

## 3. M.2 Key M socket (J2, TE 1-2199230-6): OK

Pin names from the Raspberry Pi M.2 HAT+ schematic, connector J3. That schematic drives pins 49/47 (PERp0/PERn0, also labelled SATA A) from the host's transmit pair and reads pins 43/41 (PETp0/PETn0) into the host's receive pair. So the socket's pin names are from the SSD's side.

| Function | Socket pins | Board net | Source |
|---|---|---|---|
| Lane 0, host transmit to SSD receive | 49 (+), 47 (-) | PTX0_P / PTX0_N, from U1.45 / U1.44 through C6 / C7 | correct |
| Lane 0, SSD transmit to host receive | 43 (+), 41 (-) | PRX0_P / PRX0_N to U1.42 / U1.41 | correct |
| Lane 1, host transmit | 37 (+), 35 (-) | PTX1_P / PTX1_N, from U1.38 / U1.37 through C8 / C9 | correct |
| Lane 1, host receive | 31 (+), 29 (-) | PRX1_P / PRX1_N to U1.35 / U1.34 | correct |
| Reference clock | 55 (+), 53 (-) | REF_P / REF_N from U1.48 / U1.47 | correct |
| PERST# | 50 | PERST_N from U1.54 | correct |
| CLKREQ# | 52 | CLKREQ_N to U1.55, R9 10 k to +3V3 | correct |
| 3.3 V | 2, 4, 12, 14, 16, 18, 70, 72, 74 | +3V3, all nine | correct |
| Ground | 1, 3, 9, 15, 21, 27, 33, 39, 45, 51, 57, 71, 73, 75 | GND, all fourteen | correct |
| Solder pegs | MP ×2 | GND | fine |

- **Left open:** lanes 2 and 3, PEWAKE# (54), LED (10), DEVSLP (38), SUSCLK (68), PEDET (69), the SMBus pins and the reserved pins. None of these must be driven for an NVMe drive on two lanes. Nothing is floating that must not be.
- **Minor (documentation trap):** the schematic symbol names pins 49/47 "PETp0/PETn0" and 43/41 "PERp0/PERn0". That is the reverse of the standard names. The wiring is right; only the labels differ.
- **Rating.** TE lists 0.5 A per contact. Nine supply contacts give 4.5 A, above the 3 A needed.

## 4. TPS563201 (U2): OK electrically; 3 A is marginal

| Check | Datasheet SLVSD90B | Board | Result |
|---|---|---|---|
| Pinout | Table 4-1: 1 GND, 2 SW, 3 VIN, 4 VFB, 5 EN, 6 VBST | same | OK |
| Output voltage | Equation 2: 0.768 V × (1 + R1/R2); Table 7-2 gives 33.2 k / 10 k for 3.3 V | R1 33.2 k, R2 10 k, 3.318 V | OK |
| Tolerance | VFB 749 to 787 mV | 3.24 to 3.40 V, inside ±5 % | OK |
| Inductor | Table 7-2: 2.2 µH for 3.3 V | L1 XAL4020-222, 2.2 µH, 5.6 A saturation, 4.0 A for 20 °C rise (Coilcraft Doc 806) | OK |
| Output capacitance | Table 7-2: 20 to 68 µF | C4, C5 22 µF, C30 10 µF, C31 1 µF: 55 µF nominal | OK |
| Input capacitance | Section 7.2.2.4: "over 10 µF" | C1 10 µF and C2 100 nF at the pins | at the lower edge |
| Bootstrap | Table 4-1: 0.1 µF from VBST to SW | C3 100 nF | OK |
| Enable | high above 1.6 V; rated to 19 V | tied to +5V_SW | OK |
| Current limit | 3.3 A minimum, valley | ripple about 0.9 A, so at least 3.7 A out | OK |

**Can it deliver 3 A?** Yes, with two limits. Both are my calculations from datasheet figures, not measurements.

- **Input voltage.** The part's minimum off time is 220 ns typical, 310 ns maximum. With the 95 mΩ and 57 mΩ switches and 35 mΩ in L1, it needs about 82 % duty at 4.5 V in and 3 A out. The worst-case part can give about 80 %. So the rail holds at 3 A only while the board sees roughly 4.6 V or more. A long cable carrying 2.5 to 2.7 A can drop VBUS below that.
- **Heat.** Loss is about 0.85 to 1 W at 3 A. The SOT-23-6 is rated 92.6 °C/W on a test board. On this board its ground pin has four small vias and 0.55 mm tracks. Continuous 3 A would run the junction near its limit. A typical SSD draws far less on average.

## 5. Protection and power-up

**Present.**
- **Soft start (U4, TPS22975).** Pinout and the thermal pad to GND match the TI pin table. ON and VBIAS are tied to VBUS. C38 1 nF on CT gives a 1.75 ms rise at 5 V (TI Table 1). C38 is a 50 V part, as TI asks (30 V minimum).
- **Inrush.** About 16 µF sits behind the switch. At 2,200 V/s that is about 35 mA. Then the regulator's 1 ms soft start charges 55 µF plus the SSD, a few hundred mA. Only C37 (4.7 µF) is directly on VBUS, under the 10 µF USB limit.
- **Power-on timing (JMS583 Table 25).**
  - 5 V rise: 1.75 ms against a 20 ms limit. OK.
  - 3.3 V up about 3 ms after 5 V starts, against a 10 ms limit. Calculated. OK.
  - 3.3 V to 1.0 V gap within ±5 ms: could not check, the 1.0 V start-up is inside the chip.
  - Reset: 246 ms against 120 to 500 ms. OK.

**Missing.**
- **ESD parts (serious for robustness, not for first power-up).** There is no protection device on the SuperSpeed pairs, D+/D-, CC1/CC2 or VBUS. The JMS583 datasheet gives no ESD rating. A hot-plugged cable discharges straight into the chip.
- **Current limit and power negotiation (serious for compliance).** The board draws whatever the SSD needs. At the full 3 A load that is about 2.5 A from VBUS. The README says the source must offer 3 A.
- **On a 900 mA port:** the bridge takes about 0.17 A and an idle SSD little more, so it will enumerate. A drive pulling 4 W or more pushes the input past 1 A. The port may droop or cut off, and the drive drops out mid-write. There is no bulk storage to ride through this.
- **Firmware (blocks use until done).** U3 is blank and the README says no image is supplied. The datasheet lists "software utilities for downloading the upgraded firmware code" over USB. I could not confirm that a chip with an empty flash enumerates far enough to be programmed that way.
- **Reset discharge (minor).** C34 has no fast discharge path. A quick unplug and replug may give a reset shorter than 120 ms.
- No fuse, no status LED (GPIO4 is the LED pin and is open), no test points.

## 6. Board against schematic: OK

How much I checked:
- **All 286 pads.** My own script compared every pad's net in `Kestrel.kicad_pcb` with the schematic netlist. No differences other than the spelling of "/" in three unconnected-pin names. Values and footprints agree for all 58 references.
- **Connectivity.** KiCad reports 0 unconnected items and 0 clearance violations on my re-run.
- **46 nets traced by hand** from pad to pad through tracks and vias: all twelve USB SuperSpeed nets, USB_P/USB_N, all twelve PCIe nets, REF_P/REF_N, CC1, CC2, PERST_N, CLKREQ_N, the four SPI nets, XTAL_I/XTAL_O, REXT, RESET_N, DETECT, LDO33, SLEW, FB, BST, SW, LX1, and the vias and tracks of VBUS, +5V_SW, +3V3, +1V0 and GND. Each ends on the pads the schematic names.
- **Fabrication files.** The drill file has 199 via holes, 4 slots and 1 mounting hole plated, 2 holes unplated, matching the board. Pad coordinates I sampled in the F.Cu and B.Cu Gerbers match the board. The Gerbers were written after the board file. I did not render them.

## 7. Footprints: OK, none mirrored

**JMS583, `QFN64_8x8_P0.4_EP4.46`** against PDS-17001 Figure 4 (page 7) and Figure 3 (page 5).

| Feature | Datasheet | Footprint |
|---|---|---|
| Body | 8 × 8 mm | pads centred 3.85 mm from centre |
| Pitch | 0.4 mm | 0.4 mm, 16 per side, first and last at ±3.0 mm |
| Lead | 0.2 mm wide, 0.4 mm long | pad 0.2 × 0.75 mm, 0.225 mm beyond the body edge |
| Exposed pad | 4.46 mm square | 4.46 mm square, 9 paste windows, 9 vias |
| Numbering | counter-clockwise seen from the top | counter-clockwise: 1 to 16 down the left, 17 to 32 along the bottom, 33 to 48 up the right, 49 to 64 along the top |

**USB-C, `USB_C_Receptacle_Molex_105450-0101`** against SD-105450-001 sheet 2, "Recommended PCB layout (top view)".

| Feature | Drawing | Footprint |
|---|---|---|
| A row | 12 pads 0.30 × 0.70, 0.50 pitch with a 1.00 gap at the centre, 6.00 overall | pads at ±0.5 to ±3.0 mm, 0.3 × 0.7 |
| B row inner | 10 pads, 4.50 overall | ±0.25 to ±2.25 mm |
| B1, B12 | 1.00 wide, 6.20 apart | 1.0 × 0.7 at ±3.1 mm |
| Shell slots | 8.64 apart; rear 0.60 × 1.60 in a 1.10 × 2.10 pad; front 0.60 × 2.10 in a 1.10 × 2.60 pad; 5.36 front to rear | identical |
| Pin 1 | A1 top left, B12 below it, board edge at the bottom | same; A1 at local (-3.0, -3.215) |
| Board edge | 0.18 mm inside the front of the shell | edge line at 4.325, shell front at 4.505 |
| Keep-clear area under the shell | "Pattern restricted area" | keepout zone on F.Cu |

The pad set is identical to KiCad's stock footprint of the same name (compared by script). On the board it is on the top side, rotated -90°, not flipped.

**M.2, `TE_M.2_M_2x38-1MP_P0.5mm`** against C-2199230 sheet 3, "Recommended PCB outline".

| Feature | Drawing | Footprint |
|---|---|---|
| Odd row | 34 pads 0.3 × 1.55, 0.5 pitch, pin 1 at -9.25, pin 75 at +9.25 | same |
| Even row | 33 pads, pin 2 at -9.0, pin 74 at +9.0 | same |
| Key M | pins 59 to 66 absent; 29 pads then 5 (odd), 29 then 4 (even) | same |
| Row positions | odd row 4.5 to 6.05 behind the post line; even row 1.5 to 3.05 in front | same |
| Locating holes | Ø1.1 at -10, Ø1.6 at +10 | Ø1.1 and Ø1.6. KiCad's stock footprint has Ø1.8 here; the agent corrected it to the drawing |
| Solder pegs | 2 × 1.2 × 2.75 at ±10.35 | same |

On the board it is on the top side, rotated 90°, not flipped. Pin 1 is at the bottom of the board view and the key is near the top, which is right for an SSD lying label-up toward +x.

**Other parts, checked more briefly.** U2's pads suit the SOT-23-6. U4's pads suit TI's 2 × 2 mm DSG package. U3 is a 150 mil SOIC-8, matching the "SN" part. Y1 has the crystal on diagonal pads 1 and 3. L1 and L2 use Coilcraft's XAL40xx pattern. U2, U4 and the other bottom-side parts are numbered correctly for the bottom side.

**Minor.** The USB-C shell legs are 0.80 mm long (sheet 1, table, column L) and the board is 1.59 mm thick. They end inside the slots and get no paste. They need hand soldering, or the receptacle is held only by its 24 small pads.

## 8. Mechanics: OK

- **Outline.** 110 × 28 mm with 1.5 mm corner radii. Four copper layers. Stack-up 0.2104 / 1.065 / 0.2104 mm, matching JLC04161H-7628.
- **SSD mounting point.** TE sheet 1 section view puts the card stop 1.75 mm behind the locating posts. The posts are at x = 118.25, so the card edge is at x = 116.50. H1 is at x = 196.50, exactly 80.00 mm away, and on the socket centreline (y = 99.0). The board is centred on the same line.
- **Standoff height.** The same section shows the slot floor 2.48 mm above the board. The README's 2.5 mm spacer is right. H1 is a plated 2.2 mm hole in a 4.4 mm grounded pad.
- **USB-C.** At the left edge, 0.18 mm overhang as Molex draws it. It is 7.6 mm off the board's centreline. That is a choice, not a fault, but matters for an enclosure.
- **Under the SSD.** Only R9 and C35 (0402 size, about 0.5 mm tall) are on the top side under the drive. A double-sided drive's underside parts reach 1.5 mm down from a floor 2.48 mm up, so about 1 mm is free and the two parts fit with about 0.5 mm to spare.
- **Both sides.** 27 parts on top, 30 on the bottom, so two assembly passes. Tallest bottom part is L1 at 2.1 mm. If L2 becomes XAL4030 it is 3.1 mm tall on top, clear of the SSD.
- **Part clashes.** I found none by pad positions. The board's own check for this is switched off because the custom footprints have no courtyards.

## 9. Layout quality

**PCIe and reference clock: good.**
- All on the top layer over an unbroken ground plane, no vias, 3.8 to 4.9 mm long.
- Skew within each pair is 0.04 mm or less.
- Coupling capacitors sit between the chip and the socket.
- I sampled the ground plane under every high-speed track at 0.05 mm steps; the only gaps are the clearance holes round the pairs' own vias.

**USB SuperSpeed: adequate.**
- TX1 and RX2 are on the top layer with no vias, 7 and 14 mm.
- RX1 and TX2 start at the receptacle's inner row, which can only be reached through a via in the pad. RX1 has two vias per leg and TX2 two. RX1 runs about 5 mm and TX2 about 12 mm on the bottom layer, over a ground island cut into the power layer. All the vias pass right through the board, so there are no stubs. Ground vias sit within about 1 mm of each change.
- Skew within pairs is 0.02 to 0.09 mm, except TX1 at 0.25 mm.
- **Minor:** the chip-side legs of TX1 run 4 mm apart and uncoupled, at different widths (0.29 and 0.26 mm).
- **Minor:** the gap inside pairs varies from 0.15 to 0.29 mm along the routes.
- **Minor:** for about 0.6 mm at the receptacle, RX1_N and TX2_N run along the edge of the ground island where it meets the VBUS area.
- The channels are short enough that I expect these to cost margin, not the link.

**USB 2.0.** Routed loosely on both layers, about 2 mm of mismatch. It crosses the gap between the ground island and the 1.0 V area. Fine at 480 Mb/s.

**Decoupling at the JMS583: good, with one weak spot.**
- Each of the twelve 1.0 V pins has its own via to a 1.0 V area under the chip. Seven capacitors sit on the bottom side within about 1 mm of those vias.
- The five 3.3 V pins each have a 100 nF on 1 to 2 mm of track.
- **Minor:** pin 1 (VDDREG, the input of the chip's switching regulator) has its only capacitor, C14, 2.9 mm away on a 0.2 mm track, and no 100 nF. Expect more ripple and noise there than necessary.

**3.3 V regulator loop: good.**
- C1 sits 2 mm from the VIN and GND pins on the same layer. The loop is about 2 × 2 mm.
- **Minor:** the switch-node track is 0.55 to 0.63 mm wide and passes between C1's two pads.
- The feedback track is 3.4 mm long and stays clear of the switch node.

**3 A path: adequate, thin in places.**
- 5 V: four 0.2 mm vias at the receptacle, an inner 0.5 oz area, the load switch, then a 3 mm wide inner strip about 20 mm long to the regulator, and three vias up to it. I estimate 7 to 10 mΩ and a noticeable but safe temperature rise at 2.5 A.
- 3.3 V: a 1.1 mm strip from L1 to C4/C5, four vias into the 3.3 V plane, then one via per supply pin at the socket (nine).
- Ground: a via at every socket ground pin and nine under the chip.

**Other.**
- **Minor:** XTAL_O drops through two vias and runs 5.2 mm on the bottom layer, 3 to 4 mm from the regulator's bootstrap and switch nodes.
- **Minor:** every via is 0.2 mm and many sit in pads, some with 0.1 to 0.125 mm to the next pad. The README's instruction to order filled and capped vias is mandatory, not optional.

---

## Defects by severity

**Fatal:** none found.

**Serious**
1. L2's part number (XAL4020-472MEC) does not exist. Order XAL4030-472ME. (Verified against the Coilcraft datasheet.)
2. The flash is blank and no firmware is supplied. The board will not act as a drive until it is loaded. This applies to any JMS583 board, not only this layout. (README statement; chip behaviour with empty flash not verified.)
3. No ESD protection on any USB line. (Verified absent from schematic and BOM.)
4. No current limit: unsafe to assume on 900 mA ports. (Verified absent; consequences inferred.)
5. Full 3 A needs about 4.6 V at the board and runs the regulator hot. (Calculated from datasheet figures.)

**Minor**
- VDDREG input capacitor is far and on a thin track.
- TX1 chip-side legs are uncoupled, of unequal width, with 0.25 mm skew; pair gaps vary.
- Regulator input capacitance is at the bottom of TI's recommendation.
- Switch-node track is narrow for 3 A and runs between a capacitor's pads.
- XTAL_O is routed on the bottom layer near the regulator.
- USB-C shell legs need hand soldering.
- The M.2 symbol's transmit and receive pin names are the reverse of the standard.
- Reset capacitor has no discharge path for fast replug.
- No LED, no test points, USB-C off centre.

## Could not check

- JMS583 behaviour that the datasheet does not cover: boot with empty flash, strap pins, 1.0 V regulator output capacitance, which lane pairs with which CC pin, 1.0 V start-up timing.
- Trace impedance. The agent's own field-solver figures (about 90, 85 and 100 Ω) are plausible for the widths and stack-up, but I did not recompute them and the fabricator's figures were not consulted.
- The PCI-SIG and USB-IF specifications themselves (see "How I checked").
- Rendered Gerbers, the 3-D fit, and anything that needs a bench: signal quality at 10 Gb/s, heat, real inrush.

## Sources

- Molex SD-105450-001 rev A4: https://atta.szlcsc.com/upload/public/pdf/source/20180709/C123724_06690563FC4CEE6409F277BA18939049.pdf
- TE C-2199230 rev B4: https://www.te.com/commerce/DocumentDelivery/DDEController?Action=showdoc&DocId=Customer+Drawing%7F2199230%7FB%7Fpdf%7FEnglish%7FENG_CD_2199230_B.pdf%7F1-2199230-6
- TI TPS22975: https://www.ti.com/lit/ds/symlink/tps22975.pdf
- Kyocera CX3225FB25000F0FZZH1 listing: https://www.digikey.ca/en/products/detail/kyocera-avx/CX3225FB25000F0FZZH1/28376804
- Local copies: `refs/j.pdf` (JMS583), `t.pdf` (TPS563201), `l.pdf` (Coilcraft), `pi.pdf` (Raspberry Pi M.2 HAT+ schematic)
