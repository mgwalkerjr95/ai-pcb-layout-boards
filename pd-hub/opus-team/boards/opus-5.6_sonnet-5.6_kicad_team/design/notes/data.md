# USB data path (owner: DATA agent): host, hub1, hub2, card, usba, library hub_data

Companion files: `usb_c_connector.md` (receptacle + ESD), `data_currents.md` (rail currents), `../blocks/data_place.json`.

## 1. Key parts

| Refs | Part | LCSC | Note |
|---|---|---|---|
| J701 | Amphenol 12401832E402A, 24P (also used by the PD ports) | C464604 | both rows SMT, 4 shell slots; see usb_c_connector.md |
| U701 | TI HD3SS3220RNHR | C165155 | ~3000 |
| U801, U901 | Microchip USB5744-I/2G | C633621 | ~359. Alternate (tape variant) C626715, ~259 |
| U1001 | Genesys GL3224-OIY04 | C157357 | ~3260. Rated 0..+70 C |
| J1001 | XUNPU SD-106M full-size SD, push-push, CD + WP | C266603 | ~11000 |
| J1101, J1102 | XKB U231-091N-1BLRC19-F1 USB 3.0 A, THT, horizontal | C2880601 | ~1200 |
| U1101, U1102 | TI TPS2557DRBR | C130056 | ~3000 |
| U1103 | TI INA2180A2IDGKR | C2058508 | ~2300 |
| D70x, D100x, D110x | TI TPD4E05U06DQAR | C138714 | ~42000 |
| D704 | Nexperia PESD24VS1UB,115 (VBUS_HOST TVS) | C85382 | |
| Y801, Y901, Y1001 | YXC X322525MOB4SI 25 MHz 3225 | C9006 | basic |
| R1101, R1111 | 30 mOhm 1 % 0805 (Yageo PE0805FRF470R03L) | C858599 | ~6700 |
| R1102, R1112 | 61.9k 0.1 % (Viking ARG02BTC6192) | C2686415 | ~3400 |
| C1103, C1113 | 150 uF 10 V polymer 6.3x5.8 | C48970647 | ~1900 |

Stock figures are from the day of design; re-check at order.

**Sourcing exceptions:** all of the above except the crystal are non-basic ("expand") parts. Nothing below 100 pcs.
Plain R/C numbers are assigned centrally (design/passives.json). U1002 (SPI flash) and C1015 are DNP.

## 2. Topology and port assignment

    host USB-C -> HD3SS3220 -> HUB1 upstream
    HUB1 port1 (left side, upper) -> C1   port2 (left, lower) -> C2   port3 (bottom) -> HUB2   port4 disabled
    HUB2 port1 -> A1   port2 -> A2   port3 disabled   port4 -> GL3224

Physical port numbers as seen by firmware: A1 = hub2 port 1, A2 = hub2 port 2, card = hub2 port 4, hub2 = hub1 port 3.

## 3. Host port (sheet host)

* HD3SS3220 (SLLSES1C): PORT = GND (UFP only), ENn_CC = ENn_MUX = GND, ADDR open (GPIO mode, not on I2C),
  CURRENT_MODE, INT, ID, VCONN_FAULT open. DIR: open drain, 200k to +3V3 (status only). Works with no firmware.
  VBUS_DET through R701 887k 1 % (RVBUS 855..920k, p7). VCC33 = +3V3 (100 nF), VDD5 = +5V (100 nF + 1 uF).
* AC coupling: 100 nF only on the two TX pairs at the connector side (C701-C704, between mux and ESD). The host
  couples its own TX (our RX), and USB5744 needs no capacitor toward the mux.
* VBUS_HOST capacitance: C708 4.7 uF (inside the 1..10 uF a USB sink may present) + D704 TVS. No bleed resistor;
  the dividers below already discharge it (about 70 k effective).
* Shield: 330 Ohm || 100 nF to GND.
* VBUS_HOST_DET = 0.69 x VBUS (R703 1M / R704 2.2M + 100 nF; 3.4 V at 5 V, MCU pin PB5). Hub1 VBUS_DET: 43k/49.9k -> 2.69 V at 5.0 V, 2.95 V at 5.5 V.

### Proof the hub never feeds the computer (every receptacle pin)

| Pin(s) | Connected to | Why nothing can flow out |
|---|---|---|
| VBUS A4/A9/B4/B9 | TVS, 4.7 uF, 1M+2.2M, 887k, 43k+49.9k | No switch, regulator, diode or FET from any board rail. All loads go to GND or to high-impedance inputs. Load on the host about 60 uA at 5 V |
| CC1, CC2 | HD3SS3220 CC pins, ESD | PORT = GND: Rd only, never Rp, never VCONN |
| D+, D- | hub1 upstream pins, ESD | Hub attaches its D+ pull-up only when VBUS_DET is high, i.e. host VBUS present. Pins rated +6 V |
| TX1, TX2 | 100 nF then mux | DC blocked |
| RX1, RX2 | mux, ESD | Receiver terminations only, no DC source |
| SBU1, SBU2 | not connected | |
| Shield | 330 Ohm and 100 nF to GND | |
| GND | GND | |

Only indirect DC path from board to VBUS: an MCU pin on VBUS_HOST_DET misconfigured as an output could push at most
about 3 uA through 1M (VBUS_HOST stays under 0.3 V). **Firmware: keep PB5 an input.**

## 4. Hubs (sheets hub1, hub2). USB5744, DS00001855M

### Straps

| Function | HUB1 | HUB2 | Effect |
|---|---|---|---|
| CFG_BC_EN (pin 40) | 200k down | 10k down | hub1: no charging ports (C1/C2 are PD). hub2: ports 1, 2 BC: **DCP with no host, CDP with a host** (checklist DS00002970C 9.5) |
| CFG_NON_REM (pin 41) | 200k down | 200k down | all ports removable |
| SPI_CLK/SMCLK (38), SPI_DO/SMDAT (39) | open | I2C2 (pull-ups from MCU GPIO rail I2C2_PU) | see "SMBus" |
| VBUS_DET (37) | host VBUS divider | HUB1 PRT_CTL3 | hub2 sees "no host" until hub1 powers its port 3 |
| RBIAS (56) | 12k 1 % | 12k 1 % | |
| PRT_CTL1 / 2 (36, 35) | open (C ports have their own switches) | USBA1/2_FAULT_N | open = internal 50k pull-up when on, never a false over-current |
| PRT_CTL3 (34) | HUB2_VBUS_DET | open | |
| PRT_CTL4/GANG_PWR (32) | open | open | **never pull high** (would select ganged mode) |
| Disabled port | port 4: D+, D- to +3V3; SS open | port 3: same | DS 3.4.2 |
| ATEST (52), EP | GND | GND | |

* Reset: HUBS_RESET_N = 10k to +3V3 with 4.7 uF (tau 47 ms; releases about 45 ms after 3V3), 1k series to MCU
  HUB_RST_N (open drain, PC15). Both hubs share it. The GL3224 has no reset pin.
* Crystal: 25 MHz, CL 12 pF. C = 2 x (12 pF - about 3 pF pin+board) = 18 pF C0G each side. YXC ESR 50 Ohm max,
  C0 3 pF max, +/-10 ppm; USB5744 asks +/-50 ppm, ESR <= 50 Ohm (DS p39).
* Decoupling: 100 nF at each of 4 VDD33 and 8 VDD12 pins, 10 uF on 3V3, 2 x 10 uF on 1V2 per hub.
* **Power sequence (DS p32, p36): +1V2 rises before or with +3V3, each rise <= 5 ms; 1V2 1.08..1.32 V.**
  If the computer is already plugged in at board power-up, hub1 VBUS_DET rises before VDD33 (DS asks for after or
  together). Current is limited by 43k (about 100 uA), pin stays under its 4.6 V rating. Accepted.

### SMBus and firmware (hub2 only; AN1903)

At reset release the hub reads pins 38/39: **both pulled high -> SMBus slave (7-bit 0x2D) and it waits for an attach
command**; otherwise it boots from straps. So a blank MCU (I2C2_PU floating) gives a working hub2.

Boot sequence:
1. MCU drives HUB_RST_N low (cold start), sets I2C2_PU (PB5) high, releases HUB_RST_N (RC delays release, so the
   hubs never start twice).
2. Optional register writes, then set bit 3 (BYPASS_UDC_SUSPEND) of register 0x411D and send "USB Attach with
   SMBus" (command 0xAA 0x56 0x00). This keeps SMBus alive for status reads.
3. **Always send an attach command after entering SMBus mode**, or hub2 (A1, A2, card) never appears.
4. MCU warm reset with the hubs running: set I2C2_PU high, probe 0x2D first. ACK: do not reset. NAK: pulse
   HUB_RST_N once (this resets BOTH hubs; the computer sees a re-enumeration).

SMBus frames: block write = addr, offset MSB, offset LSB, count, data..., 0x00.
Commands (16-bit, high byte first, then 0x00): reboot 99 36, attach AA 55, attach with SMBus AA 56,
register access 99 37.
* Register write: write [00 00 | count 00 len addrH addrL data...] to the buffer, then send [99 37 00].
* Register read: write [00 00 04 01 len addrH addrL], send [99 37 00], then write [00 04] + repeated-start read
  (first byte = count, then data).

Port connect status: USB2_LINK_STATE1 = 0x3100: bits 1:0 upstream, 3:2 port 1 (A1), 5:4 port 2 (A2), 7:6 port 3;
0x3101 bits 1:0 port 4 (card). 00 = L0, 01 = L1, 10 = L2 (suspended), 11 = off / nothing. SuperSpeed LTSSM state
registers 0x61C0 (up), 0x65C0, 0x69C0, 0x6DC0, 0x71C0 (ports 1-4): **state encoding not read, verify before use**.
Also BC detect 0x30E2, over-current 0x0900/0x0902.

"Device connected" LEDs: A1/A2 = hub link state (needs a computer) OR IMON current above the offset (charging only,
works with no computer). C1/C2 come from the PD side; host from VBUS_HOST_DET.

## 5. USB-A ports (sheet usba)

Per port: +5V -> 30 mOhm shunt -> TPS2557 -> VBUS_Ax (150 uF polymer + 100 nF + 1k bleed, R1103/R1113).

* EN (pin 4) and FAULT (pin 8) both on the hub PRT_CTL net (Microchip's combined topology). EN threshold 0.66..1.1 V,
  FAULT deglitch 6..13 ms.
* **Current limit, RILIM 61.9k 0.1 % (TI SLVS931B, electrical table p5): min 1.59 A / typ 1.785 A / max 1.96 A.**
  Lowest E96 setting whose tested minimum is >= 1.55 A. (TI's curve-fit equations give 1.54 / 1.79 / 1.99 A; the
  table is the tested guarantee.) Both ports overloaded: 3.92 A max from +5V.
* +5V is 5.08 V nominal, 5.22 V worst case: inside USB-A VBUS <= 5.25 V, GL3224 4.75..5.25 V and HD3SS3220 VDD5 max
  5.5 V. Drop at 1.5 A: shunt 45 mV + switch <= 53 mV (35 mOhm), about 4.98 V before copper and connector.
* Bulk: 150 uF per port (USB asks >= 120 uF per port).
* BC1.2 (AN1905): no host -> hub drives PRT_CTL high after init, DCP. Host connects -> port power off >= 600 ms,
  then CDP. **Over-current while in DCP with no host latches the port off** (AN1905 p13-14) until a host connects
  or HUB_RST_N is pulsed.
* Current sense: INA2180A2 (50 V/V), VS = +3V3, then 1k + 100 nF to the ADC. 1.5 V/A: 1.5 A = 2.25 V,
  1.96 A = 2.94 V, 10 mA = 15 mV. Input offset +/-500 uV max = up to +/-17 mA: **firmware must zero each channel
  with the port off** (bleed adds about 5 mA when on). A negative offset can clip readings below about 17 mA.
  MCU pins: USBA1_IMON = PB1, USBA2_IMON = PB2. USBA FAULT nets are not wired to the MCU.
* TX: 100 nF in line. RX: 330 nF in line + 220k to GND on the connector side (optional RX capacitor of the USB-IF
  ECN, recommended by the Microchip checklist; **the 220k value is from memory of the ECN, not verified**).

## 6. Card reader (sheet card). GL3224 DS rev1.04

* Supply: +5V into pin 15. On-chip 5V->3V3 and 3V3->1V2 regulators (p17): CARD_3V3 = pins 8, 16, 25, 30;
  CARD_1V2 = pins 3, 17; VUHSI (24) capacitor only; SD_VCC (26) is the on-chip card power switch.
  **Partly verified:** the datasheet names the regulators but does not say which pin is each output; the tie-up was
  taken from two public KiCad designs (SwiftSD, sdrewire), one of which is not reported as built. CARD_3V3 and
  CARD_1V2 must stay isolated from the board rails.
* Clock: 25 MHz crystal fitted (18 pF caps). Nothing read in the datasheet allows leaving it out: keep it. Firmware in mask ROM; SPI flash footprint DNP.
* RTERM 680 Ohm 1 %. LED pin open.
* SD lines direct (GL3224 has about 15k pulls and 50 Ohm drivers): no series or pull parts. CD closes to GND with
  a card in (SD_CDZ low = present); WP closes when the tab is unlocked (low = writable). Matches GL3224 polarity
  (socket drawing read as switches referenced to the grounded shell; confirm on first article).
* ESD arrays D1001 (CMD, CLK, D0, D1) and D1002 (D2, D3, CD, WP) at the contacts.

## 7. Currents and thermal

Rail totals: see data_currents.md (+1V2 2.0 A, +3V3 0.32 A, +5V 3.8 A continuous / 4.7 A with both A ports at max
limit plus card).
* USB5744: PD max 1.4 W each: 16 vias in the 4.6 mm EP, into L2 and L3 GND.
* GL3224: if its regulators are linear, about 1.0 W at 0.4 A card current (theta_JA 35.9 C/W, p21): via the EP.
* TPS2557 < 0.15 W (theta_JA 41.5 C/W). Shunts 0.12 W max (0.5 W part).

## 8. LAYOUT

### Board anchors assumed by data_place.json (board-local mm, rot 0)

| Block | Origin | Anchor x, y |
|---|---|---|
| host | J701 | 60.0, 5.63 (J701 itself rot 180, face flush with top edge) |
| hub1 | U801 | 56.5, 28.0 |
| hub2 | U901 (at rot 90) | 61.0, 49.0 |
| card | J1001 (at rot 90, face flush with right edge) | 85.5, 35.0 (GL3224 lands at 61.7, 37.6) |
| usba | J1101 (J1102 is +19 in x) | 62.0, 66.4 (faces flush with bottom edge) |

These clear each other and the lead's input, buck-boost, PD-port and MCU positions except MCU test points
TP201/TP202, which fall under the SD socket (y 20.1) and must move. The draft positions of buck5 / buck1v2 /
buck3v3 (56..80, 30) collide with hub1, GL3224 and the socket: they must move.

### As routed (design/routes/data.py)

* L1: all PD-port pairs from hub1, TX1 and RX2 at J701, mux <-> hub1 TX, hub1 <-> hub2 SS, card SS, both A-port SS.
* L4: TX2 and RX1 at J701 (vias in the window between the two pad rows), mux <-> hub1 SSRX (partly), upstream D+/D-
  (partly), hub1 <-> hub2 D+/D-, card D+/D-, A-port D+/D- (partly). L3 under every L4 SS section is GND.
* Intra-pair skew, counted across the AC caps, is under 0.1 mm on every link. Every pair layer change has a GND via.
* The router moves some USB-A, card and hub parts: positions are in blocks/data_place.json.
* The L4 +3V3 pour under the hubs is cut up by the slow signals; +3V3 tracks (L4, some with L1 hops) tie the
  pieces together. After any move here, check for unconnected +3V3 items.
* USBA1_FAULT_N is hand-drawn (a1_ctl): it goes round hub2 and the VBUS_A2 pour on L4.
* The A-port D+/D- L4 sections lie over the +5V band on L3, not GND (USB 2.0 only; no SS pair does).
* The script's search routes depend on what is already drawn (also by power.py and pd.py): after changing any of the
  three, rebuild and read the "data: NOT ROUTED" list and the DRC. "+1V2 (56.48, 23.38) None" is harmless (C813 is
  connected).
* hub1 top side: the power keep-clear leaves no +1V2 pour there, so C812..C814 reach the plane by short hops to the
  via inside the hub's pin ring.

### Polarity

USB 3 pairs may be swapped P<->N, per pair, **if the block file is changed to match**: USB5744 (checklist
DS00002970C: automatic polarity correction TX and RX), HD3SS3220 (mux is polarity agnostic). GL3224: its datasheet
does not say; relies on the USB 3 requirement that receivers invert. **D+/D- must never be swapped.**
Already swapped in the schematic for flat routing: U701 TX1 and RX1 (connector side) and TXp/n, RXp/n (hub side);
U901 pins 47/48 and 50/51. PD-port pairs: PD agent / lead.

### Routing rules (design targets)

* SS: 90 Ohm differential, intra-pair skew <= 0.1 mm, keep each segment short (targets: connector to chip
  <= 60 mm, chip to chip <= 50 mm), >= 0.5 mm to other signals, solid GND under them (L2 under L1 pairs;
  **L3 unbroken GND under every L4 pair**), no stubs, GND vias at layer changes, AC caps side by side.
* USB2: 90 Ohm, skew <= 1.5 mm. SD bus: 50 Ohm, CLK/CMD/DAT matched within 5 mm, L4 allowed.
* Decoupling priority: (1) hub VDD12 100 nF, (2) hub VDD33 100 nF, (3) HD3SS3220 VCC33/VDD5, (4) GL3224 pins
  3/17 then 8/16/25/30, (5) bulk. Put the capacitor via to pin, never inside a pair's escape; where a pin sits
  between two pairs (USB5744 pins 5, 12, 49; GL3224 pin 3) fan the pairs apart around the cap.
* Crystals: short, same layer, no pairs under or beside them; GND around.
* Shunts R1101/R1111: Kelvin sense from the inner pad edges, route INA inputs as a pair to U1103.
* VBUS_A1/A2 and +5V to them: >= 2 A copper (L3 pour preferred, several vias at each pad).
* SD socket: no copper or parts in the switch slot keep-out drawn on the footprint; card sticks out 6 mm locked,
  11 mm ejected beyond the right edge.
* Connector courtyards of J701, J1001, J1101, J1102 cross the board edge by design.

## 9. Open / unverified

1. GL3224 regulator pin tie-up (section 6).
2. 220k RX bleed value.
3. USB-C receptacle (Amphenol) footprint is from the drawing: check the first article.
4. Hub SuperSpeed link-state register encoding.
5. SD CD/WP switch common (section 6).
6. No signal-integrity simulation; host -> mux -> hub1 -> hub2 -> device loss not calculated.
