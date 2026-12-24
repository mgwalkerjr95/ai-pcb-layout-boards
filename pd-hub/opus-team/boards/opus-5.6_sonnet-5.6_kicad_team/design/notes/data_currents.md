# Data-path supply currents (owner: data agent). For the power agent.

## Per part (datasheet typical -> what to design for)

| Part | Qty | Rail | Typical | Design worst case | Source |
|---|---|---|---|---|---|
| USB5744 hub | 2 | +1V2 | 688 mA each (4 SS/HS ports) | **1.0 A each** | DS00001855M p34 |
| USB5744 hub | 2 | +3V3 | 93 mA each | **150 mA each** | DS00001855M p34 |
| HD3SS3220 | 1 | +3V3, +5V (VDD5) | < 1 mA | 5 mA each rail | TI SLLSES1C p6 |
| GL3224 + SD card | 1 | +5V | 147 mA (SS active, no card) | **0.8 A** (UHS-I card power comes out of the GL3224 SD_VCC pin) | GL3224 DS rev1.04 p18 |
| INA2180 | 1 | +3V3 | < 0.5 mA | 1 mA | TI INA2180 |
| TPS2557 | 2 | +5V | 85 uA | 0.2 mA | TI SLVS931B p5 |
| USB-A port power | 2 | +5V | - | **1.5 A continuous each**; limit 1.59 / 1.785 / 1.96 A (min/typ/max, RILIM 61.9k 0.1 %) | TI SLVS931B p5 |

## Rail totals (my parts only)

| Rail | Typical max | Design worst case |
|---|---|---|
| +1V2 | 1.38 A | **2.0 A** |
| +3V3 | 0.2 A | **0.32 A** |
| +5V | 0.15 A (no USB-A load) | **3.8 A continuous** (3.0 USB-A + 0.8 card); USB-A current limit allows at most 3.92 A + 0.8 A card = **4.72 A** with both ports overloaded. +5V is 5.08 V nom, 5.22 V worst (OK for all data parts) |

USB5744 power-on rules the rails must meet (DS00001855M p32, p36):
- **+1V2 must rise before or together with +3V3** (never after). E.g. enable the 3V3 buck from the 1V2 buck's PG, or make 1V2 the faster soft-start.
- Each of +1V2 and +3V3 rise time (10-90 %) **<= 5 ms** (my reset RC holds RESET_N low for > 10 ms after 3V3, but do not rely on the 100 ms allowance).
- +1V2 range at the hub pins: 1.08-1.32 V. SS pins' abs max is 1.32 V. +3V3: 3.0-3.6 V.
- PD(max) 1.4 W per hub.
