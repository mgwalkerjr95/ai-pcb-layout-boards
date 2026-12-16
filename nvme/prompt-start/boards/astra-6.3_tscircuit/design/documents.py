from readback import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from collections import defaultdict
import csv
from cam import out

W, H = 1190, 842
navy = "#142C42"
teal = "#007B7A"
blue = "#15568F"
gray = "#566C7B"
soft = "#D3E1E6"
gold = "#A34C15"
light = "#F0F6F8"
white = "#FFFFFF"


def txt(x, y, s, size=10, c=navy, align="left", font="Helvetica"):
    cv.setFillColor(HexColor(c))
    cv.setFont(font, size)
    {"left": cv.drawString, "right": cv.drawRightString, "mid": cv.drawCentredString}[
        align
    ](x, H - y, str(s))


def bold(x, y, s, size=10, c=navy, align="left"):
    txt(x, y, s, size, c, align, "Helvetica-Bold")


def rect(x, y, w, h, c, outline=None):
    cv.setFillColor(HexColor(c))
    cv.setLineWidth(0.85)
    cv.setStrokeColor(HexColor(outline or c))
    cv.rect(x, H - y - h, w, h, fill=1, stroke=bool(outline))


def path(*pts, c=teal, w=1.05):
    cv.setStrokeColor(HexColor(c))
    cv.setLineWidth(w)
    p = cv.beginPath()
    p.moveTo(pts[0][0], H - pts[0][1])
    for x, y in pts[1:]:
        p.lineTo(x, H - y)
    cv.drawPath(p)


def dot(x, y, r=1.8, c=teal):
    cv.setFillColor(HexColor(c))
    cv.circle(x, H - y, r, fill=1, stroke=0)


def header(title, sub, no, kind="SCHEMATIC"):
    rect(0, 0, W, H, white)
    rect(0, 0, W, 7, teal)
    bold(32, 35, "NVMe    /    2280      +      USB-C", 11, teal)
    bold(32, 68, title, 23)
    txt(1158, 37, kind + "     /     " + no, 11, gray, "right", "Helvetica-Bold")
    txt(1158, 65, sub, 11, gray, "right")
    path((32, 790), (1158, 790), c=soft)
    bold(32, 815, "A1     /     ENGINEERING PROTOTYPE", 10, gold)
    txt(
        595,
        815,
        "JMS583     +     TPS563201      |      110 × 28 mm      |      JLC04161H-7628",
        10,
        gray,
        "mid",
    )
    txt(
        1158,
        815,
        "Design review     /     Hardware validation pending",
        10,
        gray,
        "right",
    )


def panel(x, y, w, h, t):
    rect(x, y, w, h, white, soft)
    rect(x, y, w, 28, navy)
    bold(x + 12, y + 18, t, 10.8, white)


def net(x, y, n, al="left", sz=9.2):
    if n:
        txt(
            x,
            y,
            n,
            sz,
            teal if n == G else (gold if n in (K, V, B, "AVDD33") else blue),
            al,
            "Courier-Bold",
        )
    else:
        txt(x, y, "×", 11, gray, al)


def symbol(ref, x, y, w, dy=17.7):
    pads = parts[ref]["pads"]
    if ref == "J2":
        sides = [[p for p in pads if int(p["pin"]) % 2 == k] for k in [1, 0]]
    elif ref == "J1":
        sides = [pads, []]
    else:
        sides = [pads[: (len(pads) + 1) // 2], pads[(len(pads) + 1) // 2 :][::-1]]
    h = max(map(len, sides)) * dy + 10
    rect(x, y, w, h, light, navy)
    for i, side in enumerate(sides):
        sign = i * 2 - 1
        xx = x + w * i
        for j, p in enumerate(side):
            yy = y + dy * (j + 0.5) + 5
            path((xx, yy), (xx + sign * 25, yy), c=teal if p["net"] else gray, w=0.85)
            txt(xx + sign * 12, yy - 2, p["pin"], 7.7, gray, "mid")
            val = p["label"]
            if ref == "J1":
                val += "   " + (p["net"] or ("SBU1" if j == 7 else "SBU2"))
            if ref == "J2" and val == "V3V3":
                val = "3.3V"
            if ref == "J2" and val.startswith(("PER0", "PER1")):
                val = "RX" + val[3:]
            if ref == "J2" and val.startswith(("PET0", "PET1")):
                val = "TX" + val[3:]
            txt(
                xx - sign * 6,
                yy + 3,
                val,
                8.8 if ref != "J1" else 10,
                navy,
                "right" if i else "left",
            )
            net(xx + sign * 29, yy + 3, p["net"], "left" if i else "right")


def passive(r, x, y, rev=False, span=62):
    a, b = parts[r]["pads"]
    l, h = (b, a) if rev else (a, b)
    net(x - span - 5, y + 3, l["net"], "right", 9.7)
    net(x + span + 5, y + 3, h["net"], sz=9.7)
    path((x - span, y), (x - 14, y))
    path((x + 14, y), (x + span, y))
    if r.startswith("C"):
        path((x - 14, y), (x - 3, y))
        path((x + 14, y), (x + 3, y))
        for i in [-3, 3]:
            path((x + i, y - 7), (x + i, y + 7), c=navy, w=1.7)
    elif r.startswith("R"):
        rect(x - 14, y - 4.5, 28, 9, white, navy)
    else:
        for k in range(4):
            x1 = x - 14 + k * 7
            path(
                *[
                    (
                        x1 + 3.5 * (1 - math.cos(t * math.pi / 10)),
                        y - 5 * math.sin(t * math.pi / 10),
                    )
                    for t in range(11)
                ],
                c=navy,
            )
    bold(x, y - 12, r + "   " + parts[r]["value"], 9.6, navy, "mid")


def schematic():
    global cv
    cv = Canvas(str(out / "Schematic.pdf"), pagesize=(W, H))
    cv.setTitle("NVMe 2280 | Schematic A1")
    header(
        "Bridge and connectors",
        "Matching net labels join across all sheets.  × marks an intentionally open pin.",
        "01   /   03",
    )
    panel(32, 93, 258, 676, "J1     /     USB-C     ·     12401548E4#2A")
    panel(303, 93, 421, 676, "U1     /     JMS583     ·     QFN64 + exposed ground")
    panel(737, 93, 421, 676, "J2     /     TE 1-2199230-6     ·     M-key")
    symbol("J1", 148, 137, 115, 19)
    symbol("U1", 414, 137, 199, 17.8)
    symbol("J2", 858, 137, 176, 16.9)
    txt(45, 711, "A and B identify receptacle contacts.", 10, gray)
    txt(45, 730, "SH1 to SH4 bond the shell to ground.", 10, gray)
    txt(45, 749, "Both orientations use the internal mux.", 10, gray)
    txt(316, 752, "65 = exposed pad.  GPIO6 senses VBUS through R2 and R3.", 10, gray)
    txt(749, 752, "RX and TX refer to the host. 76 and 77 are solder tabs.", 10, gray)
    cv.showPage()
    header(
        "Data paths, clock and startup",
        "Series capacitors couple the USB and PCIe transmit pairs.",
        "02   /   03",
    )
    panel(32, 91, 555, 262, "01     /     SuperSpeed and PCIe coupling")
    for i, s in enumerate(["USB    ·    100 nF", "PCIe    ·    220 nF"]):
        bold(169 + 275 * i, 145, s, 11, teal, "mid")
        for j in range(4):
            passive("C" + str(1 + 4 * i + j), 169 + 275 * i, 186 + 47 * j)
    panel(602, 91, 556, 262, "02     /     Type-C detection, bias and sideband pulls")
    for j, rs in enumerate([["R5", "R6", "R1"], ["R7", "R8", "R2", "R3"]]):
        for k, r in enumerate(rs):
            passive(r, 741 + 275 * j, 162 + k * 52)
    txt(618, 318, "Independent 5.1 k pull-downs.", 10, gray)
    txt(618, 336, "DET is 3.00 V at 5.00 V input.", 10, gray)
    for j, (title, ref) in enumerate(
        [
            ("SPI NOR    /    W25X40CLSSIG", "U3"),
            ("Reset    /    TPS3839K33DBZR", "U4"),
            ("Reference    /    25 MHz", "Y1"),
        ]
    ):
        x = 32 + 380 * j
        panel(x, 370, 366, 400, ref + "     /     " + title)
        symbol(ref, x + 105, 423, 156, 24)
        for k, r in enumerate([["C9"], ["C12", "R4", "C13"], ["C15", "C16"]][j]):
            passive(r, x + 183, 579 + k * 46)
        for k, t in enumerate(
            [
                [
                    "4 Mbit boot store. Program the approved",
                    "JMicron image before assembly or bring-up.",
                ],
                [
                    "PORn holds reset low during startup.",
                    "R4 and C13 add a nominal 10 ms time constant.",
                ],
                [
                    "10 pF crystal load assumes 2.5 pF of stray",
                    "capacitance. Trim both capacitors on hardware.",
                ],
            ][j]
        ):
            txt(x + 19, 728 + k * 17, t, 10, gray)
    cv.showPage()
    header(
        "Power distribution",
        "V3V3 provides 3 A total. V1V0 comes from the bridge converter.",
        "03   /   03",
    )
    panel(
        32,
        90,
        1126,
        281,
        "01     /     U2     TPS563201DDCR     ·     580 kHz nominal     ·     pin 5 tied to VIN",
    )
    symbol("U2", 149, 166, 132, 34)
    for j, rs in enumerate(
        [["C18", "C35", "C36"], ["C17", "L1", "C19"], ["C20", "R9", "R10"]]
    ):
        for k, r in enumerate(rs):
            passive(r, 475 + j * 255, 175 + 57 * k)
    txt(48, 319, "SW feeds L1. C17 is the bootstrap capacitor.", 10, gray)
    txt(
        48,
        341,
        "VFB = 0.768 V nominal in continuous conduction. R9 and R10 set 3.318 V. C19 and C20 provide 44 µF nominal before DC bias.",
        11,
        navy,
    )
    panel(
        32,
        390,
        555,
        378,
        "02     /     U1     ·     core converter, analog LDO and bypass",
    )
    panel(602, 390, 556, 378, "03     /     I/O, oscillator and socket bypass")
    for j, rs in enumerate(
        [
            ["C11", "L2", "C10", "C14", "C23", "C24"],
            ["C25", "C26", "C27", "C28", "C34"],
            ["C29", "C30", "C31", "C32", "C33"],
            ["C21", "C22"],
        ]
    ):
        for k, r in enumerate(rs):
            passive(r, [170, 445, 741, 1012][j], 461 + 44 * k)
    txt(48, 730, "LXO is U1 pin 64. Pin 19 feeds only C14.", 10, gray)
    txt(48, 748, "C23 to C28 and C34 bypass the 1.0 V domain.", 10, gray)
    txt(618, 730, "C21 and C22 are near the socket supply contacts.", 10, gray)
    txt(618, 748, "See sheet 2 for the SPI and supervisor bypass capacitors.", 10, gray)
    cv.showPage()
    cv.save()


if __name__ == "__main__":
    schematic()


def board_pdf():
    global cv
    cv = Canvas(str(out / "Board.pdf"), pagesize=(W, H))
    cv.setTitle("NVMe 2280 | A1 copper and placement")
    draws = {l: artwork(f) for l, f in files.items()}
    silver = "#FFE2A3"
    substrate = "#122B3C"
    copper = "#DE9961"
    solder = "#62C4BC"
    mask = {l: artwork(f) for l, f in [("T", "top.GTM"), ("B", "bottom.GBM")]}
    legends = {l: artwork(f) for l, f in [("T", "top.GTO"), ("B", "bottom.GBO")]}
    drills = unary_union(
        [Point(v["x"], v["y"]).buffer(v["h"] / 2) for v in vias]
        + [
            Point(p["x"], p["y"]).buffer(p["drill"] / 2)
            for p in pins.values()
            if p["drill"]
        ]
        + [Point(x, y).buffer(d / 2) for x, y, d in holes]
    )

    def draw(l, X, Y, S, width=110, component=False):
        def u(x):
            return X + S * x

        def v(y):
            return Y + S * y

        rect(X, Y, S * width, S * 28, substrate)

        def fill(g, c):
            cv.setFillColor(HexColor(c))
            for poly in get_parts(g.intersection(box(0, 0, width, 28))):
                if poly.geom_type != "Polygon":
                    continue
                p = cv.beginPath()
                for loop in [poly.exterior, *poly.interiors]:
                    for j, (x, y) in enumerate(loop.coords):
                        (p.lineTo if j else p.moveTo)(u(x), H - v(y))
                    p.close()
                cv.drawPath(p, stroke=0, fill=1, fillMode=0)

        if l in mask:
            fill(
                draws[l], ("#426771" if component else (copper if l == "T" else solder))
            )
            fill(draws[l].intersection(mask[l]), silver)
            if not component:
                fill(legends[l], white)
        else:
            fill(draws[l], "#62949B")
            for t, n, g in planes:
                if t == l:
                    fill(g, {B: "#CF7953", V: "#D8B466", K: "#91BD86", G: "#63ADAA"}[n])
        fill(drills, "#051421")
        if component:
            for r, b in parts.items():
                if b["side"] != l:
                    continue
                x, y = b["x"], b["y"]
                ww, hh = {
                    "U1": (8, 8),
                    "U2": (1.65, 2.95),
                    "U3": (4.95, 3.9),
                    "U4": (1.35, 2.95),
                    "J1": (9.3, 8.1),
                    "J2": (6.5, 21.9),
                    "Y1": (3.2, 2.5),
                    "L1": (5.48, 5.28),
                    "L2": (4.3, 4.3),
                }.get(
                    r,
                    {
                        "0402": (1, 0.5),
                        "0402H": (1, 0.5),
                        "0603": (1.6, 0.8),
                        "0805": (2, 1.25),
                        "1206": (3.2, 1.6),
                    }.get(b["package"], (0, 0)),
                )
                if r == "J2":
                    x = 26.8
                if r == "J1":
                    y = 23.77
                if b["rot"] in [90, 270]:
                    ww, hh = hh, ww
                rect(
                    u(x - ww / 2),
                    v(y - hh / 2),
                    ww * S,
                    hh * S,
                    "#223D54" if r[0] in "UJY" else "#405267",
                    soft,
                )
                fs = min(14, S * min(max(ww, hh) / (0.64 * len(r)), min(ww, hh) * 0.68))
                cv.saveState()
                cv.translate(u(x), H - v(y))
                cv.rotate(90 if hh > ww else 0)
                cv.setFont("Helvetica-Bold", fs)
                cv.setFillColor(HexColor(white))
                cv.drawCentredString(0, -0.34 * fs, r)
                cv.restoreState()
                if r[0] in "UY":
                    a = pt(r + ".1")
                    dot(
                        u(x + math.copysign(ww * 0.37, a[0] - x)),
                        v(y + math.copysign(hh * 0.37, a[1] - y)),
                        min(3, S * 0.12),
                        silver,
                    )

    header(
        "Board overview",
        "Views through the top of the board    /    dimensions in mm",
        "01   /   05",
        "LAYOUT",
    )
    for i, l in enumerate("TB"):
        y = 131 + i * 337
        bold(
            34,
            y - 15,
            [
                "L1    /    Components and PCIe",
                "L4    /    Buck converter and USB crossover",
            ][i],
            12,
        )
        txt(
            1155,
            y - 15,
            [
                "110.00 × 28.00     /     USB-C at the lower edge",
                "Bottom artwork shown unmirrored",
            ][i],
            10,
            gray,
            "right",
        )
        draw(l, 34, y, 10.2)
    txt(
        35,
        774,
        "J2 peg line at 28.25     /     2280 screw centre at 106.50, 14.00     /     2.30 unplated clearance hole     /     1.6 mm nominal board",
        10,
        gray,
    )
    cv.showPage()
    for i, l in enumerate("TB"):
        header(
            ["Bridge and socket placement", "Power and bypass placement"][i],
            "Looking through L1     /     Dots identify pin 1 on ICs and the crystal.",
            f"0{i + 2}   /   05",
            "ASSEMBLY",
        )
        S = 23 if l == "T" else 20.45
        draw(l, 32, 101, S, 1126 / S, True)
        if l == "T":
            txt(
                36,
                770,
                "The M.2 card extends to the right. Keep the top surface clear past J2 except for the indicated low-profile pull-ups and mounting hardware.",
                10,
                gray,
            )
        else:
            bold(33, 713, "Bottom layer     /     board coordinates", 12)
            txt(
                33,
                740,
                "Mirror this view for direct underside inspection. Locate U2 pin 1 at upper right in this view. The inductor L1 and output bank C19 / C20 sit to its right.",
                11,
                gray,
            )
        cv.showPage()
    header(
        "Outer copper detail",
        "L1 in amber     /     L4 in teal     /     gold marks exposed lands",
        "04   /   05",
        "LAYOUT",
    )
    for i, l in enumerate("TB"):
        for j, (start, span) in enumerate([(0, 33), (33, 21)]):
            # clip a common-scale window on the full physical layer
            X = 32 + 685 * j
            Y = 97 + 340 * i
            S = 11.24
            if not j:
                X = 32
            if j:
                X = 920
            cv.saveState()
            p = cv.beginPath()
            p.rect(X, H - Y - 28 * S, span * S, 28 * S)
            cv.clipPath(p, stroke=0)
            draw(l, X - start * S, Y, S)
            cv.restoreState()
            bold(
                X,
                Y + 330,
                ("L1" if i == 0 else "L4")
                + (
                    "   /   Bridge   ·   0 to 33 mm"
                    if j == 0
                    else "   /   Power   ·   33 to 54 mm"
                ),
                10,
            )
            if not j:
                # PCIe and USB launch enlargement
                X = 418
                W2 = 485
                cv.saveState()
                p = cv.beginPath()
                p.rect(X, H - Y - 28 * S, W2, 28 * S)
                cv.clipPath(p, stroke=0)
                draw(l, X - 3.4 * 29, Y - 11.4 * 29, 29)
                cv.restoreState()
                bold(X, Y + 330, "USB launch detail", 10)
    cv.showPage()
    header(
        "Reference and supply planes",
        "Expanded view of the first 54 mm     /     Remaining area continues as GND and V3V3",
        "05   /   05",
        "LAYOUT",
    )
    for i, l in enumerate("23"):
        Y = 98 + 337 * i
        draw(l, 32, Y, 11.12, 54)
        x = 650
        bold(x, Y + 24, ["L2    /    Ground", "L3    /    Supply distribution"][i], 15)
        if i == 0:
            for j, s in enumerate(
                [
                    "L1 carries PCIe and most USB traffic over this plane.",
                    "The short CC1 escape is confined to the connector area.",
                    "Circular voids isolate non-ground plated holes.",
                ]
            ):
                txt(x, Y + 61 + j * 24, s, 11, gray)
        else:
            for j, (color, label) in enumerate(
                [
                    ("#D8B466", "V3V3     /     SSD, bridge I/O, flash and reset"),
                    ("#91BD86", "V1V0     /     JMS583 core and analog power"),
                    ("#CF7953", "VBUS     /     USB input and L4 pair reference"),
                ]
            ):
                rect(x, Y + 51 + 31 * j, 15, 15, color)
                txt(x + 26, Y + 63 + 31 * j, label, 11)
            txt(
                x,
                Y + 174,
                "C35 and C36 couple the VBUS reference to ground near J1.",
                11,
                gray,
            )
        cv.saveState()
        p = cv.beginPath()
        p.rect(x, H - Y - 302, 489, 103)
        cv.clipPath(p, stroke=0)
        draw(l, x - 4 * 26, Y + 199 - 10 * 26, 26)
        cv.restoreState()
        txt(x, Y + 318, "Detail through U1 and the PCIe escape", 10, gray)
    cv.showPage()
    cv.save()


if __name__ == "__main__":
    board_pdf()
