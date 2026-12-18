# Circuit review: the extra high effort board (USB-C PD hub, KiCad)

> An AI review (Claude), written on 2026-12-18 from the files in `../boards/astra-6.3_kicad_xhigh/` to the brief in `../../checks/REVIEW_BRIEF.md`. The reviewer was not told the effort setting. No person has checked it line by line.
> Datasheets it names were downloaded copies and are not in this repository.

Reviewed from `Atlas/Atlas.kicad_pcb` (pad-to-net list, footprints, tracks and zones read with KiCad's Python on a
scratch copy) and the makers' datasheets. The designer's README, audit and DRC were treated as claims.

## Verdict

**No FATAL fault found. One SERIOUS risk (24 V margin on the 3.3 V regulator). The wiring is right as far as I could
check it.** With competent firmware I expect this board to work.

| Question | Estimate | Reasoning |
|---|---|---|
| The wiring is right | about 85% | Every pin of every chip and connector was compared with the maker's pin table and no error was found. The remainder covers what I could not check against a maker drawing (USB-C and USB-A contact positions, GL3224 regulator pins) and errors I may have missed. |
| Works at USB 2 speed with PD and USB-A power | about 70% | Wiring right, minus: 24 V hot-plug margin on U3, USB-C pin holes smaller than the stock pattern, untested converter loop and heat at full load. USB-A ports also need firmware to start hub U6 over SMBus. |
| Every link works at 5 Gb/s | about 50% | Routing is short (longest hub-to-connector run about 46 mm), references are solid, coupling capacitors and mux lane mapping are right. Loss comes from nine links times two orientations all having to pass, a 0.4 mm-pitch mux on a shifted land pattern, vias in pads, and no measured impedance. |

Confidence in the "no FATAL" statement: high for wiring, medium for assembly fit.

## Checklist

| # | Item | Result |
|---|---|---|
| 1 | 24 V input | Jack PJ-063AH rated 24 V 8 A, centre positive, land pattern matches the maker drawing. Fuse 7 A, P-FET reverse protection wired correctly, TVS present. **U3 (TPS54202) sits directly on 24 V with 28 V operating / 30 V absolute limits: SERIOUS risk.** Other parts on 24 V are rated 35 V or more. |
| 2 | 5 V, 3.3 V, 1.2 V | Feedback values give 5.08 V, 3.30 V, 1.20 V. Load fits: 5 V about 4.0–4.2 A of 5 A; 1.2 V about 1.4 A typ of 2 A; 3.3 V well under 2 A. LMR51450 output filter differs from TI's table (minor). |
| 3 | PD ports | TPS55289 pins, addresses (0x74/0x75), boot, sense, compensation, range all correct. Back-to-back 30 V FETs driven by TCPP02-M18, discharge in both chips, CC through TCPP02 to the right UCPD pins, dead-battery pins left open. All four voltages reachable. VCONN limited to about 40 mA (minor). |
| 4 | USB5744 ×2 | Power, ground, RBIAS 12 k, ATEST, reset, crystal, straps, port disable, VBUS_DET, cascade, port power all correct. U6 is strapped to SMBus mode and waits for firmware. |
| 5 | Muxes | HD3SS3220 and both HD3SS3212: every pin correct, lane mapping correct for both orientations, 18 coupling capacitors once each on transmit pairs. |
| 6 | USB-C receptacles | All 24 contacts correct on all three; D+/D− tied across rows. Contact positions equal KiCad's stock footprint for this part; maker drawing not checked. |
| 7 | USB-A | Pinout correct including SuperSpeed contacts. TPS2069C 1.5 A switches. CDP handshake is done by hub U6, strapped for ports 1 and 2. |
| 8 | Card reader | GL3224 pins, supplies, card supply, clock, detect and write-protect all work. Footprint names two switch pads the wrong way round but the circuit still works. |
| 9 | STM32 | Power, reset, SWD, nine LEDs with the right functions, I2C pull-ups on both buses, no pin conflicts. |
| 10 | Back-power into computer | No path found. |
| 11 | Parts | All checked part numbers exist and match package and value. Several not checked (listed below). |
| 12 | Footprints | Numbering and handedness correct on every chip and connector checked. Three land patterns compared with drawings: TPS55289 exact, TCPP02 good, HD3SS3220 shifted 0.1 mm outward (minor). |
| 13 | Mechanics | 100 × 80 mm, M3 holes at 4 mm from each corner, connectors on the requested edges facing out, no same-side body overlaps, port LEDs beside their ports. |

## FATAL

None found.

## SERIOUS

**S1. U3 TPS54202DDCR (3.3 V) is fed straight from the 24 V rail (U3.3 = VIN24).**
- Datasheet: TPS54202, Recommended Operating Conditions VIN 4.5–28 V; Absolute Maximum VIN 30 V
  (https://www.ti.com/lit/ds/symlink/tps54202.pdf, sections 5.1 and 5.3).
- Protection: D2 SMBJ24A has 24 V stand-off, breaks down at 26.7–29.5 V and clamps near 38.9 V at rated pulse
  current, so it cannot hold the rail under 30 V. Input bank is seven 10 µF ceramics plus one 47 µF electrolytic
  (C1); my estimate of live-plug ringing is 29–31 V.
- Effect: U3 powers the MCU and both hubs; if it fails the board is dead. TPS55289 (35 V abs) and LMR51450 (36 V
  operating) have more room.
- How sure: the ratings are certain; that it actually fails in use, roughly 1 in 3 over the product's life. Not
  measured. Fix: feed U3 from the 5 V rail as U2 already is, or use a 36 V-class part.

## MINOR

1. **USB-C B-row holes reduced to 0.35 mm finished** (J2, J5, J6; 36 holes). KiCad's stock footprint for this
   Amphenol part uses 0.40 mm. With JLCPCB hole tolerance the pins may be tight or not enter. Maker drawing not
   checked, so this could be worse than minor. Second locating hole changed from a 0.95 × 0.65 slot to a round
   0.77 mm hole.
2. **HD3SS3220 land pattern (U4) sits 0.1 mm too far out.** Pads centred at ±1.296 / ±2.296 mm; TI drawing
   RNH0030A (4221819/B) gives ±1.2 / ±2.2 mm with 0.2 mm wide pads. Only about 0.2 mm of each 0.3 mm lead lands on
   copper, and pads are 0.25 mm wide on 0.4 mm pitch. Likely solderable, lower yield.
3. **Hub U6 (USB-A ports) is strapped for SMBus** (R24, R25 10 k pull-ups) and waits indefinitely for the MCU to
   configure it and send attach (USB5744 DS00001855M section 5.1.5). USB-A data, power and CDP are dead without
   firmware. Firmware fixes it.
4. **TPS55289 MODE (U13.2) and EXTVCC (U13.21, U16.21) are tied to the system 3.3 V rail**, not to the chip's own
   VCC as in TI's typical circuit. When EN is low, VCC is off and these pins exceed the "VCC + 0.3 V" row of
   Absolute Maximum Ratings (SLVSGA9A 6.1). Damage unlikely; not as the maker draws it.
5. **VCONN is limited to about 40 mA (0.2 W).** TCPP02-M18 Table 8: VCONN FET 40 mA max, trip 47 mA typ. Fine for
   cable markers and for 3 A ports; active cables that need more will not be powered.
6. **LMR51450 output filter** is 6.8 µH, 3 × 22 µF 10 V, no feed-forward. TI Table 9-2 gives 4.7 µH, 66 µF after
   derating, 33 pF + 1 k for 5 V at 500 kHz. Loop margin unverified.
7. **PD VBUS path drops about 0.2 V at 3 A** (two 10 mΩ shunts, two FETs, traces). The whole 3 A passes two
   0.2 mm vias and a 0.97 mm half-ounce inner trace about 12 mm long (about 14 mΩ), landing on pin B4 only. Works;
   firmware should use the TPS55289 cable-drop setting. Runs warm.
8. **SD slot switch pads.** Hirose drawing EDC3-153736-02: pad at 9.2 mm is card detect, 18.15 mm is write
   protect, 20.75 mm is common. The footprint grounds the 9.2 mm pad and sends the 20.75 mm pad to the reader's
   detect pin. Detect and write-protect still read correctly because both switches close to the same node. The
   three switch pads are also about 0.5 mm inboard of the drawing.
9. **USB-A "device connected" LEDs** (D13, D14) rely on hub link state read over SMBus; a charge-only device is
   not seen. Blue PD LEDs (D16, D18) run from 3.3 V through 330 Ω and may be dim (LED datasheet not checked).
10. **5 V-stand-off ESD diodes on 5.08 V rails** (D6, D7 on USB-A VBUS, D5 on computer VBUS); SMBJ24A stand-off
    equals the nominal input. Leakage only.
11. **Bottom-side ESD diodes sit inside the outlines of through-hole connectors** (for example D19–D22 under J5,
    about 0.1 mm from pin pads). Awkward for soldering the connector pins.
12. **Connectors overhang the board edge**: jack about 0.7 mm, USB-C 0.8 mm, USB-A 1.2 mm, SD slot about 1.3 mm.
    Normal for these parts; matters for panelling.
13. **Build cost and process**: 687 vias at 0.2 mm drill, some in pads, need the filled-and-capped option.

## Detail behind the checklist

**Supplies.** LMR51450 pinout matches TI Fig 6-1 (SW 1–3, BOOT 4, PG 5, RT 6, FB 7, AGND 8, EN 9, VIN 10–12, pad
13). FB 100 k / 18.7 k with 0.8 V reference gives 5.08 V. EN to VIN is allowed (section 7.2). TPS54202: 0.596 V
reference; 10.2 k / 10 k gives 1.204 V, 45.3 k / 10 k gives 3.296 V. U2 EN floats (allowed); U3 EN is half of
5 V, so 3.3 V follows 5 V. USB5744 draws 688 mA typ on 1.2 V each with four SuperSpeed ports (Table 10-3).

**Input.** Q1 AOD409 (−60 V, 26 A): drain to fuse, source to load, gate to ground through 47 k, 12 V zener cathode
on the source. Diode symbol pin 1 is the cathode; D1, D2, D8, D9 and all LEDs are the right way round. Full-load
input is about 5.1 A.

**PD port chain** (port 2 identical): TPS55289 VOUT/ISP → R35 10 mΩ → ISN → Q2 drain; Q2 and Q3 sources and gates
common to TCPP02 SRC and GATE; Q3 drain → Isense → R33 10 mΩ → VBUSc and the receptacle. Trip about 4.2 A typ
(Table 6: 42 mV). TCPP02 rated 22 V operating, 24 V absolute on VBUSc; AO4406A 30 V. CC: J5.A5 → CC1c (13),
J5.B5 → CC2c (11); CC1 (2) → PA8, CC2 (4) → PB15; port 2 → PD0, PD2. LQFP48 pin numbers match ST Figure 5.
TPS55289 output is off until firmware sets OE (register 06h default 0).

**Mux lane mapping.** HD3SS3212: A0 to hub receive, A1 to hub transmit through capacitors; SEL high joins port C =
TX1/RX1 (A2/A3, B11/B10), SEL low joins port B = TX2/RX2 (B2/B3, A11/A10). HD3SS3220: TX (6, 7) to hub transmit,
RX (9, 10) to hub receive, TX1/RX1/TX2/RX2 to the matching contacts, CC1 (2) to A5, CC2 (1) to B5; PORT low (UFP),
ADDR low (0x47), VBUS_DET through 900 k. Several pairs are polarity-swapped, which USB 3 allows. D+ and D− are
straight on all seven USB 2 links.

**Hubs.** U5: no charging (200 k down), ports 1 and 2 non-removable (10 k down), port 1 = reader, 2 = U6,
3 and 4 = USB-C. PRT_CTL2 drives U6 VBUS_DET. PRT_CTL3/4 go to MCU inputs only. U6: charging on ports 1 and 2
(10 k down), ports 3 and 4 disabled with D+ and D− to 3.3 V. Upstream VBUS_DET divider 49.9 k / 100 k as the
datasheet asks.

**Back-power.** The computer VBUS net holds only C21, D5, R11 (to HD3SS3220 VBUS_DET) and R12 (to the divider):
no source. HD3SS3220 is hard-strapped as a sink, so no pull-up current or VCONN on CC unless firmware overrides
it by I2C. All protection diodes go to ground.

**5 Gb/s routing.** Pairs are 0.246 mm / 0.154 mm gap on outer layers over ground fill 0.21 mm away; my estimate
is about 90 Ω. No pair crosses a cut in its reference plane except RX2 at each PD receptacle, which passes over the
0.67 mm VBUS feed for under 1 mm. At most three vias per net. Connectivity check on the saved fill: 0 unconnected.

## Parts checked against the maker

| Part | Result | Source |
|---|---|---|
| LMR51450SDRRR | exists, WSON-12, 5 A | https://www.ti.com/lit/ds/symlink/lmr51450.pdf |
| TPS54202DDCR | exists, SOT-23-6, 2 A, 28 V | https://www.ti.com/lit/ds/symlink/tps54202.pdf |
| HD3SS3220RNHR | exists, 30-pin 2.5 × 4.5 mm | https://www.ti.com/lit/ds/symlink/hd3ss3220.pdf |
| HD3SS3212IRKSR | exists, 20-pin RKS | https://www.ti.com/lit/ds/symlink/hd3ss3212.pdf |
| TPS55289RYQR | exists, 21-pin RYQ, 30 V in, 0.8–22 V out | https://www.ti.com/lit/ds/symlink/tps55289.pdf |
| TPS2069CDBVR | exists in SOT-23-5, 1.5 A, enable high, limit 1.7–2.5 A | https://www.ti.com/lit/ds/symlink/tps2001c.pdf |
| USB5744-I/2G | exists, 56-VQFN 7 × 7 mm; land pattern matches Fig 11-3 | https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB5744-Data-Sheet-DS00001855.pdf |
| TCPP02-M18 | exists, QFN-18 3.5 mm | https://www.st.com/resource/en/datasheet/tcpp02-m18.pdf |
| STM32G0B1CBT6 | exists, LQFP48 | https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf |
| GL3224-OIY04 | QFN-32 pinout matches; read from a copy of the Genesys datasheet hosted by LCSC, maker's site not reached | https://datasheet.lcsc.com/datasheet/pdf/5c4f88684f5251afc47f0c71b7afbb47.pdf |
| PJ-063AH | 24 V, 8 A, 2.0 mm pin; land pattern matches | https://www.sameskydevices.com/product/resource/pj-063ah.pdf |
| DM1AA-SF-PEJ(82) | contact pads match; switch pads see minor 8 | https://www.hirose.com/en/product/p/CL0609-0004-8-82 |
| AOD409 | −60 V, 26 A, TO-252 | https://www.aosmd.com/res/datasheets/AOD409.pdf |
| AO4406A | 30 V, 13 A, 15.5 mΩ at 4.5 V, SO-8 | https://www.aosmd.com/res/datasheets/AO4406A.pdf |
| 12401548E4#2A, 48393-0003 | **not checked**: Amphenol and Molex sites refused the download. Pad positions equal KiCad's stock footprints for these two parts. | — |
| Inductors, capacitors, resistors, crystals, LEDs, fuse, TVS and ESD diodes, header | **not checked** against maker pages | — |

## Not checked

- Amphenol and Molex connector drawings (pin fit, hole sizes, shell slots, board-edge position).
- Which GL3224 pins are the internal regulator outputs; the datasheet only says 5 V is the single supply.
- Gerbers and drill files against the board file, beyond matching hole counts; placement file rotations; BOM
  line-by-line; schematic sheets against the board (the board file was taken as the truth).
- Converter loop stability, ripple, and heat at full load (no simulation). TPS55289 and LMR51450 will each
  dissipate roughly 1–2 W.
- Measured impedance, eye quality, crosstalk; USB 2 pair geometry.
- Land patterns for inductors, electrolytics, crystals, SOT and SO packages beyond pin order.
- JLCPCB stock and limits beyond the project's rule values (0.1 mm track and gap, 0.2 mm via drill, 0.4 mm via pad).
