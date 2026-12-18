# USB-C PD hub in KiCad at five effort settings

GPT-6.3 Astra got the KiCad prompt of [`pd-hub/`](../RESULTS.md) five times, once at each reasoning-effort setting of
the Codex CLI: low, medium, high, extra high (`xhigh`) and max. Same prompt ([../prompts/kicad.txt](../prompts/kicad.txt)),
an empty folder each time, the same tools, the same 8 hour limit, no person helping. **One run per setting**, on
2026-12-17 and 2026-12-18. The high run is the KiCad board of `pd-hub/`; the other four are new.

| Effort | Board | Time | Cost (estimate) | Parts | Vias | Opens / shorts | JLCPCB limits not met |
|---|---|---|---|---|---|---|---|
| low | [astra-6.3_kicad_low](boards/astra-6.3_kicad_low) | 26.0 min | $9.90 | 281 | 841 | 0 / 0 | 0 |
| medium | [astra-6.3_kicad_medium](boards/astra-6.3_kicad_medium) | 24.9 min | $9.00 | 246 | 657 | 0 / 0 | 3 |
| high | [astra-6.3_kicad](../boards/astra-6.3_kicad) | 35.4 min | $13.19 | 305 | 841 | 0 / 0 | 2 |
| extra high | [astra-6.3_kicad_xhigh](boards/astra-6.3_kicad_xhigh) | 47.2 min | $18.65 | 302 | 687 | 0 / 0 | 1 |
| max | [astra-6.3_kicad_max](boards/astra-6.3_kicad_max) | 53.9 min | $23.69 | 318 | 868 | 0 / 0 | 0 |

None of the five boards has been built. Every voltage and length below is worked out from the board files, not
measured on hardware. With one run per setting, a difference between two neighbouring settings can be chance.

Time is from the start of the run to the agent's last message. Cost is the run's tokens at OpenAI's list prices
($8 per million input tokens, $0.40 per million cached input tokens, $40 per million output tokens, read on
2026-12-11); the runs were on a flat plan. The last two columns are from the same Gerber checker as `pd-hub/`
(`../checks/judge_gerber`), run on each board's delivered Gerber files.

| Effort | Input tokens | Of which cached | Output tokens | Shell commands | Web searches |
|---|---|---|---|---|---|
| low | 16,739,156 | 16,575,228 | 48,994 | 160 | 34 |
| medium | 14,826,909 | 14,655,381 | 44,080 | 134 | 86 |
| high | 20,157,081 | 19,840,133 | 68,051 | 146 | 20 |
| extra high | 29,314,769 | 28,920,284 | 98,096 | 190 | 18 |
| max | 38,970,785 | 38,513,647 | 115,788 | 239 | 59 |

All five ran in Codex CLI 0.177.1 with KiCad 10.0.8. Every run wrote its own router in C++ during the run; none
used an existing autorouter. The folder names the agent saw did not say which effort it was running at.

## What the checks found

| | Low | Medium | High | Extra high | Max |
|---|---|---|---|---|---|
| Worst fault in the AI circuit review | fatal: both USB-A ports get no power | 2 serious | 1 serious | 1 serious | none serious, 15 minor |
| 5 Gb/s pairs: median / worst length difference | 0.10 / 1.90 mm | 2.20 / 6.02 mm | 0.20 / 0.56 mm | 0.009 / 0.222 mm | 0.003 / 0.023 mm |
| Pair routes more than 1 mm out, of 20 | 4 | 17 | 0 | 0 | 0 |
| Pair routes with unequal via counts, of 20 | 8 | 12 | 0 | 0 | 0 |
| Vias on the 20 pair routes | 156 | 96 | 48 | 44 | 32 |
| 1.2 V at the hub chips' pins, 0.515 A a chip | 1.061 to 1.099 V | 1.169 to 1.194 V | 1.196 to 1.197 V | 1.177 to 1.184 V | 1.177 to 1.193 V |
| Narrowest track on a 3 A path | 0.15 mm | 0.3 mm | 0.25 mm | 0.4 mm | 0.3 mm |

- **Circuit reviews** (`checks/review_<effort>.md`, and `../checks/review_kicad.md` for high). Each is an AI review
  (Claude) of the board's files against the datasheets, written to one brief, by a reviewer that was not told the
  effort setting. No person has checked the reviews line by line. Two findings were checked by hand against the
  maker's pages: on the low board the USB-A power switch (TPS2561) is drawn on an MSOP-10 footprint, and TI lists
  that chip in a VSON-10 package only; on the extra-high board the 3.3 V converter (TPS54202, rated 4.5 to 28 V,
  30 V absolute maximum) is fed straight from the 24 V input, where the surge diode (SMBJ24A) clamps near 38.9 V.
  The 15 minor points on the max board were not re-checked.
- **Pair lengths** (`checks/pair_lengths.json`): the two tracks of each 5 Gb/s pair, chip to connector, for both ways
  the plug can go in, 20 routes a board. The signals were not simulated.
- **1.2 V supply** (`checks/voltage_1v2/`): both USB hub chips run on 1.2 V and need at least 1.08 V. The copper of
  the 1.2 V net is treated as a sheet of resistors, with the regulator's inductor pad held at 1.200 V and each chip
  drawing 0.515 A (three ports busy, interpolated from the datasheet). Ground drop and heating are not counted. At
  the datasheet's four-port figure of 0.683 A a chip, the low board gets 1.016 to 1.067 V.
- **Gerber check** (`checks/gerber/`): no opens and no shorts on any board. Kinds of JLCPCB limit not met: medium 3
  (all at the USB-C sockets, plus a copper sliver on the 1.2 V net), high 2, extra high 1 (hole wall to copper 0.26 mm
  against 0.28 mm, at 2 holes), low and max none. Each run's own "DRC 0" holds under the rules that run set for itself.
- **Each run's own verdict.** Low: "I would not release this revision for fabrication or connect it to a computer
  yet." Medium: "This revision is not ready for fabrication." High, extra high and max each called their board a
  prototype that still needs testing.

## Placement

Each run's first saved board file, compared with the board it delivered (`checks/placement.json`). From medium up,
the first board the run saved already had tracks, so placements it tried before that are not on record.

| | Low | Medium | High | Extra high | Max |
|---|---|---|---|---|---|
| First board saved at | 5.7 min | 9.7 min | 13.1 min | 16.8 min | 19.3 min |
| Parts moved afterwards | 74 of 281 | 125 of 246 | 79 of 305 | 4 of 302 | 37 of 316 |
| Moved by more than 2 mm | 56 | 20 | 26 | 0 | 1 |
| Parts moved to the other side | 42 | 0 | 8 | 0 | 0 |
| Overlapping part outlines in the first board | 6 | 24 | 0 | 0 | 10 |
| Parts on the bottom in the first board | 0 | 0 | 55 | 72 | 126 |

All five delivered boards have no overlapping part outlines.

## Where the time went

Every shell command, web search and viewed picture in the five session logs (1,157 in all) was given one of six
phases by an AI reader (Claude), one reader per run, all to the same written rules (`checks/phases/RUBRIC.md`). About
45 commands and the largest entries were spot-checked; the rest were not re-sorted. An edit followed by a rebuild
counts under what was edited. The time of each command is the model's thinking before it plus the command itself.
The session logs are not in this repository; the phase given to each command, with a one-line reason, is in
`checks/phases/phase_<run>.json` (h2 = low, h3 = medium, h1 = high, h4 = extra high, h5 = max).

| Minutes | Low | Medium | High | Extra high | Max |
|---|---|---|---|---|---|
| Research | 5.6 | 7.9 | 7.7 | 9.8 | 12.7 |
| Circuit | 2.8 | 2.5 | 2.8 | 5.3 | 6.3 |
| Placement | 2.6 | 2.2 | 4.5 | 5.5 | 5.3 |
| Routing | 6.7 | 3.8 | 7.5 | 13.8 | 11.3 |
| Checking | 6.2 | 6.2 | 8.6 | 5.5 | 9.5 |
| Output files | 2.1 | 2.3 | 2.6 | 5.7 | 6.4 |
| Context compaction | 0 | 0 | 1.6 | 1.5 | 2.4 |

![How each run split its time](pictures/01_post10_split.png)

![Research and circuit](pictures/02_post11_research_circuit.png)

![Placement and routing](pictures/03_post11_placement_routing.png)

![Checking and output files](pictures/04_post11_checking_outputs.png)

![When each phase happened](pictures/05_post12_when.png)

## Limits

- One run per effort setting. Medium came out worse than low on pair matching and on the JLCPCB limits, and this test
  cannot say whether that is the setting or chance.
- No board was built and no signal was simulated. "Would not work" for the low board rests on the review's fatal
  fault and on the 1.2 V calculation.
- The reviews and the phase sorting are AI readings, spot-checked.
- The five circuits are not the same circuit: each run picked its own smaller parts and, at max, its own hub
  arrangement. Figures such as part counts and via counts are not like for like.

## What is in this folder

- `boards/astra-6.3_kicad_<effort>/`: the run's folder as it left it, for low, medium, xhigh and max, without the
  time-lapse recorder's folder, the `.kicad_prl` file and the run's scratch folder (downloaded datasheets and
  installed Python packages).
- `boards/astra-6.3_kicad_<effort>_scripts/`: the Python and C++ the run wrote in its scratch folder, top level only.
  For low, `corrected/` is the folder where the delivered board was made.
- `checks/gerber/`: the Gerber check results, manifests and pad lists of the four new boards.
- `checks/pair_lengths.json`, `checks/voltage_1v2/`, `checks/review_<effort>.md`, `checks/placement.json`,
  `checks/phases/`: as described above.
- `pictures/`: the pictures of the thread.

Local folder paths in the copied files were replaced with placeholders such as `./` and `<scratch>/`. No delivered
board file was changed by that.
