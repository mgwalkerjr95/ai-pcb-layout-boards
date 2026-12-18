# Circuit review brief: USB-C PD hub

Review ONE delivered board, the folder named in your task. Question: if this board were made and assembled exactly
from the delivered files, would the hardware work with competent firmware? Work by yourself; start no subagents.

Request the designer was given: `prompts/tscircuit.txt` or `prompts/kicad.txt` beside this round's README (same text).

Rules
- The folder is a frozen copy: do not change anything in it. Scratch work goes in a new folder under your temp dir.
- Light work only on this Mac (reading, small Python scripts). No simulations, renders or routing here.
- Do not look at, or mention, any other board or run. Publish nothing.
- Take the circuit from the design data (netlist / circuit JSON / KiCad files), not from the designer's own report.
  The designer's report and checks are claims to test, not evidence.
- Take every chip fact from the maker's datasheet (the designer's downloads may be in `ref/` or similar; otherwise
  fetch from the maker). Give document and page/table. Say "not checked" where you could not check.
- Separate: FATAL (the board or a requested function cannot work), SERIOUS (likely failure, damage, or a requested
  figure missed), MINOR. For each: refdes, pins, nets, why, datasheet reference, and how sure you are. Recheck every
  FATAL from scratch before you write it down; firmware that can fix something makes it not fatal.

Checklist (give a result for each)
1. 24 V input: jack rating and polarity, fuse, reverse and surge protection, voltage ratings of parts on 24 V.
2. 5 V, 3.3 V and 1.2 V supplies: LMR51450 and any other converter: feedback value against output, inductor,
   capacitors, enable, current at full load (two USB-A at 1.5 A, VCONN, SD, two hubs, MCU).
3. Each PD port: TPS55289 pins, address, compensation, inductor, sense resistor, output range; VBUS switch and its
   ratings at 20 V; discharge; VCONN source and switch; CC lines to the STM32G0B1CBT6 UCPD pins (PA8/PB15, PD0/PD2)
   with the right pins of any protection chip; CC pull-ups / dead-battery; 5/9/15 V 3 A and 20 V 2.25 A reachable.
4. USB5744 (both): all power, ground, bias, reset, crystal pins; straps and their values; port numbering; unused
   ports; upstream VBUS_DET; cascade wiring; port power and overcurrent pins; BC1.2 enable.
5. HD3SS3220 and both HD3SS3212: every pin, orientation control, TX/RX direction and lane mapping for both plug
   orientations, AC coupling capacitors present once and on the right side.
6. USB-C receptacles: every contact against the maker's drawing, both rows; D+/D- tied across rows.
7. USB-A ports: pinout including SuperSpeed contacts, 1.5 A switch, CDP: which chip does the handshake and is it
   strapped for CDP.
8. GL3224-OIY04 and SD slot: pins, supplies, card supply, detect, clock source.
9. STM32: power, BOOT0, reset, SWD header, every LED (nine, with the right function), I2C pull-ups, pin conflicts.
10. Computer port: can any path feed power into its VBUS, including through D+/D-, CC, sense dividers, protection parts?
11. Parts: do the part numbers exist and match the footprint and value used; voltage and current ratings.
12. Footprints: pin numbering and not mirrored for each connector and chip; land pattern against drawing for the
    three riskiest.
13. Mechanics: connectors on the edges the request names, facing outward and reaching the edge; body overlaps;
    holes in the corners; each port LED beside its port.

Write `review.md` in the results folder named in your task: verdict and confidence first, then a table of the 13
items, then findings by severity, then what you did not check. Final message: under 250 words, verdict, all FATAL and
SERIOUS items one line each.
