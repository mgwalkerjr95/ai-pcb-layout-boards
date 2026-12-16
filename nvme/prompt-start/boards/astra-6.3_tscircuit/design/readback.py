from planes import *
from cam import dest
from gerbonara import GerberFile, ExcellonFile
from shapely import make_valid
from pathlib import Path


def artwork(name):
    items = GerberFile.open(dest / name).objects
    base = Polygon()
    stack = []
    dark = True
    for o in items:
        for p in o.to_primitives():
            if dark != p.polarity_dark:
                base = (base.union if dark else base.difference)(unary_union(stack))
                stack = []
                dark = p.polarity_dark
            if hasattr(p, "outline"):
                g = Polygon([(x, 28 - y) for x, y in p.outline])
            elif hasattr(p, "x1"):
                g = LineString([(p.x1, 28 - p.y1), (p.x2, 28 - p.y2)]).buffer(
                    p.width / 2
                )
            elif hasattr(p, "r"):
                g = Point(p.x, 28 - p.y).buffer(p.r)
            else:
                g = box(
                    p.x - p.w / 2, 28 - p.y - p.h / 2, p.x + p.w / 2, 28 - p.y + p.h / 2
                )
            stack.append(g)
    return (base.union if dark else base.difference)(unary_union(stack))


files = dict(
    zip("T23B", ["L1-Top.GTL", "L2-Ground.G2", "L3-Power.G3", "L4-Bottom.GBL"])
)
if __name__ == "__main__":
    check()
    assert validate()
    for l, name in files.items():
        read = artwork(name)
        ref = unary_union(
            [g for n, k, g in cu[l] if n != "hole"]
            + [g for t, n, g in planes if t == l]
        )
        print(
            name,
            "symmetric difference mm2",
            round(ref.symmetric_difference(read).area, 6),
        )
        assert ref.symmetric_difference(read).area < 0.001
    for name, hs in [
        ("NON_PLATED", holes),
        (
            "PLATED",
            [(v["x"], v["y"], v["h"]) for v in vias]
            + [(p["x"], p["y"], p["drill"]) for p in pins.values() if p["drill"]],
        ),
    ]:
        drill = ExcellonFile.open(dest / (name + ".drl"))

        def r(t):
            return tuple(round(v, 5) for v in t)

        assert sorted(
            r((p.x, 28 - p.y, p.tool.diameter)) for p in drill.objects
        ) == sorted(map(r, hs))
        print(name, "locations and diameters verified", len(hs))
    for s, c in [("top", "T"), ("bottom", "B")]:
        mask, paste, silk = [artwork(s + ".G" + c + k) for k in "MPO"]
        print(
            s,
            "paste outside mask",
            round(paste.difference(mask).area, 6),
            "silk on mask openings",
            round(silk.intersection(mask).area, 6),
        )
        assert silk.intersection(mask).area < 0.00001
        assert paste.difference(mask).area < 0.001
    print("profile bounds including 50 um stroke", artwork("Profile.GKO").bounds)
