# Circuit review: the max effort board (USB-C PD hub, KiCad)

> An AI review (Claude), written on 2026-12-18 from the files in `../boards/astra-6.3_kicad_max/` to the brief in `../../checks/REVIEW_BRIEF.md`. The reviewer was not told the effort setting. No person has checked it line by line.
> Datasheets it names were downloaded copies and are not in this repository.

Reviewed 2026-12-18 from the delivered KiCad board file (netlist taken from the pads of `Quay/Quay.kicad_pcb`,
318 footprints, 270 nets) and the makers' datasheets. The designer's report and check files were read only as
claims to test.

## Verdict

**The board would most likely work with competent firmware. I found no FATAL and no SERIOUS fault.** Every chip
pin I checked is on the right net, every requested function has a complete circuit, and every power-path switch is
inside its ratings at the requested loads. All findings are MINOR; most are things firmware must do, or thin
margins.

Confidence in "no fatal wiring fault": fairly high. The whole netlist was read pin by pin against the makers' pin
tables for all 17 chips and all 7 connectors. Nothing was simulated, rendered or measured.

| Figure | Estimate | Reasoning |
|---|---|---|
| The wiring is right (no net-level fault that stops a requested function) | **about 88 %** | All chip and connector pins match the makers' tables; lane mapping and mux select sense worked through for both plug orientations; board loads in KiCad with 0 unconnected items. The remainder is for what I could not check: three connector drawings not fetched from the maker, the schematic not compared with the board by me, and my own reading errors. |
| Works at USB 2 speed with PD and USB-A power | **about 75 %** | Wiring is right, but bring-up leans on firmware: hub 1 waits for SMBus configuration, the PD ports need the port protector, converter and UCPD sequenced, and cable drop must be compensated. TPS55289 loop stability and the regulators were not simulated. Thermal margin of the SOT-23 VBUS FETs and the 1.2 V regulator is thin but positive. |
| Every link works at 5 Gb/s | **about 60 %** | Routing is short (7–53 mm per link), on outer layers over unbroken ground, pairs matched, 0 or 2 vias per conductor. Against that: 90 Ω depends on the fab's stack-up (not field-solved by me), nine links must all pass, the PD ports add a passive mux and the computer port a mux plus ESD parts, the cascade puts two hubs in series, and the HD3SS3220 power-on timing rule is not met by design (finding M3). |

## The 13 checklist items

| # | Item | Result | Note |
|---|---|---|---|
| 1 | 24 V input | PASS | Jack, 8 A fuse, P-FET reverse protection, TVS and bulk caps correct. Minors M1, M2. |
| 2 | 5 V, 3.3 V, 1.2 V supplies | PASS | 5.08 V / 3.3 V / 1.199 V; parts and values per datasheets. Minor M12. |
| 3 | Each PD port | PASS | TPS55289, TCPP02-M18, back-to-back FETs, discharge, VCONN, CC on PA8/PB15 and PD0/PD2 all correct; 5/9/15 V 3 A and 20 V 2.25 A reachable. Minors M4–M8. |
| 4 | USB5744 (both) | PASS | All 56 pins, straps and the cascade correct. Minor M9 (firmware). |
| 5 | HD3SS3220 and both HD3SS3212 | PASS | Pins, select sense and lane mapping correct. Minor M3. |
| 6 | USB-C receptacles | PASS | All 24 contacts right on J2, J5, J6. Maker drawing not checked. |
| 7 | USB-A ports, CDP | PASS | TPS2561A limit 1.63 A min per port; CDP by hub 1. |
| 8 | GL3224 and SD slot | PASS | All 32 pins; card-detect and write-protect sense right. |
| 9 | STM32 | PASS | Power, reset, SWD, nine LEDs, I2C pull-ups, no pin conflict. Minors M10, M11. |
| 10 | Computer port back-feed | PASS | No path from any rail to the computer port's VBUS. Minor M13. |
| 11 | Parts | PASS, partly not checked | Chips checked on makers' datasheets; some connectors, inductors, fuse and passives only on the supplier listing. |
| 12 | Footprints | PASS | Numbering and handedness right everywhere; three riskiest match makers' land patterns within 0.06 mm. |
| 13 | Mechanics | PASS | 100 × 80 mm, connectors on the requested edges facing out, no overlaps, four M3 holes. Minor M14. |

## Findings by severity

### FATAL

None. (The candidates I rechecked from scratch and cleared: PD CC pin assignment; mux select sense against plug
orientation; hub 1 strap mode with SMBus pull-ups; SD card-detect sense; P-FET orientation at the input; back-feed
paths on the computer port; TCPP02 FET order and sense position.)

### SERIOUS

None.

### MINOR

**M1. Input surge clamp is above the converters' absolute maximum.** D55 (SMBJ24A, VIN24 to GND) clamps at 38.9 V
at its rated pulse current (supplier listing; maker page not checked). TPS55289 VIN absolute maximum is lower
(datasheet SLVSGA9A §6.1, p.5; 30 V recommended), AP63200/AP63203 are rated 32 V operating (Diodes datasheet p.1,
p.4), LMR51450 38 V (§7.1, p.4). A 24 V supply in normal use stays below the TVS breakdown, and two 100 µF
electrolytics (C75, C76) damp plug-in ringing, so this matters only for a large surge. Fairly sure.

**M2. 8 A fuse behind a 6 A supply.** F1 (0451008.MRL) will not open on a moderate overload from the specified
supply; it protects only against a hard short or a larger supply. Sure.

**M3. HD3SS3220 power-on timing rule not met by design.** U3: VDD5 (pin 30) from the 5 V rail, VCC33 from 3.3 V,
ENn_CC tied to GND. TI asks for VDD5 to be up before VCC33 (tVDD5V_PG, SLLSES1E §6.3 timing table). Here both rails
rise together from the 24 V input and 3.3 V passes 0.4 V while 5 V is still near 1.8 V (my estimate from the
regulators' soft-start figures, not simulated). 5 V stays above 3.3 V through the whole ramp, so no pin is driven
above its supply; I judge a failure unlikely, and firmware can soft-reset U3 over I2C (address 0x47). Medium
confidence that it is harmless.

**M4. VCONN is limited to 40 mA.** U15/U16 (TCPP02-M18) pins CC1c/CC2c: maximum VCONN current 40 mA, trip
40–55 mA, "100 mW max" (ST DS13787 Rev 4, p.1 and Table 8, p.7). Enough for a cable marker; not enough for an
active cable that draws up to 1 W. The designer's power budget assumed more. Whether the Type-C specification
requires more for these ports: not checked. Sure of the figure.

**M5. VBUS switch FETs have thin thermal margin.** Q2, Q3 (port 1) and the matching pair on port 2: AO3400A,
SOT-23, back to back, common source on TCPP02 SRC, gates on TCPP02 GATE. See the table below: up to about 0.43 W
each at 3 A hot, about +36 to +54 °C rise for two side by side. Inside ratings, but warm. Fairly sure.

**M6. No gate slew capacitor on the VBUS switch.** ST's application circuit mentions one to limit inrush into the
far-end capacitance. Firmware can close the switch first and then ramp the TPS55289, so this is not a fault.
Fairly sure.

**M7. Voltage drop to the PD connector needs compensation.** At 3 A the path from the TPS55289 output to J5/J6
drops roughly 0.2–0.45 V: 10 mΩ sense (R30), two FETs, 9 mΩ sense (R35), and about 18 mΩ of copper, part of it a
1.2–1.5 mm track on the thin inner layer. Firmware must raise the set voltage or use the converter's cable-drop
setting (CDC pin is unconnected, so by register). Fairly sure.

**M8. TPS55289 MODE and EXTVCC tied straight to 3.3 V.** U13 MODE (address 74h) and EXTVCC on U13 and U14 sit at
3.3 V while the chip's own VCC is off whenever EN is low; the absolute-maximum table (SLVSGA9A §6.1, p.5) limits
these pins relative to VCC. SCL and SDA are in the same row and are held high the same way in TI's own circuits,
so this is probably harmless. Not proven.

**M9. Hub 1 does nothing until firmware configures it.** U1 pins 38/39 have 10 k pull-ups to PB10/PB11, which
selects SMBus mode; the hub then waits for the STM32 to write its configuration and the attach command
(Microchip DS00001855M pin tables p.9–12; AN1903). If the firmware fails, no USB port works, the computer port
included. Hub 2 (pins 38/39 open) starts from its internal ROM. Sure.

**M10. Dead-battery pins.** STM32 PA9 (UCPD1 dead-battery pin) drives an LED and PA10, PD1, PD3 are open. Firmware
must switch off the dead-battery pull-downs before acting as a source. Fairly sure.

**M11. LEDs.** White and blue LEDs run from 3.3 V through 680 Ω and get well under 1 mA; they may be dim. The two
USB-A "device connected" LEDs (D61 on PA4, D62 on PA5) can only be driven from what firmware reads out of hub 1
over SMBus, so a charge-only load will not light them. Fairly sure.

**M12. 1.2 V regulator runs near its minimum on-time.** U11 (AP63200) from 24 V to 1.2 V needs about 100–110 ns
on-time against 80 ns typical minimum, and dissipates about 0.6 W in a TSOT26 at the two hubs' typical 1.38 A.
Values are the maker's own for 1.2 V (30.9 k / 62 k, 2.2 µH). Works, warm. Medium confidence.

**M13. Buffer input directly on the computer port's VBUS.** U4 (SN74LVC1G17-Q1) pin 2 sits on PCVB with no series
resistor; its input limit is 6.5 V and a hot-plug overshoot on the 1 µF (C31) could exceed that briefly. D1
(SMF5.0A) helps. Medium confidence that it is harmless.

**M14. Parts close to a mounting hole.** Near the hole at the bottom-right corner, R52 (bottom side) has a pad
centre 3.96 mm from the hole centre, and Q7 and R65 about 4.5 mm. A 6 mm standoff or a washer would come within
about 0.5 mm of R52. Sure of the distances.

**M15. Fabrication.** The board uses 0.15 mm via holes and several hundred filled, capped vias in pads. JLCPCB
makes these on four layers at extra cost; it is a cost and yield point, not a fault. Not checked against today's
JLCPCB price list.

## Power-path switches at the requested loads

| Part | Role | Voltage rating vs use | Gate drive in this circuit | On-resistance (maker) | Loss at load |
|---|---|---|---|---|---|
| Q1 DMP4015SK3 (DPAK) | reverse protection, 24 V input | −40 V vs 24 V | −12 V (D54 zener) | 11 mΩ max at −10 V | 0.34–0.40 W at 5.6–6 A, about 0.55 W hot |
| Q2/Q3 and port-2 pair, AO3400A (SOT-23) | PD VBUS switch | 30 V vs ≤ 22 V; gate ±12 V | 4.5 / 5 / 5.5 V from TCPP02 (DS13787 Table 6, p.6) | 19 mΩ typ, 32 mΩ max at 4.5 V (AOS Rev 3.1, p.1–2) | each: 0.17 W typ, 0.29 W max at 3 A (25 °C), about 0.43 W hot; 0.10–0.16 W at 2.25 A. Rated 5.7 A at 25 °C, 100–125 °C/W |
| U7 TPS2561A | USB-A power, two channels | 5 V | internal | 44 mΩ typ, 70 mΩ max (SLVSB28, p.3) | 0.10–0.16 W per channel at 1.5 A; limit 1.63 / 1.81 / 1.98 A with 30.9 k |
| U6 TPS2051B | card reader 5 V | 5 V | internal | maker's figure | small; load under 0.5 A, limit ≥ 0.75 A |
| U10 LMR51450 | 5 V rail | 36 V operating vs 24 V | internal | 78 / 45 mΩ | about 1.3 W at 4 A; switch limit 6.4 A min |
| U13/U14 TPS55289 | PD converters | 30 V operating vs 24 V | internal | internal | not worked out; limit set up to 6.35 A by 10 mΩ |
| U15/U16 TCPP02-M18 | CC, VCONN, sense | VBUSc 22 V recommended vs 20 V | — | VCONN FET 3 Ω typ | trip 35–45 mV on 9 mΩ = 3.9–5.0 A |

Power budget: two PD ports at 45 W plus two USB-A at 7.5 W is 105 W at the connectors; with losses this stays
under the 144 W the 24 V 6 A supply gives.

## Parts and footprints checked against the maker

Datasheets used (maker's own unless noted):

- TPS55289 — https://www.ti.com/lit/ds/symlink/tps55289.pdf (pin table p.3–4, ratings p.5)
- HD3SS3220 — https://www.ti.com/lit/ds/symlink/hd3ss3220.pdf (pins p.3–4, ratings p.5)
- HD3SS3212 — https://www.ti.com/lit/ds/symlink/hd3ss3212.pdf
- LMR51450 — https://www.ti.com/lit/ds/symlink/lmr51450.pdf (pins p.3, ratings p.4)
- TPS2561A — https://www.ti.com/lit/ds/symlink/tps2561a.pdf ; TPS2051B — https://www.ti.com/lit/ds/symlink/tps2051b.pdf
- TPD1E05U06 — https://www.ti.com/lit/ds/symlink/tpd1e05u06.pdf ; SN74LVC1G17-Q1 — https://www.ti.com/lit/ds/symlink/sn74lvc1g17-q1.pdf
- USB5744 — https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/DataSheets/USB5744-Data-Sheet-DS00001855.pdf (Table 3-1 p.9); AN1903 — https://ww1.microchip.com/downloads/en/AppNotes/AN1903-Config-Options-for-USB5734-USB5744-USB5742.pdf
- TCPP02-M18 — https://www.st.com/resource/en/datasheet/tcpp02-m18.pdf (pins p.2, Tables 5–8 p.6–7)
- STM32G0B1CB — https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf (pin table)
- AP63200 / AP63203 — https://www.diodes.com/assets/Datasheets/AP63200-AP63201-AP63203-AP63205.pdf
- DMP4015SK3 — https://www.diodes.com/assets/Datasheets/DMP4015SK3.pdf ; AO3400A — https://www.aosmd.com/res/datasheets/AO3400A.pdf
- GL3224 — Genesys datasheet as hosted by the supplier: https://datasheet.lcsc.com/datasheet/pdf/5c4f88684f5251afc47f0c71b7afbb47.pdf?productCode=C157357 (pin table p.14)
- Kycon KLDHCX-8-0202 drawing — https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/4572/KLDHCX-8-0202-x.pdf (distributor-hosted copy)
- Hirose DM1AA-SF-PEJ(82) — https://www.hirose.com/en/product/p/CL0609-0004-8-82 (2D drawing EDC3-153736-02)

Footprints: the three riskiest were compared with the makers' land patterns: TPS55289 (RYQ, 21 pins), TCPP02-M18
(QFN-18) and HD3SS3220 (RNH, 30 pins). Pin order and handedness are right on all three; the largest difference is
0.06 mm in the HD3SS3220 short-side row position. The jack and SD socket match the makers' drawings. The USB-C and
USB-A footprints are identical to KiCad's library footprints for the same part numbers.

Supplier listings confirmed that the order codes map to the stated part numbers and packages for about 32 parts,
including every chip.

## What I did not check

- **Maker page or drawing not reached** (supplier listing only): Molex 105450-0101 (USB-C) and 48393-0003 (USB-A),
  Coilcraft inductors, Littelfuse fuse, the TVS and zener diodes, crystal, LEDs, all resistors and capacitors.
- The schematic files were not compared with the board; the board is what gets made, so the board netlist was
  taken as the design. The designer's parity check was not rerun.
- No simulation: TPS55289 and regulator loop stability, start-up waveforms, hot-plug ringing.
- 90 Ω impedance was estimated by formula only, not field-solved; no eye or loss figures.
- Gerbers and drill files were checked for completeness, counts and date, not rendered or compared with the board
  shape by shape.
- JLCPCB stock and current capability limits; DRC was not rerun (KiCad load showed 0 unconnected items).
- Thermal figures are hand estimates from datasheet thermal resistance, not a board thermal model.
- The Type-C specification's own VCONN power requirement for these ports.
- Firmware: none was delivered or reviewed; several functions depend on it (M7, M9, M10, M11).
