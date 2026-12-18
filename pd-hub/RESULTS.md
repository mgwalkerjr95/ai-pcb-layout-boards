# USB-C PD hub from a prompt: one prompt, an empty folder, two runs

GPT-6.3 Astra got one prompt asking for a USB-C hub with USB Power Delivery, in an empty folder, once with tscircuit
and once with KiCad. It had to draw the schematic, pick the smaller parts, lay out the board and write the fabrication
files. One run each, on 2026-12-17, with no person helping. This is a bigger board than the adapter in
`nvme/prompt-start/`: about 300 parts and more than 230 nets.

| Run | Tool | Time | Cost (estimate) | Parts | Nets | Vias | Opens / shorts | JLCPCB limits not met |
|---|---|---|---|---|---|---|---|---|
| [astra-6.3_tscircuit](boards/astra-6.3_tscircuit) | tscircuit 0.0.3368 | 44.9 min | $19.31 | 310 | 249 | 635 | 0 / 0 | 0 |
| [astra-6.3_kicad](boards/astra-6.3_kicad) | KiCad 10.0.8 | 35.4 min | $13.19 | 305 | 235 | 841 | 0 / 0 | 2 |

Neither board has been built. Every voltage and length below is worked out from the board files, not measured on
hardware.

Time is from the start of the run to the agent's last message. Cost is the run's tokens at OpenAI's list prices
($8 per million input tokens, $0.40 per million cached input tokens, $40 per million output tokens, read on
2026-12-11); the runs were on a flat plan. The last two columns are from one checker run on both boards' Gerber
files (`checks/`).

| Run | Input tokens | Of which cached | Output tokens |
|---|---|---|---|
| tscircuit | 33,345,741 | 32,977,582 | 79,330 |
| KiCad | 20,157,081 | 19,840,133 | 68,051 |

## The prompt

This is all of it ([prompts/tscircuit.txt](prompts/tscircuit.txt)):

> Design a USB-C PD hub using tscircuit. A 24 V, 6 A DC barrel jack powers it. One USB-C port connects to the computer
> for data only, and the hub must never feed power back into it. Two USB-C outputs each supply USB PD at 5, 9 and 15 V
> up to 3 A, and 20 V up to 2.25 A. Two USB-A outputs supply 5 V at 1.5 A each with BC1.2 CDP charging. All four
> outputs must run at full power at once, and every USB link supports 5 Gb/s and USB 2.0. Add a full-size SD card slot,
> an SWD programming header and nine status LEDs: power, fault, one next to each of the five USB ports that shows a
> device is connected, and a second one next to each PD port that shows a PD contract is made.
>
> Use two USB5744 hubs, one behind the other, a GL3224-OIY04 card reader, an STM32G0B1CBT6 for PD and the LEDs, a
> TPS55289 and an HD3SS3212 for each PD port, an LMR51450 for 5 V and an HD3SS3220 on the computer port. Include the
> power switching, VCONN, discharge and protection the ports need. Firmware is not part of this job.
>
> The board is 100 × 80 mm with 4 layers on JLCPCB's JLC04161H-7628 stackup and an M3 mounting hole in each corner. Put
> the jack and the computer port on one long edge, the four USB outputs on the other, and the SD slot on a short edge.
> Route every 5 Gb/s pair as a 90 Ω differential pair. Stay within JLCPCB's 4-layer limits. Prefer parts JLCPCB stocks
> and list any exceptions.
>
> Give me the schematic, the routed board, Gerber and drill files, a parts list and a short report of what you checked.

The KiCad run got the same text with "using KiCad" ([prompts/kicad.txt](prompts/kicad.txt)). The two files differ
in that one word.

![What the prompt asked for](pictures/01_post03_asked.png)

![Both boards with their ports and main chips named](pictures/02_post03_map.png)

## What each run had

Both ran GPT-6.3 Astra at high reasoning effort in OpenAI's Codex CLI 0.177.1, each in its own folder and with its own
settings folder. Neither run opened the other's work.

| | tscircuit run | KiCad run |
|---|---|---|
| Folder at the start | empty, but for the recorder's folder | empty, but for the recorder's folder |
| Schematic, footprints, board file | none | none |
| Tool | tscircuit 0.0.3368 with its CLI 0.1.2512 | KiCad 10.0.8 with its standard libraries |
| Guide for AI agents | tscircuit's own skill (github.com/tscircuit/skill, commit a1c8ef7) | none |
| Web | search and downloads on | search and downloads on |

## What each agent did

**tscircuit.** It used tscircuit for the circuit, the placement, the checks and the Gerber export. It started
tscircuit's built-in autorouter twice and stopped it both times before it finished. Several routers were running at
once on a busy computer then, so those two attempts say little about the autorouter's speed. Most of the tracks come
from Freerouting 2.6, which the agent downloaded, plus scripted pairs and hand fixes
([boards/astra-6.3_tscircuit_work](boards/astra-6.3_tscircuit_work) has the Freerouting input, output and log files).
**So this run does not test tscircuit's own autorouter.** The delivered board is `output/Hub.circuit.json`. Its own
README says: "Review only. Do not fabricate or energize."

**KiCad.** It named the project Strait and wrote the schematic and the board from Python scripts. KiCad has no
autorouter of its own, so the agent wrote one in C++ during the run (`rt.cpp` in
[boards/astra-6.3_kicad_scripts](boards/astra-6.3_kicad_scripts)), plus fixed routes for the pairs. Its report says
the files "are for prototype review".

## What the checks found

**Connections and factory limits.** One script read both sets of Gerber and drill files
([checks/gerber_check_tscircuit.json](checks/gerber_check_tscircuit.json),
[checks/gerber_check_kicad.json](checks/gerber_check_kicad.json)). No opens and no shorts on either board. The
tscircuit board met every JLCPCB limit checked. The KiCad board missed two: SMD pads 0.125 mm apart on one chip
(limit 0.15 mm), and inner copper 0.15 mm from 11 non-plated holes (limit 0.20 mm). Both boards need extra-cost
options: the KiCad board has 841 vias of 0.15 mm, many of them in pads; all 635 vias of the tscircuit board are in
JLCPCB's extra-cost size class and 83 sit in pads.

**The 1.2 V supply on the tscircuit board.** Both USB hub chips run on 1.2 V and need at least 1.08 V. On the
tscircuit board all the current for both chips goes through one inner track 0.11 mm wide and 13 mm long. At about 1 A
it drops about 0.14 V by itself.

![The track](pictures/04_post06_track.png)

The voltage at the lowest supply pin of each hub chip, calculated from the copper
([checks/voltage_1v2](checks/voltage_1v2): the script and its results; the geometry file it reads, made from each
design file, is not here):

| Load per hub chip | tscircuit, hub 1 | tscircuit, hub 2 | KiCad, both hubs |
|---|---|---|---|
| about 0.5 A (several 5 Gb/s ports busy, estimated from the datasheet) | 0.95 V | 0.89 V | 1.20 V |
| 0.2 A (light use) | 1.10 V | 1.08 V | 1.20 V |

![Where the 1.2 V goes on the tscircuit board](pictures/06_post07_voltage.png)

![The 1.2 V copper on both boards](pictures/07_post07_1v2.png)

The AI review found this first; the calculation here was made separately. It is a calculation of copper resistance.
It does not count the ground side or heating.

**The 5 Gb/s pairs.** The difference in length between the two tracks of a pair, chip to connector
([checks/pair_lengths.json](checks/pair_lengths.json), `diff_planar_mm`, 20 pairs a board counting both ways a
USB-C plug can go in): tscircuit median 1.97 mm, worst 5.24 mm; KiCad median 0.20 mm, worst 0.56 mm. (The X thread
says 1.98 mm for the first figure; the two middle values are 1.969 and 1.979.) On the long runs both boards keep the two tracks of a pair together. Between the switch chip
and the USB-C socket, the tscircuit board's tracks split up and cross on four layers; the KiCad board keeps them in
pairs on the top and bottom. No signal simulation was run, so nothing here says a link fails.

![All seven links](pictures/09_post09_links.png)

![First USB-C output, socket to switch chip](pictures/11_post10_output.png)

![The computer port](pictures/12_post10_computer.png)

**Decoupling capacitors.** From a capacitor's pad to the nearest supply pin of a hub chip, straight line: median
2.94 mm on the tscircuit board (34 capacitors), 1.45 mm on the KiCad board (30). From a capacitor's ground pad to the
nearest ground hole, across the whole board: median 14.7 mm on the tscircuit board (105 capacitors), 0.05 mm on the
KiCad board (84; the via is in the pad). Ground vias on the whole board: 7 on the tscircuit board, 297 on the KiCad
board.

![At the first hub chip](pictures/15_post12_hub.png)

![Ground vias](pictures/17_post13_gnd.png)

**Power copper.** Neither is tidy. The tscircuit board's 3.3 V supply starts with a track 33 mm long and 0.11 mm
wide. The KiCad board's 3.3 V is in separate filled areas joined by thin tracks.

![Power across the board](pictures/18_post14_power.png)

![The 3.3 V supply](pictures/21_post14_3v3.png)

**The two 45 W converters on the KiCad board.** Input current goes through 0.15 mm vias, and there is no 100 nF
capacitor at the converters' pins, which the chip maker asks for. The tscircuit board has those capacitors at both
converters.

**AI reviews of both circuits against the datasheets** ([checks/review_tscircuit.md](checks/review_tscircuit.md),
[checks/review_kicad.md](checks/review_kicad.md), both written to [checks/REVIEW_BRIEF.md](checks/REVIEW_BRIEF.md)).
No person has checked them line by line.

| | tscircuit | KiCad |
|---|---|---|
| Fatal faults found | one: the 1.2 V supply | none |
| Reviewer's verdict | would not meet the request, about 85 % sure | expected to work, with risk, about 80 % sure |
| Reverse-polarity protection on the 24 V input | yes | no |

## Limits

- **One run each.** A second run of either could come out differently.
- **Nothing was built.** The Gerber check, the calculation and the reviews are not a bench test.
- **This tests a model with a tool, not the tool alone.** The tscircuit board says nothing about tscircuit's
  autorouter, because the agent stopped it and used another router.
- **The two sides were not given the same help.** The tscircuit run had tscircuit's guide for AI agents; the KiCad
  run had no guide. That is how each tool comes.
- **Costs are estimates** at list prices, from each run's token counts.

## What is in this folder

- `prompts/`: the two prompts as sent.
- `boards/astra-6.3_tscircuit/`: the tscircuit run's folder as it left it: `index.circuit.tsx`, `design/` (its
  scripts and data), `output/` (the routed board as Circuit JSON, the Gerber zip, PDFs, parts list), `checks/` and its
  own `README.md`. Left out: build output and caches (`dist/`, `.tscircuit*`), its scratch folder `work/`, and `ref/`,
  the part data and datasheets it downloaded.
- `boards/astra-6.3_tscircuit_work/`: from that scratch folder, the scripts and the Freerouting input, output and
  log files (top level only).
- `boards/astra-6.3_kicad/`: the KiCad run's folder as it left it: the Strait project, its footprint and symbol
  libraries, `Fab/`, `checks/`, the PDFs, `BOM.csv` and its own `Report.md`. Left out: KiCad's local settings file.
- `boards/astra-6.3_kicad_scripts/`: the Python and C++ the KiCad run wrote in its scratch folder.
- `checks/`: the Gerber check's results, the checker (`judge_gerber/`, the same code as in
  `nvme/prompt-start/checks/judge_gerber/`, where its README is), the tscircuit Gerbers unzipped for it, the pair
  lengths, the 1.2 V calculation and the reviews.
- `pictures/`: the pictures of the X thread, in the order of its posts. The pictures marked "Simplified" are
  diagrams. The others are drawn or measured from each board's design file (`output/Hub.circuit.json`, `Strait.kicad_pcb`),
  both boards turned a quarter turn and at the same scale; so is the 1.2 V calculation. The connection check reads
  the Gerber files.

The session logs and the recordings are not here. A local folder path was replaced in two of the tscircuit run's
check logs, in seven of its Freerouting logs, in the checker's result files and in its input lists. Nothing else in
the agents' files was changed.
