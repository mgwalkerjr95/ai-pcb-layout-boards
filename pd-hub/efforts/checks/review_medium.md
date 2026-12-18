# Circuit review: the medium effort board (USB-C PD hub, KiCad)

> An AI review (Claude), written on 2026-12-18 from the files in `../boards/astra-6.3_kicad_medium/` to the brief in `../../checks/REVIEW_BRIEF.md`. The reviewer was not told the effort setting. No person has checked it line by line.
> Datasheets it names were downloaded copies and are not in this repository.

## Verdict

**No fatal fault found. Built exactly as delivered, with competent firmware, the board should power up, enumerate
both hubs and the card reader, source USB PD at 5/9/15/20 V on both USB-C outputs and power both USB-A ports.**
Two requested things are not met: the 5 Gb/s pairs are not routed as 90 Ω differential pairs, and the two USB-A
"device connected" LEDs cannot be driven reliably.

Confidence
- Circuit wiring correct (every chip pin, connector contact, strap and address checked against the makers'
  datasheets): **high, about 85 %**.
- Board works at USB 2.0 speed with PD and USB-A power: **about 75 %**.
- All 5 Gb/s links hold 5 Gb/s in both plug orientations: **about 40 %** (not simulated; see S1).
- All four outputs at full power at once without overheating: **not checked** (no thermal or DC-drop analysis).

The circuit was taken from the delivered files: netlist exported from `Delta.kicad_sch` (246 parts, 335 nets) and
pad nets read from `Delta.kicad_pcb`. The two agree on every pad (0 mismatches). ERC and DRC rerun on a scratch
copy with KiCad 10.0.8: 0 errors, 0 unconnected, 0 parity issues.

## The 13 checklist items

| # | Item | Result |
|---|---|---|
| 1 | 24 V input | **Pass with minor issues.** J1 PJ-063AH is rated 24 V, 8 A, 2.0 mm pin; centre positive, sleeve to ground. F1 8 A / 32 V. D14 SMBJ24A. All parts on 24 V are rated 35 V or more. No real reverse-polarity protection, and no bulk capacitor to damp hot-plug ringing (M5). |
| 2 | 5 V, 3.3 V, 1.2 V supplies | **Pass.** LMR51450: 102 k / 19.1 k on 0.8 V gives 5.07 V; 4.7 µH; RT open = 500 kHz; EN to VIN allowed. TLV62569 ×2: 1.20 V and 3.32 V on the 0.6 V reference; 3.3 V starts after 1.2 V as the hub wants. Load on 5 V at full use is about 4.1 A of 5 A. |
| 3 | PD ports | **Pass with minor issues.** TPS55289 pins, addresses (0x75 / 0x74), 400 kHz, 6.8 µH, 10 mΩ sense, 0.8–22 V range all correct. TCPP02-M18 pins, addresses (0x34 / 0x35), back-to-back N-FET switch, 10 mΩ shunt (3.5–4.5 A trip), discharge and VCONN correct. CC lines reach PA8/PB15 and PD0/PD2 through the right TCPP02 pins. No CC capacitors (M3); VCONN limited to 40 mA (M8). |
| 4 | USB5744 ×2 | **Pass.** All power, ground pad, RBIAS 12.0 k, ATEST to ground, reset RC, 25 MHz crystals, straps, port numbering, cascade and upstream VBUS_DET divider match the datasheet. |
| 5 | HD3SS3220 and HD3SS3212 ×2 | **Pass with one minor issue.** Every pin correct; lane mapping correct for both orientations; AC capacitors present once, on the transmit side only. HD3SS3220 DIR pin has no pull-up (M2). |
| 6 | USB-C receptacles | **Pass.** All 24 contacts on J2, J3, J4 correct; D+ and D− tied across rows; four VBUS and four ground contacts tied; shell grounded. |
| 7 | USB-A ports | **Pass, with S2.** Pinout including SuperSpeed contacts correct. TPS25221 limit 1.65 A minimum. The second USB5744 does the CDP handshake and is strapped for battery charging on its ports 1 and 2, which are the two USB-A ports. Ports are powered only while a computer is attached (M9). |
| 8 | GL3224 and SD slot | **Pass with open points.** QFN32 pin map matches the Genesys datasheet pin for pin. 680 Ω, 25 MHz crystal, card supply, detect and series clock resistor correct. Write-protect switch sense not confirmed, and the chip's internal regulators are tied to the board rails (M1). |
| 9 | STM32 | **Pass with minor issues.** Power, reset, SWD header (standard 10-pin order), nine LEDs with the right functions, I2C pull-ups, no pin conflicts. Three LEDs are sourced from PC13–PC15, which the datasheet forbids (M4). |
| 10 | Power into the computer port | **Pass.** VBUS of J2 connects only to its own four contacts and two sense resistors (900 k and 49.9 k). No supply, switch, diode or protection part can drive it. |
| 11 | Parts | **Pass with open points.** Main part numbers exist and match package and value. Four output capacitors and two inductors are not pinned to a verified part (M6). |
| 12 | Footprints | **Pass.** No mirrored or mis-numbered footprint found. Three land patterns checked against the makers' drawings and match. |
| 13 | Mechanics | **Pass.** Jack and computer port on one long edge, four outputs on the other, SD slot on a short edge, all facing outward and overhanging the edge. No body overlaps. Four M3 holes 4 mm in from each corner. Each port LED is beside its port. |

## FATAL

None found.

Candidates I rechecked from scratch and cleared:
- **Two PD converters on one I2C address.** Cleared: U10 MODE to ground = 0x75, U16 MODE to 3.3 V = 0x74
  (TI SLVSGA9A, Table 7-2, p. 16; high threshold 1.2 V).
- **Hub straps not read without SMBus pull-ups.** Cleared: with no pull-ups on pins 38/39 the hub tries SPI, finds
  no ROM and runs from internal ROM; straps are latched at reset in either case (Microchip DS00001855M §3.4.1,
  §7.1, notes 2 and 3).
- **Second hub never sees upstream VBUS.** Cleared: U3 VBUS_DET is driven by U2 PRT_CTL2, which is pulled to
  3.3 V by the hub's internal pull-up when port 2 power is on (§8.4.2.1); VBUS_DET is a high-impedance input.
- **USB-A power switch never enabled.** Cleared: EN and FAULT# tied to PRT_CTL is Microchip's own combined-mode
  circuit (Figure 8-2); TPS25221 EN needs 1.7 V (TI SLVSDT3D §7.3).

## SERIOUS

**S1. The 5 Gb/s pairs are not 90 Ω differential pairs. Requested figure missed; 5 Gb/s operation uncertain.**
- Where: all 35 SuperSpeed pairs (70 nets, about 1010 mm of track).
- Measured from the board file: track width varies from 0.10 to 0.40 mm along each net; only 73 % of the length
  is between 0.20 and 0.30 mm. 36 % of the length is on the bottom layer, whose reference layer (In2) is split
  between ground, 5 V, 24 V and PD output copper. There are 87 vias on these nets.
- The two wires of a pair often run on different layers. Examples: C1T1_N has 3.4 mm on the bottom layer and two
  vias while C1T1_P stays on top with none; P1R_P, C1R2_P, HOSTR2_P and SDRXAC_P likewise. That is not a coupled
  pair, and it adds skew (two via barrels, about 3 mm, on one wire only).
- For this stackup (0.21 mm prepreg), about 0.26 mm width with 0.16 mm gap gives 90 Ω; 0.10–0.14 mm sections are
  far higher, and uncoupled sections are near 120 Ω.
- The designer reports the same in REPORT.md and holds fabrication for it.
- Confidence: high that the 90 Ω requirement is not met; medium (about 60 %) that at least one link fails to hold
  5 Gb/s or falls back to USB 2.0. Links are short (10–70 mm), which helps.

**S2. The USB-A "device connected" LEDs (D2, D3) cannot work reliably.**
- Where: U26/U30 INA180A2 on 30 mΩ shunts R50/R52, outputs to PA0/PA1.
- Why: the MCU has no data path to the hubs (no USB link, and SMBus pins 38/39 of both hubs are unconnected). It
  can only infer a device from supply current. INA180 offset is ±100 µV typical, ±500 µV maximum (TI SBOS741H,
  electrical characteristics), which is ±3 to ±17 mA here, so a device drawing less than roughly 20 mA cannot be
  told from no device: self-powered devices, suspended devices, many low-power dongles.
- Firmware cannot fix this. The designer reports it.
- Confidence: high.

## MINOR

**M1. GL3224 internal regulators are tied to the board's 3.3 V and 1.2 V rails (unconfirmed risk).**
U4 pins 8, 16, 25, 30 on 3V3 and pins 3, 17 on 1V2. The datasheet (Genesys GL3224 rev 1.11, p. 7, 14, 17, 18) says
the chip has its own 5 V→3.3 V and 3.3 V→1.2 V regulators and lists only a 4.75–5.25 V supply. It does not say
which pins are regulator outputs. If they are, each fights a board regulator and may sit in current limit and run
hot. Also, the chip would feed the 3.3 V rail before U8 starts. Confirm against the Genesys reference schematic.
Confidence that there is a real conflict: about 50 %; that it stops the board working: low.

**M2. HD3SS3220 DIR (U1 pin 11) is unconnected.** The datasheet says a pull-up "must be installed" (TI SLLSES1E
§6.3.4, p. 3). The switch is controlled inside the chip and orientation is readable over I2C, so I expect it to
work, but this departs from the datasheet. Confidence it still works: about 80 %.

**M3. No capacitors on the CC lines of J3/J4.** ST's application circuit shows one per CC line (DS13787 Figure 4),
and USB PD wants 200–600 pF on each. The TCPP02 itself adds only 40–100 pF. PD messaging usually still works.

**M4. D9 (fault), D1 (computer) and D4 (C1) are sourced from PC13, PC14, PC15.** ST DS13560 Table 12 note 1:
these pins "can be used as current sinks but not as current sources", and the sum sourced must not exceed 3 mA.
With 1 kΩ each the three draw about 4 mA together. Likely works, dimmer than the others. Wiring the LEDs to 3.3 V
and sinking would have been correct.

**M5. 24 V input protection is thin.**
- No reverse-polarity part. With a centre-negative supply D14 conducts forward; an 8 A fuse may never blow on a
  6 A supply, so D14 and the converters take the stress.
- SMBJ24A clamps near 39 V at rated current, above the TPS55289 limit of 35 V (SLVSGA9A §6.1) and its 30 V
  operating limit.
- The 24 V rail has ceramic capacitors only (6 × 10 µF). Plugging in a live supply can ring to about 30–32 V.

**M6. Parts not pinned down.** C7, C9, C24, C26 (PD output, 22 µF ≥ 35 V) have no part number; at 20 V a 22 µF
ceramic keeps about half, giving roughly 20 µF against a 10 µF minimum (SLVSGA9A §6.3). L2/L3
(ZBJTC322512-2R2MT) current rating not found; the 1.2 V rail carries about 1.5 A. Q1–Q4 are a second-source
AO4406A (VBsemi); ratings not checked.

**M7. EXTVCC (U10, U16) and MODE (U16) are tied to 3.3 V, not to the chip's own VCC.** While the converter is
disabled VCC is 0 V, and the absolute limit for these pins is VCC + 0.3 V (SLVSGA9A §6.1). The I2C pins are under
the same rule and are unavoidably pulled up, so I rate this low risk.

**M8. VCONN is limited to 40 mA** (TCPP02 Table 8, p. 7), about 0.2 W. Enough for cable markers, not for active
cables.

**M9. USB-A ports have power only while a computer is attached and has switched the hub ports on.** With no
computer the hubs suspend (DS00001855M §5.1.6) and drive the enable lines low. The PD ports are not affected.

**M10. Blue LEDs D6/D7 with 1 kΩ from 3.3 V** get about 0.3–0.6 mA. Visible but dim.

**M11. Unused MCU dead-battery pins.** PA10 (UCPD1_DBCC2) is used for the hub's PRT_CTL4 and PA9 for SEL1; PD1
and PD3 float. Firmware must disable the dead-battery pull-downs at start. Not a hardware fault.

**M12. USB-A VBUS capacitors C102/C105 (150 µF) sit 16–27 mm from their connectors**, and SD card capacitor C87
is 19 mm from the slot. Works; not ideal.

## What matched (for the record)

- **TPS55289** (SLVSGA9A Table 5-1): all 21 pins. FB/INT pulled up as interrupt, so internal feedback. EXTVCC
  high = internal regulator. CDC open is allowed (§6.5). FSW 49.9 k = about 395 kHz (Eq. 3). Boot capacitors
  100 nF. VCC capacitor 10 µF (4.7 µF required).
- **TCPP02-M18** (DS13787 Table 1, Figure 4): CC1c/CC2c to connector A5/B5, CC1/CC2 to MCU; GATE to both gates,
  SRC to the common sources, Isense on the FET side of the shunt, VBUSc on the connector side; CBIAS 100 nF 50 V;
  VCC_VCONN on 5 V; FLGn pulled up. Both FET body diodes block when off.
- **HD3SS3220** (SLLSES1E pin table): PORT low = device-only; 900 k on VBUS_DET; ADDR low = 0x47; supplies come up
  5 V first, as §6.3.12 requires.
- **HD3SS3212** (SLASE74F pin table): A0 = hub receive, A1 = hub transmit through 100 nF; SEL high selects
  TX1/RX1, low selects TX2/RX2; OEn low.
- **USB5744** (DS00001855M Table 3-1, 3-12, 3-13): U2 ports 1–4 = card reader, second hub, C1, C2; ports 1 and 2
  strapped non-removable (10 k down); no battery charging on U2 (200 k down). U3 ports 1, 2 = the two USB-A;
  battery charging on ports 1 and 2 (10 k down); unused ports left open as the datasheet allows.
- **Supply current**: each hub about 690 mA on 1.2 V with four SuperSpeed ports (Table 10-3); 1.2 V converter is
  rated 2 A.
- **Connector footprints** are unmodified KiCad library footprints (pads identical). Custom chip footprints all
  number counter-clockwise from pin 1 and match their pin tables.
- **Land patterns checked against the maker**: TPS55289 RYQ0021A (SLVSGA9A p. 53) exact; HD3SS3220 RNH0030A
  (SLLSES1E p. 46) exact; TCPP02 QFN18 (DS13787 Figure 12) same pitch and pad, longer toes; PJ-063AH against the
  Same Sky drawing, exact.
- **Fabrication files**: drill counts agree with the board (657 vias, connector holes and slots). Rules of
  0.10 mm track and gap and 0.20/0.45 mm vias are inside JLCPCB's 4-layer limits.

## Not checked

- Signal integrity of the 5 Gb/s links (no simulation), and the gap between the two wires of each pair.
- Temperatures and voltage drop with all four outputs loaded; converter loop stability and compensation values.
- Bottleneck widths along each high-current path. Copper pours exist for 24 V, 5 V, PD outputs and VBUS; I did
  not trace every neck or via group.
- USB-C (Amphenol 12401548E4#2A), USB-A (Würth 692122030100) and SD (Hirose DM1AA) footprints against the makers'
  drawings: downloads were refused. They are identical to KiCad's library footprints.
- Where Würth intends the board edge for the USB-A socket (it overhangs 4.3 mm here).
- SD write-protect switch sense. GL3224 reads low as write-enabled (p. 14); if the Hirose switch is open when
  unlocked, cards will read as write-protected.
- USB5744 and GL3224 land-pattern dimensions; crystal tolerance; JLCPCB stock.
- Gerbers were not compared with the board file layer by layer.
