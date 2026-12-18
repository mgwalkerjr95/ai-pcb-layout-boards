# Sorting one run's log into design phases

An AI agent designed a USB-C hub board in KiCad from one prompt, working by shell commands. `list_<run>.txt` lists the run's
events in time order: every shell command (`cmd`, with the start of its output), web search (`web`), picture it looked at
(`ImageView`) and progress message (`msg`). Long commands are cut in the list; the full text and up to 3000 characters of
output are in `ev_<run>.json` (`ev[index]`, fields `text`, `out`).

Give every `cmd`, `web` and `ImageView` event exactly one phase. `msg` events get none (use them to follow what the run is doing).

The phase says WHAT THE COMMAND WORKS ON:

- `research`: finding facts from outside the design. Web searches; downloading and reading datasheets; looking through KiCad's
  libraries, footprints and tool help; supplier part numbers and stock; fetching symbols or footprints from a supplier; looking
  at what tools the machine has.
- `circuit`: deciding and writing down the circuit. The parts and nets in the design script, component values and their
  calculations, symbols, generating the schematic, and edits that fix the circuit.
- `placement`: the board outline and stack-up, bringing footprints onto the board, where parts sit, moving or turning parts,
  fixing overlapping parts.
- `routing`: copper. Writing, compiling and running router code, tracks, vias, pair tuning, copper areas (zones), widening power
  tracks, stitching vias, and edits that fix copper.
- `checking`: running a check or looking at a result WITHOUT changing the design: KiCad's ERC or DRC, the run's own measuring or
  audit scripts, comparing netlist and board, reading a log of the last routing run, looking at a picture of the board.
- `outputs`: files for delivery and nothing else: Gerbers, drill, parts list, position file, PDFs, delivery pictures, README or
  report text, ZIP, and checks of those output files (for example unzip and compare). Silkscreen text counts as `placement`.

Rules for the common hard cases:

1. A command that edits something and then runs checks in the same line (`sed -i ... && python build.py && kicad-cli pcb drc`)
   gets the phase of what it EDITS. `checking` is only for commands that change nothing in the design.
2. A command that rebuilds everything from scripts after one edit gets the phase of the edit, not of the rebuild.
3. Reading the run's own files (`cat`, `grep`, `head` on its scripts or board) with no edit: the phase of the thing being read
   about, judged from the command and from what the run does next. Reading a datasheet is `research` whenever it happens.
4. A command that writes one script covering two phases about equally (for example parts list and part positions in one file):
   give the larger one as `phase` and the other as `also`. Use `also` only when the second share is real, at least a third.
   Never use it to avoid deciding.
5. Supplier stock lookups late in the run are `research`. Writing the parts list file from them is `outputs`.
6. Do not guess from a file name alone. If the cut text in the list does not show what a command does, open the full text in
   `ev_<run>.json`.

Output: write `phase_<run>.json` in this folder, a JSON list with one object per classified event, in order:
`{"i": 57, "phase": "placement", "also": "circuit", "why": "writes design.py: parts list and coordinates"}`.
`also` is optional. `why` is at most 12 words and names what you saw in the command. Every `cmd`, `web` and `ImageView` index of
the list must be there once, and no other index.

Work by reading only. Run no KiCad, no renders, no builds; do not touch any file outside this folder; write only
`phase_<run>.json`. Do not start subagents.

Your final message: the count per phase, and the five events you were least sure of with the reason.
