# USB-C PD hub, rev A: what was checked

21 December 2026. KiCad 10.0.8. Nothing has been built or powered; every result below comes from design files, datasheets and calculation.

## Files

| File | Contents |
|---|---|
| `../hub/usb_pd_hub.kicad_pro` | KiCad project: schematic, routed board, own symbol and footprint libraries |
| `schematic.pdf`, `board_layers.pdf` | Printable schematic (11 pages) and board layers |
| `gerber_drill.zip` | Gerbers (4 copper, mask, paste, silkscreen, outline) and drill files, also unzipped in `gerber/` |
| `BOM.csv`, `CPL.csv` | Parts list (325 parts, 70 lines) and placement file in JLCPCB's format |
| `usb_pd_hub.step`, `render_*.png` | 3D model and pictures. The SD slot, fuse and a few ICs have no 3D model, so only their pads show |
| `checks/` | ERC and DRC reports |

## Order settings

4 layers, 1.6 mm, stackup JLC04161H-7628, impedance control on, ENIG recommended for the 0.4 mm pitch parts.

## Before ordering

1. **Check part rotation in JLCPCB's placement preview.** Rotation for J1, J70, J800, J900, U1, U10, U20, U50, U600, U601, U605 and D600 (and their port 2 twins) was fitted to vendor footprints. The other ICs, Q600/Q700 and the polarised capacitors follow a public KiCad-to-JLCPCB table. **These have no confirmed rotation:** D1, D2, D3, D31, D32, D70, D601, D602, D701, D702, D800, D801, D900, D901, Q1, J30, J50, J600, J700. U31 was set by analogy with the other QFN parts, so check it too.
2. **Order the low-stock parts early.** See Parts below.
3. **Plan the firmware.** The USB-C outputs give no power until it runs.

## Results

| Check | Result |
|---|---|
| Schematic rules (ERC) | 0 errors, 0 warnings |
| Board rules (DRC) | 0 errors, 0 unrouted, 0 differences from the schematic, 8 or 9 warnings (below) |
| Netlist against datasheets | Reviewed net by net; matches the intent |
| Pinout and pad position | 10 of the hardest footprints compared pad by pad with separate vendor footprints; all match (for U601, 6 of its 10 pads could be compared) |
| Gerber read-back | 100.0 x 80.0 mm, 4 copper layers, every plated round hole has a pad on every layer, no copper within 0.5 mm of the edge |
| Power budget at full load | About 121 W: 5.0 A of 6 A at 24 V. 5 V rail 4.5 A of 5 A |
| Voltage drop in copper, full load | 24 V: 48 mV worst. USB-C VBUS: 21 mV after the switch. USB-A VBUS: 6 mV. 1.2 V: 15 mV. 3.3 V: 19 mV |
| Busiest via | 1.12 A |
| 5 Gb/s pairs | 0.20 mm track, 0.12 mm gap: about 91-92 ohm by my field solver. Top layer only, 0.08 mm worst mismatch within a pair, no other track closer than 0.25 mm. Ground below is unbroken except for slivers at via clearances (0.08 mm² or less per track) |

Remaining DRC warnings, none of which needs a change:

- 2-3 narrow copper joints (one on 3.3 V, the others on ground), each also connected by another path. The count varies by one when KiCad refills the ground areas.
- 4 footprints (J1, J50, J800, J900) differ from the library because outline strokes past the board edge or over pads were moved off the silkscreen.
- 2 small copper slivers on the top layer.

## JLCPCB limits

Compared with [JLCPCB's published capabilities](https://jlcpcb.com/capabilities/pcb-capabilities):

| Item | Limit | This board |
|---|---|---|
| Track / gap | 0.09 / 0.09 mm | 0.15 mm / 0.10 mm (0.12 mm inside pairs) |
| Via | 0.45 mm pad with 0.20 mm hole avoids extra cost | 0.45 / 0.20 and 0.50 / 0.30 mm |
| Hole to hole | 0.20 mm vias | 0.25 mm |
| Component hole ring | 0.15 mm minimum, 0.20 recommended | 0.15 mm on the USB-C shells (Amphenol's pattern), 0.25 or more elsewhere |
| Plated slot | 0.50 mm | 0.50 mm |
| Copper to edge | 0.20 mm | 0.50 mm |
| Silkscreen | 0.15 mm line, 1.0 mm text | 0.15 mm, 1.0 mm |
| SMD pad | 0.25 x 0.25 mm | **0.20 mm wide** on U10, U20, U31, U604, U704, as their 0.4 mm pitch requires |

- The last row is narrower than the page's general figure. JLCPCB stocks these parts, but expect a possible query.
- Amphenol's drawing shows a 0.65 x 0.95 mm unplated slot for one locating peg, below JLCPCB's 1.0 mm slot minimum. It is now a round 0.65 mm hole; the peg is 0.40 mm.

## Parts

**No exceptions: every part was in JLCPCB's stock when queried on 21 December 2026.** Parts come to about $67 per board at the first listed price tier. Lowest stock:

| Part | Used per board | Stock |
|---|---|---|
| HD3SS3220RNHT (U31) | 1 | 137 |
| DC jack DC-005R-8A-2.5 (J1) | 1 | 208 |
| SD slot DM1AA-SF-PEJ(82) (J50) | 1 | 296 |
| USB5744-I/2G (U10, U20) | 2 | 359 |
| 4.7 uH inductor MWSA0804S-4R7MT (L1, L600, L700) | 3 | 548 |

## How the main requirements are met

- **No power back to the computer.** The computer port's VBUS goes only to two high-value sense resistors, a 1 uF capacitor and a protection diode. Nothing on the board can drive it.
- **PD outputs.** TPS55289, then a TPS25947 switch: reverse blocking, 3.67 A breaker, 22.6 V over-voltage cut-off. Each port has VCONN switches, a VBUS discharge path, short-to-VBUS protection on CC and D+/D-, and ESD parts.
- **USB-A outputs.** One current-limited switch each; hub 2 is strapped for BC1.2 CDP.

## What firmware must do

- Turn on each TPS55289 over I2C, set its voltage and current limit, run PD, VCONN and discharge, and set the USB 3 orientation switch.
- Read hub 2 over SMBus to light the two USB-A LEDs. I could not get Microchip's register note AN1903, so that readout is unconfirmed.
- With a blank MCU, both hubs start from their straps, so USB data on the USB-A ports and the SD reader should work. The power LED lights without firmware.

## Known compromises

- **Swapped polarity on some 5 Gb/s pairs.** Both links between the hubs, both PD ports in one plug orientation, and three lanes at the computer port have + and - swapped to keep the pairs straight. This relies on the polarity correction USB 3 requires in every receiver. USB 2.0 pairs are not swapped.
- **USB 2.0 pairs cross plane gaps.** They run on the bottom layer over splits in the layer 3 power areas. That is a small risk at 480 Mb/s; check the eye diagram on the first board.
- **Heat.** About 8-9 W is lost at full load, with a rough estimate of 50 °C rise in still air. Use a vented case or some airflow, and measure it before running at full load for long.
- **USB-A connectors** are rated at 1.5 A, exactly the required current, with no margin.
- **Crystal traces.** Two of the crystal connections (U10 and U50) pass through two vias each.
- **Reference labels.** 222 of the reference labels do not fit at the legal text size, so they are on the assembly layer (F.Fab) only.

## First power-up

1. Use a current-limited 24 V supply. Check 5 V, 1.2 V and 3.3 V before connecting anything.
2. Confirm there is no voltage on the computer port's VBUS.
3. Load firmware, then test each PD voltage on a dummy load, then all four outputs together while watching temperature.
4. Test 5 Gb/s on every port, in both plug orientations on the USB-C ports.
