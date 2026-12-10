# iox32: every run

Sorted by time. Time and cost are from each run's own log. The other columns are the judge's output on the board file in this repository (`boards/<run>/judge.txt`).

| Run | Model | Tool | Time | Cost | Track length | Tracks | Vias | Pours | Referee | DRC (violations + unconnected) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| [cathode-pro_cathode](boards/cathode-pro_cathode) | Cathode Pro (Cathode's own model) | Cathode | 11.7 min | $3.75 | 954.4 mm | 449 | 35 | 2 | PASS | 0 + 0 | own agent; cost is Cathode's figure at its Pro plan price |
| [opus-5.5_backplane](boards/opus-5.5_backplane) | Claude Opus 5.5 | Backplane | 74.7 min | $17.16 | 625.0 mm | 259 | 57 | 3 | PASS | 0 + 0 | own agent |
| [opus-5.5_tracemaker](boards/opus-5.5_tracemaker) | Claude Opus 5.5 | TraceMaker | 82.1 min | $12.49 | 843.9 mm | 504 | 75 | 2 | PASS | 0 + 0 |  |
| [gemini-4-neon_plain-kicad](boards/gemini-4-neon_plain-kicad) | Gemini 4 Neon | Plain KiCad scripting | 96.3 min | $18.69 | 816.8 mm | 461 | 40 | 2 | PASS | 0 + 0 |  |
| [opus-5.5_plain-kicad](boards/opus-5.5_plain-kicad) | Claude Opus 5.5 | Plain KiCad scripting | 123.5 min | $13.26 | 606.8 mm | 277 | 73 | 2 | PASS | 0 + 0 |  |
| [fable-5.2_plain-kicad](boards/fable-5.2_plain-kicad) | Claude Fable 5.2 | Plain KiCad scripting | 128.8 min | $40.49 | 524.3 mm | 254 | 58 | 2 | PASS | 0 + 0 |  |
| [gemini-4-carbon_plain-kicad](boards/gemini-4-carbon_plain-kicad) | Gemini 4 Carbon | Plain KiCad scripting | 151.0 min | $27.35 | 772.5 mm | 668 | 32 | 4 | PASS | 0 + 0 |  |
| [opus-5.5_freerouting](boards/opus-5.5_freerouting) | Claude Opus 5.5 | Freerouting | 229.2 min | $10.48 | 813.0 mm | 561 | 51 | 3 | PASS | 0 + 0 |  |
| [opus-5.5_kicad-mcp-server](boards/opus-5.5_kicad-mcp-server) | Claude Opus 5.5 | KiCad MCP server (mixelpixx) | 236.9 min | $18.15 | 669.5 mm | 927 | 76 | 2 | PASS | 0 + 0 |  |
| [opus-5.5_sprocket](boards/opus-5.5_sprocket) | Claude Opus 5.5 | Sprocket | 313.0 min | $14.09 | 645.7 mm | 365 | 63 | 2 | PASS | 0 + 0 | own agent; cost is Sprocket's estimate |
