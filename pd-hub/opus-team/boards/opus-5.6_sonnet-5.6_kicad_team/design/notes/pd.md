# PD agent notes: `mcu`, `pdport1`, `pdport2`, library `hub_pd`

Files: `design/blocks/{mcu.py,pdport.py,pd_place.json}`, `hw/lib/hub_pd.*` (rebuild with `work/pd/mklib.py`),
placement check `work/pd/place_check.py`. Sheets pass `gen_sch.py --only` with 0 netlist mismatches.
Sources (in `work/pd/ds/`): TCPP03-M20 DS13618 r5, STM32G0B1 DS13560 r6, AN5225 r7, AN2606 r71, HD3SS3212 SLASE74F,
CSD17578Q3A SLPS525A, ESDAxxP DS14419 r4; in `work/pd/dl_vconn/`: RT9742 DS9742-08, 1N4007WS (MDD); Type-C R2.0
(`work/ext/usbc/c20.txt`).

## 1. PD port (x2, identical)

### Parts
| ref (port 1) | part | LCSC |
|---|---|---|
| U501 | TCPP03-M20 (**JLC stock 69, under 100: order early**) | C3662955 |
| U502 | HD3SS3212IRKSR (verified orderable, -40..85 C) | C544517 |
| Q501, Q502 | CSD17578Q3A, 30 V, 9.4 mOhm max at Vgs 4.5 V, VSON 3.3x3.3 | C205986 |
| R501 | 10 mOhm 1% 0805 0.5 W (TA-I RLM10FTSMR010) | C163089 |
| D504 | ESDA25P35-1U1M (ST), 22 V stand-off, VBR 24.6 V, 41 V at 35 A 8/20us | C1974707 |
| U503, U504 | RT9742QGJ5 load switch, 0.5 A class, TSOT-23-5 (2nd source AP2151WG-7 C110464, same pinout, no discharge) | C426470 |
| D505, D506 | 1N4007WS (MDD), silicon 1 A 1 kV, SOD-323 | C193404 |
| D501-503 | TPD4E05U06 (DATA agent's choice) | C138714 |
| J501 | Amphenol 12401832E402A, both rows SMT (lead) | C464604 |

### Power path
VPDn -> Q501 (drain VPD) -> common source -> Q502 (drain to shunt) -> R501 -> VBUS_Cn. Gates on GDPg, common source on GDPs.
Sense: VBUSc = connector side of R501, ISENSE = FET side (DS13618 fig 4). Consumer driver unused: **GDCg open, GDCs to GND**
(ST moderator's answer on community.st.com, thread 169116; not in the datasheet).
* Loss at 3 A: (2 x 9.4 + 10) mOhm x 9 = **0.26 W** max at 25 C (0.24 W typ); FET Rds rises when hot.
* OCP: 35/42/45 mV over 10 mOhm = **3.5 / 4.2 / 4.5 A**, 3-8 us, latched; recovery by I2C word (DS13618 tables 14, 15).
* IANA = I x 10 mOhm x 42 = 1.26 V at 3 A (gain 39..45, offset +/-2 mV, i.e. +/-0.2 A uncalibrated).
* OVP: Vsense 10k/560 -> 1.16 V x 18.86 = **21.9 V** (20.7..23.6 V). Hardware limit only; negotiated-voltage checks are firmware.
* VBUS ADC: 100k/10k -> VBUS/11 (1.82 V at 20 V, 2.0 V at 22 V), 100 nF.
* Connector-side capacitance 2.2 uF/50 V + 100 nF (ST: 2.2 uF on VBUSc is mandatory). The converter side (**>= 10 uF on VPDn,
  POWER sheet**) joins when the FETs close. The cSrcBulk figure was not checked against the USB-PD specification itself.
* Discharge: TCPP03 internal 2.5 kOhm via I2C (10 uF < 220 ms); the TPS55289 can also discharge VPD.
* TVS: clamps above the TCPP03's 24 V abs max during a large surge; it is the part ST uses on X-NUCLEO-DRP1M1.

### TCPP03 control
* VCC_VCONN from **+5V** (must stay <= 5.5 V), 100 nF + 1 uF. ENABLE (from MCU, 100k pull-down) also sets the I2C level (3.3 V).
* FLGn: open drain, both ports and the four VCONN switch FLG pins on one net `PD_FLG_N` (10k R216 on the MCU sheet).
  In off/low-power mode a TCPP03 pulls FLGn low just because it sees VBUS; in normal mode it means OVP/OCP/OTP.
* I2C: port 1 **0x34** (I2C_ADD = GND), port 2 **0x35** (I2C_ADD = 3V3), 7-bit.
* CC: CC1c/CC2c to receptacle with 330 pF each; CBIAS 100 nF/50 V (needed for +/-8 kV); CC OVP 5.75 V, pins tolerate 24 V.
* TCPP03's own VCONN switches are **unused** (40 mA max, OCP 47 mA: far below the 1 W required). VCC_VCONN stays on
  +5V because it also biases the VBUS OCP.

### VCONN (USB Type-C R2.0 tables 4-4, 4-5: a source with TX/RX must supply 1 W, 3.0..5.5 V)
Per CC line: +5V -> RT9742QGJ5 (EN = `PDn_VCONN1_EN` / `VCONN2_EN`, 100k pull-down) -> 1N4007WS -> CCx on the connector
side of the TCPP03. 100 nF on each switch output, 10 uF at the two inputs.
* **Voltage at 1 W:** +5V (about 4.98 V worst) - 0.33 A x 70 mOhm - Vf (1.1 V max at 1 A, used as the bound) =
  **>= 3.8 V** against 3.0 V required. Light load: <= about 4.8 V, under the STM32 FT_c 5.0 V operating / 5.5 V abs max
  and the TCPP03 CC OVP (5.5 V min). The CC switch of the TCPP03 stays closed, so the MCU CC pin does see this.
* **Why silicon, not Schottky:** a Schottky that carries 0.33 A leaks up to hundreds of uA (B0530WS: 500 uA at 30 V,
  25 C), which would upset the 330 uA Rp levels on the other CC line, and its light-load drop would put > 5.0 V on the
  MCU pin. 1N4007WS: IR 5 uA max at 1000 V (50 uA at 125 C), Cj 5 pF, Vf higher but the margin allows it.
* **CC load when off:** the diode is reverse biased, so switch, output capacitor and discharge resistor are isolated
  (spec: VCONN bypass must not load CC). Adds about 5 pF to the 330 pF (cReceiver 200..600 pF); zOPEN unaffected.
* **CC shorted to 20 V VBUS:** the diode blocks; leakage goes to GND through the switch's 100 Ohm output discharge.
* **Current limit:** 0.6..0.8 A, soft start 1.5 ms typ, FLG after 10 ms (to `PD_FLG_N`); spec allows latch-off.
* **Discharge (firmware):** the TCPP03 discharge only acts on a pin its own switch used, so use the MCU: after EN low,
  make that line's UCPD pin (PA8/PB15/PD0/PD2) a GPIO open-drain low until it is below 800 mV (a few ms is plenty for
  the 400 pF here), Rp stays on the other line. Rdch = pin Ron + CC switch 0.7 Ohm: the datasheet only bounds it
  (<= about 200 Ohm from VOL), so the 30 Ohm spec minimum is expected but **not guaranteed by ST**.
* **Bulk on +5V:** a VCONN source shared with other outputs needs VBUS-class bypass (>= 120 uF). +5V has 6 x 22 uF
  ceramic (132 uF nominal, less at bias); the POWER agent added a 100 uF polymer, C120 (`power_place.json` block
  `bulk5`), to sit near the VCONN switches.

### Behaviour in the fault cases
| case | what the hardware does |
|---|---|
| 24 V absent | TCPP03 unpowered: gate off, 5.1k-equivalent dead-battery Rd on both CC (DS13618 table 12) |
| External charger plugged in (unpowered or blank) | It sees Rd and may apply 5 V to VBUS_Cn. Q502 body diode blocks it: nothing flows into VPD or the board rails. Only the sense dividers/TCPP see it |
| External source while running | Firmware presents Rp: a Type-C charger (also Rp) does not attach. Rule: close the gate only after Rd is detected AND VBUS reads vSafe0V |
| VBUS short | OCP opens both FETs in 3-8 us, FLGn low, latched; TPS55289 current limit is the second line |
| Blank MCU | TCPP_EN low (pull-down) -> gate driver off; BB_EN low -> VPD off; VCONN switches off; mux OE# high. VBUS stays off |

### SuperSpeed mux
Port A = hub, port B = receptacle TX2/RX2, port C = receptacle TX1/RX1; channel 0 = RX, channel 1 = TX (A0/A1 = SSRX/SSTX).
**SEL = 1: TX1/RX1 (plug detected on CC1). SEL = 0: TX2/RX2 (CC2).** OE# has 10k pull-up (off until firmware), SEL 100k pull-down.
TX AC caps 100 nF between mux and receptacle; no caps on RX.
Pin order follows the layout (SLASE74F table 1 note): both pairs are P-to-"n"-pin on ports A and C (so A-C is straight)
and straight on port B, so **the TX2/RX2 pairs are polarity inverted end to end** (allowed by USB 3.x).
Common mode (mux limit 0..2 V): the USB5744 SuperSpeed PHY runs from 1.2 V, so its TX common mode should be well under 2 V.
**Inferred; the USB5744 datasheet gives no TX common-mode figure.** RX is terminated to ground in the hub.

## 2. MCU (STM32G0B1CBT6, C2847904, stock symbol checked pin-by-pin against DS13560 table 12)

| pin | port | net | pin | port | net |
|---|---|---|---|---|---|
|1|PC13|BB_INT_N|25|PB13|PD2_TCPP_EN|
|2|PC14|HUB_RST_N|26|PB14|LED_C1|
|3|PC15|BB_EN|27|PB15|PD1_CC2|
|4|VBAT|+3V3|28|PA8|PD1_CC1|
|5|VREF+|+3V3|29|PA9|LED_HOST|
|6|VDD/VDDA|+3V3|30|PC6|LED_C2_PD|
|7|VSS/VSSA|GND|31|PC7|PD1_TCPP_EN|
|8|PF0|PD1_VCONN1_EN|32|PA10|PD1_MUX_OE_N|
|9|PF1|PD1_VCONN2_EN|33|PA11|PD_FLG_N|
|10|PF2-NRST|NRST|34|PA12|NC|
|11|PA0|PD1_VBUS_SNS|35|PA13|SWDIO|
|12|PA1|VIN_SENSE|36|PA14-BOOT0|SWCLK|
|13|PA2|LED_A1|37|PA15|I2C2_PU|
|14|PA3|PD2_MUX_OE_N|38|PD0|PD2_CC1|
|15|PA4|PD1_IMON|39|PD1|NC|
|16|PA5|USBA2_IMON|40|PD2|PD2_CC2|
|17|PA6|PD2_VBUS_SNS|41|PD3|LED_FAULT|
|18|PA7|USBA1_IMON|42|PB3|I2C2_SCL|
|19|PB0|PD2_VCONN2_EN|43|PB4|I2C2_SDA|
|20|PB1|LED_C2|44|PB5|VBUS_HOST_DET|
|21|PB2|LED_A2|45|PB6|I2C1_SCL|
|22|PB10|PD2_IMON|46|PB7|I2C1_SDA|
|23|PB11|LED_C1_PD|47|PB8|PD1_MUX_SEL|
|24|PB12|PD2_VCONN1_EN|48|PB9|PD2_MUX_SEL|

(Pins reassigned by the lead for routing, following the rules below. I2C1 = PB6/PB7 AF6, I2C2 = PB3/PB4 AF8. Power LED has no MCU link.)

Spare GPIO: PA12, PD1. USBA load-switch FAULT is not wired to the MCU (those nets are the hub PRT_CTL nodes, so they
cannot be OR'ed): read over HUB2 SMBus and USBAn_IMON. PA4/PA5 are 3.6 V max (TT_a); every ADC input must stay <= 3.3 V.

### Freely swappable during layout
* LEDs: any GPIO except PC13-15 (those only sink).
* Inputs / open drain (PD_FLG_N, BB_INT_N, HUB_RST_N, VBUS_HOST_DET): any GPIO.
* MUX_SEL, MUX_OE_N: any GPIO except PC13-15.
* **BB_EN, TCPP_EN, VCONN*_EN: only pins the ROM bootloader does not drive or pull high** (blank part runs it, AN2606 table 112):
  never PA2, PA3, PA6, PA9, PA10, PA11, PA12, PB6, PB7, PB10, PB11, PB14, PC10, PD0, PD1. VCONN*_EN also not PC13-15 (cannot source).
* I2C2_PU: as above and also no bootloader pull-down (avoid PA4, PA5, PA7, PB12, PB13, PB15).
* ADC nets: among PA0, PA1, PA4, PA5, PA7, PB0, PB1, PB2 (PB10/11/12 are also ADC if their nets move away).
* Fixed: CC pins, SWD, NRST. I2C1 may move to PB6/PB7; I2C2 to PB10/PB11 (bootloader then adds weak pull-ups).

### Other decisions
* No crystal: UCPD is always clocked by HSI16 (DS13560 table footnote); no USB on the MCU.
* BOOT0 (PA14) has an internal pull-down at reset; no parts. An empty part enters the ROM bootloader by the empty check.
  The factory value of the nBOOT_SEL option bit was not checked (RM0444 not read).
* UCPD DBCC pins (PA9, PA10, PD1, PD3) are reused as GPIO. With them high at reset the MCU may show its own Rd on the
  MCU-side CC pins; this is behind the TCPP03 switches. **Firmware must set UCPD1/2_STROBE before enabling a TCPP03.**
* I2C1: 2.2k pull-ups, 400 kHz. TPS55289 0x74/0x75, TCPP03 0x34/0x35 (HD3SS3220 if strapped to I2C: host sheet).
* I2C2 (HUB2 SMBus 0x2D): 10k pull-ups to GPIO I2C2_PU, never to 3V3, so a blank MCU leaves the USB5744 booting from straps.
* SWD: 2x5 1.27 mm Cortex (C4943297, KH-1.27PH180-2X5P; EasyEDA land pattern matches the KiCad footprint used).
* LEDs: 680 ohm, about 2 mA (Vf at 2 mA estimated). Power LED hardware-on.
  D201 PWR green, D202 FAULT red, D203 HOST, D204 C1, D205 C1-PD yellow, D206 C2, D207 C2-PD yellow, D208 A1, D209 A2
  (green C2289, red C2286, yellow C2287). 3V3 load from LEDs: about 17 mA worst case plus 3 mA power LED when off.

### Firmware notes
1. Early: UCPD1/2_STROBE; drive BB_EN, TCPP_EN, VCONN*_EN low. BB_EN is common: switch ports on/off with OE (REG 06h),
   which resets to 0.
2. HUB2: set I2C2_PU high, pulse HUB_RST_N, configure/attach over SMBus.
3. Port bring-up: TCPP_EN high -> I2C wake, low-power mode -> UCPD Rp -> on Rd: normal mode, check VBUS = 0 V, set
   TPS55289 to 5 V, remove Rp from the VCONN line (other CC, if Ra or unconditionally) and raise its VCONN_EN (before
   or within 2 ms of vSafe5V), close gate (GDP), set mux SEL, OE# low.
4. Voltage change: TPS55289 slew; on the way down use discharge. 20 V: limit 2.25 A in PDO and TPS55289.
5. Detach: open gate, discharge, TPS55289 OE = 0, mux OE# high, VCONN_EN low (within 35 ms), discharge that CC pin
   (GPIO open-drain low), then give it back to UCPD.
6. PD_FLG_N low: read both TCPP03 flag registers; if neither reports a fault, it is a VCONN switch (drop VCONN_EN one
   at a time to find it). BB_INT_N low: read both TPS55289 STATUS registers.

## LAYOUT

`pd_place.json` block `pdport` uses port-1 refs (port 2: ref+100, translate only). **Exception, the port LEDs:**
D204/D205/R204/R205 (port 1) become D206/D207/R206/R207 (port 2). Origin = receptacle origin, mouth to y+,
board edge y = +5.63. LEDs (C1, C1-PD) sit left of the receptacle at that edge; VCONN parts top right.
Extent 23.2 x 22.2 mm (courtyards, no overlaps). Left column: VPDn in at the top, Q501, Q502, R501 downward to VBUS;
TVS and VBUS caps below. Centre: ESD arrays behind the receptacle, TX caps, mux (port A up; 12.3 mm above origin). Right: TCPP03 and its parts.
Block `mcu` is relative to U201 (D201-D203, D208, D209 and resistors are not placed; put them by their ports).

Routing is `design/routes/pd.py` (port 2 = port 1 + 22.9 mm; all its numbers are relative to the receptacle).

* Hand-off with data: mux top pads, board y 60.95: SSTX_P/N x 16.75/17.25, SSRX_P/N 18.75/19.25; D+/D- end at
  y 60.0, x 14.34/14.66 (P west), arriving south. Port 2 = +22.9. POWER: VPDn pours reach the 12 drain vias.
* SS: mux bottom pads, west to east TX1, RX1, TX2, RX2. TX1 and RX2 stay on L1 to the A-row pads (outer ESD
  channels); RX1 and TX2 use the inner channels, drop to L4, come up between the pad rows (0.4/0.2 vias, GND via
  beside each pair) and reach the B-row pads with short L1 stubs. Mux pad to receptacle pad: TX1 8.68/8.67,
  TX2 9.20/9.26, RX1 10.17/10.18, RX2 9.59/9.60 mm.
* Receptacle is the Amphenol 12401832E402A (both rows SMT). No signal via or L1 signal track under the shell in
  front of row B. Copper stays >= 0.3 mm from the NPTH pegs.
* D+/D-: down the west side on L1, under TX1/RX1 on L4, up between the pair vias, through D503 to A6/A7. A6-B6 on
  L1, A7-B7 on L4.
* VBUS: L1 pour after the shunt, 8 vias, L4 pour that also passes under row B. One 0.6 via behind A4 and A9, one
  0.4 via between the rows at each end; wide L1 copper ties A4-B9 and A9-B4. The A9/B4 pair is fed through about
  0.55 mm of L4 beside the D_N via (short, about 10 C rise at 1.5 A).
* Spacing below 0.4 mm to a pair, short runs near pads: CC1c/RX1 0.15, TX2/RX2 0.15, CC/D 0.17, TX1/RX1 0.26,
  TX2/RX1 0.30 mm; VBUS (DC) 0.16 mm at the receptacle.
* RX1/RX2 series capacitors (optional USB 3.2 hardening) not fitted: about 1.2-1.35 mm of free width beside the TX
  capacitors, two 0402 plus two 220k bleeds need more. An RX contact shorted to VBUS would reach the mux.
* Left for the autorouter (vias placed, port 1 board mm): CC1, CC2, IMON, TCPP_EN, VCONN1_EN, VCONN2_EN, MUX_SEL,
  VBUS_SNS, I2C1, PD_FLG_N (join TCPP03, U503, U504), MUX_OE_N (join mux via and pull-up via), LED_C1, LED_C1_PD
  (resistor pads free).
* MCU: C202/C201 at pin 6, C203 pin 4, C204/C205 pin 5, C206 pin 10.
