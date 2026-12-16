from check import *
from shapely.geometry.polygon import orient
from shapely import get_parts

border = box(0.4, 0.4, 109.6, 27.6)
core = Polygon(
    [
        (3.55, 3.1),
        (10.74, 3.1),
        (10.74, 7.6),
        (12, 7.6),
        (12, 6.66),
        (12.59, 6.66),
        (12.59, 7.58),
        (13.43, 7.58),
        (13.43, 6.55),
        (14.39, 6.55),
        (14.39, 13.48),
        (8.73, 13.48),
        (8.73, 8.06),
        (7.31, 8.06),
        (7.31, 4.72),
        (3.55, 4.72),
    ]
)
bus = unary_union(
    [
        box(0.4, 5.47, 1.31, 25),
        box(0.4, 5.47, 6.73, 7.22),
        Polygon(
            [
                (0.4, 14.15),
                (4.29, 14.15),
                (5.58, 12.86),
                (6.69, 12.86),
                (6.69, 13.95),
                (5.33, 15.31),
                (0.4, 15.31),
            ]
        ),
        box(0.4, 24, 42.88, 27.6),
        box(5.25, 18.42, 16.7, 25.3),
        box(7.05, 13.86, 14.38, 19.0),
        box(36.6, 22.28, 42.88, 25),
    ]
)
ref = Polygon()


def add(l, n, area):
    exclude = [
        a.buffer(0.29 if m == "hole" else 0.156, quad_segs=8)
        for m, k, a in cu[l]
        if m != n
    ]
    area = (
        area.difference(unary_union(exclude)).buffer(-0.08).buffer(0.08).simplify(0.004)
    )
    for poly in get_parts(area):
        if poly.area > 1 and any(
            poly.intersects(a) for m, k, a in cu[l] if m == n and k != "track"
        ):
            planes.append((l, n, orient(poly, 1)))


add("2", G, border)
add("3", B, bus)
add("3", K, core)
add("3", G, ref)
add("3", V, border.difference(unary_union([core, bus, ref]).buffer(0.18)))


def validate():
    import collections

    # Build connected regions from actual unions, ignoring net names, and join layers only at barrels.
    islands = []
    groups = defaultdict(set)
    parent = {}

    def root(i):
        if parent[i] != i:
            parent[i] = root(parent[i])
        return parent[i]

    def join(a, b):
        parent[root(a)] = root(b)

    look = {}
    for l in "T23B":
        shapes = [(n, k, a) for n, k, a in cu[l] if n != "hole"] + [
            (n, "zone", a) for t, n, a in planes if t == l
        ]
        idx = STRtree([a for n, k, a in shapes])
        for g in get_parts(unary_union([a for n, k, a in shapes])):
            i = len(islands)
            islands.append(g)
            parent[i] = i
            nets = set()
            for j in idx.query(g, predicate="intersects"):
                n, k, a = shapes[j]
                nets.add(n)
                if k not in ["track", "via", "zone"]:
                    look[k] = i
            if len(nets) > 1:
                raise ValueError(("SHORT", l, nets, g.bounds))
        for v in vias + [dict(x=p["x"], y=p["y"]) for p in pins.values() if p["drill"]]:
            x, y = v["x"], v["y"]
            i = next(
                k
                for k in range(len(islands) - 1, -1, -1)
                if islands[k].covers(Point(x, y))
            )
            if (x, y) in look:
                join(i, look[x, y])
            look[x, y] = i
    for k, p in pins.items():
        groups[p["net"] or k].add(root(look[k]))
    for v in vias:
        groups[v["net"]].add(root(look[v["x"], v["y"]]))
    for n, ids in groups.items():
        if len(ids) > 1:
            print("OPEN", n)
            for i in ids:
                print(
                    i,
                    [k for k, p in pins.items() if root(look[k]) == i][:30],
                    [k for k in look if type(k) == tuple and root(look[k]) == i][:5],
                )
    print(
        "Copper groups",
        len(set(map(root, parent))),
        "expected",
        len(groups),
        "net splits",
        sum(len(s) - 1 for s in groups.values()),
    )
    return all(len(ids) == 1 for ids in groups.values()) and len(
        set(map(root, parent))
    ) == len(groups)


if __name__ == "__main__":
    check()
    print([(l, n, round(a.area, 1)) for l, n, a in planes])
    validate()
