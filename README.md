# AI PCB layout test boards

These are the finished boards from a test of AI agents doing PCB layout in KiCad. Each agent got the same schematic,
footprints, design rules and task, started from the same unplaced board, and worked with no person helping. The
boards are here so you can open them and judge them yourself.

There are three test boards and 23 finished layouts, one two-pass test on the third board, one layout of the
third board made in tscircuit, not KiCad, and two tests that start from a prompt and no files at all:

- **`buck/`**: a 24 V to 5 V, 5 A synchronous buck converter. 25 parts, 45 x 33 mm, 4 layers. 11 layouts.
- **`iox32/`**: a 32-channel I2C I/O expander. 115 parts and 4 mounting holes, 215 connections, 2 layers. 10 layouts.
- **`nvme/`**: a USB-C to M.2 NVMe SSD adapter. 58 parts, 110 x 28 mm, 4 layers, USB 3.2 Gen 2 (10 Gb/s) and PCIe
  pairs. 2 layouts.
- **`nvme/two-pass/`**: the same adapter laid out again by the same two models, each then given a second prompt
  to find and fix the faults in its own layout. 4 boards: each model's board after pass 1 and after pass 2.
- **`nvme/tscircuit/`**: the same adapter laid out by Claude Fable 5.2 in tscircuit, where the board is a
  TypeScript file. 1 layout, with its own starting kit and judge.
- **`nvme/prompt-start/`**: the adapter designed from a one-paragraph prompt in an empty folder, with no schematic
  and no footprints given, by Astra 6.3 twice in tscircuit (without and with its autorouter) and once in KiCad.
  3 boards, each with its own schematic.
- **`pd-hub/`**: a USB-C hub with USB Power Delivery, designed from one prompt in an empty folder by Astra 6.3, once
  in tscircuit and once in KiCad. About 300 parts, 100 x 80 mm, 4 layers, two 45 W USB-C outputs, 5 Gb/s on every
  port. 2 boards, each with its own schematic.
- **`pd-hub/efforts/`**: the same hub prompt in KiCad at five effort settings of Astra 6.3 (low, medium, high, extra
  high, max), one run each. 4 more boards; the high run is the KiCad board of `pd-hub/`.
- **`pd-hub/opus-5.6/`**: the same hub prompt in KiCad by Claude Opus 5.6 at high effort. 1 board, compared with Astra's.
- **`pd-hub/sub-agents/`**: the same hub prompt in KiCad by an Astra 6.3 lead with five Astra 6.3 sub-agents, all at high effort.
  1 board, compared with one Astra agent at high and at max.
- **`pd-hub/opus-team/`**: the same hub prompt in KiCad by Claude Opus 5.6 leading five Claude Sonnet 5.6 sub-agents, all at high effort.
  Stopped unfinished at 8 hours. The board it delivered and the later one it never exported, compared with Opus alone.

Every layout in the first five passes its board's judge with 0 DRC violations and 0 unconnected items. Passing the
judge does not prove a board works. The three boards of `nvme/prompt-start/`, the two of `pd-hub/`, the four of `pd-hub/efforts/`, the one of `pd-hub/opus-5.6/`, the one of `pd-hub/sub-agents/` and the two of `pd-hub/opus-team/` have no starting
kit to be judged against; they were checked from their Gerber files (see below).

## What is in each folder

```
buck/                     (iox32/ and nvme/ have the same layout)
  start/                  what every agent was given
    TASK.md               the task, word for word
    schematic.pdf
    design.json           parts, land patterns, nets, outline, stackup and rules
    buck.kicad_pro ...    the KiCad project with the unplaced board
    judge/                the checks every board was judged with
  boards/<run>/           one finished layout
    buck.kicad_pcb        the board as the agent delivered it
    buck.kicad_pro ...    project files, so the folder opens in KiCad by itself
    REPORT.md             the agent's own report on its layout
    TASK.md               only for tool runs: the task with that tool's section
    judge.txt             the judge's output on this board file
  RESULTS.md              one table of every run
```

A run folder is named `<model>_<tool>`. Open `boards/<run>/buck.kicad_pro` (or `iox32.kicad_pro`,
`nvme_bridge.kicad_pro`) in KiCad 10.0.

## The runs

On the buck converter and the I/O expander, two kinds of run are here.

- **Four models, plain KiCad.** Claude Opus 5.5, Claude Fable 5.2, Gemini 4 Carbon and Gemini 4 Neon, each writing
  Python against KiCad's own scripting interface with no add-on.
- **Layout tools.** Claude Opus 5.5 at high effort with one tool added: the mixelpixx KiCad MCP server, TraceMaker,
  gpuroute (buck only), Freerouting, Backplane and Sprocket. Cathode ran its own model, since it does not offer
  another. The plain-KiCad Opus run is the baseline for these.

### Buck converter

| Run | Model | Tool | Time | Cost | Tracks | Vias | Pours | Referee | DRC (violations + unconnected) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| [cathode-pro_cathode](buck/boards/cathode-pro_cathode) | Cathode Pro (Cathode's own model) | Cathode | 7.7 min | $2.39 | 85 | 29 | 5 | PASS | 0 + 0 | own agent; cost is Cathode's figure at its Pro plan price |
| [opus-5.5_sprocket](buck/boards/opus-5.5_sprocket) | Claude Opus 5.5 | Sprocket | 25.2 min | $6.62 | 71 | 287 | 9 | PASS | 0 + 0 | own agent; cost is Sprocket's estimate |
| [gemini-4-neon_plain-kicad](buck/boards/gemini-4-neon_plain-kicad) | Gemini 4 Neon | Plain KiCad scripting | 28.7 min | $4.98 | 101 | 143 | 11 | PASS | 0 + 0 |  |
| [opus-5.5_plain-kicad](buck/boards/opus-5.5_plain-kicad) | Claude Opus 5.5 | Plain KiCad scripting | 28.7 min | $6.93 | 71 | 207 | 9 | PASS | 0 + 0 |  |
| [opus-5.5_kicad-mcp-server](buck/boards/opus-5.5_kicad-mcp-server) | Claude Opus 5.5 | KiCad MCP server (mixelpixx) | 29.6 min | $7.55 | 62 | 84 | 8 | PASS | 0 + 0 |  |
| [opus-5.5_backplane](buck/boards/opus-5.5_backplane) | Claude Opus 5.5 | Backplane | 29.9 min | $7.93 | 71 | 109 | 8 | PASS | 0 + 0 | own agent |
| [opus-5.5_tracemaker](buck/boards/opus-5.5_tracemaker) | Claude Opus 5.5 | TraceMaker | 33.0 min | $8.41 | 132 | 159 | 11 | PASS | 0 + 0 |  |
| [opus-5.5_gpuroute](buck/boards/opus-5.5_gpuroute) | Claude Opus 5.5 | gpuroute | 41.9 min | $9.67 | 60 | 144 | 11 | PASS | 0 + 0 |  |
| [gemini-4-carbon_plain-kicad](buck/boards/gemini-4-carbon_plain-kicad) | Gemini 4 Carbon | Plain KiCad scripting | 54.7 min | $9.53 | 111 | 112 | 12 | PASS | 0 + 0 |  |
| [opus-5.5_freerouting](buck/boards/opus-5.5_freerouting) | Claude Opus 5.5 | Freerouting | 59.2 min | $10.18 | 103 | 133 | 9 | PASS | 0 + 0 |  |
| [fable-5.2_plain-kicad](buck/boards/fable-5.2_plain-kicad) | Claude Fable 5.2 | Plain KiCad scripting | 65.8 min | $21.17 | 83 | 200 | 9 | PASS | 0 + 0 |  |

### I/O expander

| Run | Model | Tool | Time | Cost | Track length | Tracks | Vias | Pours | Referee | DRC (violations + unconnected) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| [cathode-pro_cathode](iox32/boards/cathode-pro_cathode) | Cathode Pro (Cathode's own model) | Cathode | 11.7 min | $3.75 | 954.4 mm | 449 | 35 | 2 | PASS | 0 + 0 | own agent; cost is Cathode's figure at its Pro plan price |
| [opus-5.5_backplane](iox32/boards/opus-5.5_backplane) | Claude Opus 5.5 | Backplane | 74.7 min | $17.16 | 625.0 mm | 259 | 57 | 3 | PASS | 0 + 0 | own agent |
| [opus-5.5_tracemaker](iox32/boards/opus-5.5_tracemaker) | Claude Opus 5.5 | TraceMaker | 82.1 min | $12.49 | 843.9 mm | 504 | 75 | 2 | PASS | 0 + 0 |  |
| [gemini-4-neon_plain-kicad](iox32/boards/gemini-4-neon_plain-kicad) | Gemini 4 Neon | Plain KiCad scripting | 96.3 min | $18.69 | 816.8 mm | 461 | 40 | 2 | PASS | 0 + 0 |  |
| [opus-5.5_plain-kicad](iox32/boards/opus-5.5_plain-kicad) | Claude Opus 5.5 | Plain KiCad scripting | 123.5 min | $13.26 | 606.8 mm | 277 | 73 | 2 | PASS | 0 + 0 |  |
| [fable-5.2_plain-kicad](iox32/boards/fable-5.2_plain-kicad) | Claude Fable 5.2 | Plain KiCad scripting | 128.8 min | $40.49 | 524.3 mm | 254 | 58 | 2 | PASS | 0 + 0 |  |
| [gemini-4-carbon_plain-kicad](iox32/boards/gemini-4-carbon_plain-kicad) | Gemini 4 Carbon | Plain KiCad scripting | 151.0 min | $27.35 | 772.5 mm | 668 | 32 | 4 | PASS | 0 + 0 |  |
| [opus-5.5_freerouting](iox32/boards/opus-5.5_freerouting) | Claude Opus 5.5 | Freerouting | 229.2 min | $10.48 | 813.0 mm | 561 | 51 | 3 | PASS | 0 + 0 |  |
| [opus-5.5_kicad-mcp-server](iox32/boards/opus-5.5_kicad-mcp-server) | Claude Opus 5.5 | KiCad MCP server (mixelpixx) | 236.9 min | $18.15 | 669.5 mm | 927 | 76 | 2 | PASS | 0 + 0 |  |
| [opus-5.5_sprocket](iox32/boards/opus-5.5_sprocket) | Claude Opus 5.5 | Sprocket | 313.0 min | $14.09 | 645.7 mm | 365 | 63 | 2 | PASS | 0 + 0 | own agent; cost is Sprocket's estimate |

Time and cost come from each run's own log. The other columns are the judge's output on the board files in this
repository. For the I/O expander, shorter track is better once a board passes. The buck converter has no track-length
ranking: most of its copper is pours.

### USB-C to NVMe adapter

Two models, plain KiCad: Claude Fable 5.2 (in Claude Code) and Astra 6.3 (OpenAI's gpt-6.3-astra, in the Codex
CLI), each writing Python against KiCad's own scripting interface with no add-on. Both got the same task, word for
word. On this board the prompt is much shorter than on the first two: `nvme/start/TASK.md` is 286 words. It says
what the board is, what must stay, and what "finished" means (the two judge checks and a short report), and it tells
the agent that a finished board "is then reviewed as a board designer would review it before ordering: will it work,
first time, at full speed and full load." It does not say what would be checked.

| Run | Model | Tool | Time | Cost | Tracks | Vias | Pours | Referee | DRC (violations + unconnected) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| [astra-6.3_plain-kicad](nvme/boards/astra-6.3_plain-kicad) | Astra 6.3 (gpt-6.3-astra) | Plain KiCad scripting | 34.7 min | $13.80 | 605 | 215 | 26 | PASS | 0 + 0 | run in the Codex CLI |
| [fable-5.2_plain-kicad](nvme/boards/fable-5.2_plain-kicad) | Claude Fable 5.2 | Plain KiCad scripting | 113.5 min | $40.94 | 682 | 213 | 10 | PASS | 0 + 0 |  |

Both runs were on flat plans; the costs are the tokens used at API list prices (Fable's is Claude Code's own figure,
Astra's is its token counts at OpenAI's list prices).

The kit for this board has a fault, the same for both runs: the KiCad project's net-class patterns are written
without the leading slash the board's signal nets have (`USB_D_P` against the net `/USB_D_P`), so the USB and PCIe
net classes apply to no net, and of the power patterns only `VBUS`, `+3V3` and `+1V0` match. The judge does not
depend on it, and the kit is published as the agents got it. Claude Fable 5.2 found it (see its report).
`nvme/RESULTS.md` has the details.

### USB-C to NVMe adapter, two passes

Three days later both models laid out the same board again from `nvme/start/`, with the same task. When a model said
it had finished, its board was copied and it got a second prompt in the same session (`nvme/two-pass/SECOND_PROMPT.md`):

> Analyze the layout you just did, find its deficiencies and fix them. Both checks must still pass when you stop. Add
> to REPORT.md what you found, what you fixed and what you left. This pass has a time limit of 4 hours.

`nvme/two-pass/boards/` has each model's board after pass 1 and after pass 2, each with the model's own report as it
stood then. Time and cost are for that pass alone.

| Board | Model | Pass | Time for the pass | Cost of the pass | Tracks | Vias | Pours | Referee | DRC (violations + unconnected) |
|---|---|---|---|---|---|---|---|---|---|
| [fable-5.2_pass1](nvme/two-pass/boards/fable-5.2_pass1) | Claude Fable 5.2 | 1 | 98.5 min | $35.32 | 590 | 180 | 9 | PASS | 0 + 0 |
| [fable-5.2_pass2](nvme/two-pass/boards/fable-5.2_pass2) | Claude Fable 5.2 | 2 | 79.2 min | $30.28 | 617 | 187 | 10 | PASS | 0 + 0 |
| [astra-6.3_pass1](nvme/two-pass/boards/astra-6.3_pass1) | Astra 6.3 (gpt-6.3-astra) | 1 | 32.2 min | $14.46 | 716 | 208 | 18 | PASS | 0 + 0 |
| [astra-6.3_pass2](nvme/two-pass/boards/astra-6.3_pass2) | Astra 6.3 (gpt-6.3-astra) | 2 | 21.5 min | $8.32 | 731 | 226 | 18 | PASS | 0 + 0 |

The wait between the two passes was 39 min for Fable and 15 min for Astra, and in its second pass Fable started one
sub-agent to review its board. `nvme/two-pass/RESULTS.md` has the details.

### USB-C to NVMe adapter in tscircuit

Claude Fable 5.2 laid out the same adapter in [tscircuit](https://tscircuit.com), with the newest tscircuit and
tscircuit's own skill for AI agents installed. The task is the KiCad one with three changes
(`nvme/tscircuit/start/TASK.md`, 302 words): it says "with tscircuit", it describes the tscircuit board file, and
"finished" also needs `tsci check` to pass. It says nothing about how to route. The agent switched tscircuit's
autorouter off and wrote every part position, track, via and copper area itself as code, so this board does not test
the autorouter.

| Run | Model | Tool | Time | Cost | Tracks | Vias | Pours | Referee | DRC (violations + unconnected) | `tsci check` |
|---|---|---|---|---|---|---|---|---|---|---|
| [fable-5.2_tscircuit](nvme/tscircuit/boards/fable-5.2_tscircuit) | Claude Fable 5.2 | tscircuit 0.0.3362 | 50.9 min | $20.74 | 414 | 336 | 96 | PASS | 0 + 0 | 0 errors, 153 warnings |

The delivered board is `index.circuit.tsx`. The rule check is still KiCad's, with the same rules as the KiCad
boards: the judge exports the tscircuit board to KiCad's format and checks that. The export is in the folder as
`export.kicad_pcb`, so the board can be opened in KiCad too. The time and cost are not like for like with the KiCad
runs above: the task differs in those three places and this agent had a skill written for its tool.
`nvme/tscircuit/RESULTS.md` has the details and how to rerun the judge.

### USB-C to NVMe adapter from a prompt

Astra 6.3 (gpt-6.3-astra, high reasoning effort, in the Codex CLI) got one paragraph and an empty folder, twice with
tscircuit and once with KiCad (`nvme/prompt-start/prompts/`):

> Design a USB-C to M.2 NVMe SSD adapter using tscircuit. Use a JMS583 bridge chip and a TPS563201 regulator for the
> 3.3 V rail. The board is 110 × 28 mm with 4 layers on JLCPCB's JLC04161H-7628 stackup. It takes a 2280 SSD over
> PCIe x2, runs USB at 10 Gb/s, and the 3.3 V rail supplies 3 A in total. Give me the schematic, the routed board,
> Gerber files, a parts list and a short report of what you checked.

The KiCad prompt differs in the tool's name only. The second tscircuit prompt has one more sentence: "Route the board
with tscircuit's built-in autorouter, not with hand-written traces."

There was no schematic, footprint or board file to start from. Each agent picked the parts, drew the schematic, laid
out the board and wrote the fabrication files. All had the same web access. The tscircuit runs had tscircuit and
tscircuit's own skill for AI agents; the KiCad run had plain KiCad with its standard libraries.

| Run | Tool | Time | Cost (estimate) | Parts | Vias | Opens / shorts | JLCPCB limits not met |
|---|---|---|---|---|---|---|---|
| [astra-6.3_tscircuit](nvme/prompt-start/boards/astra-6.3_tscircuit) | tscircuit 0.0.3366 | 31.7 min | $11.51 | 55 | 136 | 0 / 0 | 5 |
| [astra-6.3_tscircuit_autorouter](nvme/prompt-start/boards/astra-6.3_tscircuit_autorouter) | tscircuit 0.0.3366, its autorouter | 19.6 min | $8.47 | 45 | 98 | 0 / 0 | 3 |
| [astra-6.3_kicad](nvme/prompt-start/boards/astra-6.3_kicad) | KiCad 10.0.8 | 24.6 min | $8.53 | 58 | 199 | 0 / 0 | 1 |

These boards are different circuits with different parts, so the judge of `nvme/start/` does not apply. The last
two columns are from one script that reads each board's Gerber and drill files and measures them against JLCPCB's
published limits (`nvme/prompt-start/checks/`). The KiCad board also needs filled and capped vias, which cost extra.
In the first tscircuit run the agent switched the autorouter off and wrote every track from a Python script; in the
second, tscircuit's autorouter routed the whole board; in KiCad the agent wrote the high-speed and power tracks by hand
in Python and a small router of its own in C++ for the rest. None of the boards has been built.
`nvme/prompt-start/RESULTS.md` has the side-by-side pictures, the checks and an AI review of the first tscircuit
circuit and the KiCad circuit.

### USB-C PD hub from a prompt

Astra 6.3 (gpt-6.3-astra, high reasoning effort, in the Codex CLI) got one prompt and an empty folder, once with
tscircuit and once with KiCad (`pd-hub/prompts/`). The prompt names the main chips, the board size and which edge each
connector goes on: a 24 V barrel jack in, a USB-C port to the computer, two USB-C outputs with USB PD up to 45 W each,
two USB-A outputs, an SD card slot, and 5 Gb/s on every USB link.

| Run | Tool | Time | Cost (estimate) | Parts | Nets | Vias | Opens / shorts | JLCPCB limits not met |
|---|---|---|---|---|---|---|---|---|
| [astra-6.3_tscircuit](pd-hub/boards/astra-6.3_tscircuit) | tscircuit 0.0.3368 | 44.9 min | $19.31 | 310 | 249 | 635 | 0 / 0 | 0 |
| [astra-6.3_kicad](pd-hub/boards/astra-6.3_kicad) | KiCad 10.0.8 | 35.4 min | $13.19 | 305 | 235 | 841 | 0 / 0 | 2 |

The last two columns are from the same Gerber checker as the adapter above (`pd-hub/checks/`). In the tscircuit run
the agent started tscircuit's built-in autorouter twice and stopped it both times, then routed most tracks with
Freerouting, which it downloaded, so this run does not test tscircuit's own autorouter. In KiCad the agent wrote its
own router in C++ during the run. On the tscircuit board, the 1.2 V supply of both USB hub chips runs through one
track 0.11 mm wide and 13 mm long; calculated from the copper, the chips get 0.95 V and 0.89 V with several fast
ports busy, against a minimum of 1.08 V. On the KiCad board the same calculation gives 1.20 V. Neither board has
been built. `pd-hub/RESULTS.md` has the prompt, the pictures, the checks and an AI review of each circuit.

### USB-C PD hub in KiCad at five effort settings

The KiCad prompt of `pd-hub/` again, once at each reasoning-effort setting of Astra 6.3 in the Codex CLI. Same prompt,
empty folder and tools every time; one run per setting. The high row is the KiCad board above.

| Effort | Board | Time | Cost (estimate) | Parts | Vias | Opens / shorts | JLCPCB limits not met | Worst fault in the AI review |
|---|---|---|---|---|---|---|---|---|
| low | [astra-6.3_kicad_low](pd-hub/efforts/boards/astra-6.3_kicad_low) | 26.0 min | $9.90 | 281 | 841 | 0 / 0 | 0 | fatal: both USB-A ports get no power |
| medium | [astra-6.3_kicad_medium](pd-hub/efforts/boards/astra-6.3_kicad_medium) | 24.9 min | $9.00 | 246 | 657 | 0 / 0 | 3 | 2 serious |
| high | [astra-6.3_kicad](pd-hub/boards/astra-6.3_kicad) | 35.4 min | $13.19 | 305 | 841 | 0 / 0 | 2 | 1 serious |
| extra high | [astra-6.3_kicad_xhigh](pd-hub/efforts/boards/astra-6.3_kicad_xhigh) | 47.2 min | $18.65 | 302 | 687 | 0 / 0 | 1 | 1 serious |
| max | [astra-6.3_kicad_max](pd-hub/efforts/boards/astra-6.3_kicad_max) | 53.9 min | $23.69 | 318 | 868 | 0 / 0 | 0 | none serious |

Every run wrote its own router in C++. The worst length difference inside a 5 Gb/s pair was 1.90 mm at low, 6.02 mm
at medium, 0.56 mm at high, 0.22 mm at extra high and 0.02 mm at max. Calculated from the copper, the low board's
1.2 V supply reaches the hub chips at 1.06 V at the lowest pin, against a minimum of 1.08 V; the other four stay at
1.17 V or more. None of the five has been built, and with one run per setting a difference between neighbouring
settings can be chance. `pd-hub/efforts/RESULTS.md` has the checks, the reviews, the placement figures and the time
each run spent in each design phase.

## The same hub by Claude Opus 5.6

The KiCad prompt of `pd-hub/` again, given to Claude Opus 5.6 at high effort. One run each.

| Run | Time | Cost (estimate) | Parts | Vias | Opens / shorts | JLCPCB limits not met | Worst 5 Gb/s pair mismatch |
|---|---|---|---|---|---|---|---|
| [opus-5.6_kicad](pd-hub/opus-5.6/boards/opus-5.6_kicad) | 210.4 min | $25.79 | 329 | 1,394 | 0 / 0 | 2 | 0.17 mm |
| [astra-6.3_kicad](pd-hub/boards/astra-6.3_kicad) | 35.4 min | $13.19 | 305 | 841 | 0 / 0 | 2 | 0.56 mm |

Neither has been built. `pd-hub/opus-5.6/RESULTS.md` has the pictures, the checks, a circuit review of each board by the same
reviewer and where the time went.

## The same hub by one Astra agent, or by six

The KiCad prompt of `pd-hub/` with one line added: use up to five sub-agents. The lead started five. All six were Astra 6.3 at
high effort. One run each. The serious faults are from one AI review of each circuit, with the same reviewer and brief.

| Run | Time | Cost (estimate) | Parts | Vias | Opens / shorts | JLCPCB limits not met | Serious faults |
|---|---|---|---|---|---|---|---|
| [lead and five sub-agents, high](pd-hub/sub-agents/boards/astra-6.3_kicad_team) | 28.6 min | $42.78 | 297 | 732 | 0 / 0 | 3 | 3 |
| [one agent, high](pd-hub/boards/astra-6.3_kicad) | 35.4 min | $13.19 | 305 | 841 | 0 / 0 | 2 | 7 |
| [one agent, max](pd-hub/efforts/boards/astra-6.3_kicad_max) | 53.9 min | $23.69 | 318 | 868 | 0 / 0 | 0 | 4 |

The effort table above counts fewer serious faults for high and max. Another model wrote those reviews, so the two sets do not
compare. None of the three boards has been built. `pd-hub/sub-agents/RESULTS.md` has the pictures, the split of the work, the checks and the three reviews.

## The same hub by Opus 5.6 alone, or leading five Sonnet 5.6 agents

The prompt with the same added line, given to Claude Opus 5.6 with sub-agents set to Claude Sonnet 5.6. All at high effort, one run each.

| Run | Time | Cost (estimate) | Parts | Vias | Opens / shorts | JLCPCB limits not met | Worst 5 Gb/s pair mismatch |
|---|---|---|---|---|---|---|---|
| [Opus and five Sonnets](pd-hub/opus-team/boards/opus-5.6_sonnet-5.6_kicad_team) | stopped at 480 min, unfinished | about $85 | 379 | 1,430 | 0 / 0 | 3 | 0.09 mm |
| [Opus alone](pd-hub/opus-5.6/boards/opus-5.6_kicad) | 210.4 min | $25.79 | 329 | 1,394 | 0 / 0 | 2 | 0.17 mm |

**Do not order the team's delivered board.** It is an earlier version with three layout faults, which the run then fixed on a board it never
exported. Both are in `pd-hub/opus-team/`, and its `RESULTS.md` explains the faults. Neither run's board has been built.

## How the boards were judged

The scripts are in each board's `start/judge/` and need Python 3 and KiCad 10.0 (`kicad-cli`).

- **`referee.py --finished`** checks the board is the circuit in `design.json`: the same parts, pads, nets, outline
  and layers, every part inside the outline, no courtyard overlap.
- **`same_rules_drc.py`** runs KiCad's DRC with the kit's rules, not the rules in the agent's own project file, and
  counts violations and unconnected items.
- **`score.py`** (I/O expander only) measures track length and counts vias.

The USB-C to NVMe adapter's judge has the first two only. Its `same_rules_drc.py` reads the kit's rules from
`judge/test_rules.json`. The tscircuit layout has its own copy of the two scripts in `nvme/tscircuit/start/judge/`,
which build the tscircuit project first and also need the installed tscircuit.

To rerun them on a board:

```
cd iox32/boards/opus-5.5_plain-kicad
python3 ../../start/judge/referee.py --kicad iox32.kicad_pcb --finished
python3 ../../start/judge/same_rules_drc.py --kicad iox32.kicad_pcb
python3 ../../start/judge/score.py --kicad iox32.kicad_pcb
```

## Limits

- **One run each.** Every row is a single run, so small gaps between rows mean nothing.
- **Not like for like across tools.** Backplane, Sprocket and Cathode each run their own agent with their own
  prompts and skills. The other tool runs used Claude Code with the tool added.
- **Costs are not all measured the same way.** Sprocket's cost is its own estimate at API prices. Cathode's is the
  figure Cathode gave for each run: the run's share of its Pro plan at $99 a month. It is a subscription price,
  not a metered model cost, and Cathode says its pricing is not settled.
- **Passing is not working.** The judge checks connectivity and design rules. None of these I/O expander or NVMe
  adapter boards was simulated or built, and nothing here has been fabricated.
- **Newer file formats were converted.** Backplane, Sprocket and Cathode work in a newer KiCad file format. Their
  boards are here in KiCad 10.0 format, converted with `kicad-cli pcb downgrade`, and were judged in that form.

## What is not here

Only the boards, the starting kit, the judge and the agents' reports are in this repository. The agents' own
scripts, the session logs and the time-lapse recordings are not. `nvme/prompt-start/`, `pd-hub/`, `pd-hub/efforts/`, `pd-hub/opus-5.6/`, `pd-hub/sub-agents/` and `pd-hub/opus-team/` are
the exceptions for scripts: there the agents' scripts are how the boards were written, so they are included.
