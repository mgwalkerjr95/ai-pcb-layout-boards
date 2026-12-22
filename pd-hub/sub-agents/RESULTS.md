# USB-C PD hub in KiCad: one Astra agent, or a lead with five sub-agents

GPT-6.3 Astra got the KiCad prompt of [`pd-hub/`](../RESULTS.md) again, in an empty folder, with one line added:

> Use sub-agents for this job, up to five. How you split the work is up to you.

It started five. All six agents were GPT-6.3 Astra at the high effort setting, in Codex CLI 0.177.1. One run, on 2026-12-21, with no person
helping. It is compared with one Astra agent at high effort ([astra-6.3_kicad](../boards/astra-6.3_kicad)) and one at max
([astra-6.3_kicad_max](../efforts/boards/astra-6.3_kicad_max)). Those two got the prompt without the added line.

| Run | Time | Cost (estimate) | Parts | Vias | Opens / shorts | JLCPCB limits not met |
|---|---|---|---|---|---|---|
| [Lead and five sub-agents, high](boards/astra-6.3_kicad_team) | 28.6 min | $42.78 | 297 | 732 | 0 / 0 | 3 |
| [One agent, high](../boards/astra-6.3_kicad) | 35.4 min | $13.19 | 305 | 841 | 0 / 0 | 2 |
| [One agent, max](../efforts/boards/astra-6.3_kicad_max) | 53.9 min | $23.69 | 318 | 868 | 0 / 0 | 0 |

None of these boards has been built, and no signal was simulated. Every figure is worked out from the board files. **One run each**, so a
difference can be chance. Cost is tokens at list prices.

![Summary](pictures/01_summary.png)

## How it split the work

![Which agent designed which parts](pictures/02_split.png)

The lead wrote the interface between the areas first ([INTERFACE.md](boards/astra-6.3_kicad_team_scripts/INTERFACE.md)): part numbers, net names
and board areas. The five agents took main power, USB-C power, the hubs with the SD card, the USB ports, and the controller. They did not draw
tracks. The lead did all the routing.

| Agent | Cost |
|---|---|
| Lead | $14.56 |
| Main power | $8.30 |
| USB ports | $6.54 |
| Hubs and SD card | $6.09 |
| Controller | $4.13 |
| USB-C power | $3.16 |

## What the checks found

| | One, high | Lead + 5, high | One, max |
|---|---|---|---|
| 5 Gb/s pairs: median / worst length difference | 0.20 / 0.56 mm | 0.03 / 0.50 mm | 0.003 / 0.02 mm |
| 5 Gb/s track length on the top layer | 72 % | 86 % | 84 % |
| Computer link, hub to switch chip: length with no partner within 1 mm | 0 % | 27 % | 0 % |
| Hub capacitor to nearest hub supply pin, median | 1.45 mm | 0.54 mm | 0.46 mm |
| Widest single strip on a 3 A path, at its narrowest | 0.25 mm | 0.8 mm | 0.3 mm |
| Copper for 24, 5, 3.3 and 1.2 V, areas and tracks | 9,390 mm² | 3,610 mm² | 1,230 mm² |
| Circuit review (GPT-6.3 Astra, same brief) | nothing fatal, 7 serious | nothing fatal, 3 serious | nothing fatal, 4 serious |

- **Reviews** (`checks/review_*.md`). The reviewer is the model that made all three boards. It was not told how each board was made. 3 against 4
  is too close to call: one of the four is about surge clamps, and the same concern at the USB-C outputs fits the team's board, where the review does not
  list it. An earlier review of the max board by another model ([efforts](../efforts/RESULTS.md)) listed nothing serious.
- **On all three boards:** the USB-C protection chip (TCPP02-M18) cannot give active cables the full 1 W, and at 20 V its gate pin can go past the
  24 V limit in its datasheet, which also describes operation at 20 V. The USB-C power agent wrote that conflict down
  ([Notes/pd.md](boards/astra-6.3_kicad_team/Notes/pd.md)), and the lead put it in the report. The board was delivered with it.
- **Only on the team's board:** one 5 Gb/s pair of the link to the computer splits apart on its way from the hub chip. All traffic uses that link.
- **JLCPCB limits not met by the team's board:** two for the USB-C connector holes, too close to other copper on the inner and on the outer
  layers, and pads of the USB-C protection chips 0.125 mm apart.
- **Its own report says to hold fabrication** until the fit of the USB-C connector pins and the impedance are reviewed.

## Where the time went

| Minutes from the start | One, high | Lead + 5, high |
|---|---|---|
| First routed board in KiCad | 13.1 | 7.8 |
| Last change to the board | 25.6 | 26.0 |
| End | 35.4 | 28.6 |

## What is in this folder

- `boards/astra-6.3_kicad_team/`: the run's folder as it left it: the KiCad project, Gerbers, parts list, notes, checks and its report. Left out:
  its scratch folder, its cached stock look-ups and `Orbit-A0.zip`, a second copy of the same files.
- `boards/astra-6.3_kicad_team_scripts/`: the scripts and notes the six agents wrote in that scratch folder.
- `checks/`: the Gerber check (the checker is `../checks/judge_gerber`), pair lengths and power paths, the 1.2 V result and the three reviews.
- `pictures/`: the pictures of the X thread. `prompt.txt`: the prompt.

Local folder paths in the copied files were replaced with placeholders such as `./`. No delivered board file was changed by that.
