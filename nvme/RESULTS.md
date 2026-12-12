# nvme: every run

Sorted by time. Time and cost are from each run's own log. The other columns are the judge's output on the board file in this repository (`boards/<run>/judge.txt`).

| Run | Model | Tool | Time | Cost | Tracks | Vias | Pours | Referee | DRC (violations + unconnected) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| [astra-6.3_plain-kicad](boards/astra-6.3_plain-kicad) | Astra 6.3 (gpt-6.3-astra) | Plain KiCad scripting | 34.7 min | $13.80 | 605 | 215 | 26 | PASS | 0 + 0 | run in the Codex CLI |
| [fable-5.2_plain-kicad](boards/fable-5.2_plain-kicad) | Claude Fable 5.2 | Plain KiCad scripting | 113.5 min | $40.94 | 682 | 213 | 10 | PASS | 0 + 0 |  |

Both runs were on flat plans; the costs are the tokens used at API list prices (Fable's is Claude Code's own figure, Astra's is its token counts at OpenAI's list prices).

## A fault in the kit

The KiCad project in `start/` has net classes for the USB 2.0 pair (USB2), the USB SuperSpeed pairs (USB_SS), the PCIe pairs and clock (PCIe) and the power rails (Power), but its net-class patterns are written without the leading slash the board's signal nets have: `USB_D_P` against the net `/USB_D_P`. So the USB2, USB_SS and PCIe classes apply to no net, and of the five Power patterns only the three rails without a slash (`VBUS`, `+3V3`, `+1V0`) match; `/LXO` and `/SW` stay in Default. Every fast pair is therefore in the Default class. The fault was the same for both runs, and the judge does not depend on it: every class has the same 0.1 mm clearance as Default, and with the patterns corrected in a copy of the judge's rules both boards still come out 0 violations and 0 unconnected. The kit is left as the agents got it. Claude Fable 5.2 found it and says so in its report; it set its pair widths and gaps by hand.
