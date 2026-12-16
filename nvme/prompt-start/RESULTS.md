# nvme from a prompt: one paragraph, an empty folder, two tools

The other tests in this repository start from a finished schematic and an unplaced board. This one starts from a
prompt. GPT-6.3 Astra got one paragraph asking for a USB-C to M.2 NVMe SSD adapter, in an empty folder, once with
tscircuit and once with KiCad. It had to pick the parts, draw the schematic, lay out the board and write the
fabrication files. One run each, on 2026-12-16, with no person helping.

| Run | Tool | Time | Cost (estimate) | Parts | Vias | Opens / shorts | JLCPCB limits not met |
|---|---|---|---|---|---|---|---|
| [astra-6.3_tscircuit](boards/astra-6.3_tscircuit) | tscircuit 0.0.3366 | 31.7 min | $11.51 | 55 | 136 | 0 / 0 | 5 |
| [astra-6.3_kicad](boards/astra-6.3_kicad) | KiCad 10.0.8 | 24.6 min | $8.53 | 58 | 199 | 0 / 0 | 1 |

Neither board has been built, so nothing here says which one works.

Time is from the start of the run to the agent's last message. Cost is the run's tokens at OpenAI's list prices
($8 per million input tokens, $0.40 per million cached input tokens, $40 per million output tokens, read on
2026-12-11); the runs were on a flat plan. The last three columns are from one checker run on both boards' Gerber
files ([checks/gerber_check.md](checks/gerber_check.md)).

| Run | Input tokens | Of which cached | Output tokens |
|---|---|---|---|
| tscircuit | 19,275,016 | 19,075,707 | 57,171 |
| KiCad | 12,563,521 | 12,380,086 | 52,831 |

## The prompt

This is all of it ([prompts/tscircuit.txt](prompts/tscircuit.txt)):

> Design a USB-C to M.2 NVMe SSD adapter using tscircuit. Use a JMS583 bridge chip and a TPS563201 regulator for the
> 3.3 V rail. The board is 110 × 28 mm with 4 layers on JLCPCB's JLC04161H-7628 stackup. It takes a 2280 SSD over
> PCIe x2, runs USB at 10 Gb/s, and the 3.3 V rail supplies 3 A in total. Give me the schematic, the routed board,
> Gerber files, a parts list and a short report of what you checked.

The KiCad run got the same text with "using KiCad" ([prompts/kicad.txt](prompts/kicad.txt)). The two files differ
in that one word.

![The prompt, with the time and cost of each run](pictures/prompt_card.png)

## What each run had

Both ran GPT-6.3 Astra at high reasoning effort in OpenAI's Codex CLI 0.177.1, each in its own folder and with its
own settings folder. Neither could read the other's work.

| | tscircuit run | KiCad run |
|---|---|---|
| Folder at the start | empty, but for the recorder's folder | empty, but for the recorder's folder |
| Schematic, footprints, board file | none | none |
| Tool | tscircuit 0.0.3366 with its CLI 0.1.2512 | KiCad 10.0.8 with its standard libraries |
| Guide for AI agents | tscircuit's own skill (github.com/tscircuit/skill, commit a1c8ef7) | none |
| Parts importer | tscircuit's own (`tsci import`), never run | easyeda2kicad 1.0.1, never run |
| Web | search and downloads on | search and downloads on |

The recorder's folder (`.pcb-timelapse/`) held a `.gitignore` and a three-line label file naming the test. Both
agents listed the folder; neither opened the label file. It is not in this repository.

Web access was the same on both sides on purpose: any agent can look up a datasheet or a reference design, whatever
tool it draws the board in. Neither run opened this repository.

## What each agent did

**tscircuit.** It ran 35 web searches, read the datasheets, and wrote the design as data in a Python script
(`design/layout.py`: pins, footprints, part positions, and every track and via by hand). That script writes
`design/board.json`, which `index.circuit.tsx` turns into tscircuit parts, traces and vias. It switched tscircuit's
autorouter off (`routeRemaining={false}`) before its first full build and never ran it. tscircuit's skill says
"Use tscircuit's built-in autorouting and documented APIs; do not implement a custom router unless the user
explicitly requests one"; the agent did not write a router, it wrote the routes. It added the copper areas on the
two inner layers with its own script (`design/planes.py`) and wrote the Gerber files with its own exporter
(`design/cam.py`), not tscircuit's. Its README says: "Standalone `tsci build` does not complete the board." The
delivered board is `output/adapter.circuit.json`.

So this run says what the model did with tscircuit as a way to write a board down. It does not test tscircuit's
autorouter.

**KiCad.** It named the project Kestrel and wrote the schematic and the board from Python scripts that write
KiCad's files directly. The PCIe pairs, the USB pairs and the power path are written by hand as coordinates
(`route.py`). For the remaining tracks it wrote a small grid router in C++ (`auto.cpp`, 68 lines, called from
`finish.py`). KiCad has no autorouter of its own. It added a part the prompt did not ask for, a TPS22975 load
switch on the 5 V input, for a soft start. Those scripts were in the run's scratch folder, not in the folder it delivered; they are
in [boards/astra-6.3_kicad_scripts](boards/astra-6.3_kicad_scripts) so that both runs can be read the same way.

## Side by side

In every picture the tscircuit board is on the left and the KiCad board is on the right, at the same scale. The
pictures are drawn from the delivered board files.

High-speed signals: USB-C in, through the bridge chip, PCIe out to the SSD.

![All high-speed signals](pictures/ps_hs1_all.png)

The USB 10 Gb/s pairs, from the socket to the chip. The tscircuit board has its USB-C socket on the long edge; the
KiCad board has it on the short end.

![USB 10 Gb/s pairs](pictures/ps_hs2_usb10g.png)

The PCIe pairs, from the chip to the SSD socket. Both boards kept them on the top layer.

![PCIe pairs](pictures/ps_hs3_pcie.png)

Decoupling capacitors. Each line goes from a capacitor to the pin it is there for. Red is the top of the board and
blue is the bottom.

![Decoupling capacitors](pictures/ps_decap.png)

Power, with the copper areas drawn too, all but ground.

![Power](pictures/ps_pw1_all.png)

The 3.3 V regulator, and the 1.0 V supply the bridge chip makes for itself.

![3.3 V regulator](pictures/ps_pw2_3v3.png)

![1.0 V supply](pictures/ps_pw3_1v0.png)

## How the boards were checked

Each agent ran its own checks and reported them. Three more were made afterwards.

**1. One Gerber checker for both** ([checks/gerber_check.md](checks/gerber_check.md)). A script reads what a
fabricator would get from each board (copper, mask, paste and outline Gerbers, and the drill files) and the list of
which pad belongs to which net from each design's own file. It uses neither tool's rule checker. It checks that
every net is joined and no two are shorted, and measures the copper and holes against JLCPCB's published limits
for 4-layer boards (jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-16). Before it was trusted, five known
faults were put into scratch copies of each board; it reported all ten.

| | tscircuit | KiCad |
|---|---|---|
| Opens | 0 | 0 |
| Shorts | 0 | 0 |
| Limits not met | 5 | 1 |
| Needs filled and capped vias (costs extra) | no | yes: 89 vias sit inside pads |
| Vias in JLCPCB's extra-cost size class | 34 | 0 |

The limits not met on the tscircuit board:

- SMD pad to pad, different nets: 0.100 mm against 0.15 mm, at 3 pairs of capacitor pads on the bottom.
- Component-hole annular ring: 0.125 mm against 0.15 mm, at the 16 through-hole pins of the USB-C socket.
- Hole to hole where a component hole is involved: 0.333 mm against 0.45 mm, at 19 pairs, all at the USB-C socket.
- Component hole wall to other copper, outer layers: 0.248 mm against 0.28 mm, at 12 holes of the USB-C socket.
- Component hole wall to other copper, inner layers: 0.275 mm against 0.30 mm, at 16 holes of the USB-C socket.

Four of the five come from one part: the through-hole USB-C socket, whose pins are 0.8 mm apart. The review below found that its
footprint matches the maker's drawing. The report's total row says 8 because it counts the annular ring once per layer.

The limit not met on the KiCad board:

- Non-plated hole wall to copper, inner layers: 0.180 mm against 0.20 mm, at the 2 locating holes of the SSD socket.

`checks/judge_gerber/` is the checker, and `README.md` in it says how to run it again. Run from this copy of the
files it gives the same numbers.

**2. KiCad's own checks, run again.** On a copy of the KiCad board: DRC 0 violations, 0 unconnected items,
0 schematic parity issues; ERC 0. The board's own rules are loose (0.1 mm clearance, courtyard check off), which
is why the Gerber checker matters more. tscircuit's own checks were not run again on the tscircuit board; the
agent's record of the ones it ran is `output/Checks.pdf` in its folder.

**3. An AI review of each circuit against the datasheets** ([checks/review_tscircuit.md](checks/review_tscircuit.md),
[checks/review_kicad.md](checks/review_kicad.md)). Claude Fable 5.2 read each schematic, board and footprint
against the makers' datasheets and drawings, with the same nine-point list for both. No person has checked these
reviews line by line.

| | tscircuit | KiCad |
|---|---|---|
| Fatal mistakes found | none | none |
| Reviewer's guess that it works first time | likely, about 60 % | likely, about 65 % |
| On condition that | the flash is ordered in the narrow package, and holds JMicron's firmware | the 1.0 V inductor is ordered under a real part number, and the flash holds JMicron's firmware |

The main faults each review lists:

- **tscircuit:** the flash on the parts list (W25X40CLSSIG, 208 mil wide) does not fit its footprint (150 mil); the
  USB-C socket chosen is obsolete; two USB pairs run on the bottom over the 5 V copper, not over ground; only 1 µF
  on the input of the bridge chip's 1.0 V converter; no ESD protection and no current limit.
- **KiCad:** the part number given for the 1.0 V inductor (XAL4020-472MEC) does not exist, though a close one fits
  the footprint; no ESD protection and no current limit; the board needs filled and capped vias.
- **Both:** the bridge chip needs JMicron's firmware in its flash, which neither run could supply.

## Limits

- **One run each.** A second run of either could come out differently. Small gaps between the two rows mean
  nothing.
- **Nothing was built.** Passing a Gerber check does not prove a board works, and the reviews are an AI's reading
  of datasheets, not a bench test.
- **The two sides were not given the same help.** The tscircuit run had tscircuit's guide for AI agents; the KiCad
  run had no guide. That is how each tool comes.
- **This tests a model with a tool, not the tool alone.** The agent chose not to use tscircuit's autorouter, so
  the tscircuit board says little about it.
- **Costs are estimates** at list prices, from each run's token counts.

## What is in this folder

- `prompts/`: the two prompts as sent.
- `boards/astra-6.3_tscircuit/`: the tscircuit run's folder as it left it: `index.circuit.tsx`, `design/` (its
  scripts and `board.json`), `output/` (the routed board as Circuit JSON, Gerbers, PDFs, parts list) and its own
  `README.md`. Left out: `node_modules/` and the other folders its own `.gitignore` leaves out (build output,
  caches, its scratch files and the datasheets it downloaded), and the copy of tscircuit's skill.
- `boards/astra-6.3_kicad/`: the KiCad run's folder as it left it: the Kestrel project, its footprint and symbol
  libraries, `Fabrication/`, `Assembly/`, `Checks/`, the PDFs, `BOM.csv` and its own `README.md`. Left out:
  `Kestrel-A1.zip`, a second copy of the same files, and KiCad's local settings file.
- `boards/astra-6.3_kicad_scripts/`: the Python and C++ the KiCad run wrote in its scratch folder.
- `checks/`: the Gerber check and the two reviews.
- `pictures/`: the pictures above.

The session logs and the recordings are not here. A local folder path was replaced by a relative one in
`boards/astra-6.3_kicad/Checks/Kestrel.xml`, in the checker's result files and in its input lists. Nothing else in
the agents' files was changed.
