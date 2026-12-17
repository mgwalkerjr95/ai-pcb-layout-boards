# judge_gerber

One checker for the three boards of this test. It reads what a fabricator gets (Gerber copper, mask, paste and profile
layers, Excellon drills) and the pad-to-net list from each design's own file. Neither tool's rule checker is used.
Results: `../gerber_check.md`, `../gerber_check_tscircuit.json`, `../gerber_check_kicad.json`,
`../gerber_check_tscircuit_autorouter.json`. `gerber_check.md`, the seeded faults and the second reader cover the first
two boards only.

## Files

| File | What it does |
|---|---|
| `gerber.py` | Gerber (RS-274X) and Excellon reader, to shapely polygons. Stops with an error on anything it does not implement. Ignores Gerber X2 net attributes. |
| `judge.py` | The checker: connectivity, geometry against the limits, plain facts. Same code path for every board. |
| `limits_jlcpcb.json` | JLCPCB limits for 4-layer boards with the page's wording, URL and date read (2026-12-16). |
| `manifest_A_tscircuit.json`, `manifest_B_kicad.json`, `manifest_C_tscircuit_autorouter.json` | Which file is which layer for each board, and what needed handling. |
| `netlist_tscircuit.py`, `netlist_kicad.py` | Turn each design file into the common netlist (`netlists/*.json`): pad, layer, position, net. |
| `seed_faults.py` | Seeds five known faults into scratch copies and checks that each is reported. |
| `crosscheck_gerbonara.py` | Renders each copper layer with a second parser (gerbonara) and compares. |
| `hand_checks.json` | Hand re-derivation of every failure found on the unaltered files. |
| `make_report.py` | Runs the checker on boards A and B and writes their three result files. |

## How it decides

1. Each copper layer is drawn in file order: dark objects add copper, clear objects remove it. Each separate
   polygon is one copper island. Pours whose holes are cut in with slits are repaired with `make_valid`.
2. A plated hole (or plated slot) joins every island it touches, on all four layers.
3. Each pad of the intended netlist is looked up at its position on its layer. A net in more than one piece of
   copper is an open. One piece of copper with pads of two nets is a short. Pads with no net count as one-pad nets.
4. The same run is repeated with all copper narrower than the minimum track width removed, to catch nets that
   hang on a sliver.
5. Geometry is measured on the drawn copper and the holes. A plated hole with a through-hole pad of the netlist at
   its position is a component hole; any other plated hole is a via. Pass/fail tolerance is 0.001 mm.

## Run

All commands are single-process and take a few seconds each.

```sh
cd nvme/prompt-start/checks/judge_gerber
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# intended netlists (KiCad's own Python, on a scratch copy of the board file)
.venv/bin/python netlist_tscircuit.py ../../boards/astra-6.3_tscircuit/output/adapter.circuit.json netlists/A_tscircuit.json
cp ../../boards/astra-6.3_kicad/Kestrel.kicad_pcb "$SCRATCH/kicad_copy/"
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
    netlist_kicad.py "$SCRATCH/kicad_copy/Kestrel.kicad_pcb" netlists/B_kicad.json

# one board
.venv/bin/python judge.py manifest_A_tscircuit.json --out "$SCRATCH/A.json"

# the autorouted board (its Gerbers have their origin at the board centre)
.venv/bin/python netlist_tscircuit.py ../../boards/astra-6.3_tscircuit_autorouter/release/board.circuit.json netlists/C_tscircuit_autorouter.json --centred
.venv/bin/python judge.py manifest_C_tscircuit_autorouter.json --out "$SCRATCH/C.json"

# seeded faults, second reader, then the result files
.venv/bin/python seed_faults.py manifest_A_tscircuit.json "$SCRATCH/faults" "$SCRATCH/faults_A.json"
.venv/bin/python seed_faults.py manifest_B_kicad.json "$SCRATCH/faults" "$SCRATCH/faults_B.json"
.venv/bin/python crosscheck_gerbonara.py manifest_A_tscircuit.json manifest_B_kicad.json
.venv/bin/python make_report.py "$SCRATCH"
```

`judge.py --root DIR` reads the fabrication files from another folder (used for the altered copies).
The manifests hold paths relative to this folder, so run the commands from here.

## Not covered

See the last section of `../gerber_check.md`.
