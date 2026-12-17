# nvme from a prompt: one paragraph, an empty folder, three runs

The other tests in this repository start from a finished schematic and an unplaced board. This one starts from a
prompt. GPT-6.3 Astra got one paragraph asking for a USB-C to M.2 NVMe SSD adapter, in an empty folder, twice with
tscircuit and once with KiCad. It had to pick the parts, draw the schematic, lay out the board and write the
fabrication files. One run each, on 2026-12-16, with no person helping.

In the first tscircuit run the agent switched tscircuit's autorouter off and wrote the tracks itself. The second
tscircuit run got one more sentence in its prompt, asking for the built-in autorouter, and used it.

| Run | Tool | Time | Cost (estimate) | Parts | Vias | Opens / shorts | JLCPCB limits not met |
|---|---|---|---|---|---|---|---|
| [astra-6.3_tscircuit](boards/astra-6.3_tscircuit) | tscircuit 0.0.3366 | 31.7 min | $11.51 | 55 | 136 | 0 / 0 | 5 |
| [astra-6.3_tscircuit_autorouter](boards/astra-6.3_tscircuit_autorouter) | tscircuit 0.0.3366, its autorouter | 19.6 min | $8.47 | 45 | 98 | 0 / 0 | 3 |
| [astra-6.3_kicad](boards/astra-6.3_kicad) | KiCad 10.0.8 | 24.6 min | $8.53 | 58 | 199 | 0 / 0 | 1 |

None of the boards has been built, so nothing here says which one works.

Time is from the start of the run to the agent's last message. Cost is the run's tokens at OpenAI's list prices
($8 per million input tokens, $0.40 per million cached input tokens, $40 per million output tokens, read on
2026-12-11); the runs were on a flat plan. The last three columns are from one checker run on every board's Gerber
files ([checks/gerber_check.md](checks/gerber_check.md) for the first tscircuit board and the KiCad board,
[checks/gerber_check_tscircuit_autorouter.json](checks/gerber_check_tscircuit_autorouter.json) for the autorouted one).

| Run | Input tokens | Of which cached | Output tokens |
|---|---|---|---|
| tscircuit | 19,275,016 | 19,075,707 | 57,171 |
| tscircuit, autorouter | 13,846,895 | 13,667,166 | 39,243 |
| KiCad | 12,563,521 | 12,380,086 | 52,831 |

## The prompt

This is all of it ([prompts/tscircuit.txt](prompts/tscircuit.txt)):

> Design a USB-C to M.2 NVMe SSD adapter using tscircuit. Use a JMS583 bridge chip and a TPS563201 regulator for the
> 3.3 V rail. The board is 110 × 28 mm with 4 layers on JLCPCB's JLC04161H-7628 stackup. It takes a 2280 SSD over
> PCIe x2, runs USB at 10 Gb/s, and the 3.3 V rail supplies 3 A in total. Give me the schematic, the routed board,
> Gerber files, a parts list and a short report of what you checked.

The KiCad run got the same text with "using KiCad" ([prompts/kicad.txt](prompts/kicad.txt)). Those two files
differ in that one word.

The autorouter run got the tscircuit text with this sentence added before the last one
([prompts/tscircuit-autorouter.txt](prompts/tscircuit-autorouter.txt)):

> Route the board with tscircuit's built-in autorouter, not with hand-written traces.

![The prompt, with the time and cost of each run](pictures/prompt_card.png)

## What each run had

All three ran GPT-6.3 Astra at high reasoning effort in OpenAI's Codex CLI 0.177.1, each in its own folder and with
its own settings folder. No run opened another run's work.

| | tscircuit runs (the same for both) | KiCad run |
|---|---|---|
| Folder at the start | empty, but for the recorder's folder | empty, but for the recorder's folder |
| Schematic, footprints, board file | none | none |
| Tool | tscircuit 0.0.3366 with its CLI 0.1.2512 | KiCad 10.0.8 with its standard libraries |
| Guide for AI agents | tscircuit's own skill (github.com/tscircuit/skill, commit a1c8ef7) | none |
| Parts importer | tscircuit's own (`tsci import`), never run | easyeda2kicad 1.0.1, never run |
| Web | search and downloads on | search and downloads on |

The recorder's folder (`.pcb-timelapse/`) held a `.gitignore` and a three-line label file naming the test. None
of the agents opened the label file. It is not in this repository.

Web access was the same for every run on purpose: any agent can look up a datasheet or a reference design, whatever
tool it draws the board in. No run opened this repository.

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

**tscircuit, autorouter asked for.** It ran 20 web searches and wrote the circuit and the part positions in
`index.circuit.tsx` (122 lines) and `footprints.tsx`, with no hand-written tracks. tscircuit's autorouter routed the
board in two passes: the high-speed nets first, then the rest (`release/checks/build.txt`). The Gerber files are from
tscircuit's own export. The agent gave the high-speed nets a width and the early pass, but nothing that tells the
router which two wires form a pair. tscircuit's guide says of its bus-lane router that coupled differential pairs
"are not currently supported by this solver"; the agent read that page and did not use that router. It looked up some
land patterns in KiCad's public footprint library, as its README says.

**KiCad.** It named the project Kestrel and wrote the schematic and the board from Python scripts that write
KiCad's files directly. The PCIe pairs, the USB pairs and the power path are written by hand as coordinates
(`route.py`). For the remaining tracks it wrote a small grid router in C++ (`auto.cpp`, 68 lines, called from
`finish.py`). KiCad has no autorouter of its own. It added a part the prompt did not ask for, a TPS22975 load
switch on the 5 V input, for a soft start. Those scripts were in the run's scratch folder, not in the folder it delivered; they are
in [boards/astra-6.3_kicad_scripts](boards/astra-6.3_kicad_scripts) so that every run can be read the same way.

## Side by side

In every picture the tscircuit board without the autorouter is on the left, the autorouted tscircuit board is in the
middle and the KiCad board is on the right, at the same scale. The pictures are drawn from the delivered board files.

High-speed signals: USB-C in, through the bridge chip, PCIe out to the SSD.

![All high-speed signals](pictures/ps_hs1_all.png)

The USB 10 Gb/s pairs, from the socket to the chip. On the autorouted board the two wires of a pair do not always run
side by side. Their lengths differ by 2.29 mm on RX1, 1.54 mm on TX2, 0.78 mm on TX1 and 0.55 mm on RX2
(`release/pairs.csv` in its folder; vias not counted).

![USB 10 Gb/s pairs](pictures/ps_hs2_usb10g.png)

The PCIe pairs, from the chip to the SSD socket. All three boards kept them on the top layer.

![PCIe pairs](pictures/ps_hs3_pcie.png)

Decoupling capacitors. Each line goes from a capacitor to the pin it is there for. Red is the top of the board and
blue is the bottom.

![Decoupling capacitors](pictures/ps_decap.png)

Power, with the copper areas drawn too, all but ground.

![Power](pictures/ps_pw1_all.png)

The 3.3 V regulator, and the 1.0 V supply the bridge chip makes for itself. The autorouted board has no copper area
for 1.0 V; it reaches the chip's pins on tracks.

![3.3 V regulator](pictures/ps_pw2_3v3.png)

![1.0 V supply](pictures/ps_pw3_1v0.png)

## How the boards were checked

Each agent ran its own checks and reported them. Three more were made afterwards. The second and third do not cover
the autorouted board.

**1. One Gerber checker for all three** ([checks/gerber_check.md](checks/gerber_check.md)). A script reads what a
fabricator would get from each board (copper, mask, paste and outline Gerbers, and the drill files) and the list of
which pad belongs to which net from each design's own file. It uses neither tool's rule checker. It checks that
every net is joined and no two are shorted, and measures the copper and holes against JLCPCB's published limits
for 4-layer boards (jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-16). Before it was trusted, five known
faults were put into scratch copies of the first tscircuit board and of the KiCad board; it reported all ten. For the
autorouted board the Gerber reader had to learn how tscircuit's export writes slots; the results of the other two
boards did not change.

| | tscircuit | tscircuit, autorouter | KiCad |
|---|---|---|---|
| Opens | 0 | 0 | 0 |
| Shorts | 0 | 0 | 0 |
| Limits not met | 5 | 3 | 1 |
| Needs filled and capped vias (costs extra) | no | no | yes: 89 vias sit inside pads |
| Vias in JLCPCB's extra-cost size class | 34 | 98 (all of them, a size the agent set) | 0 |

The limits not met on the first tscircuit board:

- SMD pad to pad, different nets: 0.100 mm against 0.15 mm, at 3 pairs of capacitor pads on the bottom.
- Component-hole annular ring: 0.125 mm against 0.15 mm, at the 16 through-hole pins of the USB-C socket.
- Hole to hole where a component hole is involved: 0.333 mm against 0.45 mm, at 19 pairs, all at the USB-C socket.
- Component hole wall to other copper, outer layers: 0.248 mm against 0.28 mm, at 12 holes of the USB-C socket.
- Component hole wall to other copper, inner layers: 0.275 mm against 0.30 mm, at 16 holes of the USB-C socket.

Four of the five come from one part: the through-hole USB-C socket, whose pins are 0.8 mm apart. The review below found that its
footprint matches the maker's drawing. The report's total row says 8 because it counts the annular ring once per layer.

The limits not met on the autorouted tscircuit board:

- Non-plated hole wall to copper, outer layers: 0.04 mm against 0.20 mm, where the agent placed capacitor C9 beside a
  locating hole of the USB-C socket.
- Non-plated hole wall to copper, inner layers: 0.154 mm against 0.20 mm, at 5 holes, from the clearance the agent set
  on its copper areas.
- Hole to hole where a component hole is involved: 0.363 mm against 0.45 mm, at 1 pair inside the USB-C footprint the
  agent wrote.

None of the three is in the autorouter's tracks.

The limit not met on the KiCad board:

- Non-plated hole wall to copper, inner layers: 0.180 mm against 0.20 mm, at the 2 locating holes of the SSD socket.

`checks/judge_gerber/` is the checker, and `README.md` in it says how to run it again. Run from this copy of the
files it gives the same numbers.

**2. KiCad's own checks, run again.** On a copy of the KiCad board: DRC 0 violations, 0 unconnected items,
0 schematic parity issues; ERC 0. The board's own rules are loose (0.1 mm clearance, courtyard check off), which
is why the Gerber checker matters more. tscircuit's own checks were not run again on the tscircuit boards; each
agent's record of the ones it ran is in its folder (`output/Checks.pdf`, and `release/checks/` for the autorouted
board).

**3. An AI review of the first two circuits against the datasheets** ([checks/review_tscircuit.md](checks/review_tscircuit.md),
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

- **One run each.** A second run of any of them could come out differently. Small gaps between the rows mean
  nothing.
- **Nothing was built.** Passing a Gerber check does not prove a board works, and the reviews are an AI's reading
  of datasheets, not a bench test.
- **The two sides were not given the same help.** The tscircuit runs had tscircuit's guide for AI agents; the KiCad
  run had no guide. That is how each tool comes.
- **This tests a model with a tool, not the tool alone.** The first tscircuit board says little about tscircuit's
  autorouter, because the agent did not use it. On the second, the placement, the rules and the copper areas are the
  agent's, and a run that told the router about the pairs could come out better.
- **Costs are estimates** at list prices, from each run's token counts.

## What is in this folder

- `prompts/`: the three prompts as sent.
- `boards/astra-6.3_tscircuit/`: the tscircuit run's folder as it left it: `index.circuit.tsx`, `design/` (its
  scripts and `board.json`), `output/` (the routed board as Circuit JSON, Gerbers, PDFs, parts list) and its own
  `README.md`. Left out: `node_modules/` and the other folders its own `.gitignore` leaves out (build output,
  caches, its scratch files and the datasheets it downloaded), and the copy of tscircuit's skill.
- `boards/astra-6.3_tscircuit_autorouter/`: the autorouter run's folder as it left it: `index.circuit.tsx`,
  `footprints.tsx`, `release/` (the routed board as Circuit JSON, Gerbers, schematic, parts list, report, its checks
  and the autorouter's input and output), `scripts/` and its own `README.md`. Left out: `node_modules/`, build output
  and caches. It deleted its trial boards itself.
- `boards/astra-6.3_kicad/`: the KiCad run's folder as it left it: the Kestrel project, its footprint and symbol
  libraries, `Fabrication/`, `Assembly/`, `Checks/`, the PDFs, `BOM.csv` and its own `README.md`. Left out:
  `Kestrel-A1.zip`, a second copy of the same files, and KiCad's local settings file.
- `boards/astra-6.3_kicad_scripts/`: the Python and C++ the KiCad run wrote in its scratch folder.
- `checks/`: the Gerber check, the two reviews and the autorouted board's Gerber files, unzipped for the checker.
- `pictures/`: the pictures above.

The session logs and the recordings are not here. A local folder path was replaced by a relative one in
`boards/astra-6.3_kicad/Checks/Kestrel.xml`, in the checker's result files and in its input lists. Nothing else in
the agents' files was changed.
