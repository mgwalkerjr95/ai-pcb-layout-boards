# AI PCB layout test boards

These are the finished boards from a test of AI agents doing PCB layout in KiCad. Each agent got the same schematic,
footprints, design rules and task, started from the same unplaced board, and worked with no person helping. The
boards are here so you can open them and judge them yourself.

There are two test boards and 21 finished layouts:

- **`buck/`**: a 24 V to 5 V, 5 A synchronous buck converter. 25 parts, 45 x 33 mm, 4 layers. 11 layouts.
- **`iox32/`**: a 32-channel I2C I/O expander. 115 parts and 4 mounting holes, 215 connections, 2 layers. 10 layouts.

Every layout here passes the same judge with 0 DRC violations and 0 unconnected items. Passing the judge does not
prove a board works.

## What is in each folder

```
buck/                     (iox32/ has the same layout)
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

A run folder is named `<model>_<tool>`. Open `boards/<run>/buck.kicad_pro` (or `iox32.kicad_pro`) in KiCad 10.0.

## The runs

Two kinds of run are here.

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

## How the boards were judged

The three scripts are in `start/judge/` and need Python 3 and KiCad 10.0 (`kicad-cli`).

- **`referee.py --finished`** checks the board is the circuit in `design.json`: the same parts, pads, nets, outline
  and layers, every part inside the outline, no courtyard overlap.
- **`same_rules_drc.py`** runs KiCad's DRC with the kit's rules, not the rules in the agent's own project file, and
  counts violations and unconnected items.
- **`score.py`** (I/O expander only) measures track length and counts vias.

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
- **Passing is not working.** The judge checks connectivity and design rules. None of these I/O expander boards was
  simulated or built, and nothing here has been fabricated.
- **Newer file formats were converted.** Backplane, Sprocket and Cathode work in a newer KiCad file format. Their
  boards are here in KiCad 10.0 format, converted with `kicad-cli pcb downgrade`, and were judged in that form.

## What is not here

Only the boards, the starting kit, the judge and the agents' reports are in this repository. The agents' own
scripts, the session logs and the time-lapse recordings are not.
