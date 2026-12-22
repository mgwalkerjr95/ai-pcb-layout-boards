# USB-C PD hub in KiCad: Claude Opus 5.6

Claude Opus 5.6 got the KiCad prompt of [`pd-hub/`](../RESULTS.md), word for word ([../prompts/kicad.txt](../prompts/kicad.txt)), in an
empty folder, at the high effort setting, with no person helping. One run, on 2026-12-21. It is compared here with the GPT-6.3 Astra
board made from the same prompt at the same effort setting, [astra-6.3_kicad](../boards/astra-6.3_kicad).

| Run | Time | Cost (estimate) | Parts | Vias | Opens / shorts | JLCPCB limits not met |
|---|---|---|---|---|---|---|
| [opus-5.6_kicad](boards/opus-5.6_kicad) | 210.4 min | $25.79 | 329 | 1,394 | 0 / 0 | 2 |
| [astra-6.3_kicad](../boards/astra-6.3_kicad) | 35.4 min | $13.19 | 305 | 841 | 0 / 0 | 2 |

Neither board has been built, and no signal was simulated. Every figure below is worked out from the board files. **One run each**, so a
difference can be chance. Parts count the four mounting holes. Cost is tokens at list prices.

![The 5 Gb/s pairs on both boards](pictures/01_fast_both.png)

![Power on both boards](pictures/02_power_both.png)

## What the checks found

| | Opus 5.6, high | Astra 6.3, high |
|---|---|---|
| 5 Gb/s pairs: median / worst length difference | 0.001 / 0.166 mm | 0.20 / 0.56 mm |
| 5 Gb/s track length on the top layer | 97 % | 72 % |
| Vias on the 20 pair routes | 24 | 48 |
| Hub capacitor to nearest hub supply pin, median | 3.72 mm | 1.45 mm |
| Widest single strip on a 3 A path, at its narrowest | 0.15 mm | 0.25 mm |
| 24 V to the 45 W converters, the same measure | 0.5 mm | 0.3 mm |
| 1.2 V at the hub chips' pins, 0.683 A a chip | 1.189 to 1.192 V | 1.195 to 1.197 V |
| Circuit review (GPT-6.3 Astra, not told who made which) | nothing fatal, 3 serious | nothing fatal, 7 serious |

- **Reviews** (`checks/review_opus-5.6.md`, `checks/review_astra-6.3_high.md`). Same reviewer and same brief for both. The reviewer is the
  model that made one of the two boards. The counts are not a clean score: two of the three serious faults on the Opus board (USB 2.0 data
  pins not protected from a short to VBUS, and chip pads 0.20 mm wide) are on the Astra board too, where the review does not list them as serious.
- **Fix first on the Opus board:** the supply capacitor of the second 45 W converter (U700, C704) sits 2.4 mm from its pin, but the copper
  between them is 32 mm long and goes through six vias.
- **Two statements in the run's own report are wrong.** It says the 5 Gb/s pairs are on the top layer only; two pairs at each USB-C socket run
  about 2 mm on the bottom layer. It says the USB data lines are protected from a short to VBUS; the part it uses only clamps them.
- **JLCPCB limits not met:** vias 0.30 mm from component holes against 0.45 mm (34 places), and one loose sliver of copper touching ground.
- **Astra at max effort is a closer match on price.** That run ([efforts](../efforts/RESULTS.md)) took 53.9 min and $23.69, its worst pair is
  0.02 mm off and it met every JLCPCB limit checked. Opus 5.6 was not run at max.

Astra at max effort beside Opus 5.6 at high effort, at about the same cost:

![The 5 Gb/s pairs, Astra max and Opus high](pictures/12_fast_astra_max.png)

![Power, Astra max and Opus high](pictures/13_power_astra_max.png)

## Where the time went

| Minutes | Whole run | Model working | Waiting for its commands |
|---|---|---|---|
| Opus 5.6 | 210 | 60 | 150 |
| Astra 6.3 | 35 | 28 | 7 |

Opus spent about 44 minutes around the Freerouting autorouter, dropped it, and wrote its own router in Python, which it ran 14 times at up to
9 minutes a run. The computer was busy with other jobs during part of the run. That is estimated to have cost 13 to 26 minutes, from the
processor time the run's programs got (`checks/time_split.json`). Nothing was rerun on an idle computer.

## Limits of the comparison

- Opus ran in Claude Code 2.1.352 and Astra in Codex CLI 0.177.1, two different agent programs.
- The Astra board and this prompt were already public in this repository when Opus ran with web access. Its session log never mentions them.

## What is in this folder

- `boards/opus-5.6_kicad/`: the run's folder as it left it. `hub/` is the KiCad project, `output/` the Gerbers, drill files, parts list,
  drawings and its report, `gen/` and `work/` the scripts that drew, routed and checked the board. Left out: downloaded datasheets, downloaded
  part data and 3D models, the STEP file made from them, and Freerouting's program file. A few parts therefore show no 3D model.
- `checks/`: the Gerber check (the checker is `../checks/judge_gerber`), pair lengths and power paths, the 1.2 V result, the time split and both reviews.
- `pictures/`: the pictures of the X thread.

Local folder paths in the copied files were replaced with placeholders such as `./`. No delivered board file was changed by that.
