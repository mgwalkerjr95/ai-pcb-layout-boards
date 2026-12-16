"""Explicit board coordinates in mm from the top left, y down. No pathfinding."""

import math, json, os
from collections import defaultdict

G, V, K, B = "GND", "V3V3", "V1V0", "VBUS"
parts = {}
pins = {}
vias = []
lines = []
holes = []
planes = []


def part(ref, value, package, x, y, side="T", rot=0):
    global now
    now = parts[ref] = dict(
        ref=ref, value=value, package=package, x=x, y=y, side=side, rot=rot, pads=[]
    )


def pad(n, net, x, y, w, h, label=None, drill=0):
    key = now["ref"] + "." + str(n)
    p = dict(
        key=key,
        pin=str(n),
        net=net,
        x=round(x, 5),
        y=round(y, 5),
        w=w,
        h=h,
        label=label or (net if net else "NC"),
        drill=drill,
        side=now["side"],
    )
    now["pads"].append(p)
    pins[key] = p


def pt(p):
    if type(p) == str:
        return (pins[p]["x"], pins[p]["y"])
    return tuple(round(z, 5) for z in p)


def line(l, n, w, *ps):
    ps = list(map(pt, ps))
    lines.append(dict(layer=l, net=n, width=w, points=ps))


def wire(p, *ps, w=0.16, l=None):
    a = pins[p]
    line(l or a["side"], a["net"], w, p, *ps)


def via(net, x, y, d=0.45, h=0.2):
    vias.append(dict(net=net, x=x, y=y, d=d, h=h))
    return (x, y)


def tap(p, x, y, w=0.2, d=0.45, h=0.2):
    wire(p, via(pins[p]["net"], x, y, d, h), w=w)


def pair(ref, val, a, b, x, y, rot=0, side="T", pkg="0402"):
    pitch, w, h = {
        "0402": (1, 0.54, 0.57),
        "0402H": (0.95, 0.5, 0.48),
        "0603": (1.55, 0.85, 0.95),
        "0805": (1.95, 1.05, 1.35),
        "1206": (2.85, 1.25, 1.8),
        "XAL5030": (3.31, 1.18, 4.7),
        "XAL4030": (2.37, 0.98, 3.4),
    }[pkg]
    part(ref, val, pkg, x, y, side, rot)
    dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][rot // 90]
    if dy:
        w, h = h, w
    for i, n in enumerate((a, b)):
        pad(i + 1, n, x + (i - 0.5) * pitch * dx, y + (i - 0.5) * pitch * dy, w, h)


# JMS583 / PDS-17001 Rev 2.1
part("U1", "JMS583", "QFN64-8x8-0.4-EP4.46", 11, 10)
labels = """VDDREG VCCK GPIO0_SO GPIO1_SCK GPIO2_SI VCCO GPIO3_CE GPIO4 GPIO5 GPIO6_SNS VCCO GPIO7 UART_TX UART_RX RESETn VBUS
DM DP AVDD33 AVDDL U_TXP1 U_TXN1 U_TXN2 U_TXP2 AVDDL U_RXP1 U_RXN1 U_RXN2 U_RXP2 AVDDL VCCK VCCO
AVDDL P_RXN1 P_RXP1 AVDDL P_TXN1 P_TXP1 REXT AVDDL P_RXN0 P_RXP0 AVDDL P_TXN0 P_TXP0 AVDDL CLKN CLKP
AVDDL XIN XOUT XAVDDH VCCK P_RSTN P_CLKREQN VCCO GPIO12 GPIO11 GPIO10 TME CC2 CC1 GND LXO EP""".split()
nets = """VBUS V1V0 MISO SCK MOSI V3V3 CSn - - DET V3V3 - - - RESETn VBUS
DM DP AVDD33 V1V0 T1P T1N T2N T2P V1V0 RX1P RX1N RX2N RX2P V1V0 V1V0 V3V3
V1V0 PER1N PER1P V1V0 PT1N PT1P REXT V1V0 PER0N PER0P V1V0 PT0N PT0P V1V0 CLKN CLKP
V1V0 XIN XOUT V3V3 V1V0 PERSTn CLKREQn V3V3 - - - GND CC2 CC1 GND LXO GND""".split()
for i in range(64):
    t = (i % 16 - 7.5) * 0.4
    k = i // 16
    dx, dy = [(-3.87, t), (t, 3.87), (3.87, -t), (-t, -3.87)][k]
    pad(
        i + 1,
        nets[i] if nets[i] != "-" else "",
        11 + dx,
        10 + dy,
        *[(0.77, 0.2), (0.2, 0.77)][k % 2],
        labels[i],
    )
pad(65, G, 11, 10, 4.46, 4.46, "EP")
# TE 1-2199230-6, datum at pegs
part("J2", "1-2199230-6", "M.2-M", 28.25, 14)
m = {
    29: "PER1N",
    31: "PER1P",
    35: "PET1N",
    37: "PET1P",
    41: "PER0N",
    43: "PER0P",
    47: "PET0N",
    49: "PET0P",
    50: "PERSTn",
    52: "CLKREQn",
    53: "CLKN",
    55: "CLKP",
}
for i in [1, 3, 9, 15, 21, 27, 33, 39, 45, 51, 57, 71, 73, 75]:
    m[i] = G
for i in [2, 4, 12, 14, 16, 18, 70, 72, 74]:
    m[i] = V
unused = {
    5: "PER3N",
    7: "PER3P",
    11: "PET3N",
    13: "PET3P",
    17: "PER2N",
    19: "PER2P",
    23: "PET2N",
    25: "PET2P",
    10: "DASn",
    38: "DEVSLP",
    54: "PEWAKEn",
    68: "SUSCLK",
    69: "PEDET",
}
for i in range(1, 76):
    if 59 <= i <= 66:
        continue
    pad(
        i,
        m.get(i, ""),
        22.975 if i % 2 else 30.525,
        23.5 - i * 0.25,
        1.55,
        0.30,
        unused.get(i),
    )
for i, y in enumerate([24.35, 3.65]):
    pad(76 + i, G, 23.575, y, 2.75, 1.2, "MP" + str(i + 1))
holes.extend([(28.25, 24, 1.1), (28.25, 4, 1.6), (106.5, 14, 2.3)])
# Amphenol hybrid 24-way, circular shield drill option
part("J1", "12401548E4#2A", "USB-C Gen2", 11, 24.02)
for i, n in enumerate(
    [G, "TX1P", "TX1N", B, "CC1", "DP", "DM", "", B, "RX2N", "RX2P", G]
):
    pad(i + 1, n, 8.25 + i * 0.5, 19, 0.3, 0.7, "A" + str(i + 1))
for i, n in enumerate(
    [G, "TX2P", "TX2N", B, "CC2", "DP", "DM", "", B, "RX1N", "RX1P", G]
):
    pad(
        i + 13,
        n,
        11 + [2.8, 2.4, 1.6, 1.2, 0.8, 0.4, -0.4, -0.8, -1.2, -1.6, -2.4, -2.8][i],
        20.31 if i in [0, 3, 5, 6, 8, 11] else 21.01,
        0.65,
        0.65,
        "B" + str(i + 1),
        0.4,
    )
for i, (dx, y) in enumerate(
    [(-4.13, 20.91), (4.13, 20.91), (-4.49, 26.86), (4.49, 26.86)]
):
    pad(i + 25, G, 11 + dx, y, 1.35, 1.35, "SH" + str(i + 1), 1.1)
holes.extend([(7.4, 19.66, 0.65), (14.6, 19.66, 0.95)])
# PCIe fanout. Differential sections neck at IC. Matched 45-degree corners.
for j, (u, s, xc) in enumerate(
    [(34, 29, 18.8), (37, 35, 19.15), (41, 41, 19.4), (44, 47, 19.78), (47, 53, 20.25)]
):
    for k in [0, 1]:
        a = "U1." + str(u + k)
        b = "J2." + str(s + 2 * k)
        y = pt(a)[1]
        z = pt(b)[1]
        t = xc + 0.32 + (0.16 if j % 2 == 0 else 0.065) * k
        w = 0.265 if j != 4 else 0.22
        if j in [1, 3]:
            c = "C" + str((5 if j == 1 else 7) + k)
            pair(
                c,
                "220nF",
                pins[a]["net"],
                pins[b]["net"],
                20.95,
                z + (0.07 if k == 0 else -0.07),
                pkg="0402H",
            )
            wire(c + ".2", (21.79, pt(c + ".2")[1]), (21.86, z), b, w=w)
            b = c + ".1"
            z = pt(b)[1]
        else:
            wire(b, (21.8, z), (21.75, z + (0.05 if k == 0 else -0.05)), w=w)
            z += 0.05 if k == 0 else -0.05
            b = (21.75, z)
        wire(a, (t - (z - y), y), (t, z), b, w=w)
# QFN taps and heat spreading. Keep drills outside the solderable EP.
for n in [2, 6, 11, 20, 25, 30, 32, 33, 36, 40, 43, 46, 49, 52, 53, 56, 60, 63]:
    p = "U1." + str(n)
    x, y = pt(p)
    if n in [53, 52]:
        x += 0.1 if n == 52 else -0.1
    if n == 63:
        x += 0.17
    if n == 33:
        y -= 0.16
    if n == 32:
        tap(p, 14.62, 14.5, 0.16)
        continue
    if n < 17:
        x = 8.12
    elif n < 33:
        y = 12.9
    elif n < 49:
        x = 13.88
    else:
        y = 7.1
    tap(p, x, y, 0.18, 0.4)
wire("U1.31", (13.6, 13.28), (13.2, 12.9), w=0.18)
for x, y in [
    (8.2, 8.35),
    (8.2, 10.2),
    (8.2, 11.65),
    (13.79, 8.4),
    (13.79, 9.65),
    (13.65, 11.29),
    (10, 12.8),
    (11.95, 12.8),
    (11.72, 7.18),
]:
    line("T", G, 0.32, via(G, x, y), (min(13, max(9, x)), min(12, max(8, y))))
# reference resistance, tucked in under the package at pad 39
tap("U1.39", 13.9, 10.82, 0.17, 0.4)
pair("R1", "12k", "REXT", G, 15.25, 10.6, 0, "B")
wire("R1.1", (13.9, 10.82))
wire("R1.2", (15.75, 11.15), (15.54, 11.36), (13.65, 11.29))
# USB1/2 Tx coupling, Gen2 return pairs
for i, (u, j, x) in enumerate(
    [(21, 2, 8.68), (22, 3, 9.35), (23, 15, 12.5), (24, 14, 13.18)]
):
    c = "C" + str(i + 1)
    a = "U1." + str(u)
    b = "J1." + str(j)
    pair(
        c,
        "100nF",
        pins[a]["net"],
        pins[b]["net"],
        x,
        16.62 if i < 2 else 18,
        90,
        "T" if i < 2 else "B",
        "0402H",
    )
    if i < 2:
        y = 14.68 + 0.18 * i
        wire(a, (pt(a)[0], y), (x, y + pt(a)[0] - x), c + ".1", w=0.25)
        wire(c + ".2", (x, 18.13), (pt(b)[0], 18.13 + abs(pt(b)[0] - x)), b, w=0.25)
    else:
        vx = 10.45 + 0.56 * (i - 2)
        tap(a, vx, 14.73, 0.2)
        y = 15.10 - 0.05 * (i - 2)
        wire(c + ".1", (x, y + x - vx), (vx, y), (vx, 14.73), w=0.25)
        wire(
            c + ".2",
            (x, 19.1),
            (12.79 + 0.42 * (i - 2), 19.38 if i == 2 else 19.31),
            (12.79 + 0.42 * (i - 2), 19.73),
            w=0.26,
        )
        wire(
            b,
            (pt(b)[0], 20.69),
            (12.79 + 0.42 * (i - 2), 20.50),
            (12.79 + 0.42 * (i - 2), 19.73),
            l="B",
            w=0.207,
        )
for i in [0, 1]:
    p = "U1." + str(26 + i)
    x = 11.6 + i * 0.4
    vx = 9.94 + 0.555 * i
    y = 15.21 + 0.18 * i
    wire(p, (x, y), (vx, y + x - vx), via(pins[p]["net"], vx, 17.4), w=0.25)
    b = "J1." + str(23 - i)
    x2 = 8.79 + 0.42 * i
    wire(b, (pt(b)[0], 20.69), (x2, 20.50), (x2, 19.73), l="B", w=0.207)
    line(
        "B",
        pins[b]["net"],
        0.26,
        (x2, 19.73),
        (x2, 19.18 + i * 0.19),
        (vx, 19.18 + i * 0.19 - (vx - x2)),
        (vx, 17.4),
    )
    p = "U1." + str(28 + i)
    x = 12.4 + 0.4 * i
    z = 12.8 + 0.4 * i
    wire(
        p,
        (x, 16.03 - 0.18 * i),
        (z, 16.03 - 0.18 * i + z - x),
        (z, 18),
        (12.75 + 0.5 * i, 18.05),
        "J1." + str(10 + i),
        w=0.25,
    )
for i in [0, 1]:
    a = "U1." + str(17 + i)
    x = 7.85 + 0.62 * i
    z = 11.29 - 0.58 * i
    tap(a, x, 14.94, 0.18)
    # DM / DP through the gap between the two SS launches
    y = 15.94 - 0.32 * i
    if i == 0:
        wire("J1.7", via("DM", 11.27, 18.05))
    z = 11.44 if i else 10.94
    line(
        "B",
        pins[a]["net"],
        0.21,
        (x, 14.94),
        (x, y),
        (9.97 + 0.14 * i, y),
        (z, y + z - 9.97 - 0.14 * i),
        (z, 17.56),
        (11.27, 18.05) if not i else (11.72, 17.84),
    )
wire("J1.6", (10.75, 19.46), (11.4, 20.11), "J1.18")
wire("J1.19", (10.6, 19.72), (11.27, 19.05), (11.27, 18.05), l="B")
wire("J1.18", (11.4, 19.72), (11.72, 19.4), (11.72, 17.84), l="B")
for a, b in [(1, 24), (12, 13), (4, 21), (9, 16)]:
    wire("J1." + str(a), "J1." + str(b), w=0.28)
# Socket grounds and 3V3 feed
for n in [1, 3, 9, 15, 21, 27, 33, 39, 45, 51, 57, 71, 73, 75]:
    p = "J2." + str(n)
    tap(p, 24.25 if n not in [3, 73] else 24.75, pt(p)[1])
for n in (76, 77):
    tap("J2." + str(n), 25.55, pt("J2." + str(n))[1], 0.48, 0.65, 0.3)
for n in (2, 4, 12, 14, 16, 18, 70, 72, 74):
    p = "J2." + str(n)
    tap(p, 31.9 if n % 4 else 32.45, pt(p)[1], 0.29, 0.55, 0.25)
# SOIC-8 SPI NOR. SI and SO named from the flash perspective
part("U3", "W25X40CLSSIG", "SOIC-8", 3, 9, "T", 270)
for i, n in enumerate(["CSn", "MISO", V, G, "MOSI", "SCK", V, V]):
    pad(
        i + 1,
        n,
        3 + ((i if i < 4 else 7 - i) - 1.5) * 1.27,
        11.7 if i < 4 else 6.3,
        0.6,
        1.5,
        ["CSn", "SO", "WPn", G, "SI", "SCK", "HOLDn", "VCC"][i],
    )
wire("U3.7", "U3.8", w=0.28)
tap("U3.8", 1.99, 7.78)
tap("U3.3", 3.635, 13.05)
tap("U3.4", 4.43, 12.94)
wire("U3.1", (1.095, 10.4), (2.095, 9.4), "U1.7")
wire("U3.2", (2.365, 10.52), via("MISO", 2.72, 10.165))
tap("U1.3", 6.03, 7.8, 0.15, 0.4)
line(
    "B",
    "MISO",
    0.15,
    (2.72, 10.165),
    (4.325, 8.56),
    (4.325, 7.61),
    (4.75, 7.185),
    (5.57, 7.185),
    (5.99, 7.605),
    (6.03, 7.8),
)
wire("U3.6", (3.635, 7.5), (4.335, 8.2), "U1.4")
wire("U3.5", (4.905, 7.48), via("MOSI", 5.15, 7.725))
tap("U1.5", 6.04, 8.67, 0.16, 0.4)
line("B", "MOSI", 0.15, (5.15, 7.725), (6.04, 8.615), (6.04, 8.67))
pair("C9", "100nF", V, G, 1.595, 4.67)
wire("C9.1", "U3.8")
tap("C9.2", 2.095, 3.99)
# 1 V switcher
pair("L2", "4.7uH", "LXO", K, 6.45, 2.45, 180, "T", "XAL4030")
wire("U1.64", (8, 5.05), (7.635, 4.685), "L2.1", w=0.25)
wire("U1.63", (8.4, 6.57), (8.57, 7.1))
pair("C10", "10uF", K, G, 3.21, 2.8, 270, "T", "0805")
wire("L2.2", (5.265, 3.775), "C10.1", w=0.72)
tap("C10.1", 4.245, 3.775, 0.49, 0.55, 0.25)
tap("C10.2", 2.12, 1.825, 0.49, 0.55, 0.25)
tap("U1.1", 6.05, 7, 0.22)
pair("C11", "1uF", B, G, 6.38, 5.48, 270, "T")
wire("C11.1", (6.40, 6.53), (6.05, 7), w=0.26)
tap("C11.2", 6.23, 4.28)
# reset, 5 V detection and local LDO bypass
pair("R2", "10k", B, "DET", 3.15, 14.65)
pair("R3", "15k", "DET", G, 4.97, 14.65)
wire("R2.2", "R3.1")
tap("R2.1", 2.04, 14.65)
tap("R3.2", 6.12, 14.65)
tap("U1.10", 6.13, 10.6, 0.16, 0.40)
tap("R3.1", 4.58, 15.39)
line(
    "B",
    "DET",
    0.16,
    (6.13, 10.6),
    (6.59, 11.06),
    (6.59, 13.47),
    (5.05, 15.01),
    (4.78, 15.01),
    (4.58, 15.39),
)
part("U4", "TPS3839K33DBZR", "SOT-23", 2.52, 18)
for i, (x, y, n) in enumerate([(1.47, 17.05, G), (1.47, 18.95, "PORn"), (3.57, 18, V)]):
    pad(i + 1, n, x, y, 1.17, 0.62, ["GND", "RESETn", "VDD"][i])
tap("U4.1", 0.61, 17.05)
pair("C12", "100nF", V, G, 4.94, 17.5, 270)
wire("C12.1", "U4.3")
tap("C12.2", 4.94, 16.36)
tap("U4.3", 2.55, 17.32)
pair("R4", "10k", "PORn", "RESETn", 3.14, 19.65)
wire("U4.2", (2.08, 18.95), (2.58, 19.65), "R4.1")
pair("C13", "1uF", "RESETn", G, 4.95, 19.65)
wire("R4.2", "C13.1")
tap("C13.2", 5.45, 18.99)
wire("U1.15", (5.82, 12.6), via("RESETn", 5.63, 12.51))
tap("C13.1", 4.45, 20.35)
line(
    "B",
    "RESETn",
    0.16,
    (5.63, 12.51),
    (5.46, 12.78),
    (5.57, 13.87),
    (3.96, 15.32),
    (4, 19.24),
    (4.45, 20.35),
)
tap("U1.16", 6.08, 13.38, 0.24)
pair("C14", "4.7uF", "AVDD33", G, 7.05, 16.5, 90, "T", "0603")
wire("U1.19", (8.8, 14.53), via("AVDD33", 8.99, 14.58), w=0.16)
tap("C14.1", 6.11, 15.73)
tap("C14.2", 6.11, 17.27)
line(
    "B",
    "AVDD33",
    0.18,
    (8.99, 14.58),
    (9.05, 14.34),
    (8.7, 13.99),
    (7.55, 13.99),
    (6.11, 15.43),
    (6.11, 15.73),
)
# CC sense and independent Rd
for i in [0, 1]:
    n = "CC" + str(i + 1)
    r = "R" + str(5 + i)
    pair(r, "5.1k", n, G, 3.55, 22.4 + i * 1.35, 180)
    tap(r + ".2", 2.32, 22.4 + i * 1.35)
    x = 8.8 + 0.4 * i
    tap("U1." + str(62 - i), x + 0.05 * i, 4.72 + 0.47 * i, 0.16, 0.4)
    a = 3.83 + i * 0.92
    b = 22.4 + i * 1.35
    wire(r + ".1", via(n, a + 0.04, b - 0.69))
    line(
        "B",
        n,
        0.14,
        (a + 0.04, b - 0.69),
        (3.02 + i * 0.37, b - 1.63 - i * 3.1),
        (3.02 + i * 0.37, 15.25 + i * 0.12),
        (4.87 + i * 0.33, 13.70 + i * 0.14),
        (4.87 + i * 0.33, 10.29 + i * 0.09),
        (6.91 + i * 0.39, 8.37),
        (6.91 + i * 0.39, 6.34),
        (8.46 - i * 0.10, 4.72 + i * 0.47),
        (8.64 + i * 0.14, 4.72 + i * 0.47),
        (x + 0.05 * i, 4.72 + 0.47 * i),
    )
wire("J1.5", via("CC1", 10.22, 19.73, 0.4))
line(
    "2",
    "CC1",
    0.14,
    (10.22, 19.73),
    (9.99, 19.50),
    (8.56, 19.50),
    (8.07, 19.01),
    (7.12, 19.01),
    (6.17, 19.96),
    (6.17, 20.05),
    via("CC1", 5.39, 20.83),
)
wire("R5.1", (5.39, 22.4), (5.39, 20.83))
wire("R6.1", (10.18, 23.75), (11.8, 22.13), "J1.17")
# Clock and sidebands
part("Y1", "25MHz", "3225", 14.1, 3.25)
for i, (x, y, n) in enumerate(
    [(12.95, 4.15, "XIN"), (15.25, 4.15, G), (15.25, 2.35, "XOUT"), (12.95, 2.35, G)]
):
    pad(i + 1, n, x, y, 1.3, 1.1)
wire("U1.50", (13.6, 5.17), (12.95, 4.52), "Y1.1")
wire(
    "U1.51",
    (13.2, 5.42),
    (12.54, 5.42),
    (11.96, 4.84),
    (12.05, 1.57),
    (12.73, 0.89),
    (14.89, 0.89),
    (15.25, 1.25),
    "Y1.3",
)
pair("C15", "15pF", "XIN", G, 16.92, 5.55, 90)
pair("C16", "15pF", "XOUT", G, 16.72, 2.85, 90)
wire("Y1.1", (13.45, 4.65), (13.69, 4.89), (16.76, 4.89), "C15.1")
wire("Y1.3", "C16.1")
tap("C15.2", 17.55, 6.05)
tap("C16.2", 17.38, 3.35)
tap("Y1.2", 16.12, 3.40)
tap("Y1.4", 13.96, 2.35)
for i in [0, 1]:
    p = "U1." + str(54 + i)
    q = "J2." + str(50 + 2 * i)
    x = pt(p)[0] - 0.41 - 0.23 * i
    y = pt(q)[1]
    wire(
        p,
        (pt(p)[0], 5.63 + i * 0.07),
        via(pins[p]["net"], x, 4.98 - 0.2 * i, 0.4),
        w=0.15,
    )
    tap(q, 29.18 - 0.46 * i, y, 0.16, 0.4)
    line(
        "B",
        pins[p]["net"],
        0.16,
        (x, 4.98 - 0.2 * i),
        (x + 0.59, 4.66 - 0.47 * i),
        (21.4 + 0.6 * i, 4.66 - 0.47 * i),
        (27.74 + 0.57 * i, y),
        (29.18 - 0.46 * i, y),
    )
    r = "R" + str(7 + i)
    pair(
        r,
        "10k",
        V,
        pins[p]["net"],
        33.9,
        y + (0.7 if not i else -0.7),
        90 if i else 270,
    )
    wire(q, r + ".2")
    tap(r + ".1", 34.56, pt(r + ".1")[1])
# Mirrored DDC, bottom layer. GND / SW / VIN face the input ceramic.
part("U2", "TPS563201DDCR", "SOT-23-6", 38.0, 21, "B")
for i, n in enumerate([G, "SW", B, "FB", B, "BST"]):
    pad(
        i + 1,
        n,
        39.12 if i < 3 else 36.88,
        21 + (i - 1 if i < 3 else 4 - i) * 0.95,
        1.14,
        0.60,
        ["GND", "SW", "VIN", "VFB", "EN", "VBST"][i],
    )
pair("C17", "100nF", "BST", "SW", 38.46, 17.88, 0, "B", "0603")
wire("U2.6", (36.88, 19.32), (37.52, 17.88), "C17.1", w=0.24)
pair("C18", "10uF", B, G, 40.73, 21, 270, "B", "0805")
pair("L1", "2.2uH", "SW", V, 44.69, 21, 0, "B", "XAL5030")
wire("U2.2", "L1.1", w=0.59)
line("B", "SW", 1.4, (42.17, 21), pt("L1.1"))
wire("C17.2", (41.15, 17.88), (42.15, 18.88), (42.15, 21), w=0.38)
for u, c in [(1, 2), (3, 1)]:
    wire("U2." + str(u), "C18." + str(c), w=0.58)
line("B", B, 0.53, (39.0, 22.1), (41.49, 22.1))
for x in [39.0, 39.83, 40.66, 41.49]:
    line("B", B, 0.49, (x, 22.1), via(B, x, 23.05, 0.57, 0.27))
for x in [38.18, 39.08, 40.0, 40.83]:
    line("B", G, 0.48, (x, 20.05), via(G, x, 19.13, 0.55, 0.25))
line("B", G, 0.5, (38.18, 20.05), (40.83, 20.05))
wire("U2.5", (37.88, 21), (37.88, 21.64), (38.19, 21.95), "U2.3", w=0.17)
pair("R9", "33.2k", V, "FB", 35.18, 22.55, 270, "B")
pair("R10", "10k", "FB", G, 35.18, 20.64, 270, "B")
wire("U2.4", (36.04, 21.95), (35.94, 22.05), "R9.2")
wire("R9.2", "R10.1")
tap("R10.2", 34.47, 20.14)
# Kelvin sense taken at Cout, not SW
for i in [0, 1]:
    r = "C" + str(19 + i)
    pair(r, "22uF", V, G, 48.96 + 2.3 * i, 21, 270, "B", "1206")
    for dx in [-0.47, 0.47]:
        x = 48.96 + 2.3 * i + dx
        line("B", G, 0.54, (x, 19.575), via(G, x, 18.36, 0.6, 0.3))
        line("B", V, 0.56, (x, 22.425), via(V, x, 23.64, 0.6, 0.3))
line("B", V, 1.57, (46.345, 22.425), (51.26, 22.425))
wire(
    "R9.1", (35.18, 24), (35.93, 24.75), (47.36, 24.75), (48.96, 23.15), "C19.1", w=0.19
)
# Socket bulk and HF ceramics on reverse
for i, y in enumerate([5.8, 21]):
    r = "C" + str(21 + i)
    pair(r, "4.7uF", V, G, 33.91 if not i else 28.03, y, 90, "B", "0603")
    x = parts[r]["x"]
    tap(r + ".1", x + 0.9, y - 0.775, 0.32, 0.5, 0.25)
    tap(r + ".2", x + 0.9, y + 0.775, 0.32, 0.5, 0.25)
# Bottom-side local bypass at supply and EP stitch vias
for i, (n, x, y, rot, pp, gp) in enumerate(
    [
        (K, 9.22, 8.23, 90, (8.12, 7.4), (8.2, 8.35)),
        (K, 12.45, 8.36, 90, (12.3, 7.1), (13.79, 8.4)),
        (K, 12.55, 9.99, 270, (13.88, 10.2), (13.79, 9.65)),
        (K, 12.55, 11.63, 270, (13.88, 11.8), (13.65, 11.29)),
        (K, 11.36, 11.44, 0, (11.2, 12.9), (11.95, 12.8)),
        (K, 9.5, 12.15, 0, (9.2, 12.9), (10, 12.8)),
        (V, 9.27, 9.89, 90, (8.12, 9), (8.2, 10.2)),
        (V, 9.27, 11.08, 0, (8.12, 11), (8.2, 11.65)),
        (V, 10.78, 8.11, 0, (11.2, 7.1), (11.72, 7.18)),
        (V, 15.44, 7.46, 0, (12.9, 7.1), (17.55, 6.05)),
        (V, 15.71, 14.48, 0, (14.62, 14.5), (16.19, 15.27)),
        (K, 15.54, 12.9, 0, (13.88, 12.84), (15.75, 13.69)),
    ]
):
    r = "C" + str(23 + i)
    pair(r, "100nF", n, G, x, y, rot, "B")
    if i == 9:
        wire(r + ".1", (14.94, 6.54), (13.46, 6.54), pp, w=0.17)
    elif i == 7:
        wire(r + ".1", pp, w=0.17)
    else:
        wire(r + ".1", pp, w=0.19)
    if i >= 10:
        via(G, *gp)
    if i == 7:
        wire(r + ".2", (9.77, 11.55), (9.67, 11.65), gp, w=0.16)
    else:
        wire(r + ".2", gp, w=0.19)
line("B", V, 0.26, (3.635, 13.05), (2.61, 14.075), (2.61, 17.26), (2.55, 17.32))
pair("C35", "100nF", B, G, 15.13, 16.9, 0, "B")
tap("C35.1", 14.15, 16.34)
tap("C35.2", 16.26, 16.9)
pair("C36", "100nF", B, G, 6.16, 18.24, 0, "B")
tap("C36.1", 6.1, 18.95)
wire("C36.2", (6.11, 17.27))
# Return stitching next to SS transition and connector
for x, y in [
    (11.96, 17.27),
    (13.94, 17.4),
    (8, 17.95),
    (17, 18.24),
    (7, 24.5),
    (14, 23.5),
]:
    via(G, x, y, 0.4)
if __name__ == "__main__":
    json.dump(
        dict(parts=list(parts.values()), vias=vias, lines=lines, holes=holes),
        open("design/board.json", "w"),
        indent=1,
    )
