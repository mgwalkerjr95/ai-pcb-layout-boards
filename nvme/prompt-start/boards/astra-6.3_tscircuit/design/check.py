from layout import *
from shapely.geometry import Point, LineString, box, Polygon
from shapely.ops import unary_union, nearest_points
from shapely import STRtree
import sys

cu = defaultdict(list)
for p in pins.values():
    x, y = p["x"], p["y"]
    w, h = p["w"] / 2, p["h"] / 2
    for l in "T23B" if p["drill"] else p["side"]:
        cu[l].append(
            (
                p["net"] or p["key"],
                p["key"],
                Point(x, y).buffer(w)
                if p["drill"]
                else box(x - w, y - h, x + w, y + h),
            )
        )
for v in vias:
    for l in "T23B":
        cu[l].append((v["net"], "via", Point(v["x"], v["y"]).buffer(v["d"] / 2)))
for a in lines:
    cu[a["layer"]].append(
        (a["net"], "track", LineString(a["points"]).buffer(a["width"] / 2))
    )
for l in "T23B":
    for x, y, d in holes:
        cu[l].append(("hole", "NPTH", Point(x, y).buffer(d / 2)))


def check():
    count = 0
    for l, geo in cu.items():
        tree = STRtree([g for n, k, g in geo])
        for i, (n, k, g) in enumerate(geo):
            for j in tree.query(g, predicate="dwithin", distance=0.25):
                if i >= j:
                    continue
                m, q, a = geo[j]
                lim = 0.2 if "hole" in [m, n] else 0.10
                if m == n and not ("via" in [k, q] and "track" not in [k, q]):
                    continue
                if m == n:
                    lim = 0.01
                if g.distance(a) >= lim - 0.0001:
                    continue
                if l in "23B" and k == q == "via":
                    continue
                print(
                    l,
                    n,
                    k,
                    m,
                    q,
                    round(g.distance(a), 3),
                    *(
                        tuple(round(c, 3) for c in p.coords[0])
                        for p in nearest_points(g, a)
                    ),
                )
                count += 1
    print("clearance issues", count)
    assert count == 0


if __name__ == "__main__":
    check()
