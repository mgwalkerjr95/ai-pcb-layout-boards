# nvme in tscircuit: the same adapter, laid out as code

Claude Fable 5.2 (in Claude Code) laid out the USB-C to NVMe adapter once more, this time in
[tscircuit](https://tscircuit.com), where a board is a TypeScript file, and not in KiCad. The circuit, the footprints,
the outline, the four layers, the locked parts and the fabrication rules are those of `../start/`. One run, on
2026-12-15.

| Run | Model | Tool | Time | Cost | Tracks | Vias | Pours | Referee | DRC (violations + unconnected) | `tsci check` |
|---|---|---|---|---|---|---|---|---|---|---|
| [fable-5.2_tscircuit](boards/fable-5.2_tscircuit) | Claude Fable 5.2 | tscircuit 0.0.3362 | 50.9 min | $20.74 | 414 | 336 | 96 | PASS | 0 + 0 | 0 errors, 153 warnings |

Time and cost are from the run's own log. The run was on a flat plan; the cost is the tokens used at API list prices,
as Claude Code reports it. The other columns are the judge's output on the files in this repository
(`boards/fable-5.2_tscircuit/judge.txt` and `tsci_check.txt`). The referee counts the traces in tscircuit's build
output; the rule check counts straight segments in the exported board, so `judge.txt` has a larger track count in its
second half for the same copper.

## What the agent was given

Everything in `start/`, with tscircuit 0.0.3362 and its CLI `tsci` 0.1.2511 installed in the folder (`bun install`
or `npm install` puts them back; `node_modules/` is not in this repository), and tscircuit's own skill for AI agents
(github.com/tscircuit/skill, commit a1c8ef7, the newest on the day) installed as a Claude Code skill. The skill is
tscircuit's and is not copied here.

- **`TASK.md`** is the KiCad task (`../start/TASK.md`) with three changes: "with KiCad" became "with tscircuit"; the
  paragraph on the board file describes `index.circuit.tsx`, the installed tscircuit and the skill; and "finished"
  names the tscircuit form of the two judge commands and adds "`tsci check` passes". 302 words against 286. It does
  not mention KiCad, and it says nothing about how to route.
- **`index.circuit.tsx`** is the unplaced board: the circuit, the footprints, the outline, with J1, J2 and H1 placed
  and the other 55 parts given no position.
- **`design.json` and `schematic.pdf`** hold what `../start/`'s hold, with KiCad's words taken out: layer names
  (`F.Cu` became `top`), a few key names and sentences, and the schematic's title block.
- **Network.** The folder could reach tscircuit's own services, the npm registry and easyeda.com (part data), and
  could read tscircuit's documentation site. Web search was off.

## What it did

It read the skill and tscircuit's source, then switched tscircuit's autorouter off (`routeRemaining={false}` on the
board) and wrote every part position, track, via and copper area itself, as tables in `index.circuit.tsx`. Nothing in
the task asked for that or against it. It ran `tsci build` 14 times; the first build already held the whole
board. Its own account, and what it is unsure of, is in `boards/fable-5.2_tscircuit/REPORT.md`.

So this board says what the model did with tscircuit as a way to write a board down. It does not test tscircuit's
autorouter.

## How it was judged

With `start/judge/`, which needs Python 3, KiCad 10.0 and the installed tscircuit:

- **`referee.py --tscircuit . --finished`** builds the project and checks tscircuit's output against `design.json`:
  the same parts, pads, nets, outline and layers, the locked parts where they were, every part inside the outline and
  outside the area under the SSD, no courtyard overlap, nothing left unrouted.
- **`same_rules_drc.py --tscircuit .`** builds the project, exports it with `tsci export -f kicad_pcb`, and runs
  KiCad's DRC on the export with the same rules the KiCad boards were judged with (`judge/test_rules.json`). So the
  rule check is KiCad's on every board in `nvme/`. The export had two faults on this board, which the judge corrects
  before checking and reports in `judge.txt`: the hole offset of 2 turned pads, and the rounded corners of
  2 plated-hole pads. `boards/fable-5.2_tscircuit/export.kicad_pcb` is that corrected export, so the board
  can be opened in KiCad. It is a conversion, placed where tscircuit's export puts it; the delivered board is
  `index.circuit.tsx`.
- **`tsci check`** is tscircuit's own check, as the task asked. `tsci_check.txt` ends with a line about two chip
  overlaps (R5 on C7, R11 on C30). Those are symbols in the schematic tscircuit draws by itself, not parts on the
  board: on the board R5 and C7 are 2 mm apart and R11 and C30 are 9 mm apart.

To rerun them:

```
cp -r start scratch && cp boards/fable-5.2_tscircuit/index.circuit.tsx scratch/ && cd scratch
bun install
python3 judge/referee.py --tscircuit . --finished
python3 judge/same_rules_drc.py --tscircuit .
node_modules/.bin/tsci check
```

## Limits

- One run.
- The agent chose not to use the autorouter, so nothing here measures it.
- The task is not word for word the KiCad one (see above), and the agent had a skill written for its tool, which the
  KiCad runs did not. Time and cost beside `../RESULTS.md` compare two set-ups, not only two tools.
- tscircuit's board file does not carry every rule in `design.json`: the 0.28 mm plated-hole to track rule, the
  rules for J1's pads, the pair definitions and gaps, the layer stack, and a keep-out for parts only. The agent had
  those from `design.json` and from the judge.
- The agent's rule check ran on a conversion of its board. Where tscircuit's own output and the conversion differ,
  the judge sees the conversion. The agent's report names one such case (copper areas, which KiCad refills).
- The board has not been built. Passing the judge does not prove it works.
