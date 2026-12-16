"""Deterministic RS-274X and Excellon writer for the linked Circuit JSON."""

from pathlib import Path
import json, zipfile, math
from collections import defaultdict

out = Path("output")
a = json.load(open(out / "adapter.circuit.json"))


def get(t):
    return [i for i in a if i["type"] == t]


dest = out / "Gerbers"


def pos(p):
    return (55 + p["x"], 14 - p["y"])


def coord(x, y):
    return "X%dY%d" % (round(x * 1e6), round((28 - y) * 1e6))


class Layer:
    def __init__(self, name):
        self.name = name
        self.body = []
        self.aps = {}

    def tool(self, w, h=None):
        key = "C,%.6f" % w if h is None else "R,%.6fX%.6f" % (w, h)
        self.body.append("D%d*" % self.aps.setdefault(key, len(self.aps) + 10))

    def flash(self, p, w, h=None):
        self.tool(w, h)
        self.body.append(coord(*p) + "D03*")

    def draw(self, points, w=0.15):
        self.tool(w)
        for j, p in enumerate(points):
            self.body.append(coord(*p) + ("D01*" if j else "D02*"))

    def zone(self, z):
        self.tool(0.1)
        self.body.append("G36*")
        for j, p in enumerate(z + [z[0]]):
            self.body.append(coord(*p) + ("D01*" if j else "D02*"))
        self.body.append("G37*")

    def save(self):
        header = (
            ["G04 NVM / A - " + self.name + "*", "%FSLAX46Y46*%", "%MOMM*%", "%LPD*%"]
            + ["%%ADD%d%s*%%" % (v, k) for k, v in self.aps.items()]
            + ["G01*"]
        )
        (dest / self.name).write_text("\n".join(header + self.body + ["M02*", ""]))


def exc(name, holes):
    groups = defaultdict(list)
    for x, y, d in holes:
        groups[d].append("X%.5fY%.5f" % (x, 28 - y))
    pre = ["M48", ";TYPE=" + name, "METRIC,TZ", "G90"]
    body = ["%", "G05"]
    for i, (d, hs) in enumerate(sorted(groups.items()), 1):
        pre.append("T%02dC%.4f" % (i, d))
        body += ["T%02d" % i] + hs
    (dest / (name + ".drl")).write_text("\n".join(pre + body + ["M30", ""]))


def silk(side, f):
    # Compact single-stroke lettering
    chars = {
        "0": "01258 87630",
        "1": "147 13",
        "2": "012543678",
        "3": "01258 876 45",
        "4": "0345 258",
        "5": "210345876",
        "6": "2103678543",
        "7": "01247",
        "8": "012587630 345",
        "9": "5430125876",
        "A": "6301258 345",
        "B": "03678543012 25",
        "C": "2103678",
        "D": "03675210",
        "E": "2103678 34",
        "G": "210367854",
        "I": "012 147 678",
        "J": "0125876",
        "K": "036 2348",
        "L": "03678",
        "M": "6304258",
        "N": "6304852",
        "P": "63012543",
        "R": "63012543 48",
        "S": "210345876",
        "T": "012 147",
        "U": "0367852",
        "V": "03752",
        "X": "048 246",
        "/": "246",
        "-": "345",
        ".": "77",
    }

    def label(txt, x, y, h=1):
        for i, c in enumerate(txt):
            for seq in chars.get(c, "").split():
                pts = []
                for q in map(int, seq):
                    xx = x + (
                        (i - len(txt) / 2 + 0.5) * 0.93 + (q % 3 - 1) * 0.30
                    ) * h * (1 if side == "top" else -1)
                    pts.append((xx, y + (q // 3 - 1) * h / 2))
                if seq == "77":
                    f.flash(pts[0], 0.17)
                else:
                    f.draw(pts, 0.15 if h < 1.3 else 0.2)

    if side == "top":
        label("NVME   /   2280", 74, 13, 1.7)
        label("PCIE X2    USB 10G", 74, 16.1, 1)
        label("A1", 99.5, 14, 1)
        label("5V 3A", 11, 25, 0.9)
        f.draw([(35, 3), (106, 3)])
        f.draw([(35, 25), (106, 25)])
        for p in [
            (6.28, 6.54),
            (0.62, 12.94),
            (0.6, 16.46),
            (21.71, 23.25),
            (12.05, 4.95),
        ]:
            f.flash(p, 0.32)
        label("J2", 20.7, 25.55, 0.85)
        label("U1", 19.1, 6.44, 0.9)
        label("U3", 3.14, 9.22, 0.85)
    else:
        label("JMS583   /   NVME", 73, 12.6, 1.65)
        label("5V 3A    USB C    REV A", 73, 15.9, 1.05)
        label("3.3V", 45.2, 16.6, 0.94)
        label("U2", 37, 23.75, 0.8)
        f.flash((38.5, 19.41), 0.31)
    for i in range(3):
        f.draw([(59 - i * 1.2, 12.35), (60 - i * 1.2, 14), (59 - i * 1.2, 15.65)], 0.3)


def export():
    assert "No shorts" in Path("debug/shorts").read_text()
    assert not any(
        i["type"].endswith("_error") for i in json.load(open("debug/linked-drc.json"))
    )
    dest.mkdir(exist_ok=True)
    for s, name in zip(
        ["top", "inner1", "inner2", "bottom"],
        ["L1-Top.GTL", "L2-Ground.G2", "L3-Power.G3", "L4-Bottom.GBL"],
    ):
        f = Layer(name)
        zones = [p["brep_shape"] for p in get("pcb_copper_pour") if p["layer"] == s]
        for z in zones:
            f.zone(list(map(pos, z["outer_ring"]["vertices"])))
            if z["inner_rings"]:
                f.body.append("%LPC*%")
                for r in z["inner_rings"]:
                    f.zone(list(map(pos, r["vertices"])))
                f.body.append("%LPD*%")
        for p in get("pcb_smtpad"):
            if p["layer"] == s:
                f.flash(pos(p), p["width"], p["height"])
        for t in get("pcb_trace"):
            r = t["route"]
            if r[0]["layer"] == s:
                f.draw(list(map(pos, r)), r[0]["width"])
        for p in get("pcb_via") + get("pcb_plated_hole"):
            f.flash(pos(p), p["outer_diameter"])
        f.save()
    for s, c in [("top", "T"), ("bottom", "B")]:
        mask, paste, legend = [Layer(s + ".G" + c + k) for k in "MPO"]
        for p in get("pcb_smtpad"):
            if p["layer"] != s:
                continue
            w, h = p["width"], p["height"]
            x, y = pos(p)
            mask.flash((x, y), w + 0.06, h + 0.06)
            if w > 4 and h > 4:
                for i in [-1, 0, 1]:
                    for j in [-1, 0, 1]:
                        paste.flash((x + i * 1.39, y + j * 1.39), 1.1, 1.1)
            else:
                paste.flash((x, y), w * 0.96, h * 0.96)
        for p in get("pcb_plated_hole"):
            mask.flash(pos(p), p["outer_diameter"] + 0.06)
        silk(s, legend)
        for f in [mask, paste, legend]:
            f.save()
    f = Layer("Profile.GKO")
    f.draw([(0, 0), (110, 0), (110, 28), (0, 28), (0, 0)], 0.05)
    f.save()
    exc(
        "PLATED",
        [
            (*pos(p), p["hole_diameter"])
            for p in get("pcb_via") + get("pcb_plated_hole")
        ],
    )
    exc("NON_PLATED", [(*pos(p), p["hole_diameter"]) for p in get("pcb_hole")])
    with zipfile.ZipFile(out / "Gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(dest.iterdir()):
            z.write(f, f.name)


if __name__ == "__main__":
    export()
