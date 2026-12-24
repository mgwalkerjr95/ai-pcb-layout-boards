# POWER notes: `power_in`, `power_logic`, `buckboost1`, `buckboost2`, library `hub_power`

Files: `design/blocks/{power_in,power_logic,buckboost}.py`, `design/blocks/power_place.json`,
`hw/lib/hub_power.*` (rebuild: `python3 -I work/power/gen_lib.py`), placement check `work/power/place.py`
(KiCad python). Datasheets in `work/power/ds/`.
Sheets pass `gen_sch.py --only` with 0 netlist mismatches. `power_in` is ERC clean; the other three show only the
expected single-sheet errors (rails, SCL, BB_EN driven from other sheets). Full-project ERC: not run by POWER.

## 1. Key parts

| ref | part | LCSC | note (JLC stock when checked) |
|---|---|---|---|
| J101 | Same Sky/CUI PJ-063AH, right angle, 2.0 mm pin, 24 V 8 A | C22434582 | 160. Alt PJ-063BH (2.5 mm pin) C3095900 |
| F101 | Littelfuse 0451010.MRL, NANO2 10 A 125 V | C44479 | |
| D101 | SMBJ26CA (bidirectional) | C83332 | |
| U101 | LM74502DDFR | C3236215 | |
| Q101, Q102 | BSC028N06NS, 60 V, 2.8 mOhm, VGS +/-20 V | C148250 | |
| C105, C106, C120, C313, C413 | Panasonic EEHZK1V101XP 100 uF/35 V hybrid polymer 6.3x7.7 | C454360 | **207** (5 per board). Alt C454289 is 8x10.2 (2687) |
| U102 | LMR51450SDRRR (PFM, spread spectrum) | C6890985 | |
| U150 | LMR33630ADDAR, 36 V 3 A, 400 kHz, PG | C841384 | 11702 |
| U151 | TPS62A03DRLR 3 A | C42482209 | |
| U301, U401 | TPS55289RYQR | C5942077 | 2981 |
| L101, L301, L401 | Sunlord MWSA0804S-4R7MT 4.7 uH | C17700167 | 528 (3 per board) |
| L150 | Sunlord MWSA0503S-3R3MT 3.3 uH | C408409 | 11907 |
| L151 | cjiang FTC252012S1R0MBCD 1 uH | C22400405 | |
| R302, R402 | YAGEO PA1206FRE470R01Z 10 mOhm 1 % 1 W 1206 | C723412 | |

Plain R/C carry value/voltage/dielectric/package only; `pick_passives.py` assigns JLC numbers.

## 2. Input chain (`power_in`)

J101: terminal 1 = centre pin = **+24 V**, sleeve = GND (datasheet schematic; footprint checked against the
recommended layout). Mark the polarity on silk.

J101 -> F101 -> VFUSED (D101 to GND) -> Q101 (drain) / common source / Q102 (drain) -> +24V.

* **Fuse**: 10 A, full load about 5.3 A = 53 %. (The 75 % continuous derating rule is from general Littelfuse
  practice; the fuse datasheet was not downloaded.)
* **Reverse polarity**: Q102 body diode blocks; LM74502 VS rated -65..65 V (DS 7.1).
* **OVP** (R104 100k / R105 4k7): off above 1.25 V x 104.7/4.7 = 27.8 V (26.0 to 29.7 V with tolerance).
* **UVLO** (R102 100k / R103 7k5): on 17.8 V, off 16.3 V.
* **Soft start**: C104 100 nF + R101 1k on GATE. dV/dt = 60 uA / 100 nF = 0.6 V/ms, about 40 ms to 24 V,
  inrush about 0.2 A into about 300 uF. FET dissipation during the ramp is a few watts for tens of ms (SOA graph
  not evaluated point by point).
* **Gate voltage**: U101 drives at most 13.9 V above SRC (15 V abs max), FET rated +/-20 V (Infineon rev 2.6 table 2).
* **Loss**: 0.1 W per FET at 6 A.
* **Downstream ratings**: TPS55289 VIN/SW1 abs max 35 V (recommended 30 V); LMR51450 and LMR33630 VIN abs max 38 V
  (recommended 36 V). D101 clamps at 42.1 V on VFUSED only (FETs 60 V, LM74502 65 V); +24V behind the FETs is
  protected by the OV cut-off (about 1 us) plus the bulk capacitance.
* Bulk on +24V: C105, C106 (200 uF) plus about 100 uF nominal ceramic.
* **VIN_SENSE** (`power_logic`, R170 100k / R171 10k, C170 100n): x1/11. 24 V = 2.18 V, 29.7 V = 2.70 V (<= 3.3 V).

## 3. +5V buck (LMR51450SDRRR)

* S variant: PFM + spread spectrum. RT open = 500 kHz. Internal compensation, soft start 5 ms (3.2 to 7.2).
* VOUT = 0.8 V x (1 + 100k/18.7k) = **5.08 V** (about 5.22 V max with tolerance, plus a little in PFM).
  Limits: VCONN switch/TCPP03 5.5 V OK; GL3224 operating 4.75 to 5.25 V OK but little headroom at the top.
* EN: R106 100k / R107 7k5: on 17.9 V, off 14.3 V.
* L = 4.7 uH (DS table 9-2). Ripple 1.7 A p-p, peak 5.9 A at 5 A; Isat 11.5 A typ, Irms 9.5 A typ.
* CIN 3 x 10 uF/50 V 1206 + 100 nF (RMS about 2 A). COUT 6 x 22 uF/25 V 0805 + C120 100 uF polymer. CFF 33 pF + RFF 1k.
* **C120** was added for the two 1 W VCONN outputs (PD agent: a VCONN source shared with other loads needs VBUS-like
  bulk, at least 120 uF; that spec clause was not read by POWER). 6 x 22 uF alone is well below 120 uF at 5 V bias.
  The datasheet states no maximum COUT; the added capacitance lowers the loop crossover. Check transient response.

### Load on +5V (+1V2 no longer comes from this rail)

| load | realistic A | extreme A | basis |
|---|---|---|---|
| 2 x USB-A | 3.00 | 3.00 | 1.5 A each |
| 2 x VCONN, 1 W | 0.48 | 0.66 | 0.24 / 0.33 A each |
| GL3224 + SD card | 0.55 | 0.95 | 150 mA reader + 400 / 800 mA card |
| +3V3 buck input | 0.32 | 0.32 | 0.45 A x 3.33 V / (0.92 x 5.08) |
| TPS55289 VCC, 2x | 0.03 | 0.03 | 15 mA each, estimate |
| misc | 0.02 | 0.02 | |
| **total** | **4.40** | **4.98** | |
| margin to the 5 A rating | 0.60 (12 %) | 0.02 (0.4 %) | |
| margin to valley-limit load, about 5.85 A typ | 1.45 | 0.87 | DS gives no min for this limit |

(`data_currents.md` gives 0.8 A for reader + card together; with that the extreme column is 4.83 A.)

+3V3 budget 0.45 A: 2 x USB5744 VDD33 (150 mA each, data agent's design figure), MCU, LEDs, HD3SS3220, muxes, misc.

**USB-A overload**: with both ports at their switch limit the rail carries 2 x Ilim + 1.40 A (realistic) or
+ 1.98 A (extreme). At the TPS2557 maximum of 2.44 A (RILIM 49.9k) that is 6.3 / 6.9 A: brown-out. To stay inside
5 A realistic needs Ilim max <= 1.8 A; to stay under the 5.85 A typ limit even in the extreme case needs
<= 1.9 A. Ask for **Ilim max about 1.9 A, min >= 1.5 A** (data agent), plus firmware shut-off from USBA_IMON.

## 4. +1V2 (LMR33630ADDAR from +24V) and +3V3 (TPS62A03DRLR from +5V)

### +1V2
* VOUT = 1.0 V x (1 + 22k/100k) = **1.22 V**; 1.197 to 1.243 V with VFB (0.985..1.015 V) and 1 % resistors.
  USB5744 VDD12 1.08 to 1.32 V: 117 mV below the minimum value to 1.08 V, 77 mV above the maximum to 1.32 V.
* 400 kHz fixed. On-time = 1.22/(VIN x 400 kHz): 127 ns at 24 V, 110 ns at 27.8 V, 103 ns at 29.7 V. tON_MIN for the
  DDA package is 75 typ / 108 ns max; past it the converter lowers its frequency and keeps regulating (DS 8.4.3).
* L 3.3 uH: ripple 0.88 A p-p, peak 2.44 A at 2 A. Current limits: low side 2.9/3.5/4.1 A, high side
  3.85/4.5/5.05 A; L Isat 4.8 A spec / 6 A typ.
* CIN 10 uF/50 V + 220 nF/50 V (DS table 9-2), CBOOT 100 nF, CVCC 1 uF. COUT 5 x 22 uF 0805 at the converter,
  plus about 40 uF at the hubs (data agent). No CFF.
* Droop budget: 1.197 V min - 1.08 V = 117 mV, minus 30 mV distribution = 87 mV for load transients. DS eq. 6
  estimate for a 0.7 A step with about 125 uF: about 60 mV. Hub load steps are not specified: **measure**.
* EN: R153 100k / R154 7k5 from +24V: on 17.6 V, off 16.2 V (after the input soft start, as for +5V).
* Load 1.38 A typ (2 x USB5744, DS table 10-3 gives typical only), 2.0 A design worst case; 3 A converter.

### +3V3
* R160 100k / R161 22k, CFF 10 p: 3.33 V. L 1 uH, COUT 2 x 22 uF, CIN 22 uF + 100 nF. 2.2 MHz, soft start 1 ms.

### Sequencing (USB5744 table 10-5: VDD33 rises with or after VDD12)
* U150 PG (open drain, R152 100k to +5V) drives U151 EN. PG goes high only when +1V2 is at 92..97 % (DS 7.5),
  and is held low while U150 is disabled. So +3V3 starts after +1V2 is in regulation.
* Rise times: +1V2 soft start 4 ms typ (2.9 to 6), about 3 to 5 ms 10-90 % (limit 5 ms; the 100 ms allowance also
  applies while RESET_N is actively held, DS 10.6). +3V3 1 ms, or following the +5V ramp.
* Power-down: +1V2 stops at 16.2 V while +5V lives to 14.3 V; PG falls and takes +3V3 off.
* **Hub RESET_N / HUB_RST_N pull-ups and RC must be on +3V3**, never +5V.

## 5. Buck-boost (2 x TPS55289), `buckboost1` / `buckboost2`

### Straps and parts

| pin | port 1 | port 2 | meaning |
|---|---|---|---|
| MODE | VCC1 | GND | I2C address **0x74** / **0x75** (DS table 7-2) |
| EXTVCC | GND | GND | VCC supplied externally: +5V through R301/R401 1R, 10 uF |
| EN/UVLO | BB_EN | BB_EN | common; one pull-down R305 100k (buckboost1). No R405 |
| FSW | 49.9k | 49.9k | 400 kHz |
| DITH/SYNC | 10 nF | 10 nF | about +/-7 % spread, about 700 Hz |
| CDC | open | open | internal cable compensation (off by default) |
| COMP | 47k + 4n7, 33p | same | see below |
| FB/INT | BB_INT_N | BB_INT_N | open-drain fault outputs wired-OR; pull-up on the MCU sheet |

* External VCC keeps the gate-drive regulator loss off the IC (roughly 0.2 to 0.5 W) and keeps VCC present
  whenever the MCU drives I2C (I2C pins are limited to VCC + 0.3 V).
* No ILIM pin: average inductor limit is internal (8 A typ), output current limit is set over I2C.
* L 4.7 uH (DS needs L > 1.2/fSW = 3 uH). 24 V in is always buck mode: ripple 2.1 A (5 V), 3.0 A (9 and 15 V),
  1.8 A (20 V) p-p; peak <= 4.6 A at 3 A. Fault current can exceed Isat briefly before hiccup.
* CIN 4 x 10 uF/50 V 1206 + 100 nF. COUT 4 x 22 uF/25 V 1206 + 100 nF + 100 uF polymer (35 mOhm, 1.7 A rms,
  distributor data) before the shunt; 22 uF more on VPD behind the shunt (C319/C419).
  Input RMS about 1.45 A, output ripple current about 0.9 A rms.
* Shunt 10 mOhm (0.09 W at 3 A); C314 1 nF across ISP-ISN (value is our choice, TI gives none).
* Compensation (DS eq. 24 to 26): RC = 2 pi VOUT RSENSE COUT fC / (VREF GEA), RSENSE 0.055 Ohm internal,
  GEA 190 uA/V. VOUT/VREF = 17.7, COUT about 150 uF effective, RC 47k gives fC about 10 kHz. CC 4.7 nF puts the
  zero at 720 Hz; 33 pF pole about 100 kHz. **Check transient response on the first board.**
* No snubber called for in the datasheet. OVP 23.5 V; VOUT/SW2/ISP/ISN abs max 25 V.

### Firmware (DS 7.6)

* BB_EN low at boot. Raise it, then configure each converter before setting its OE. REG 06h resets to 20h (OE = 0).
* REF (00h = LSB, then 01h = MSB), internal ratio 0.0564 (reg 04h default 03h: keep FB = 0, INTFB = 11):
  5 V = 01A4h (default), 9 V = 0334h, 15 V = 058Ch, 20 V = 0780h; 10 mV/step.
* IOUT_LIMIT (02h) = 80h + mV/0.5, 10 mOhm shunt so 1 mV = 0.1 A. Default E4h = 5 A. Examples: C2h = 3.3 A,
  B2h = 2.5 A (20 V, 2.25 A contract).
* MODE (06h): OE bit 7, HICCUP bit 5 (default 1), DISCHG bit 4 (100 mA), FPWM bit 1 (set 1).
* STATUS (07h): SCP/OCP/OVP, read to clear; these pull FB/INT low. On BB_INT_N read both converters.
* VOUT_SR (03h): slew rate and OCP delay.

## 6. Losses, temperature, input current (estimates)

DS efficiency curves stop at VIN 20 V; 24 V figures are extrapolated. TPS55289 RthJA 43.4 K/W (JEDEC) / 27.5 K/W
(TI EVM); about 35 K/W assumed.

| output | efficiency | loss per converter | IC rise (about) |
|---|---|---|---|
| 5 V / 3 A | 90 % | 1.7 W | 40 K |
| 9 V / 3 A | 93 % | 2.0 W | 50 K |
| 15 V / 3 A | 95 % | 2.4 W (IC 1.7, L 0.45, shunt 0.09) | 60 K |
| 20 V / 2.25 A | 96 % | 1.9 W | 50 K |

* Both ports at 45 W: about 4.8 W in the two buck-boosts.
* 5 V buck at 4.4 to 5 A: about 2.7 W total (IC about 1.8 W, inductor 0.7 W): IC rise about 55 K at 30 K/W.
* +1V2 buck at 2 A: efficiency about 80 % (estimate), 0.6 W. +3V3 buck: under 0.3 W.
* **System input** at full load: 2 x 45 W / 0.95 = 94.7 W; +5V 4.40..4.98 A / 0.90 = 24.8..28.1 W; +1V2 3.1 W;
  fuse and FETs 0.3 W: **123..126 W = 5.1..5.3 A at 24 V** (5.5 A at 23 V). Under 6 A, 8 to 14 % margin.
* **Thermal risk**: about 13 W dissipated on a 100 x 80 mm board; in still air the whole board may rise 50 to 70 K
  (rough estimate, h about 11 W/m2K). USB5744 commercial grade and GL3224 are 0 to 70 C. Recommend: continuous
  GND planes, via farms at all converters, a vented enclosure or airflow, and consider the industrial USB5744-I.
  Measure before trusting full power on all four ports for long periods.

## 7. Verification status

Datasheets read: TPS55289, LMR51450, LMR33630, LM74502, TPS62A03, USB5744, GL3224, PJ-063AH/BH, MWSA series,
BSC028N06NS (ratings and pinout). **Not** obtained as a datasheet (ratings from JLC/distributor listings only):
SMBJ26CA, fuse, EEHZK1V101XP, shunt, FTC252012 inductor. 15 mA VCC current is an estimate. TPS55289 3D model is a
same-size stand-in; 3D model alignment was not checked visually.

## LAYOUT

`design/blocks/power_place.json`: `{block: {ref: [x, y, rot]}}`, mm, y down, CCW degrees, footprint origins.
Courtyard overlap check passed for every block. Preview boards in `work/power/place/`.

| block | origin | extent (courtyards) |
|---|---|---|
| `buckboost` (refs 3xx; port 2 = same with 4xx, **no R405**) | U301 centre | 21.6 x 21.5 mm, x -8.75..12.9, y -8.9..12.6 |
| `buck5` | U102 centre | 16.5 x 18.1 mm, x -8.05..8.4, y -12.3..5.8 |
| `buck1v2` | U150 centre | 15.1 x 14.2 mm, x -7.85..7.3, y -9.5..4.7 |
| `buck3v3` | U151 centre | 9.6 x 8.6 mm |
| `input` | J101 pin 1 | 43.2 x 23.5 mm, x -6.05..37.2, y -12.6..10.9; jack mouth to y-, board edge about y = -12 |
| `vin_sense` | R170 | 3 parts, anywhere near the MCU |
| `bulk5` | C120 | 9.5 x 7.2 mm, between the two VCONN switches |

Targets missed: `buck1v2` (11 x 10), `buck5` (16 x 16), `buck3v3` (8 x 8).

Common to all: L2 solid GND directly under every converter, no splits. Power as pours, not tracks. Vias
0.3 mm drill; about 1 via per 0.5 A, more at GND.

### Buck-boost
* +24V enters at the top (y-), VPD leaves at the bottom (y+). Inductor right, capacitors left, shunt bottom centre.
* Hot loops: C307 (100 nF) VIN to PGND and C312 (100 nF) VOUT to PGND hard against the IC (TI 10.1), then
  C303-C306 and C308-C311. Their GND pads join the PGND bar on the top layer, not only through vias.
* SW1/SW2: short wide copper from IC to L301 only, no vias, nothing sensitive under or beside them.
  C301/C302 directly BOOT to SW.
* Copper: +24V >= 3 mm, SW1/SW2 >= 2.5 mm where the package allows, VOUT and VPD >= 3 mm. Also drop VIN and
  VOUT into L3 pours.
* Thermal/current vias: many at PGND (pin 9) and beside it; vias in the VIN and VOUT copper next to (and under,
  if via-in-pad is used) the IC bars, to inner/bottom areas of the same net (TI 10.1).
* AGND (pin 17) with compensation, FSW, DITH returns in a small quiet GND area, joined to PGND at the C318 GND
  terminal; C318 GND to the plane with 3 to 4 vias.
* ISP/ISN: Kelvin from the inner edges of R302, routed side by side away from SW; C314 near the IC.
* COMP parts stay below the IC as placed. BB_EN, I2C and INT leave at the top-left/top edge, away from the inductor.
* The two instances are translations; do not mirror them. Keep L301 and L401 at least 3 mm apart and both ICs
  away from the hubs.

### 5 V buck
* C113 then C110-C112 right at VIN/PGND (hot loop). C108 at BOOT-SW.
* SW pour short to L101 (above the IC). No signals on L4 under SW.
* EP (PGND): 3 vias in the footprint plus more GND copper and vias around it.
* FB divider below the IC; sense +5V from the output capacitors (C114-C119) with a thin track away from L101/SW.
* +5V leaves from the capacitor bank: pour >= 4 mm (5 A), or plane on L3. Wide, short feed to C120 and the
  VCONN switches.

### +1V2 (`buck1v2`)
* Input loop on the left: C151 (220 nF) hard against VIN and PGND, C150 outside it; their GND joins the EP.
* Boot capacitor right of the IC, inductor above (SW pad at the bottom), output capacitors on both sides of the
  inductor's top pad; join them by a wide top pour across the top of L150.
* EP: thermal vias in the footprint, more GND around it. FB, EN, PG parts below the IC; FB sense from the output
  capacitors, routed on the far side of the IC from SW.
* +1V2 to the hubs as a wide pour on L3: 2 A, total drop under 30 mV.

### +3V3
* CIN between VIN and GND pins, inductor right above SW, output capacitors to the right; FB parts below.

### Input chain
* J101 mouth flush with or just past the board edge. VJACK, VFUSED, the FET drains and +24V: pours >= 4 mm (6 A),
  many vias if layers change; thermal copper on both drain pads.
* D101 right behind the fuse with a short, wide return and several GND vias.
* U101 area below the FETs: keep GATE and SRC short. OV/UVLO dividers beside pins 1 and 7.
* C105/C106 at the +24V exit; feed both buck-boosts and the 5 V and 1V2 bucks from there (star, not daisy-chain).
* Keep the DC input and converters away from the SuperSpeed pairs, the hub crystals and the SD lines.

## As routed (design/routes/power.py; pour outlines in design/notes/power_map.md)

* L1: input pours (VJACK, VFUSED, common source, +24V), hot loops and SW/output pours of all converters, VPD1/VPD2.
* L4: +24V (strip from Q102, band across y 30..35, fingers to each input), VOUT1/2 ahead of the shunts, VPD1/2, +5V/+1V2/+3V3 helpers.
* L3: VPD1/2, +5V, +1V2, +3V3 distribution. ISP/ISN Kelvin pairs run on L3 (their nets are VOUT and VPD, so keep them out of any VOUT/VPD pour on L3).
* Drops from a 0.2 mm grid solve of the filled polygons (my vias only; consumer vias, shunts and vias add to this):
  +5V to R1101/R1111 33 mV at 1.5 A each, GL3224 30 mV at 0.95 A; +1V2 24 / 26 mV at 1 A per hub; +3V3 < 6 mV;
  +24V 24 / 19 mV to the buck-boost inputs at 2.3 A each.
* Vias sit in the TPS55289 PGND, VIN and VOUT bars (0.45/0.2) and in the LMR exposed pads: order filled and capped vias, or accept some solder wicking.
* Do not add horizontal via rows in x 38..45 y 3..28: the +24V L4 strip runs vertically there.
