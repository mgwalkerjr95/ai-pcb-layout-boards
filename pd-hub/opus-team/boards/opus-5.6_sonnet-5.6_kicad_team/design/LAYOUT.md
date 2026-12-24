# Layout rules and ownership (all agents; read fully)

Board-local coordinates: mm, origin = top-left corner, y down, 100 x 80. Placement = design/floor.py + design/blocks/*_place.json
(floor.py positions the blocks; OVERRIDE wins). `design/tools/place.sh` rebuilds work/placed.kicad_pcb, checks courtyards, renders work/pl.png.
Look at any region: `design/tools/view.sh <board.kicad_pcb> <out.png> <layers> <dpi> <x> <y> <w> <h>` (layers e.g. F.Cu,F.Mask,F.Courtyard,Edge.Cuts or B.Cu).

## Stack and rules (JLC04161H-7628)
L1 F: parts, SS pairs, local power pours. L2: solid GND, NO tracks or cut-outs ever. L3: GND, plus power pours. L4 B: signals, power pours, GND.
* 90 ohm pair = 0.20 mm wide / 0.127 mm gap on F (over L2) and on B (over L3). Tool default. >= 0.4 mm (goal 0.5) from a pair to anything else that switches, incl. another pair;
  GND pour keeps 0.2 mm.
* Default clearance 0.127, power nets 0.15, zones 0.2. Tracks >= 0.127 (use 0.15-0.2 for signals). Vias: signal 0.45/0.2, power + GND 0.6/0.3 (0.45/0.2 where tight).
  Hole-hole >= 0.25 (0.5 for component holes), hole to other copper >= 0.2, copper to edge >= 0.3. No vias in SMD pads except exposed/thermal pads and big power pads.
* 1 A per 0.6/0.3 via max. L1/L4 1 oz (0.5 mohm/sq), L2/L3 0.5 oz (1 mohm/sq).
* SS pair on B needs unbroken GND on L3 under it; SS via pairs need a GND via beside each signal via (tool does it). USB2 may cross SS only on the other outer layer.

## Tools (KiCad python = /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3)
Each owner writes design/routes/<owner>.py with `def route(c):` using the API in design/tools/copper.py (tracks, vias, zones, keepouts, pad lookup)
and design/tools/pairs.py (c.ends, c.pair, c.via_pair: A* 45-degree pair router with obstacle avoidance and skew tuning; or explicit pts).
Net names: "GND", "PD1_SSTX_P" (global) or "buckboost1/SW1" (sheet-local).
Test:  KICADPY design/tools/assemble.py --only <owner>[,other] --out work/<owner>/board.kicad_pcb --drc --box x1 y1 x2 y2 [--un] [--max n]
(about 10 s; always use your own --out dir; the GND pours on all four layers are added automatically, never draw them, only drop GND vias).
The lead runs the complete board. Do not edit the tools; ask me. You may move/rotate parts inside your region (via your *_place.json or floor.py OVERRIDE
lines for your refs only, no courtyard overlaps, connectors stay). You may swap pins that are electrically free (mux channels, SS polarity, MCU GPIOs) in your block file;
then rerun `python3 design/tools/gen_sch.py` (must end with 0 mismatches) and place.sh.

## Regions
* `power`: x 0..45.3, y 0..54.8 (input chain, 5 V, 1V2, 3V3, both buck-boosts), all layers there. Also the board-wide power distribution on L3/L4 listed below.
* `pd`: the two port blocks, x 6.5..53.5, y 58..80 incl. port LEDs. Everything local: VBUS path, gates, sense, CC, VCONN, SS from mux to connector, D+/D- to the hand-off.
  Port 2 must be the exact translation of port 1 (dx = 40.9-18.0 = 22.9).
* `data`: host port, hub1, hub2, card, USB-A incl. switches (x 45.3..100 except the MCU area x 66..100, y 0..19), all USB pairs including the long runs hub1 -> PD muxes.
* `lead`: MCU, SWD, control signals, LEDs outside the ports, autorouting of what is left, GND stitching.
* C1/C2 corridor: x 45.6..52 for y 24..55, then the band y 54.9..58 west to x 14: L1 reserved for the PD1_*/PD2_* pairs. Nothing else on L1 there; L3 must not carry
  switching power islands edges parallel to them (crossings are fine, L2 shields).
* VPD1/VPD2 go from the buck-boost bottoms to the port FETs across that band on L3+L4 pours with vias on both sides (>= 6 vias each side) at x < 13 (port 1) and
  x 30..36 (port 2).

## Power distribution (L3/L4), owner `power`
+24V: from Q102 to 5 V buck, 1V2 buck, both buck-boosts: L4 (1 oz) pour plus L1 where free. >= 6 A at the source.
+5V: from the 5 V buck output bank: L3 (and L4 where free): (a) left to the 3V3 buck, (b) buck-boost VCC resistors R301/R401, TCPP03/VCONN switches of both ports
(x 24..32 and 47..55, y 58..66), C120, (c) down the corridor on L3 and right along y 55..62 to the USB-A shunts R1101 (95.15,60.9) and R1111 (92.9,52.0), 3 A, <= 40 mV drop,
(d) GL3224 pin 15 (0.8 A) and HD3SS3220 VDD5.
+1V2: 2 A from the buck to both hubs, <= 30 mV drop (L3, plus L4 where possible); +3V3: 0.5 A to hubs, muxes, MCU, INA, LEDs.
Under every SS run on L4 (near the USB-C / USB-A connectors, and wherever `data`/`pd` cross a pair on L4) L3 must stay GND: see the keep-clear boxes below; owners add to them.
L3 keep-clear boxes (GND only): J501/J601 rear x 13..23 / 36..46, y 63.5..76; J701 rear x 55..65, y 4..15; add yours here:
