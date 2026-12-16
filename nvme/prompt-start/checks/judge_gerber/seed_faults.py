#!/usr/bin/env python3
"""Prove the checker can fail: seed known faults into copies of the fabrication
files and check that each is reported.

  seed_faults.py MANIFEST.json SCRATCH_DIR OUT.json

The originals are never touched: each fault gets its own copy of the folder
under SCRATCH_DIR. Each fault is chosen by a fixed rule written below, applied
once, with no retry, so the choice does not depend on what the checker finds.

  a  cut one track       the longest straight narrow (< 0.3 mm) track segment on L1 gets a
                         gap in its middle that leaves 0.20 mm between the copper ends
  b  bridge two nets     a 0.1 mm-class track is added between the two closest SMD pads on
                         L1 that the netlist puts on different multi-pad nets
  c  spacing             one pad flash on L1 is moved towards its nearest different-net pad
                         until 0.05 mm is left (pairs starting 0.12 to 0.40 mm apart, nearest first)
  d  remove plated hole  the single via of the alphabetically first net that has exactly
                         one via in the design file is deleted from the plated drill file
  e  plane short         on L2, the isolated copper island nearest the board centre is joined
                         to the largest island (the plane) with a short track
"""
import json
import math
import os
import shutil
import sys
from collections import Counter

from shapely.geometry import Point
from shapely.ops import nearest_points

import judge
from gerber import GerberFile, polys_of


def fmt(v):
    return "%d" % round(v * 1e6)


def xy(x, y, d):
    return "X%sY%sD0%d*" % (fmt(x), fmt(y), d)


def read_lines(p):
    return open(p).read().split("\n")


def write_lines(p, lines):
    open(p, "w").write("\n".join(lines))


def smallest_round_ap(gf, at_least=0.1):
    aps = [a for a in gf.apertures.values() if a.is_circle and a.diameter >= at_least - 1e-9]
    return min(aps, key=lambda a: a.diameter)


def append_track(path, gf, p, q):
    ap = smallest_round_ap(gf)
    lines = read_lines(path)
    end = max(i for i, l in enumerate(lines) if l.strip().startswith("M02"))
    add = ["%LPD*%", "G01*", "D%d*" % ap.code, xy(p[0], p[1], 2), xy(q[0], q[1], 1)]
    lines[end:end] = add
    write_lines(path, lines)
    return ap, add


def near(where, target, tol=0.5):
    return where is not None and math.hypot(where[0] - target[0], where[1] - target[1]) <= tol


def summarize(res):
    v = res["verdict"]
    return {"opens": v["opens"], "shorts": v["shorts"], "geometry_failures": v["geometry_failures"]}


def main(manifest_path, scratch, out_path):
    manifest = json.load(open(manifest_path))
    limits_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "limits_jlcpcb.json")
    limits = json.load(open(limits_path))["values"]
    src = manifest["root"]
    tag = manifest["name"].split()[0]
    net = json.load(open(manifest["netlist"]))
    base = judge.run(manifest_path, limits_path)
    base_sum = summarize(base)
    f1 = manifest["copper"]["L1"]
    f2 = manifest["copper"]["L2"]
    g1 = GerberFile(os.path.join(src, f1))
    assert any("4.6" in n or "X46" in n for n in g1.notes), "seeding assumes 4.6 coordinates"
    results = []

    def copy(name):
        dst = os.path.join(scratch, "%s_%s" % (tag, name))
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        return dst

    def finish(name, what, expect, dst, test):
        res = judge.run(manifest_path, limits_path, root=dst)
        caught, evidence = test(res)
        after = summarize(res)
        results.append({"fault": name, "what_was_changed": what, "must_report": expect, "caught": bool(caught),
                        "evidence": evidence, "unaltered_result": base_sum, "altered_result": after,
                        "altered_copy": dst})
        print("%s %-16s %s  %s" % (tag, name, "CAUGHT" if caught else "MISSED", json.dumps(evidence)[:300]))

    # ---- a: cut one track
    draws = [o for o in g1.objects if o.kind == "draw" and o.dark and o.ap.is_circle and o.width < 0.3
             and o.center is not None and len(o.center.coords) == 2]
    o = max(draws, key=lambda d: d.center.length)
    (x0, y0), (x1, y1) = o.p0, o.p1
    ln = o.center.length
    half = (0.20 + o.width) / 2
    ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dst = copy("a_cut_track")
    p = os.path.join(dst, f1)
    lines = read_lines(p)
    old = lines[o.line - 1]
    new = [xy(mx - ux * half, my - uy * half, 1), xy(mx + ux * half, my + uy * half, 2), xy(x1, y1, 1)]
    lines[o.line - 1:o.line] = new
    write_lines(p, lines)

    def test_a(res):
        hits = []
        for op in res["connectivity"]["opens"]:
            for d in op["detail"]:
                g = d.get("nearest_same_layer_gap")
                if g and near(g["file_xy"], (mx, my)):
                    hits.append({"net": op["net"], "gap_mm": g["gap_mm"], "at": g["file_xy"], "layer": g["layer"]})
        return bool(hits), {"opens_reported": res["verdict"]["opens"], "open_at_the_cut": hits}
    finish("a_cut_track", {"file": f1, "line": o.line, "old": old, "new": new, "track_width": o.width,
                           "segment": [list(o.p0), list(o.p1)], "cut_centre": [round(mx, 4), round(my, 4)]},
           "an open on the net of that track, located at the cut", dst, test_a)

    # ---- b: bridge two nets
    netcount = Counter(pd["net"] for pd in net["pads"] if pd["net"])
    smd = [pd for pd in net["pads"] if pd["kind"] == "smd" and pd["layers"] == ["L1"] and pd["net"] and netcount[pd["net"]] > 1]
    best = None
    for i, a in enumerate(smd):
        for b in smd[i + 1:]:
            if a["net"] != b["net"]:
                d = math.hypot(a["x"] - b["x"], a["y"] - b["y"])
                if best is None or d < best[0]:
                    best = (d, a, b)
    _, pa, pb = best
    dst = copy("b_bridge")
    ap, add = append_track(os.path.join(dst, f1), g1, (pa["x"], pa["y"]), (pb["x"], pb["y"]))

    def test_b(res):
        hits = [s["nets"] for s in res["connectivity"]["shorts"] if pa["net"] in s["nets"] and pb["net"] in s["nets"]]
        where = [c for s in res["connectivity"]["shorts"] for c in s["same_island_contacts"]
                 if pa["net"] in c["nets_on_island"] and pb["net"] in c["nets_on_island"]]
        return bool(hits), {"shorts_reported": res["verdict"]["shorts"], "short_between": hits,
                            "place": where[0]["closest_pads"] if where else None}
    finish("b_bridge", {"file": f1, "added_before_M02": add, "track_width": ap.diameter,
                        "from_pad": "%s.%s (%s)" % (pa["ref"], pa["pin"], pa["net"]),
                        "to_pad": "%s.%s (%s)" % (pb["ref"], pb["pin"], pb["net"]),
                        "from": [pa["x"], pa["y"]], "to": [pb["x"], pb["y"]]},
           "a short between %s and %s" % (pa["net"], pb["net"]), dst, test_b)

    # ---- c: spacing
    flashes = [o for o in g1.objects if o.kind == "flash" and o.dark]
    by_xy = {}
    for o in flashes:
        by_xy.setdefault((round(o.p0[0], 3), round(o.p0[1], 3)), []).append(o)
    lands = []
    for pd in net["pads"]:
        if pd["kind"] == "smd" and pd["layers"] == ["L1"]:
            q = (pd.get("probes") or [[pd["x"], pd["y"]]])[0]
            c = by_xy.get((round(q[0], 3), round(q[1], 3)))
            if c and len(c) == 1:
                lands.append((pd, c[0]))
    best = None
    for i, (pa, oa) in enumerate(lands):
        for pb, ob in lands[i + 1:]:
            if (pa["net"] or id(pa)) == (pb["net"] or id(pb)):
                continue
            if abs(pa["x"] - pb["x"]) > 3 or abs(pa["y"] - pb["y"]) > 3:
                continue
            d = oa.geom.distance(ob.geom)
            if 0.12 <= d <= 0.40 and (best is None or d < best[0]):
                best = (d, pa, oa, pb, ob)
    d0, pa, oa, pb, ob = best
    a_pt, b_pt = nearest_points(oa.geom, ob.geom)
    ux, uy = (b_pt.x - a_pt.x) / d0, (b_pt.y - a_pt.y) / d0
    shift = d0 - 0.05
    nx, ny = oa.p0[0] + ux * shift, oa.p0[1] + uy * shift
    dst = copy("c_spacing")
    p = os.path.join(dst, f1)
    lines = read_lines(p)
    old = lines[oa.line - 1]
    assert old.strip().endswith("D03*"), old
    lines[oa.line - 1] = xy(nx, ny, 3)
    write_lines(p, lines)
    spot = ((a_pt.x + ux * shift + b_pt.x) / 2, (a_pt.y + uy * shift + b_pt.y) / 2)
    bb = oa.geom.bounds
    reach = 0.1 + max(bb[2] - bb[0], bb[3] - bb[1])

    def test_c(res):
        rec = res["geometry"]["copper_spacing_different_nets"]["L1"]
        # facing pad edges are parallel, so the closest point may lie anywhere along them
        hits = [v for v in rec["violation_list"] if near(v["file_xy"], spot, reach)]
        pp = res["geometry"].get("smd_pad_to_pad", {})
        return (not rec["ok"]) and bool(hits), {
            "L1_min_spacing": rec["value"], "limit": rec["limit"], "L1_violations": rec["violations"],
            "violation_at_the_spot": [{"value": h["value"], "between": h["between"], "at": h["file_xy"]} for h in hits[:2]],
            "smd_pad_to_pad": {"value": pp.get("value"), "ok": pp.get("ok")}}
    finish("c_spacing", {"file": f1, "line": oa.line, "old": old, "new": lines[oa.line - 1],
                         "moved_pad": "%s.%s (%s)" % (pa["ref"], pa["pin"], pa["net"]),
                         "towards_pad": "%s.%s (%s)" % (pb["ref"], pb["pin"], pb["net"]),
                         "gap_before": round(d0, 4), "gap_after": 0.05, "moved_by": round(shift, 4)},
           "a copper spacing failure on L1 of about 0.05 mm at that spot", dst, test_c)

    # ---- d: remove one plated hole
    vc = Counter(v["net"] for v in net["design_vias"] if v["net"])
    one = sorted(n for n, c in vc.items() if c == 1 and netcount.get(n, 0) > 1)
    target_net = one[0]
    via = next(v for v in net["design_vias"] if v["net"] == target_net)
    dst = copy("d_remove_hole")
    done = None
    for dn in manifest["plated_drills"]:
        holes, _ = judge.read_excellon(os.path.join(dst, dn), True)
        for h in holes:
            if math.hypot(h.x - via["x"], h.y - via["y"]) < 0.005 and not h.is_slot:
                p = os.path.join(dst, dn)
                lines = read_lines(p)
                old = lines[h.line - 1]
                lines[h.line - 1] = "; removed by seed_faults.py: " + old
                write_lines(p, lines)
                done = (dn, h.line, old)
                break
    assert done, "via not found in the drill file"

    def test_d(res):
        hits = [op for op in res["connectivity"]["opens"] if op["net"] == target_net]
        stacked = [s["file_xy"] for op in hits for d in op["detail"] for s in d.get("stacked_pads_without_plated_hole", [])]
        return bool(hits), {"opens_reported": res["verdict"]["opens"], "open_nets": [op["net"] for op in res["connectivity"]["opens"]],
                            "stacked_pads_without_hole_reported_at": stacked[:3],
                            "plated_holes_counted": res["facts"]["plated_holes"]}
    finish("d_remove_hole", {"file": done[0], "line": done[1], "old": done[2], "net_of_via": target_net,
                             "via_at": [via["x"], via["y"]], "drill": via["drill"]},
           "an open on net %s (its only via has no hole)" % target_net, dst, test_d)

    # ---- e: plane short on an inner layer
    g2 = GerberFile(os.path.join(src, f2))
    isl = sorted(polys_of(g2.image()), key=lambda q: -q.area)
    plane, others = isl[0], isl[1:]
    bx = base["facts"]["outline"]
    cx = bx["file_origin_of_lower_left_corner"][0] + bx["width_mm"] / 2
    cy = bx["file_origin_of_lower_left_corner"][1] + bx["height_mm"] / 2
    it = min(others, key=lambda q: math.hypot(q.centroid.x - cx, q.centroid.y - cy))
    c = it.representative_point()
    _, q = nearest_points(c, plane)
    ln = math.hypot(q.x - c.x, q.y - c.y)
    ex, ey = q.x + (q.x - c.x) / ln * 0.1, q.y + (q.y - c.y) / ln * 0.1
    dst = copy("e_plane_short")
    ap, add = append_track(os.path.join(dst, f2), g2, (c.x, c.y), (ex, ey))
    vnear = min(net["design_vias"], key=lambda v: math.hypot(v["x"] - c.x, v["y"] - c.y))
    pnear = min((pd for pd in net["pads"] if pd["kind"] == "pth"), key=lambda v: math.hypot(v["x"] - c.x, v["y"] - c.y))
    cand = vnear if math.hypot(vnear["x"] - c.x, vnear["y"] - c.y) <= math.hypot(pnear["x"] - c.x, pnear["y"] - c.y) else pnear
    island_net = cand["net"]

    def test_e(res):
        hits = [s["nets"] for s in res["connectivity"]["shorts"] if island_net in s["nets"]]
        return bool(hits), {"shorts_reported": res["verdict"]["shorts"], "short_between": hits}
    finish("e_plane_short", {"file": f2, "added_before_M02": add, "track_width": ap.diameter,
                             "island_at": [round(c.x, 4), round(c.y, 4)], "island_net_per_design_file": island_net,
                             "joined_to_plane_at": [round(q.x, 4), round(q.y, 4)]},
           "a short between %s and the net of the L2 plane" % island_net, dst, test_e)

    out = {"board": manifest["name"], "unaltered_result": base_sum, "faults": results,
           "all_caught": all(r["caught"] for r in results)}
    json.dump(out, open(out_path, "w"), indent=1)
    print("%s: %d of %d seeded faults caught" % (tag, sum(r["caught"] for r in results), len(results)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
