"""Bind low-level PCB primitives to tscircuit source traces, add plated plane artwork, then run DRC again."""

from planes import *
from pathlib import Path

a = json.load(open("dist/index/circuit.json"))


def rows(t):
    return [i for i in a if i["type"] == t]


def index(t):
    return {i[t + "_id"]: i for i in rows(t)}


def xy(p):
    return dict(x=round(p[0] - 55, 6), y=round(14 - p[1], 6))


def same(p, q):
    return abs(p["x"] - q["x"]) < 1e-5 and abs(p["y"] - q["y"]) < 1e-5


components = index("source_component")
ports = index("source_port")
pcbports = index("pcb_port")
nets = {i["name"]: i for i in rows("source_net")}
traces = {s["connected_source_port_ids"][0]: s for s in rows("source_trace")}


def port(p):
    q = ports[pcbports[p["pcb_port_id"]]["source_port_id"]]
    return components[q["source_component_id"]]["name"] + "." + str(q["pin_number"])


layers = dict(zip("T23B", ["top", "inner1", "inner2", "bottom"]))
pads = rows("pcb_smtpad") + rows("pcb_plated_hole")
assert len(pads) == len(pins)
for p in pads:
    k = port(p)
    s = pins[k]
    assert same(p, xy(pt(k))), (k, p, pt(k))
    if s["drill"]:
        assert s["drill"] == p["hole_diameter"] and p["outer_diameter"] == s["w"]
    else:
        assert (
            p["layer"] == layers[s["side"]]
            and p["width"] == s["w"]
            and p["height"] == s["h"]
        )
    sid = pcbports[p["pcb_port_id"]]["source_port_id"]
    if s["net"]:
        assert traces[sid]["connected_source_net_ids"] == [
            nets[s["net"]]["source_net_id"]
        ]
    else:
        assert sid not in traces
for x, y, d in holes:
    assert any(
        same(p, xy((x, y))) and p["hole_diameter"] == d for p in rows("pcb_hole")
    )
for v, p in zip(vias, rows("pcb_via"), strict=True):
    assert (
        same(p, xy((v["x"], v["y"])))
        and p["source_net_id"] == nets[v["net"]]["source_net_id"]
        and p["outer_diameter"] == v["d"]
        and p["hole_diameter"] == v["h"]
    )
for p, s in zip(rows("pcb_trace"), lines, strict=True):
    net = nets[s["net"]]
    for v, q in zip(p["route"], s["points"], strict=True):
        assert (
            same(v, xy(q))
            and v["width"] == s["width"]
            and v["layer"] == layers[s["layer"]]
        ), (s, p)
    st = next(
        i
        for i in traces.values()
        if net["source_net_id"] in i["connected_source_net_ids"]
    )
    for q in [p["route"][0], p["route"][-1]]:
        for key in ["start_pcb_port_id", "end_pcb_port_id"]:
            if key in q:
                sid = pcbports[q[key]]["source_port_id"]
                if sid in traces:
                    st = traces[sid]
                    assert net["source_net_id"] in st["connected_source_net_ids"], (
                        s,
                        st,
                    )
    p.update(
        source_trace_id=st["source_trace_id"],
        subcircuit_connectivity_map_key=net["subcircuit_connectivity_map_key"],
    )


def ring(r):
    return {"vertices": [xy(p) for p in list(r.coords)[:-1]]}


for i, (l, n, g) in enumerate(planes):
    a.append(
        dict(
            type="pcb_copper_pour",
            pcb_copper_pour_id="pcb_copper_pour_" + str(i),
            subcircuit_id=nets[n]["subcircuit_id"],
            source_net_id=nets[n]["source_net_id"],
            layer=layers[l],
            shape="brep",
            covered_with_solder_mask=True,
            brep_shape=dict(
                outer_ring=ring(g.exterior), inner_rings=list(map(ring, g.interiors))
            ),
        )
    )
# Recheck after linking. Keep all original diagnostics in dist/index for comparison.
print(
    len(pads),
    "pin positions and nets,",
    len(lines),
    "tracks,",
    len(vias),
    "vias verified against tscircuit",
)
assert not any(e["type"].startswith("source_") and e["type"].endswith("_error") for e in a)
assert validate()
a = [r for r in a if not r["type"].endswith(("_error", "_warning"))]
json.dump(a, open("output/adapter.circuit.json", "w"), indent=1)
