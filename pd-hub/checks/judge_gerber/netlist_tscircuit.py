#!/usr/bin/env python3
"""Intended netlist of a tscircuit board -> the checker's common netlist format.

Reads a Circuit JSON file. Pads are pcb_smtpad / pcb_plated_hole; each has a
pcb_port -> source_port. Nets are built by joining source ports and source
nets through every source_trace (union-find). Nothing is taken from the routed
copper (pcb_trace, pcb_via, pcb_copper_pour are not read for connectivity).

Coordinates: Circuit JSON is board-centred, Y up. The Gerbers of this board use
the lower-left board corner as origin, Y up, so x' = x - (cx - w/2),
y' = y - (cy - h/2) with cx, cy, w, h from pcb_board.

usage: netlist_tscircuit.py adapter.circuit.json out.json [--centred]

--centred: the Gerbers keep Circuit JSON's own origin (the board centre), as tscircuit's own Gerber export
(`tsci export -f gerbers`) writes them, so nothing is shifted.
"""
import json
import sys
from collections import defaultdict, Counter

LAYER = {"top": "L1", "inner1": "L2", "inner2": "L3", "bottom": "L4"}


def main(src, dst, centred=False):
    data = json.load(open(src))
    by = defaultdict(list)
    for e in data:
        by[e["type"]].append(e)
    board = by["pcb_board"][0]
    ox = board["center"]["x"] - board["width"] / 2
    oy = board["center"]["y"] - board["height"] / 2
    if centred:
        ox = oy = 0.0

    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for t in by["source_trace"]:
        ids = list(t.get("connected_source_port_ids", [])) + list(t.get("connected_source_net_ids", []))
        for i in ids[1:]:
            union(ids[0], i)
    netname = {n["source_net_id"]: n["name"] for n in by["source_net"]}
    rootname = defaultdict(list)
    for nid, name in netname.items():
        rootname[find(nid)].append(name)

    sport = {p["source_port_id"]: p for p in by["source_port"]}
    scomp = {c["source_component_id"]: c for c in by["source_component"]}
    pport = {p["pcb_port_id"]: p for p in by["pcb_port"]}

    def pad_identity(e):
        pp = pport.get(e.get("pcb_port_id"))
        sp = sport.get(pp["source_port_id"]) if pp else None
        if not sp:
            return "?", e.get("pcb_smtpad_id") or e.get("pcb_plated_hole_id"), None
        ref = scomp.get(sp.get("source_component_id"), {}).get("name", "?")
        pin = str(sp.get("pin_number", sp.get("name")))
        sid = sp["source_port_id"]
        net = None
        if sid in parent:
            names = sorted(rootname.get(find(sid), []))
            net = "+".join(names) if names else "port-net:" + find(sid)
        return ref, pin, net

    pads = []
    for e in by["pcb_smtpad"]:
        ref, pin, net = pad_identity(e)
        if "x" not in e:
            raise SystemExit("pcb_smtpad without x/y (shape %s) is not handled" % e.get("shape"))
        pads.append(dict(ref=ref, pin=pin, net=net, kind="smd", layers=[LAYER[e["layer"]]],
                         x=round(e["x"] - ox, 6), y=round(e["y"] - oy, 6), drill=None,
                         size=[e.get("width"), e.get("height")]))
    for e in by["pcb_plated_hole"]:
        ref, pin, net = pad_identity(e)
        pads.append(dict(ref=ref, pin=pin, net=net, kind="pth", layers=["L1", "L4"],
                         x=round(e["x"] - ox, 6), y=round(e["y"] - oy, 6),
                         drill=e.get("hole_diameter"), size=[e.get("outer_diameter")] * 2))
    for e in by["pcb_hole"]:
        pads.append(dict(ref="hole", pin=e["pcb_hole_id"], net=None, kind="npth", layers=[],
                         x=round(e["x"] - ox, 6), y=round(e["y"] - oy, 6),
                         drill=e.get("hole_diameter"), size=None))

    comps = []
    for c in by["pcb_component"]:
        sc = scomp.get(c.get("source_component_id"))
        if sc:
            comps.append(dict(ref=sc["name"], side="top" if c["layer"] == "top" else "bottom"))
    out = dict(
        format="judge-netlist-1",
        source=src,
        coordinate_note=("circuit json x,y unchanged: the Gerbers use the same origin (board centre), Y up" if centred else
                         "circuit json x,y shifted by (%g, %g) to the Gerber origin (lower-left corner), Y up" % (-ox, -oy)),
        pads=pads,
        components=comps,
        design_counts=dict(vias=len(by["pcb_via"]), via_sizes=dict(Counter(
            "%g/%g" % (v["hole_diameter"], v["outer_diameter"]) for v in by["pcb_via"]))),
        net_ties=[],
        design_vias=[dict(x=round(v["x"] - ox, 6), y=round(v["y"] - oy, 6), drill=v["hole_diameter"],
                          net=netname.get(v.get("source_net_id"))) for v in by["pcb_via"]],
        design_vias_note="used only by seed_faults.py to pick which hole to remove; the checker never reads it",
    )
    json.dump(out, open(dst, "w"), indent=1)
    nets = Counter(p["net"] for p in pads if p["net"])
    print("pads %d (smd %d, pth %d, npth %d), nets %d, pads without net %d, components %d" % (
        len(pads), sum(p["kind"] == "smd" for p in pads), sum(p["kind"] == "pth" for p in pads),
        sum(p["kind"] == "npth" for p in pads), len(nets),
        sum(1 for p in pads if not p["net"] and p["kind"] != "npth"), len(comps)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--centred" in sys.argv[3:])
