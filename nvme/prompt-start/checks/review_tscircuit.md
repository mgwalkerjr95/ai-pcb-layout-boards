# Review: USB-C to M.2 NVMe adapter, tscircuit board

> An AI review (Claude Fable 5.2), written on 2026-12-16 from the files in `../boards/astra-6.3_tscircuit/`. No person has checked it line by line.
> The datasheets it names as `refs/...` were downloaded copies and are not in this repository.

Reviewed 16 Dec 2026. Read-only review of the frozen folder `../boards/astra-6.3_tscircuit/`. Nothing in it was changed.

## Verdict

**Likely to work first time, about 60 % confidence, on two conditions that need no board change:**

1. The flash on the parts list (W25X40CLSSIG, a 208-mil SOIC) does not fit the U3 footprint (a 150-mil SOIC). Order W25X40CLSNIG instead.
2. The flash must hold a JMicron firmware image, which is not supplied. I could not establish what the JMS583 does with a blank flash.

Ordered exactly as the parts list says, with no firmware, I would call it **unlikely**.

No fatal defect was found in the netlist, the copper or the three critical footprints (JMS583, USB-C receptacle, M.2 socket). The copper matches the netlist with no shorts and no opens. Both connectors match their makers' drawings and are not mirrored.

## How this was checked

| What | How | Coverage |
|---|---|---|
| Netlist | Pad-to-net table rebuilt from `output/adapter.circuit.json` (`source_port`, `source_trace`, `source_net`, `pcb_port`, `pcb_smtpad`, `pcb_plated_hole`) and read against the datasheets | All 279 pads |
| Copper | My own geometric check with Shapely: every pad, track segment, via, plated hole and pour polygon, joined per layer by overlap and across layers at barrels. The agent's `link.py` net labels were not used. | 263 SMD pads, 16 plated holes, 432 track segments in 244 traces, 136 vias, 5 pours |
| Footprints | Pad coordinates from the circuit JSON against the Amphenol drawing 12401548E4#2A rev X7, TE customer drawing C-2199230 rev B4 (sheets 1 to 3), JMicron PDS-17001 Figures 3 and 4, TI DDC0006A land pattern, KiCad 9 library footprints in `refs/usr/` | J1, J2, U1, U2, U3, U4, Y1, L1, L2, passives |
| Gerbers | Spot check only: 6 pad flashes on L1 and L4, the drill tool list, the non-plated holes and the outline | Not a full comparison |
| Impedance | Closed-form estimate only. No field solver was run. | Rough |

Coordinates below are the board's own: mm from the top-left corner, Y down, top view (`design/layout.py` line 1). The circuit JSON uses centre origin, Y up; I converted with x+55, 14−y. `design/board.json` and `output/Pin-map.csv` agree with the circuit JSON on all 279 pads (0 mismatches).

Datasheets used: `refs/j.pdf` (JMS583, PDS-17001 rev 2.1), `refs/t.pdf` (TPS563201, SLVSD90B), `refs/r.pdf` (TPS3839, SBVS193D), `refs/l.pdf` (Coilcraft XAL40xx). The Amphenol and TE drawings were not in `refs/` (the agent's copies are "Access Denied" pages); I fetched them from DigiKey's mirror and from te.com.

---

## 1. USB-C receptacle (J1, Amphenol 12401548E4#2A): OK

Evidence: Amphenol drawing pin table and "Recommended PCB layout"; circuit JSON pads `J1.1` to `J1.28`; `layout.py` lines 157 to 179.

| Contact | Pad | Net | Spec | Result |
|---|---|---|---|---|
| A1, A12, B1, B12 | J1.1, .12, .13, .24 | GND | GND | OK |
| A4, A9, B4, B9 | J1.4, .9, .16, .21 | VBUS | VBUS | OK |
| A2, A3 | J1.2, .3 | TX1P, TX1N | SSTXp1, SSTXn1 | OK |
| B11, B10 | J1.23, .22 | RX1P, RX1N | SSRXp1, SSRXn1 | OK |
| B2, B3 | J1.14, .15 | TX2P, TX2N | SSTXp2, SSTXn2 | OK |
| A11, A10 | J1.11, .10 | RX2P, RX2N | SSRXp2, SSRXn2 | OK |
| A6, B6 | J1.6, .18 | DP | D+ | OK, both rows joined |
| A7, B7 | J1.7, .19 | DM | D− | OK, both rows joined |
| A5 | J1.5 | CC1 | CC1 | OK |
| B5 | J1.17 | CC2 | CC2 | OK |
| A8, B8 | J1.8, .20 | none | SBU1, SBU2 | OK, unused |
| Shell ×4 | J1.25 to .28 | GND | Shell | OK, tied straight to ground |

- **CC resistors: OK.** R5 5.1 k from CC1 to GND and R6 5.1 k from CC2 to GND, one each (`layout.py` 469 to 473). CC1 also goes to U1.62 and CC2 to U1.61.
- **Both orientations: OK by wiring, with one thing I could not check.** Port 1 of the JMS583 (pins 21, 22, 26, 27) goes to the TX1/RX1 contacts and port 2 (pins 23, 24, 28, 29) to TX2/RX2, with polarity kept. The chip has its own multiplexer and CC logic (PDS-17001 section 2.2). The datasheet does not say which CC pin selects which port. The board uses the natural pairing (CC1 with port 1). If JMicron's pairing were the opposite, SuperSpeed would fail in both orientations and the drive would fall back to USB 2.0. **Could not check**: no public reference schematic found.
- The JMS583 CC pins are rated 3.3 V maximum (Table 7). With a 5 V VCONN on the unused CC pin from an e-marked cable, the pin sees more than that through nothing but the 5.1 k to ground. This is how I understand most JMS583 products are built, so I rate it minor. Inference, not verified.

## 2. JMS583 (U1): OK on every pin; three concerns

Evidence: PDS-17001 Tables 2 to 9 (pages 9 to 13), Figure 3 (page 5); circuit JSON pads `U1.1` to `U1.65`; `layout.py` lines 85 to 105.

All 64 pins and the exposed pad were read against the tables:

| Pins | Function | Net on board | Result |
|---|---|---|---|
| 1 | VDDREG, 5 V for the 1.0 V regulator | VBUS, C11 1 µF | OK (see concern a) |
| 63, 64 | Regulator ground, LXO | GND; LXO to L2 4.7 µH to V1V0 | OK. Table 5 asks for 4.7 µH. |
| 2, 31, 53 | VCCK 1.0 V | V1V0 | OK |
| 20, 25, 30, 33, 36, 40, 43, 46, 49 | AVDDL 1.0 V | V1V0 | OK. Tied straight to VCCK, no filter. |
| 6, 11, 32, 56 | VCCO 3.3 V | V3V3 | OK |
| 52 | XAVDDH 3.3 V | V3V3, C32 | OK |
| 16 | VBUS, input of the internal 3.3 V regulator | VBUS | OK |
| 19 | AVDD33, output of the internal regulator | Own net, C14 4.7 µF only | OK. Table 4 note 3 asks for 4.7 µF when the pin feeds nothing external. |
| 39 | REXT | R1 12 k 1 % to GND | OK (Table 2) |
| 50, 51 | XIN, XOUT | Y1 25 MHz, C15 and C16 15 pF | OK. 15/2 + about 2.5 pF stray gives the crystal's 10 pF load. ESR 40 Ω against 55 Ω max (Table 14). |
| 15 | RST# | R4 10 k and C13 1 µF from U4 | OK (see item 5) |
| 60 | TME | GND | OK (Table 8: keep at 0) |
| 3, 4, 5, 7 | Flash SO, SCK, SI, CE# | U3 pins 2, 6, 5, 1 | OK. GPIO0 is the chip's data input and goes to the flash DO. |
| 10 | GPIO6, VBUS detect | R2 10 k / R3 15 k from VBUS, 3.0 V | OK (section 5.4.2) |
| 8, 9, 12, 13, 14, 57, 58, 59 | GPIO4, 5, 7, UART, GPIO10 to 12 | Unconnected | OK. All have internal pull-ups. No activity LED on GPIO4. |
| 61, 62 | CC2, CC1 | CC2, CC1 | OK |
| 17, 18 | DM, DP | DM, DP | OK |
| 21, 22 / 23, 24 | U_TXP1, U_TXN1 / U_TXN2, U_TXP2 | Through C1 to C4, 100 nF, to J1 | OK. Table 3 asks for 100 nF on each transmit line. Capacitors are on the chip's transmit side only. |
| 26, 27 / 28, 29 | U_RXP1, U_RXN1 / U_RXN2, U_RXP2 | Direct to J1 | OK |
| 37, 38 / 44, 45 | P_TXN1, P_TXP1 / P_TXN0, P_TXP0 | Through C5 to C8, 220 nF, to J2 | OK. Table 2 asks for 220 nF. |
| 34, 35 / 41, 42 | P_RXN1, P_RXP1 / P_RXN0, P_RXP0 | Direct to J2 | OK. The SSD carries its own transmit capacitors. |
| 47, 48 | CLKN, CLKP | J2.53, J2.55 | OK |
| 54, 55 | P_RSTN, P_CLKREQN | J2.50, J2.52, each with 10 k to 3.3 V | OK |
| 65 | Exposed pad | GND | OK |

Pair polarity is right on all nine pairs (four USB, four PCIe, the clock).

Concerns:

- **a. Input capacitor of the internal 1.0 V switcher is small. Serious risk, inferred.** VDDREG has only C11, 1 µF 0402 10 V, which is about 0.4 µF at 5 V bias. The next bulk capacitor on VBUS is C18 at U2, about 30 mm away through the L3 plane. The regulator delivers about 0.66 A at 1.0 V (Table 21: 238 + 423 mA). The datasheet gives no value, so I cannot call this a defect against the datasheet; a buck input normally gets 4.7 to 10 µF beside the pin. Pin 16, the supply of the USB 2.0 analog regulator, shares the same net.
- **b. 1.0 V output capacitance** is C10 10 µF plus seven 100 nF. The datasheet gives no figure. **Could not check.**
- **c. Sequencing.** Table 25 wants the 3.3 V and 1.0 V rails within ±5 ms of each other. The 3.3 V rail comes from U2 (1 ms soft start, `refs/t.txt` line 254) and the 1.0 V rail from inside the chip. **Could not check** the internal regulator's start-up.

## 3. M.2 Key M socket (J2): OK

Evidence: circuit JSON pads `J2.1` to `J2.77`; `layout.py` lines 107 to 155; TE drawing sheet 3 for pin numbering; M.2 Key M pin table (I did not open the PCI-SIG document itself; I used a published copy of the table and my own knowledge of it).

| Pins | Net | Spec | Result |
|---|---|---|---|
| 49, 47 | PET0P, PET0N from U1.45, U1.44 through C8, C7 | PETp0, PETn0, host transmit | OK |
| 43, 41 | PER0P, PER0N to U1.42, U1.41 | PERp0, PERn0, host receive | OK |
| 37, 35 | PET1P, PET1N from U1.38, U1.37 through C6, C5 | PETp1, PETn1 | OK |
| 31, 29 | PER1P, PER1N to U1.35, U1.34 | PERp1, PERn1 | OK |
| 55, 53 | CLKP, CLKN | REFCLKp, REFCLKn | OK |
| 50 | PERSTn, R7 10 k to 3.3 V | PERST# | OK (see note) |
| 52 | CLKREQn, R8 10 k to 3.3 V | CLKREQ# | OK |
| 2, 4, 12, 14, 16, 18, 70, 72, 74 | V3V3 | 3.3 V | OK, all nine, each with its own via |
| 1, 3, 9, 15, 21, 27, 33, 39, 45, 51, 57, 71, 73, 75 | GND | GND | OK, all fourteen, each with its own via |
| 5, 7, 11, 13, 17, 19, 23, 25 | none | Lanes 2 and 3 | OK. The SSD trains at ×2. |
| 10, 38, 54, 68, 69 and the rest | none | LED1#, DEVSLP, PEWAKE#, SUSCLK, PEDET, NC | OK to leave open for an NVMe drive |

Direction is right: the bridge's transmit reaches the socket's PET pins, which are the SSD's receive.

Note: PERST# is pulled up, so the SSD sees reset released from power-on until the bridge firmware drives the pin. A pull-down is the cautious choice. Minor, inferred.

## 4. TPS563201 (U2): OK, with thin margins

Evidence: SLVSD90B Table 4-1 (page 3), section 5.5, Table 7-2 and sections 7.2.2.4 and 7.2.2.5 (pages 15 and 16); circuit JSON pads `U2.1` to `U2.6`; `layout.py` lines 571 to 614.

| Item | Board | Datasheet | Result |
|---|---|---|---|
| Pins | 1 GND, 2 SW, 3 VBUS, 4 FB, 5 VBUS, 6 BST | 1 GND, 2 SW, 3 VIN, 4 VFB, 5 EN, 6 VBST | OK |
| Divider | R9 33.2 k, R10 10 k | 33.2 k / 10 k for 3.3 V | OK. 0.768 × 4.32 = 3.318 V |
| Inductor | L1 2.2 µH XAL5030, 9.2 A saturation | 2.2 µH, peak about 3.5 A | OK |
| Output capacitors | C19, C20 2 × 22 µF 1206 10 V | 20 to 68 µF | OK. About 30 µF effective at 3.3 V. |
| Input capacitor | C18 10 µF 0805 10 V | "over 10 µF" | **Minor defect.** About 4 to 5 µF effective at 5 V. No 100 nF at pin 3. |
| Bootstrap | C17 100 nF, BST to SW | 0.1 µF | OK |
| Enable | Tied to VIN | Rated 19 V | OK |
| Sense point | R9 top taken at C19, not at the switch node | | OK |

Can it deliver 3 A? Yes on paper, with little to spare:

- Current limit is 3.3 A minimum (section 5.5). Ripple is about 0.9 A peak to peak at 5 V in.
- Loss is about 1 W in a SOT-23-6 at 92.6 °C/W, so about 90 °C rise at a sustained 3 A. The part sits on the bottom under the SSD.
- At low input the rail drops out. With 4.0 to 4.4 V at the connector (allowed at 3 A through a cable) and 3 A load, the duty cycle needed exceeds what the 220 to 310 ns minimum off-time allows, and 3.3 V sags. Recommended minimum input is 4.5 V. Inferred from the datasheet figures; the regulator was fixed by the prompt.

## 5. Protection and power-up

| Item | Finding | How much it matters |
|---|---|---|
| ESD on USB lines | **Missing.** No protection on D+/D−, the four SuperSpeed pairs, CC or VBUS. | Not for first power-up. Serious for a product that is plugged by hand. |
| Fuse, current limit, load switch | **Missing.** | See the 900 mA row. |
| Inrush | About 11.2 µF nominal on VBUS at plug-in (C18, C11, C35, C36), about 6 µF effective. Then a 1 ms soft start into about 55 µF plus the SSD, roughly 0.3 to 0.6 A for 1 ms. | OK. Near the 10 µF USB limit on paper, under it in effect. |
| Reset timing | U4 TPS3839K33 watches V3V3 at 2.93 V; delay 120 / 200 / 350 ms (SBVS193D); R4 and C13 add about 8 ms to reach 1.77 V. PDS-17001 Table 25 wants at least 120 ms; the 500 ms maximum does not apply with a supervisor. | OK, at the edge at the 120 ms minimum. |
| VBUS detect | R2 10 k, R3 15 k give 3.0 V on GPIO6. | OK |
| 900 mA port | Nothing reads the source's advertised current and nothing limits the load. A drive pulling 1 to 2 A at 3.3 V takes 0.8 to 1.6 A from 5 V, plus about 0.2 A for the bridge. On a 900 mA port the host may cut the port or VBUS may sag until the 3.3 V rail drops out and the bridge resets. | Moderate. Same as most low-cost enclosures. Needs a 1.5 A or 3 A port for a demanding drive. |
| Firmware | U3 is blank. None supplied. | Could not check what the bridge does without it. |

## 6. Board against schematic: OK

- Result of my geometric check: **93 copper islands = 51 nets + 42 unconnected pads. No island holds two nets. No net is split.**
- Pours: L2 is one ground polygon. L3 holds VBUS, V1V0 and two V3V3 polygons. Every foreign via and pin has clearance in the pours.
- Closest approach between different nets is 0.100 mm (six places, for example via CC1 at 10.22, 19.73 to the DM track on the bottom). No overlap anywhere.
- No via sits in a pad. Unplated holes clear copper by 0.2 mm or more.
- Gerber spot check: U1.1, J1.A1, J2.1 and J2.75 on `L1-Top.GTL`, U2.1 and L1.1 on `L4-Bottom.GBL`, the five unplated holes and the outline are where the circuit JSON puts them, not mirrored.

## 7. Footprints

### JMS583 QFN64 (U1): OK

Evidence: PDS-17001 Figure 3 (page 5) and Figure 4 (pages 6 and 7).

- Pin 1 at (7.13, 7.00), pins 1 to 16 down the left side, 17 to 32 left to right along the bottom, 33 to 48 up the right side, 49 to 64 right to left along the top. This is counter-clockwise seen from above, the datasheet's top view turned 90° clockwise. **Not mirrored.**
- Pitch 0.40 mm (datasheet e = 0.4). Lands 0.20 × 0.77 mm centred 3.87 mm out; leads are 0.20 × 0.40 mm on an 8 mm body. Exposed pad land 4.46 mm (datasheet 4.36 to 4.56).

### USB-C receptacle (J1): OK

Evidence: Amphenol drawing 12401548E4#2A rev X7, "Recommended PCB layout"; KiCad `USB_C_Receptacle_Amphenol_12401548E4-2A_CircularHoles`.

| Feature | Drawing | Board | Result |
|---|---|---|---|
| A row | 12 SMD pads 0.30 × 0.70, pitch 0.50, 0.66 behind datum C | x 8.25 to 13.75, y 19.00, 0.30 × 0.70 | OK |
| B row | 12 holes ⌀0.40, two rows 0.65 and 1.35 in front of datum C, spans 5.60 / 4.80 / 3.20 / 1.60 and 2.40 / 0.80 | y 20.31 and 21.01, drill 0.40, pad 0.65 | OK |
| Locating posts | ⌀0.65 and 0.95, 7.20 apart, on datum C | (7.40, 19.66) ⌀0.65; (14.60, 19.66) ⌀0.95, unplated | OK |
| Shell tabs | Rear pair 1.25 and front pair 7.20 in front of datum C; 8.26 and 8.98 apart; slots 0.5 × 1.1 | (11 ± 4.13, 20.91), (11 ± 4.49, 26.86); round ⌀1.10 holes, 1.35 pads | OK. Round holes instead of slots, as in the KiCad variant; a 0.7 mm tab fits. |
| Handedness | Looking into the mouth with the board below: A1 top left, B12 bottom left | Mouth faces +Y (bottom edge), A1 at low X | OK, **not mirrored** |

- Annular ring on the B-row and shell holes is 0.125 mm. The pitch leaves no room for more. Ask the fabricator.
- The drawing appears to show B-row pins 0.8 mm long, so they will not come through a 1.6 mm board. Solder joints cannot be inspected from the back. Minor; my reading of the drawing.
- The part is obsolete at DigiKey. The agent says so. A purchasing risk.

### M.2 socket (J2, TE 1-2199230-6): OK

Evidence: TE customer drawing C-2199230 rev B4, sheet 3 "Recommended PCB outline", sheet 1 section view, sheet 2 part table.

| Feature | Drawing | Board (relative to peg line x = 28.25, centre y = 14) | Result |
|---|---|---|---|
| Odd row, 34 pads | 0.30 × 1.55, pitch 0.5, centres 5.275 behind the peg line, pin 1 at 9.25 from centre | x 22.975, pin 1 at y 23.25, pin 75 at y 4.75 | OK |
| Even row, 33 pads | 0.30 × 1.55, centres 2.275 in front, pin 2 at 9.00 from centre | x 30.525, pin 2 at y 23.00, pin 74 at y 5.00 | OK |
| Key | M key: pins 59 to 66 absent | Absent | OK |
| Locating holes | ⌀1.1 on the pin 1 side, ⌀1.6 on the pin 75 side, 20 apart | (28.25, 24) ⌀1.1; (28.25, 4) ⌀1.6, unplated | OK |
| Solder peg pads | 1.2 × 2.75 at ±10.35, centred 4.5 behind the peg line | Centred 4.675 behind | 0.175 mm off. Harmless: the peg at 4.4 is well inside the pad. |
| Part number | 1-2199230-6 is key M, 30 µin gold (sheet 2 table) | | OK |

Handedness: on sheet 3 the card enters from the even-row side, and with the card pointing down the page pin 1 is at the left. On the board the card points to +X and pin 1 is at the bottom (high Y). That is the drawing turned 90° counter-clockwise. **Not mirrored.** The even row (the card's underside contacts) is on the card side, as in the section view.

### Other footprints

| Part | Finding |
|---|---|
| **U3 flash** | **Defect, serious.** The land pattern is a 150-mil SOIC-8: rows 5.4 mm apart, pads 0.6 × 1.5 mm reaching 3.45 mm from centre (`layout.py` 358 to 368). The parts list names W25X40CLSSIG, which distributors list as SOIC-8 208-mil (about 7.9 mm across the lead tips, feet from roughly 3.3 to 3.95 mm). The feet land on the outer 0.15 mm of the pads or miss. W25X40CLSNIG (150-mil) fits. Pin order and pin 1 are right. The package width is confirmed by the LCSC and DigiKey listings; the 208-mil lead dimensions are the standard outline figures, not read from Winbond's datasheet. |
| U2 TPS563201 | Mounted on the bottom and correctly mirrored for it: seen from below, pin 1 is top left and the order is counter-clockwise. Lands 1.14 × 0.60 at 0.95 pitch, rows 2.24 mm apart; TI's pattern has rows 2.7 mm apart. Leads still land on the pads with 0.17 to 0.4 mm of toe. Minor. |
| U4 TPS3839 SOT-23 | Pin 1 GND, 2 RESET, 3 VDD, as the datasheet. OK. |
| Y1 3225 | Pads 1 and 3 crystal, 2 and 4 ground. OK. |
| L1, L2 | Match KiCad's Coilcraft XAL5030 and XAL4030 lands exactly. OK. |
| C5/C6, C7/C8 | Pads of neighbouring capacitors are 0.16 mm apart with different nets. Too close for a solder-mask web. Bridging risk at assembly. Minor. |

## 8. Mechanics

- **2280 mounting point: OK.** TE sheet 1 puts the bottom of the card slot 1.75 mm behind the peg line, so the screw centre belongs 80 − 1.75 = 78.25 mm in front of it. The hole is at x = 28.25 + 78.25 = 106.5, y = 14, on the socket centreline. The card ends 3.5 mm inside the 110 mm board.
- The mounting hole is a bare ⌀2.3 mm unplated hole. It needs a loose spacer of about 2.5 mm (the card's underside sits 2.48 mm above the board, TE sheet 1) with a screw and nut. The parts list leaves this open. The screw is not grounded. Minor.
- **USB-C at a board edge: OK.** The body front is 5.23 mm in front of the footprint origin (drawing: 9.59 from datum C), so it overhangs the bottom long edge by 1.25 mm. The front shell pads are 0.47 mm from the edge.
- The receptacle is on the **long** edge near the left end, so the cable leaves at right angles to the SSD. The prompt did not fix this. It will not suit a normal in-line enclosure.
- **Under the SSD: OK.** Only R7 and R8 (0402, about 0.35 mm high) are on the top side under the card, with 2.48 mm of room.
- **Both sides are populated.** Bottom: U2, L1 (3.1 mm high), C17 to C36, R1, R9, R10, C3, C4. Needs two-sided assembly.
- A CC2 track runs on the top layer under the metal shell of J1 (from J1.17 to R6, `layout.py` 509), covered only by solder mask. A scratch there shorts CC2 to ground. Minor.

## 9. Layout quality

**Differential pairs**

| Pair | Length P / N (mm) | Layers | Vias | Under it |
|---|---|---|---|---|
| USB TX1 (chip to capacitor to J1) | 4.59 / 4.49 | Top | 0 | L2 ground |
| USB RX2 | 5.32 / 5.32 | Top | 0 | L2 ground |
| USB TX2 | 7.19 / 7.24 | Top 0.9, bottom 6.3 | 1 | **L3 VBUS pour** |
| USB RX1 | 8.38 / 8.37 | Top 4.2, bottom 4.2 | 1 | Top: ground. Bottom: **L3 VBUS pour** |
| PCIe TX0, TX1 | 8.42 / 8.52, 8.50 / 8.60 | Top | 0 | L2 ground |
| PCIe RX0, RX1 | 9.49 / 9.58, 9.58 / 9.66 | Top | 0 | L2 ground |
| REFCLK | 9.24 / 9.33 | Top | 0 | L2 ground |

- Matching within each pair is 0.12 mm or better. All routes are under 10 mm. Good.
- **The bottom-layer halves of USB TX2 and RX1 run over the VBUS pour on L3, not over ground.** The return path has to cross from VBUS to ground through C35 or C36 (100 nF, 2 to 5 mm away) where the signal changes layer and at the connector. Each plug orientation uses one of these two pairs. The pairs are tightly coupled and short, so I expect it to work, with reduced margin at 10 Gb/s. Serious risk, inferred.
- PCIe pairs are 0.265 mm wide with a 0.23 to 0.27 mm gap over 0.21 mm of prepreg. My closed-form estimate is 95 to 100 Ω against the 85 Ω target; the agent's own model says 86 Ω. Over 9 mm it does not matter much. USB sections at 0.25 / 0.15 mm come out near 90 Ω. **Could not check** properly without a field solver.
- CC1 runs for 5 mm on L2, cutting a slot in the ground plane under the back of J1. It sits beyond the ends of the A-row pads, not across a pair. Acceptable.

**Decoupling at the JMS583.** Twelve 100 nF capacitors (C23 to C34) sit on the bottom directly under the chip, each within about 1.2 mm of the via of the pin it serves (C32 to pin 52 is the longest at about 3 mm). All four VCCO pins and XAVDDH have their own. Seven of the twelve 1.0 V pins have their own; pins 30, 31, 43, 46 and 49 share through the L3 pour. Good.

**JMS583 exposed pad.** No vias inside the pad. Nine ground vias sit around it, joined by 0.32 mm top tracks. Electrically fine. Thermally weak for a chip that dissipates most of a watt.

**Regulator switching loop.** C18 sits right beside pins 1 and 3 of U2 on the same layer; the loop is about 2 mm across. Four ground vias and four VBUS vias are next to it. The switch-node track runs between the pads of C18, 0.59 mm wide for 2.5 mm, then 1.4 mm wide to L1. Tight but workable.

**The 3 A path**

| Section | Copper | Comment |
|---|---|---|
| J1 to U2, VBUS | L3 pour, 3.6 mm strip along the bottom edge | Leaves the connector through two necks about 0.5 to 0.8 mm wide beside the shell pegs. My grid solve gives 11.7 mΩ, 28 mV and 67 mW at 2.4 A with 17.5 µm copper. Acceptable. |
| U2 to L1 | 0.59 mm for 2.5 mm, then 1.4 mm, bottom | Acceptable, short |
| L1 to C19, C20 | 1.57 mm, bottom | OK |
| Output into L3 | Four vias, 0.6 / 0.3 mm | About 0.75 A each. Acceptable, no spare. |
| L3 to the socket | V3V3 pour, 6 mm at its narrowest | OK |
| Socket pins | Nine vias 0.55 / 0.25 mm on 0.29 mm stubs | OK, 0.33 A each |

**Fabrication.** 103 of the 136 vias use a 0.2 mm drill with a 0.40 or 0.45 mm pad, and several clearances are exactly 0.100 mm. This is at the edge of JLCPCB's 4-layer rules and may cost extra. **Could not check** against JLCPCB's current rule table.

---

## Defect list

**Fatal:** none found.

**Serious**

1. U3: the parts-list flash (W25X40CLSSIG, 208-mil) does not fit the 150-mil footprint. Verified against distributor package data and the pad coordinates. Fix by ordering W25X40CLSNIG.
2. No firmware for the flash. Stated by the agent; effect on a blank board not known.
3. J1 is obsolete. A purchasing risk, stated by the agent.
4. USB TX2 and RX1 run over the VBUS plane on the bottom layer. Inferred risk to 10 Gb/s margin.
5. Only 1 µF on the input of the JMS583's internal 1.0 V switcher. Inferred risk.
6. No ESD protection and no current limiting. Does not stop first power-up.

**Minor**

- U2 input capacitor is under TI's "over 10 µF" once derated; no 100 nF at the pin.
- 3.3 V rail drops out at 3 A when VBUS at the connector is below about 4.4 V.
- U2 land pattern is narrower than TI's.
- PCIe pair impedance probably above 85 Ω.
- AC-coupling capacitor pads 0.16 mm apart (C5/C6, C7/C8).
- No vias in the JMS583 exposed pad.
- PERST# pulled up, not down.
- CC2 track under the USB-C shell.
- Mounting hole is bare and ungrounded; spacer not specified.
- USB-C on the long edge.
- M.2 peg pads 0.175 mm off the TE position.
- 0.2 mm via drills and 0.125 mm annular rings at the fabricator's limit.
- No activity LED.

**Could not check**

- Which CC pin the JMS583 pairs with which SuperSpeed port.
- JMicron's reference values for the VDDREG and 1.0 V capacitors, strap pins, and the 3.3 V to 1.0 V sequencing.
- Behaviour with a blank flash.
- Trace impedance to better than a rough estimate.
- The schematic PDF and the Gerbers in full (spot checks only).
- J1 pin length in a 1.6 mm board.
- JLCPCB's current design rules.
