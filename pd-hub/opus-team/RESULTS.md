# USB-C PD hub in KiCad: Claude Opus 5.6 alone, or leading five Sonnet 5.6 agents

Claude Opus 5.6 got the KiCad prompt of [`pd-hub/`](../RESULTS.md) again, in an empty folder, with one line added:

> Use sub-agents for this job, up to five. How you split the work is up to you.

It started five. The sub-agents were set to Claude Sonnet 5.6. All six ran at the high effort setting, in Claude Code 2.1.355. One run, on
2026-12-23, with no person helping. It is compared with Opus 5.6 alone ([opus-5.6_kicad](../opus-5.6/boards/opus-5.6_kicad)), which got the
prompt without that line, and with six Astra 6.3 agents ([`sub-agents/`](../sub-agents/RESULTS.md)).

**The run did not finish.** It was stopped at a time limit of 8 hours, which the agents were not told about.

| Run | Time | Cost (estimate) | Parts | Vias | Opens / shorts | JLCPCB limits not met |
|---|---|---|---|---|---|---|
| [Opus and five Sonnets](boards/opus-5.6_sonnet-5.6_kicad_team) | stopped at 8:00 h | about $85 | 379 | 1,430 | 0 / 0 | 3 |
| [Opus alone](../opus-5.6/boards/opus-5.6_kicad) | 3:30 h | $25.79 | 329 | 1,394 | 0 / 0 | 2 |
| [Six Astra agents](../sub-agents/boards/astra-6.3_kicad_team) | 0:29 h | $42.78 | 297 | 732 | 0 / 0 | 3 |

None of these boards has been built, and no signal was simulated. Every figure is worked out from the board files. **One run each**, so a
difference can be chance. Cost is tokens at list prices.

![Summary](pictures/01_summary.png)

## Do not order the delivered board

The files the run left in `hw/` and `fab/` are a trial export of an earlier board. Its own layout reviewer had already said not to order
that board, for three reasons:

- Four ground vias cut the copper between the 5 V converter and its coil down to 0.20 mm, on a path that carries up to 5 A.
- The current sensing of both USB-C outputs reads about 8 % off.
- 26 ordinary solder pads have open via holes in them.

Opus fixed all three 16 minutes after the export, in a board that passes KiCad's rule check with nothing unconnected. It never exported that one.
It is here as [the later board](boards/opus-5.6_sonnet-5.6_kicad_team_later_board), with Gerbers that we exported from it. **The run's own
[report](boards/opus-5.6_sonnet-5.6_kicad_team/docs/report.md) is unfinished**: it says the three faults are fixed, which is not true of the files beside it,
and it still has placeholders such as `@@DRC@@`.

![The fault and the fix](pictures/06_fault.png)

## How it split the work

![Which agent designed which parts](pictures/02_split.png)

Opus wrote the plan ([SPEC.md](boards/opus-5.6_sonnet-5.6_kicad_team/design/SPEC.md)). Three Sonnets each took a part of the circuit and routed their own
sections. A fourth checked the circuit and a fifth the layout. Opus kept the placement and the slow control signals, which took it most of
the last five hours, with a router it wrote itself.

| Agent | Cost (estimate) |
|---|---|
| Opus, lead | $26.7 |
| USB data | $24.7 |
| USB-C power | $13.4 |
| Main power | $13.1 |
| Circuit check | $3.4 |
| Layout check | $3.2 |

## What the checks found

| | Opus alone | Opus + 5 Sonnets | Six Astra |
|---|---|---|---|
| 5 Gb/s pairs: median / worst length difference | 0.001 / 0.17 mm | 0.004 / 0.09 mm | 0.03 / 0.50 mm |
| 5 Gb/s track length on the top layer | 97 % | 94 % | 86 % |
| 5 Gb/s copper with no partner within 1 mm | 5.9 % | 0.9 % | 4.7 % |
| Hub capacitor to nearest supply pin, median | 3.72 mm | 2.15 mm | 0.54 mm |
| Widest single strip on a 3 A path, at its narrowest | 0.15 mm | 0.4 mm | 0.8 mm |
| Copper for 24, 5, 3.3 and 1.2 V, areas and tracks | 3,840 mm² | 4,530 mm² | 3,610 mm² |
| Parts for one board, when building 5 | $61 | $70 | $102 |
| Circuit review (GPT-6.3 Astra, same brief) | nothing fatal, 3 serious | nothing fatal, 1 serious | nothing fatal, 3 serious |

- **1 against 3 is not a win for the team.** Two of the three on the board Opus made alone are on the team's board as well: USB 2.0 pins that a 20 V
  fault can reach, and chip pads narrower than JLCPCB's general limit. The review does not count them as serious there. It also missed the cut 5 V path.
- **Its one serious finding** is open via holes in three small control pads. They are gone on the later board.
- **Parts cost** is from JLCPCB's catalog on 2026-12-23, parts only (`checks/parts_cost.json`). The prompt did not ask for a low one.
- The 3 A row leaves out the 5 V converter's own path, where the fault above is.

## What is in this folder

- `boards/opus-5.6_sonnet-5.6_kicad_team/`: what the run delivered: the KiCad project (`hw/`), Gerbers and parts list (`fab/`), its report (`docs/`), and
  the plan, notes and scripts (`design/`). Left out: its scratch folder, downloaded datasheets and the parts makers' 3D models.
- `boards/opus-5.6_sonnet-5.6_kicad_team_later_board/`: the fixed board it never exported.
- `checks/`: the Gerber checks (the checker is `../checks/judge_gerber`), pair lengths and power paths, parts cost and the circuit review.
- `pictures/`: the pictures of the X thread. `prompt.txt`: the prompt.

Local folder paths in the copied files were replaced with placeholders such as `./`. No delivered board file was changed by that.
