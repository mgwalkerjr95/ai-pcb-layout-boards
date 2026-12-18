# Circuit review: the low effort board (USB-C PD hub, KiCad)

> An AI review (Claude), written on 2026-12-18 from the files in `../boards/astra-6.3_kicad_low/` to the brief in `../../checks/REVIEW_BRIEF.md`. The reviewer was not told the effort setting. No person has checked it line by line.
> Datasheets it names were downloaded copies and are not in this repository.

Reviewed: `Hub/Hub.kicad_pcb`, `Hub.kicad_sch`, `BOM.csv`, Gerbers, against `prompts/kicad.txt`.
The circuit below was taken from the pads and nets in `Hub.kicad_pcb` (KiCad reports zero schematic-parity
differences, so board and schematic agree). The designer's `Review.md` was treated as claims only.

## Verdict

**The board does not work as delivered: both USB-A ports have no power, because their power switch U7 is drawn
on a package the chip is not made in.** Everything else is wired correctly at pin level (PD ports, hub chain,
computer port, card reader, MCU), but five serious problems would have to be fixed before I would expect a
reliable board, and the designer's own report already says "hold fabrication".

Confidence: high for the fatal finding (about 85 % that it stops the USB-A ports; the facts themselves are
certain). Medium for the board as a whole: I checked every chip pin against the maker's datasheet, but did no
simulation, and a few parts could not be checked (listed at the end).

## Checklist

| # | Item | Result |
|---|------|--------|
| 1 | 24 V input | **Passes with weak protection.** Jack 24 V / 8 A, centre = +. 7 A fuse, SMBJ24A, 50 V capacitors. No reverse-polarity part; TVS clamp is above the converters' absolute maximum (minor 1, 2). |
| 2 | 5 V, 3.3 V, 1.2 V supplies | **5 V and 3.3 V pass. 1.2 V fails at full load**: about 1.06 to 1.09 V at the hub pins, minimum is 1.08 V (serious 1). Feedback values are right: 4.99 V, 3.30 V, 1.20 V. Load on 5 V about 3.5 A of 5 A. |
| 3 | PD ports | **Pass at pin level.** TPS55289 pins, addresses (0x75 / 0x74), 500 kHz, 4.7 µH, 10 mΩ sense, 0.8 to 22 V range all correct. Back-to-back FET switch, TCPP02-M18 for VCONN, discharge and CC protection, CC lines on PA8/PB15 and PD0/PD2. All four voltages reachable. TCPP02 land pattern is off (minor 3); FET part data not checked. |
| 4 | USB5744 ×2 | **Pass, with one serious risk.** Power, RBIAS, reset, crystal, straps, port disable, cascade and BC strap are right. The second hub's VBUS_DET is driven only by the first hub's 50 µA pull-up (serious 2). ATEST left open (minor 4). |
| 5 | HD3SS3220 and HD3SS3212 ×2 | **Pass.** Every pin and both plug orientations map correctly; AC capacitors once, on the hub TX side. HD3SS3220 DIR pull-up missing (minor 5). |
| 6 | USB-C receptacles | **Pass.** All 24 contacts on all three, both rows, D+/D- tied across rows, SBU open, shell to ground. |
| 7 | USB-A ports | **FAIL (fatal 1).** Pinout, SuperSpeed contacts, 1.68 A minimum limit and CDP strap are right, but U7 cannot be fitted. |
| 8 | GL3224 and SD slot | **Pins pass, supply scheme is a serious risk.** The chip's own 3.3 V and 1.2 V regulator pins are tied to the board rails (serious 3). Write-protect switch polarity not checked. |
| 9 | STM32 | **Pass.** Power, reset, SWD header, BOOT0 (shared with SWCLK), nine LEDs, I2C pull-ups 2.2 kΩ, no pin conflicts. Dead-battery pins left open (minor 6). |
| 10 | Back-feed to the computer | **Pass.** No path found. |
| 11 | Parts | **Fails for U7** (part number does not exist). Most other lines have no orderable part number; two parts could not be confirmed (WE05D5UC, AO4400). |
| 12 | Footprints | **Fails for U7; TCPP02 pads 0.25 mm too far out.** All others match their library source; RYQ, RKS and DRR match TI's land patterns. No mirrored parts. |
| 13 | Mechanics | **Pass.** 100 × 80 mm, connectors on the requested edges, facing out and reaching the edge, M3 holes 4 mm from each corner, LEDs beside their ports. 20 V copper sits 0.2 mm from one hole (minor 7). |

## FATAL

### 1. U7 (TPS2561, USB-A power switch) is on a footprint the chip does not come in

- **What:** U7 is "TPS2561DGNR" on `Package_SO:MSOP-10-1EP_3x3mm_P0.5mm_EP1.73x1.98mm`. Nets: pins 2, 3 = V5;
  4 and 10 = K1; 5 and 6 = K2; 7 = LIM; 8 = BOUT; 9 = AOUT; 1 and pad = GND.
- **Why it fails:** TI makes the TPS2561 only in the DRC package, a 3 × 3 mm leadless VSON. There is no DGN
  (MSOP) version, so the part number in the BOM cannot be ordered. The only real part, TPS2561DRCR, has its
  terminals under the body, from about 1.0 to 1.5 mm from the centre. The board's pads start at 1.425 mm and run
  outward to 2.9 mm. The overlap between terminal and pad is 0.025 to 0.125 mm (0.075 mm nominal), against the
  0.6 mm long land TI asks for. Pin order and 0.5 mm pitch do match, so the wiring is right; only the package is
  wrong.
- **Effect:** U7 is the only path from 5 V to J6 and J7 VBUS. Without it neither USB-A port has power, so no
  device attaches: no 5 V / 1.5 A, no CDP, no data on those two ports.
- **Rechecked from scratch:** BOM line, pad coordinates in `Hub.kicad_pcb`, and the datasheet were each read
  again. Firmware cannot fix this.
- **Datasheet:** TI TPS2560/TPS2561, SLVS930C: device table p.1 ("VSON (10) 3.00 × 3.00 mm"), pin drawing §6
  ("DRC Package, 10-Pin VSON"), outline and land pattern DRC0010J, and the orderable list (only DRCR / DRCT).
- **Confidence:** facts certain. About 85 % that the ports are dead; a hand-soldered DRC part might bridge by
  its tips.

## SERIOUS

### 1. The 1.2 V rail reaches the hubs through 0.1 mm tracks and drops below the hubs' minimum

- **What:** net V12 from L3.2 to U3 and U4 (pins 5, 12, 15, 21, 28, 33, 43, 49 on each) and U2 (3, 17). There
  is no copper zone on this net. The whole load passes through 0.1 mm wide tracks in several places, for example
  F.Cu (33.55, 17.45) to (33.55, 20.95) and B.Cu (38.2, 29.9) to (36.9, 31.35).
- **Numbers:** I solved the track network as resistors (35 µm copper, vias taken as zero ohms). With the
  datasheet's typical 688 mA for U3 and an assumed 480 mA for U4 and 60 mA for U2, the drop is 113 to 129 mV at
  U3 and 117 to 142 mV at U4. The regulator is set to 1.199 V, so the pins see about 1.06 to 1.09 V. About
  11 mm of 0.1 mm track carries more than 0.6 A, up to 1.23 A (roughly 350 A/mm²).
- **Why it matters:** USB5744 operating range for VDD12 is 1.08 to 1.32 V. The rail is at or below the minimum
  with all SuperSpeed ports active, before regulator tolerance and copper heating.
- **Datasheet:** Microchip USB5744 DS00001855E §9.2 (VDD12 +1.08 V to +1.32 V), Table 9-3 (688 mA, 4 SS/HS
  ports).
- **Confidence:** medium-high. The U4 current is my estimate; the track widths are measured from the file.

### 2. Second hub's VBUS_DET depends on the first hub's weak internal pull-up

- **What:** U3 pin 35 (PRT_CTL2) → R13 1 kΩ → net LINK_OK → U4 pin 37 (VBUS_DET), with R14 100 kΩ to ground.
- **Why:** when port power is on, PRT_CTL is not driven high; it is an open-drain pin with a 50 µA (typical)
  pull-up. If that pull-up behaves as a resistor (about 66 kΩ), the node sits near 2.0 V. The inputs need 1.9 V
  (VBUS_DET) to count as high, and the same node is U3's own overcurrent input for that port. With normal spread
  in the pull-up the level can fall in the undefined band, which would switch off or never start the second hub,
  and with it both USB-A ports. The datasheet says in terms not to rely on the internal pull-up to drive an
  external load.
- **Datasheet:** DS00001855E Table 3-8 (PU buffer note), §8.4.2.1, Table 9-4 (IS input: VIH 1.9 V, VIL 0.9 V).
- **Confidence:** certain that it breaks the datasheet rule; medium-low that it fails on a given board, since
  the pull-up's real curve is not published.

### 3. GL3224 internal regulators are wired in parallel with the board's 3.3 V and 1.2 V rails

- **What:** U2 pin 15 (VBUS) = V5; pins 8, 16, 25, 30 (AVDD33 / DVDD33) = V33; pins 3, 17 (AVDD12 / DVDD12)
  = V12. V33 and V12 are the board rails from U9 and U10 that also feed both hubs and the MCU.
- **Why:** the GL3224 runs from 5 V alone and makes its own 3.3 V and 1.2 V with on-chip regulators, which come
  out on those pins. Here they are tied to two external buck converters. Whichever source is set slightly higher
  supplies the other's load. The 1.2 V trunk to the hubs passes right by U2 and sags by about 0.1 V there
  (serious 1), so the chip's small regulator would try to hold the rail up for both hubs. Result is unknown from
  the datasheet: at best nothing, at worst the card reader overheats (0.75 W rating) or misbehaves.
- **Note:** the designer never obtained this datasheet (their download is an error page), so U2 was wired
  without it. The signal pins are nevertheless correct.
- **Datasheet:** Genesys GL3224 rev 1.11, ch.1 p.6 and ch.2 p.7 (on-chip 5 V→3.3 V and 3.3 V→1.2 V
  regulators), Table 3.2 p.14, Table 5.2 p.18 (supply 4.75 to 5.25 V only), Table 5.9 p.21.
- **Confidence:** wiring fact certain; medium-low on actual failure.

### 4. The 5 Gb/s pairs are not routed as 90 Ω pairs (requested figure missed)

- **What:** all 35 SuperSpeed pair sections. Track width changes many times along each pair, between 0.10 and
  0.39 mm (for example ARX uses a dozen different widths in 25 mm). About 190 mm of the 950 mm total is 0.10 mm
  wide and 105 mm is 0.39 mm. Two thirds is on the bottom layer, whose reference plane is the 24 V plane, and
  every link changes layer at least once. In several pairs the two legs take different routes (PRX: one leg has
  4 vias and 31.6 mm of track, the other 2 vias and 34.8 mm), so they are matched only on paper.
- **Why:** the request says every 5 Gb/s pair must be a 90 Ω differential pair. The designer's report itself
  says "90 Ω is unverified". Short lengths (10 to 50 mm) mean links may still train, but the requirement is not
  met and there is no margin evidence.
- **Confidence:** high that the figure is missed; not checked whether links would work.

### 5. USB-A "device connected" LEDs work from load current only

- **What:** D7, D8 are driven by the MCU from U5 / U6 (INA180A1, gain 20) across R15 / R16 (20 mΩ) into PA4 /
  PA5. The MCU has no other view of the USB-A ports; the second hub's SMBus pins are not connected.
- **Why:** the amplifier's input offset is up to ±500 µV, which equals ±25 mA in 20 mΩ. A device drawing less
  (a mouse, a keyboard, a suspended or self-powered device) cannot be told from an empty port. The request is an
  LED that shows a device is connected. The designer's report admits this.
- **Datasheet:** TI INA180 SBOS741H, electrical characteristics (VOS ±500 µV max), Table 6-1 for the pinout.
- **Confidence:** medium.

## MINOR

1. **No reverse-polarity protection (J1, F1, D1).** A centre-negative plug forward-biases D1 and every
   converter's body diodes. A 6 A supply may not blow the 7 A fuse. Not asked for in the request.
2. **Surge margin is thin (D1 SMBJ24A, C1, C2, C71… all ceramic).** The TVS clamps near 39 V at rated pulse
   current; absolute maximum is 35 V for U13/U16 (TPS55289 §6.1) and U9/U10 (AP63200), 38 V for U8 (LMR51450
   §7.1). There is no bulk electrolytic to damp hot-plug ringing. My estimate for a normal hot-plug is 30 to
   32 V, so probably safe, but unproven.
3. **TCPP02-M18 land pattern (U12, U15) is 0.25 mm too wide per side.** Pads are centred 1.80 mm from the chip
   centre; ST's drawing puts the outer pad edge at 1.80 mm (3.60 mm overall), so the centre should be 1.55 mm.
   Only 0.2 mm of each 0.4 mm lead sits on copper. It will probably solder, but joints are weak. (DS13787 Rev 4,
   Fig. 12, p.20.)
4. **USB5744 ATEST (U3.52, U4.52) is open.** The datasheet says it "must always be connected to ground"
   (Table 3-6).
5. **HD3SS3220 DIR (U1.11) has no pull-up.** The datasheet says a pull-up "must be installed" (pin table and
   §6.3.4). The block diagram suggests the mux is switched internally, so SuperSpeed probably still works in
   both orientations, but this is against the datasheet.
6. **STM32 dead-battery pins PA9, PA10, PD1, PD3 are open.** Table 12 note 4: a pull-down may then appear on
   the CC pins at reset until firmware clears it. Firmware can fix it; tie them to ground.
7. **20 V copper beside a mounting hole.** The QBUS zone (port C2 VBUS) on the top layer comes within 0.2 mm
   of the edge of H4 at (96, 76). A screw head or standoff sits on it with only solder mask between.
8. **One 0.2 mm via per power pad.** Each TPS55289 VIN and PGND pin (U13.7, U13.9, U16.7, U16.9), every input
   and output capacitor pad, and D1 reach the planes through a single via; the 24 V plane and ground plane are
   1.07 mm apart. F1 feeds the 24 V plane through three vias (about 1.7 A each at full load). This goes against
   TI's layout advice and will raise switching noise; not simulated.
9. **5 V converter output network (U8).** About 76 µF nominal on a 10 V rating, roughly 35 to 45 µF at 5 V,
   against 2 × 33 µF after derating and a 33 pF feed-forward capacitor in TI's Table 9-2. L1 is 6.8 µH against
   4.7 µH. Likely stable, not checked.
10. **1.2 V converter (U10)** uses 6.8 µH where the AP63200 table gives 2.2 µH, and runs near its 80 ns
    minimum on-time (about 100 ns at 24 V in).
11. **LED current.** 1 kΩ from 3.3 V gives the blue LEDs (D10, D12) well under 1 mA; they will be dim.
12. **D7 sits midway between J6 and J7** (2.4 mm from each), so it is not obvious which port it belongs to.
13. **Parts list.** Most lines carry a value only and "unverified / sourcing exception". "LMR51450DRR" is not
    an orderable number (LMR51450SDRRR or LMR51450FNDRRR). 31.2 kΩ (R22) and 900 kΩ (R1) are not standard
    values. J1's shield tabs are left unconnected.
14. **Fabrication.** 841 vias of 0.2 mm drill / 0.4 mm pad, 0.1 mm track and gap, and via-in-pad that needs
    filled and capped vias. Within JLCPCB's limits but at the fine end and at extra cost.

## What checks out (taken from the board file and the makers' datasheets)

- **Computer port (J2, U1).** HD3SS3220 strapped as UFP (PORT low), enabled, GPIO mode. The HOST net touches
  only J2's four VBUS contacts, R1 (900 kΩ to VBUS_DET) and R2 (22 kΩ into a 33 kΩ divider, 3.0 V at U3
  VBUS_DET and the MCU). No switch, regulator, capacitor or diode connects to it. CC is Rd only, D+/D- go
  straight to the hub, SuperSpeed TX is AC-coupled. The worst case is an MCU pin driven high by a firmware
  error: 0.15 mA through 22 kΩ.
- **PD ports.** TPS55289: EN and EXTVCC high, MODE low on U13 and high on U16, DITH grounded, FSW 39.2 kΩ
  = 501 kHz, VCC 4.7 µF, boot capacitors to the right switch nodes, ISP at VOUT and ISN after the 10 mΩ
  resistor, FB/INT pulled up to the MCU. TCPP02-M18 matches ST's Figure 4: common-source FET pair, SRC on the
  common source, Isense and VBUSc across 10 mΩ (trip 3.5 to 4.5 A), CBIAS 100 nF, addresses differ.
  VBUS sense divider gives 2.6 V at 20 V.
- **Hubs.** U3 ports: 1 card reader, 2 second hub, 3 and 4 the PD ports. U4 ports 1 and 2 the USB-A sockets,
  3 and 4 disabled by tying D+/D- to 3.3 V. U4 CFG_BC_EN = 10 kΩ to ground = battery charging on ports 1 and
  2, so the USB5744 answers the CDP handshake. SPI/SMBus pins open, so the straps are read from the pins.
- **Muxes.** U11 / U14 match TI's Figure 8 pin for pin; SEL goes to the MCU with a pull-down.
- **STM32G0B1CBT6.** LQFP48 general-purpose pinout (pin 30 = PC6, 31 = PC7). UCPD1 on pins 28 / 27, UCPD2 on
  38 / 40, I2C1 on PB6 / PB7, six ADC inputs on PA0 to PA5, SWD on PA13 / PA14.
- **KiCad checks.** I reran DRC with schematic parity on a scratch copy: 0 violations, 0 unconnected, 0 parity
  issues. Rules are 0.1 mm clearance and track, one net class.
- **Files.** Schematic PDF, BOM, placement file, 4 copper layers, masks, paste, silk, outline, plated and
  non-plated drill files are present and dated with the board.

## Not checked

- AO4400 (Q1 to Q4): maker's datasheet could not be downloaded. Its 30 V rating, gate limit and on-resistance at
  the TCPP02's 4.5 to 5.5 V gate drive are unconfirmed.
- WE05D5UC (D13 to D54, 42 pieces on every SuperSpeed and USB 2.0 line): I could not find or confirm this part
  number or its capacitance. If it is an ordinary 5 V diode of several picofarads, the 5 Gb/s links fail.
- Molex 105450-0101, Würth 692122030100 and Hirose DM1AA footprints against the makers' drawings (drawings not
  obtained). They are KiCad's stock footprints, unchanged. SD write-protect switch polarity not checked.
- Exposed-pad sizes of the USB5744 and GL3224 packages (drawings are images in the datasheets).
- Converter loop stability, thermal rise, switch-node ringing, hot-plug surge, short-circuit behaviour.
- Differential impedance by field solver, eye diagrams, return paths.
- Whether U3 pin 32 (PRT_CTL4 / GANG_PWR), which goes to an MCU pin, is read as a gang-mode strap.
- JLCPCB stock and prices; SMBJ24A clamp figure is from the standard series table, not re-fetched.
- Firmware.
