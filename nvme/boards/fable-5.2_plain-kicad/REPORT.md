# REPORT: USB-C to M.2 NVMe adapter layout

The board is finished: all 58 parts are placed on the top side and every connection is routed.
Both checks pass on the saved `nvme_bridge.kicad_pcb`.

| Check | Result |
|---|---|
| `python3 judge/referee.py --kicad nvme_bridge.kicad_pcb --finished` | PASS, 0 unrouted, no other KiCad DRC findings |
| `python3 judge/same_rules_drc.py --kicad nvme_bridge.kicad_pcb` | 0 violations + 0 unconnected |

The board has 682 tracks, 213 vias and 10 copper pours.

## What I did

The layout is scripted with KiCad's Python API. `work/build.py` starts from the untouched original board (`work/orig.kicad_pcb`), places the parts (`work/place.py`), draws every track, via and pour (`work/route.py`), fills the pours and saves. No autorouter was used.

**Placement**
- The bridge chip U1 sits between the USB-C connector and the M.2 socket, with its USB pins facing J1 and its PCIe pins facing J2.
- The ESD arrays U5/U6 are directly at J1, with the series capacitors behind them.
- The 3.3 V buck (U2, L2, C30/C31) is in the lower-left corner, next to the socket's 3.3 V pins.
- The flash, LED, 1.0 V inductor and crystal are around U1. Nothing is in the area under the SSD.

**Layers**
- F.Cu: all parts and most signals, the VBUS pour at the buck input, the 3.3 V output pour, and ground pour.
- In1: solid ground plane with no tracks.
- In2: ground plane with a few tracks (3.3 V feed to U1 along the top edge, a copy of the VBUS trunk, the VBUS pin link at J1, two SPI hops and one short 1.0 V hop).
- B.Cu: the pair sections that have to cross, VBUS trunk, 1.0 V pour under U1, 3.3 V pour under the socket, slow signals, and ground pour.

**High-speed pairs**
- USB SuperSpeed pairs are 0.19 mm wide with a 0.10 mm gap (the 90 Ω geometry in `design.json`). PCIe pairs are 0.23/0.10 mm (85 Ω).
- Between J1 and the ESD parts the SuperSpeed pairs run 0.3 mm wide on the 0.5 mm pad pitch.
- Each pair is length-matched within itself with small bumps near the mismatch:

| Pair | P / N length (mm) | Layer changes |
|---|---|---|
| USB TX1 | 9.053 / 9.054 | 0 |
| USB RX1 | 16.117 / 16.121 | 1 |
| USB RX2 | 11.748 / 11.748 | 0 |
| USB TX2 | 11.312 / 11.300 | 3 |
| PCIe RX | 10.835 / 10.835 | 0 |
| PCIe TX | 10.142 / 10.145 | 0 |
| PCIe REFCLK | not matched by script | 2 |

**Power**
- VBUS runs from J1 to the buck as a 0.6 mm B.Cu track with a parallel In2 track (0.4 mm near J1, 0.6 mm after), landing on three vias at the input capacitors.
- 3.3 V leaves L2 into a top pour at least 2.4 mm wide, with no other-net pad or via in its throat. It reaches socket pins 2, 4 and 12–18 directly, and pins 70–74 through a B.Cu pour with ten 0.6 mm vias down and two vias up.
- 1.0 V is a B.Cu pour under U1, with a via at each 1.0 V pin.
- The buck switch node goes from U2 to L2 as a 0.4 mm top neck between C26's pads plus a 1.0 mm B.Cu strap with two 0.6 mm vias at each end.

**Ground**
- U1's exposed pad has 9 vias. Each decoupling capacitor has a ground via at or beside its pad; some neighbouring pairs share one.
- The socket's ground pins are tied to vias inside the socket footprint.
- 76 stitching vias tie the four ground layers together across the empty card area.

## What I checked

- Both judge scripts, on the final saved file (results above).
- KiCad's own DRC on the project as saved, with the fab rules, with and without refilling the pours: 0 violations, 0 unconnected.
- Pair lengths, computed from the drawn geometry (table above).
- A script check (`work/xcheck.py`) that no SuperSpeed or PCIe track crosses a break in its reference plane. In1 has no tracks. On B.Cu the only crossing is USB2 D− over the 0.3 mm In2 VBUS link at J1, and no SuperSpeed or PCIe track runs within 0.25 mm (in plan) of non-ground copper on In2.
- Rendered images of the top and bottom copper, read by eye for power-path width, pour continuity and stray copper. This found and fixed one real fault: two ground vias had pinched the 3.3 V output pour to about 0.3 mm beside the socket tab. C32 and C33 were moved to clear it.

## Changes outside the board file

- **`nvme_bridge.kicad_pro` now carries the fab rules from `judge/test_rules.json`.** The original had KiCad's defaults (0.2 mm clearance and track width), which this board cannot meet at U1's 0.5 mm pitch. The original is kept as `work/default_rules_backup.kicad_pro.json`.
- **Reference designators are on F.Fab, not silkscreen.** The board is too dense for legible text, and silk over pads counted as violations. The assembled board will carry no designators except on J1, J2 and H1.

## What I am unsure of

- **Impedance is not verified.** I used the widths and gaps from `design.json` and ran no field solver. The 0.3 mm sections at J1 are about 89 Ω by my own estimate.
- **USB TX2 changes layer three times.** It must cross RX1, pass through U6 on top, and end on J1's through-hole B-row pins; I found no way to do it with fewer. Ground vias sit beside each change. This is the lane I would look at first if 10 Gb/s is marginal.
- **VBUS trunk heating.** About 2.3 A flows through roughly 9 mm of 0.6 mm track on two layers. I estimate about 5 mΩ, a 12 mV drop and a 10–15 °C rise. It works, but it is narrower than I would like; the pin field at J1 left no room for more.
- **Some decoupling is not at its pin.** C12 and C14 (1.0 V) sit about 3 mm south of U1 on a short spur into the 1.0 V pour. C5 (VBUS bulk) is at the buck input. U1 pin 2 and C9 are fed through a short In2 hop.
- **USB2 D± is the least tidy route.** It goes from J1 to U4 on B.Cu with a detour of about 17 mm, two via pairs and some 0.12 mm sections. That is fine at 480 Mb/s, but its impedance is not controlled along the whole path.
- **PCIe REFCLK runs on B.Cu** with two layer changes. A 4 mm stretch of the REXT trace runs 0.19 mm from the PCIe RX pair.
- **Buck switch node.** C26 sits between U2 and L2, so the 3 A inductor current splits between the 0.4 mm top neck and the B.Cu strap (about half each by my estimate). This is not the datasheet's reference layout, and ripple, EMI and the neck's temperature are not simulated.
- **VBUS pin sharing at J1.** Pins A4/B4 feed the trunk directly; A9/B9 join through a 0.3 mm In2 link of about 11 mΩ, so the four pins will not share current equally. By my estimate each pin stays under 1 A.
- **Pour pinch points were checked by eye only.** I looked at every power pour after finding the 3.3 V fault, but no tool measured the narrowest copper in each current path.
- **Net classes are not applied.** The kit's net-class patterns do not match the `/`-prefixed signal net names, so the pairs are checked as the Default class. Widths and gaps were set by hand in the script.
- **Nothing was simulated or measured.** There is no signal-integrity, power-integrity or thermal analysis behind this layout, only the rule checks and estimates above.
