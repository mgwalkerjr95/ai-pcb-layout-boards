# buck: every run

Sorted by time. Time and cost are from each run's own log. The other columns are the judge's output on the board file in this repository (`boards/<run>/judge.txt`).

| Run | Model | Tool | Time | Cost | Tracks | Vias | Pours | Referee | DRC (violations + unconnected) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| [cathode-pro_cathode](boards/cathode-pro_cathode) | Cathode Pro (Cathode's own model) | Cathode | 7.7 min | $2.39 | 85 | 29 | 5 | PASS | 0 + 0 | own agent; cost is Cathode's figure at its Pro plan price |
| [opus-5.5_sprocket](boards/opus-5.5_sprocket) | Claude Opus 5.5 | Sprocket | 25.2 min | $6.62 | 71 | 287 | 9 | PASS | 0 + 0 | own agent; cost is Sprocket's estimate |
| [gemini-4-neon_plain-kicad](boards/gemini-4-neon_plain-kicad) | Gemini 4 Neon | Plain KiCad scripting | 28.7 min | $4.98 | 101 | 143 | 11 | PASS | 0 + 0 |  |
| [opus-5.5_plain-kicad](boards/opus-5.5_plain-kicad) | Claude Opus 5.5 | Plain KiCad scripting | 28.7 min | $6.93 | 71 | 207 | 9 | PASS | 0 + 0 |  |
| [opus-5.5_kicad-mcp-server](boards/opus-5.5_kicad-mcp-server) | Claude Opus 5.5 | KiCad MCP server (mixelpixx) | 29.6 min | $7.55 | 62 | 84 | 8 | PASS | 0 + 0 |  |
| [opus-5.5_backplane](boards/opus-5.5_backplane) | Claude Opus 5.5 | Backplane | 29.9 min | $7.93 | 71 | 109 | 8 | PASS | 0 + 0 | own agent |
| [opus-5.5_tracemaker](boards/opus-5.5_tracemaker) | Claude Opus 5.5 | TraceMaker | 33.0 min | $8.41 | 132 | 159 | 11 | PASS | 0 + 0 |  |
| [opus-5.5_gpuroute](boards/opus-5.5_gpuroute) | Claude Opus 5.5 | gpuroute | 41.9 min | $9.67 | 60 | 144 | 11 | PASS | 0 + 0 |  |
| [gemini-4-carbon_plain-kicad](boards/gemini-4-carbon_plain-kicad) | Gemini 4 Carbon | Plain KiCad scripting | 54.7 min | $9.53 | 111 | 112 | 12 | PASS | 0 + 0 |  |
| [opus-5.5_freerouting](boards/opus-5.5_freerouting) | Claude Opus 5.5 | Freerouting | 59.2 min | $10.18 | 103 | 133 | 9 | PASS | 0 + 0 |  |
| [fable-5.2_plain-kicad](boards/fable-5.2_plain-kicad) | Claude Fable 5.2 | Plain KiCad scripting | 65.8 min | $21.17 | 83 | 200 | 9 | PASS | 0 + 0 |  |
