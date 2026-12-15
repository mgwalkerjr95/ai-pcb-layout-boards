#!/usr/bin/env python3
"""Referee: prove the board of a tscircuit project is the circuit and land patterns of design.json.

    python3 judge/referee.py --tscircuit .  [--finished] [--rebuild] [--dump PATH]
    python3 judge/referee.py --tscircuit-json circuit.json [--finished]
    --tscircuit  reads the project's dist/<main>/circuit.json when it is newer than every source file of the
                 project; otherwise (or with --rebuild) runs the project's own `tsci build` in a temporary copy
                 (the project itself is not touched)
    --finished   also require every part that is not fixed inside the outline, clear of the keep-out areas of
                 design.json, with no two courtyards overlapping; and report the ports tscircuit's build reports
                 not connected

The board is read into one canonical form, in design.json's frame (mm, +y up, origin at the outline's lower-left
corner, each pad in its part's own frame at rotation 0), and compared with design.json:
  - the same references;
  - for each part, the same pads: name, position in the part frame, size, shape, corner radius, drill (round or
    oval, with its offset), plating, and copper side (a mirrored land pattern fails here: its pads land in the
    wrong places);
  - the same courtyard;
  - each pad on the same net, and the no-connect pins on no net;
  - a rectangular outline of the same size; 4 copper layers; the fixed parts (J1 USB-C, J2 M.2 socket, H1
    standoff) where design.json fixes them; all parts on the top side;
  - non-plated holes are compared like pads (position, size, drill, not plated) and are on no net.
Names: tscircuit allows no '+' in a net name, so design.json's +3V3 is V3V3 in the project and +1V0 is V1V0; pins
are pin1, pin2, ... (a pad named with a whole number keeps it; the others are numbered on after the largest, in
design.json's pad order). Both are mapped back to design.json's names here.
A part's position and rotation are found from its pads (a least-squares fit, rotation only, no mirror). Prints
PASS or FAIL and every difference. Exit code 1 on FAIL.
"""
import argparse
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True  # no __pycache__ beside the script: it sits inside the project it judges
import kitlib  # noqa: E402

TOL = 0.002      # mm, positions and sizes
TOL_FIX = 0.01   # mm, fixed-part positions
TOL_ROT = 0.05   # degrees
EDGE_ALLOW = 0.0  # mm a courtyard may reach past the outline in --finished (touching the edge is allowed)


def rot(x, y, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


def norm_angle(a):
    a = a % 360.0
    return 0.0 if abs(a - 360.0) < 1e-6 else a


def fit_pose(pairs):
    """pairs: [((dx, dy) design part frame, (bx, by) board)]. Rigid fit, no mirror. Returns (x, y, deg, rms)."""
    n = len(pairs)
    mdx = sum(p[0][0] for p in pairs) / n
    mdy = sum(p[0][1] for p in pairs) / n
    mbx = sum(p[1][0] for p in pairs) / n
    mby = sum(p[1][1] for p in pairs) / n
    sxx = sxy = 0.0
    for (dx, dy), (bx, by) in pairs:
        ax, ay, cx, cy = dx - mdx, dy - mdy, bx - mbx, by - mby
        sxx += ax * cx + ay * cy
        sxy += ax * cy - ay * cx
    deg = math.degrees(math.atan2(sxy, sxx)) if n > 1 and (abs(sxx) + abs(sxy)) > 1e-12 else 0.0
    rx, ry = rot(mdx, mdy, deg)
    tx, ty = mbx - rx, mby - ry
    rms = math.sqrt(sum((rot(dx, dy, deg)[0] + tx - bx) ** 2 + (rot(dx, dy, deg)[1] + ty - by) ** 2
                        for (dx, dy), (bx, by) in pairs) / n)
    return tx, ty, deg, rms


def snap_angle(deg):
    for k in (0, 90, 180, 270, 360):
        if abs(deg - k) < 1e-3:
            return float(k % 360)
    return deg


def poly_area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                     for i in range(len(pts)))


def convex_overlap(p, q):
    """True when two convex polygons overlap with positive area (separating axis test; touching = no)."""
    for poly in (p, q):
        for i in range(len(poly)):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % len(poly)]
            nx, ny = y2 - y1, x1 - x2
            a = [nx * x + ny * y for x, y in p]
            b = [nx * x + ny * y for x, y in q]
            ln = math.hypot(nx, ny) or 1.0
            if min(a) >= max(b) - 1e-6 * ln or min(b) >= max(a) - 1e-6 * ln:
                return False
    return True


def clip_convex(subject, clipper):
    """Sutherland-Hodgman: subject polygon clipped by a convex clipper (counter-clockwise)."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

    def cross(p1, p2, a, b):
        x1, y1 = p1; x2, y2 = p2; x3, y3 = a; x4, y4 = b
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-12:
            return p2
        tt = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + tt * (x2 - x1), y1 + tt * (y2 - y1))
    out = list(subject)
    for i in range(len(clipper)):
        a, b = clipper[i], clipper[(i + 1) % len(clipper)]
        inp, out = out, []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(cross(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(cross(s, e, a, b))
            s = e
    return out


def overlap_area(convex, poly):
    """Area shared by a convex polygon and a simple polygon (any orientation)."""
    c = list(convex) if poly_area(convex) > 0 else list(convex)[::-1]
    pts = [tuple(p) for p in poly]
    sgn = 1.0 if poly_area(pts) > 0 else -1.0
    # clip the (possibly concave) polygon by the convex one: Sutherland-Hodgman keeps the area right for a convex
    # clipper even when the subject is concave
    clipped = clip_convex(pts, c)
    return abs(poly_area(clipped)) if len(clipped) >= 3 else 0.0 * sgn


def same_cycle(a, b, tol):
    """Two closed polygons equal as vertex cycles (any start, either direction)."""
    if len(a) != len(b):
        return False
    n = len(a)
    for seq in (b, b[::-1]):
        for s in range(n):
            if all(abs(a[i][0] - seq[(i + s) % n][0]) <= tol and abs(a[i][1] - seq[(i + s) % n][1]) <= tol
                   for i in range(n)):
                return True
    return False


def to_part_frame(raw, pose):
    """Raw board-frame pads -> pads in the part frame at rotation 0."""
    px, py, deg = pose
    out = []
    for p in raw:
        x, y = rot(p["x"] - px, p["y"] - py, -deg)
        local = norm_angle(p["angle"] - deg)
        w, h = p["w"], p["h"]
        q = dict(p, x=x, y=y)
        k = round(local / 90.0)
        if abs(local - 90.0 * k) < TOL_ROT:
            if k % 2 == 1:
                w, h = h, w
            q["angle"] = 0.0
        else:
            q["angle"] = local
        q["w"], q["h"] = w, h
        if p.get("points"):
            q["points"] = [rot(a - px, b - py, -deg) for a, b in p["points"]]
        out.append(q)
    return out


def finish_parts(parts_raw, design, origin):
    """parts_raw: ref -> {"pads": raw pads in tool board frame, "courtyard_poly": [(x, y)] board frame or None,
    "side", "tool_pose"}. origin(x, y) maps tool board coords to the design frame. Fits each part's pose."""
    dparts = {p["ref"]: p for p in design["parts"]}
    parts = {}
    for ref, pr in parts_raw.items():
        raw = []
        for p in pr["pads"]:
            q = dict(p)
            q["x"], q["y"] = origin(p["x"], p["y"])
            if p.get("points"):
                q["points"] = [origin(a, b) for a, b in p["points"]]
            raw.append(q)
        cy = [origin(a, b) for a, b in pr["courtyard_poly"]] if pr.get("courtyard_poly") else None
        tx, ty, tdeg = pr["tool_pose"]
        tx, ty = origin(tx, ty)
        tool_pose = (tx, ty, norm_angle(tdeg))
        pose, rms, how = tool_pose, None, "tool"
        if ref in dparts:
            want, got = {}, {}
            poly_only = all(p["shape"] == "polygon" for p in dparts[ref]["pads"])
            for p in dparts[ref]["pads"]:
                if p["shape"] != "polygon" or poly_only:
                    want.setdefault(p["name"], []).append((p["x"], p["y"]))
            for p in raw:
                got.setdefault(p["name"], []).append((p["x"], p["y"]))
            pairs = []
            for name, ws in want.items():
                for w, g in zip(sorted(ws), sorted(got.get(name, []))):
                    pairs.append((w, g))
            if pairs:
                def rms_of(ps):
                    x, y, d = ps
                    return math.sqrt(sum((rot(a, b, d)[0] + x - gx) ** 2 + (rot(a, b, d)[1] + y - gy) ** 2
                                         for (a, b), (gx, gy) in pairs) / len(pairs))
                rms_tool = rms_of(tool_pose)
                rms = rms_tool
                if rms_tool > TOL:
                    x, y, deg, rms_fit = fit_pose(pairs)
                    if rms_fit <= TOL:  # the pads are right; only the tool's stored origin is off
                        pose, how, rms = (x, y, snap_angle(norm_angle(deg))), "fitted", rms_fit
                    else:
                        mx, my, mdeg, rms_m = fit_pose([((-a, b), g) for (a, b), g in pairs])
                        if rms_m <= TOL and len(pairs) > 2:
                            how = "mirrored"
        pads = to_part_frame(raw, pose)
        court = None
        if cy:
            pts = [rot(a - pose[0], b - pose[1], -pose[2]) for a, b in cy]
            court = [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)]
        parts[ref] = {"pose": pose, "pose_from": how, "tool_pose": tool_pose, "fit_rms": rms, "side": pr["side"],
                      "pads": pads, "courtyard": court, "courtyard_board": cy}
    return parts


def read_tscircuit(path, design):
    cj = json.load(open(path))
    by = {}
    for e in cj:
        by.setdefault(e["type"], []).append(e)
    boards = by.get("pcb_board", [])
    if len(boards) != 1:
        raise SystemExit("%d pcb_board elements in %s" % (len(boards), path))
    b = boards[0]
    if b.get("outline"):
        op = [(float(p["x"]), float(p["y"])) for p in b["outline"]]
        xmin, xmax = min(p[0] for p in op), max(p[0] for p in op)
        ymin, ymax = min(p[1] for p in op), max(p[1] for p in op)
        rect = len(op) == 4 and all(
            (abs(op[i][0] - op[(i + 1) % 4][0]) < 1e-6) or (abs(op[i][1] - op[(i + 1) % 4][1]) < 1e-6)
            for i in range(4))
    else:
        xmin, xmax = b["center"]["x"] - b["width"] / 2, b["center"]["x"] + b["width"] / 2
        ymin, ymax = b["center"]["y"] - b["height"] / 2, b["center"]["y"] + b["height"] / 2
        rect = True
    dob = design["board"]["outline"]

    def origin(x, y):  # tscircuit is y-up already; shift the outline's lower-left corner onto design.json's
        return x - xmin + dob["x_min"], y - ymin + dob["y_min"]

    pin_names = kitlib.tsci_pin_map(design)
    net_names = kitlib.tsci_net_names(design)
    src = {e["source_component_id"]: e["name"] for e in by.get("source_component", [])}
    comp = {e["pcb_component_id"]: e for e in by.get("pcb_component", [])}
    pcb_port = {e["pcb_port_id"]: e for e in by.get("pcb_port", [])}
    sport = {e["source_port_id"]: e for e in by.get("source_port", [])}

    def pad_name(e, ref):
        ids = [e.get("pcb_port_id")] + list(e.get("pcb_port_ids", []) or [])
        for i in ids:
            if i and i in pcb_port and pcb_port[i].get("source_port_id") in sport:
                sp = sport[pcb_port[i]["source_port_id"]]
                k = sp.get("pin_number")
                if k is None:
                    m = re.match(r"^pin(\d+)$", sp.get("name", ""))
                    k = int(m.group(1)) if m else None
                if k is not None:
                    return pin_names.get(ref, {}).get(int(k), "pin%s" % k), sp["source_port_id"]
                return sp.get("name"), sp["source_port_id"]
        for h in e.get("port_hints", []) or []:
            m = re.match(r"^pin(\d+)$", str(h))
            if m:
                return pin_names.get(ref, {}).get(int(m.group(1)), h), None
        return "?", None

    def ref_of(e):
        return src.get(comp[e["pcb_component_id"]]["source_component_id"], e["pcb_component_id"])

    parts_raw, port_of_pad = {}, {}
    for cid, c in comp.items():
        ref = src.get(c["source_component_id"], cid)
        o = c.get("footprint_origin") or c["center"]  # the footprint's own origin; center is its bounding box's
        parts_raw[ref] = {"pads": [], "courtyard_poly": None, "side": c.get("layer", "top"),
                          "tool_pose": (o["x"], o["y"], float(c.get("rotation", 0)))}
    for e in by.get("pcb_smtpad", []):
        if e.get("pcb_component_id") not in comp:
            continue
        ref = ref_of(e)
        name, spid = pad_name(e, ref)
        shape = e["shape"]
        q = {"name": name, "kind": "smd", "plated": False, "layer": e.get("layer", "top"), "drill": None,
             "radius": 0.0, "points": None, "angle": 0.0}
        if shape == "polygon":
            pts = [(float(p["x"]), float(p["y"])) for p in e["points"]]
            q.update(shape="polygon", points=pts, x=sum(p[0] for p in pts) / len(pts),
                     y=sum(p[1] for p in pts) / len(pts), w=0.0, h=0.0)
        elif shape == "circle":
            q.update(shape="circle", x=e["x"], y=e["y"], w=2 * e["radius"], h=2 * e["radius"])
        elif shape in ("rect", "rotated_rect"):
            r = float(e.get("corner_radius") or e.get("rect_border_radius") or 0.0)
            q.update(shape="roundrect" if r > 0 else "rect", radius=r, x=e["x"], y=e["y"], w=e["width"],
                     h=e["height"], angle=float(e.get("ccw_rotation", 0) or 0))
        else:
            q.update(shape=shape, x=e.get("x", 0), y=e.get("y", 0), w=e.get("width", 0), h=e.get("height", 0))
        parts_raw[ref]["pads"].append(q)
        port_of_pad.setdefault("%s.%s" % (ref, name), []).append(spid)
    for e in by.get("pcb_plated_hole", []):
        if e.get("pcb_component_id") not in comp:
            continue
        ref = ref_of(e)
        name, spid = pad_name(e, ref)
        q = {"name": name, "kind": "thru", "plated": True, "layer": "all", "radius": 0.0, "points": None,
             "x": e["x"], "y": e["y"], "angle": float(e.get("ccw_rotation", 0) or 0)}
        sh = e["shape"]
        if sh == "circle":
            q.update(shape="circle", w=e["outer_diameter"], h=e["outer_diameter"], drill=e["hole_diameter"],
                     angle=0.0)
        elif sh == "pill":
            q.update(shape="oval", w=e["outer_width"], h=e["outer_height"], drill=[e["hole_width"], e["hole_height"]])
        elif sh in ("pill_hole_with_rect_pad", "circular_hole_with_rect_pad", "rotated_pill_hole_with_rect_pad"):
            w, h = e["rect_pad_width"], e["rect_pad_height"]
            r = float(e.get("rect_border_radius") or 0)
            if r > 0 and abs(r - min(w, h) / 2) < TOL:
                shape = "oval" if abs(w - h) > TOL else "circle"
            else:
                shape = "roundrect" if r > 0 else "rect"
            drill = [e["hole_width"], e["hole_height"]] if "pill" in sh else e["hole_diameter"]
            q.update(shape=shape, radius=r if shape == "roundrect" else 0.0, w=w, h=h, drill=drill,
                     angle=float(e.get("rect_ccw_rotation", e.get("ccw_rotation", 0)) or 0))
            ox, oy = float(e.get("hole_offset_x", 0) or 0), float(e.get("hole_offset_y", 0) or 0)
            if abs(ox) > 1e-9 or abs(oy) > 1e-9:
                q["drill_offset"] = [ox, oy]
        else:
            q.update(shape="plated_hole:" + sh, w=e.get("outer_width", 0), h=e.get("outer_height", 0),
                     drill=e.get("hole_diameter"))
        parts_raw[ref]["pads"].append(q)
        port_of_pad.setdefault("%s.%s" % (ref, name), []).append(spid)
    loose_holes = 0
    for e in by.get("pcb_hole", []):
        if e.get("pcb_component_id") not in comp:
            loose_holes += 1
            continue
        ref = ref_of(e)
        d = e.get("hole_diameter") or e.get("hole_width") or 0
        q = {"name": "", "kind": "thru", "plated": False, "layer": "all", "radius": 0.0, "points": None,
             "x": e["x"], "y": e["y"], "angle": 0.0, "w": d, "h": e.get("hole_height") or d, "drill": d,
             "shape": "circle" if e.get("hole_shape", "circle") == "circle" else "hole:" + str(e.get("hole_shape"))}
        parts_raw[ref]["pads"].append(q)
    for e in by.get("pcb_courtyard_rect", []):
        if e.get("pcb_component_id") not in comp:
            continue
        ref = ref_of(e)
        cx, cy, w, h = e["center"]["x"], e["center"]["y"], e["width"], e["height"]
        a = float(e.get("ccw_rotation", 0) or 0)
        corners = [rot(sx * w / 2, sy * h / 2, a) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        parts_raw[ref]["courtyard_poly"] = [(cx + x, cy + y) for x, y in corners]
    for e in by.get("pcb_courtyard_outline", []) + by.get("pcb_courtyard_polygon", []):
        if e.get("pcb_component_id") in comp:
            ref = ref_of(e)
            pts = e.get("outline") or e.get("points") or []
            parts_raw[ref]["courtyard_poly"] = [(float(p["x"]), float(p["y"])) for p in pts]

    # nets: union-find over source ports and source nets joined by source traces
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        parent[find(a)] = find(b)
    for t in by.get("source_trace", []):
        ids = list(t.get("connected_source_port_ids", [])) + list(t.get("connected_source_net_ids", []))
        for i in ids[1:]:
            union(ids[0], i)
    for e in by.get("source_component_internal_connection", []):
        ids = e.get("source_port_ids", [])
        for i in ids[1:]:
            union(ids[0], i)
    netname = {}
    for nn in by.get("source_net", []):
        netname.setdefault(find(nn["source_net_id"]), set()).add(net_names.get(nn["name"], nn["name"]))
    pin_net, groups = {}, {}
    for key, spids in port_of_pad.items():
        roots = {find(s) for s in spids if s is not None}
        if not roots:
            pin_net[key] = None
            continue
        if len(roots) > 1:  # pads that share a name (J1 'SH') on different nets: report as one odd net
            for r_ in roots:
                groups.setdefault(r_, []).append(key)
            pin_net[key] = "(pads of %s on %d different nets)" % (key, len(roots))
            continue
        groups.setdefault(roots.pop(), []).append(key)
    for root, keys in groups.items():
        names = netname.get(root)
        if names:
            name = "+".join(sorted(names))
        elif len(keys) == 1 and len(port_of_pad[keys[0]]) == 1:
            name = None
        else:
            name = "(unnamed %s)" % "/".join(sorted(keys))
        for k in keys:
            if not str(pin_net.get(k, "")).startswith("(pads of"):
                pin_net[k] = name
    canon = {"tool": "tscircuit", "file": os.path.abspath(path),
             "outline": {"rect": rect, "width": xmax - xmin, "height": ymax - ymin,
                         "note": "" if rect else "outline is not an axis-aligned rectangle"},
             "copper_layers": int(b.get("num_layers", 2))}
    canon["parts"] = finish_parts(parts_raw, design, origin)
    canon["pin_net"] = pin_net
    canon["loose_holes"] = loose_holes
    errs = {}
    for e in cj:
        if e["type"].endswith("_error"):
            errs[e["type"]] = errs.get(e["type"], 0) + 1
    not_conn = [e.get("message", "") for e in by.get("pcb_port_not_connected_error", [])]
    canon["routing"] = {"tracks": len(by.get("pcb_trace", [])), "vias": len(by.get("pcb_via", [])),
                        "zones": len(by.get("pcb_copper_pour", [])), "errors": errs,
                        "ports_not_connected": not_conn}
    return canon


def design_pads_frame(p):
    q = {"name": p["name"], "x": p["x"], "y": p["y"], "w": p["width"], "h": p["height"], "shape": p["shape"],
         "radius": kitlib.corner_radius(p), "kind": "thru" if p["type"] in ("thru_hole", "np_thru_hole") else "smd",
         "drill": p.get("drill"), "plated": bool(p.get("plated", False)) if p["type"] == "thru_hole" else False,
         "drill_offset": p.get("drill_offset"), "points": None}
    if p["shape"] == "polygon":
        q["points"] = [(p["x"] + a, p["y"] + b) for a, b in p["points"]]
    return q


def compare_pad(ref, want, got, side):
    errs = []
    tag = "%s pad %s" % (ref, want["name"])
    if got["kind"] != want["kind"]:
        errs.append("%s: %s, design.json %s" % (tag, got["kind"], want["kind"]))
    gshape = got["shape"]
    if want["shape"] == "circle" and gshape in ("circle", "roundrect") and abs(got["w"] - got["h"]) < TOL and \
            gshape == "roundrect" and abs(got["radius"] - got["w"] / 2) < TOL:
        gshape = "circle"
    if gshape != want["shape"]:
        errs.append("%s: shape %s, design.json %s" % (tag, gshape, want["shape"]))
    if abs(got.get("angle", 0.0)) > TOL_ROT:
        errs.append("%s: turned %.2f deg in the part frame" % (tag, got["angle"]))
    if want["shape"] == "polygon":
        if not got.get("points") or not same_cycle(want["points"], got["points"], TOL):
            errs.append("%s: polygon differs (%d vertices, design.json %d)" % (
                tag, len(got.get("points") or []), len(want["points"])))
    else:
        if abs(got["x"] - want["x"]) > TOL or abs(got["y"] - want["y"]) > TOL:
            errs.append("%s: at (%.4f, %.4f) in the part frame, design.json (%.4f, %.4f)" % (
                tag, got["x"], got["y"], want["x"], want["y"]))
        if abs(got["w"] - want["w"]) > TOL or abs(got["h"] - want["h"]) > TOL:
            errs.append("%s: size %.4f x %.4f, design.json %.4f x %.4f" % (tag, got["w"], got["h"], want["w"],
                                                                          want["h"]))
        if want["shape"] == "roundrect" and abs(got["radius"] - want["radius"]) > TOL:
            errs.append("%s: corner radius %.4f, design.json %.4f" % (tag, got["radius"], want["radius"]))
    if want["kind"] == "thru":
        wd, gd = want["drill"], got.get("drill")
        if isinstance(wd, list):
            if not isinstance(gd, list) or abs(gd[0] - wd[0]) > TOL or abs(gd[1] - wd[1]) > TOL:
                errs.append("%s: drill %s, design.json oval %s" % (tag, gd, wd))
        elif gd is None or isinstance(gd, list) or abs(gd - wd) > TOL:
            errs.append("%s: drill %s, design.json %.4f" % (tag, gd, wd))
        wo, go = want.get("drill_offset") or [0.0, 0.0], got.get("drill_offset") or [0.0, 0.0]
        if abs(wo[0] - go[0]) > TOL or abs(wo[1] - go[1]) > TOL:
            errs.append("%s: hole offset %s, design.json %s" % (tag, go, wo))
        if bool(got["plated"]) != bool(want["plated"]):
            errs.append("%s: plated %s, design.json %s" % (tag, got["plated"], want["plated"]))
        if got["layer"] != "all":
            errs.append("%s: through-hole pad on %s only" % (tag, got["layer"]))
    else:
        if got["layer"] != "top":
            errs.append("%s: copper on %s, design.json top" % (tag, got["layer"]))
    return errs


def check(canon, design, finished=False):
    errs, notes = [], []
    ob = design["board"]["outline"]
    W, H = ob["x_max"] - ob["x_min"], ob["y_max"] - ob["y_min"]
    o = canon["outline"]
    if not o["rect"]:
        errs.append("outline: " + o["note"])
    if abs(o["width"] - W) > TOL or abs(o["height"] - H) > TOL:
        errs.append("outline: %.4f x %.4f mm, design.json %.4f x %.4f" % (o["width"], o["height"], W, H))
    if canon["copper_layers"] != design["board"]["layers"]:
        errs.append("copper layers: %d, design.json %d" % (canon["copper_layers"], design["board"]["layers"]))
    dparts = {p["ref"]: p for p in design["parts"]}
    got = canon["parts"]
    for ref in sorted(set(dparts) - set(got)):
        errs.append("%s is missing" % ref)
    for ref in sorted(set(got) - set(dparts)):
        errs.append("%s is not in design.json" % ref)
    for ref in sorted(set(dparts) & set(got)):
        dp, gp = dparts[ref], got[ref]
        if gp["side"] != "top":
            errs.append("%s is on the %s side" % (ref, gp["side"]))
        if gp.get("pose_from") == "mirrored":
            errs.append("%s: its pads are a mirror image of design.json's land pattern" % ref)
        want = {}
        for p in dp["pads"]:
            want.setdefault(p["name"], []).append(design_pads_frame(p))
        have = {}
        for p in gp["pads"]:
            have.setdefault(p["name"], []).append(p)
        for name in sorted(set(want) - set(have), key=lambda s: (len(s), s)):
            errs.append("%s pad %s is missing" % (ref, name))
        for name in sorted(set(have) - set(want), key=lambda s: (len(s), s)):
            errs.append("%s has a pad %s that design.json does not" % (ref, name))
        for name in sorted(set(want) & set(have), key=lambda s: (len(s), s)):
            ws, hs = want[name], have[name]
            if len(ws) != len(hs):
                errs.append("%s pad %s: %d copper shapes, design.json %d" % (ref, name, len(hs), len(ws)))
                continue
            ws = sorted(ws, key=lambda p: (round(p["x"], 3), round(p["y"], 3)))
            hs = sorted(hs, key=lambda p: (round(p["x"], 3), round(p["y"], 3)))
            for w, h in zip(ws, hs):
                errs += compare_pad(ref, w, h, gp["side"])
        if gp["courtyard"] is None:
            errs.append("%s has no courtyard" % ref)
        elif any(abs(a - b) > TOL for a, b in zip(gp["courtyard"], dp["courtyard"])):
            errs.append("%s courtyard [%s], design.json [%s]" % (
                ref, ", ".join("%.3f" % v for v in gp["courtyard"]), ", ".join("%.3f" % v for v in dp["courtyard"])))
        if dp.get("fixed"):
            fx = dp["fixed"]
            x, y, deg = gp["pose"]
            dr = abs((deg - fx["rotation"] + 180) % 360 - 180)
            if abs(x - fx["x"]) > TOL_FIX or abs(y - fx["y"]) > TOL_FIX or dr > TOL_ROT:
                errs.append("%s is at (%.3f, %.3f) rotation %.2f, fixed at (%.3f, %.3f) rotation %g" % (
                    ref, x, y, deg, fx["x"], fx["y"], fx["rotation"]))
    # nets
    dnet = {}
    for n in design["nets"]:
        for pin in n["pins"]:
            dnet[pin] = n["name"]
    nc = {x["pin"] for x in design.get("no_connect", [])}
    pin_net = canon["pin_net"]
    all_pins = {"%s.%s" % (p["ref"], pad["name"]) for p in design["parts"] for pad in p["pads"]
                if pad["type"] != "np_thru_hole"}
    for pin in sorted(set(pin_net) - all_pins):
        if pin_net[pin] is not None and pin.split(".")[0] in dparts and \
                any(q["type"] == "np_thru_hole" and "%s.%s" % (pp["ref"], q["name"]) == pin
                    for pp in design["parts"] for q in pp["pads"]):
            errs.append("hole %s is on net %s; design.json puts it on no net" % (pin, pin_net[pin]))
    groups_got = {}
    for pin, name in pin_net.items():
        if name is not None:
            groups_got.setdefault(name, set()).add(pin)
    groups_want = {}
    for pin, name in dnet.items():
        groups_want.setdefault(name, set()).add(pin)
    for pin in sorted(all_pins & set(pin_net)):
        if pin in nc:
            if pin_net[pin] is not None and len(groups_got.get(pin_net[pin], ())) > 1:
                errs.append("no-connect pin %s is on net %s" % (pin, pin_net[pin]))
            continue
        want = dnet.get(pin)
        gotn = pin_net[pin]
        if gotn is None:
            errs.append("pin %s is on no net, design.json %s" % (pin, want))
            continue
        if gotn != want:
            errs.append("pin %s is on net %s, design.json %s" % (pin, gotn, want))
    if finished:
        parts = canon["parts"]
        keepouts = design["board"].get("keepouts", [])
        for ref in sorted(parts):
            cyb = parts[ref].get("courtyard_board")
            if not cyb or (ref in dparts and dparts[ref].get("fixed")):
                continue
            for ko in keepouts:
                if "footprints" in ko["not_allowed"] and overlap_area(cyb, ko["polygon"]) > 1e-4:
                    errs.append("%s is inside the keep-out '%s' (%.2f mm2 of its courtyard)" % (
                        ref, ko["name"], overlap_area(cyb, ko["polygon"])))
            xs, ys = [p[0] for p in cyb], [p[1] for p in cyb]
            if min(xs) < ob["x_min"] - EDGE_ALLOW - 1e-6 or max(xs) > ob["x_max"] + EDGE_ALLOW + 1e-6 or \
                    min(ys) < ob["y_min"] - EDGE_ALLOW - 1e-6 or max(ys) > ob["y_max"] + EDGE_ALLOW + 1e-6:
                errs.append("%s is not inside the outline (courtyard x %.2f..%.2f, y %.2f..%.2f)" % (
                    ref, min(xs), max(xs), min(ys), max(ys)))
        refs = sorted(r for r in parts if parts[r].get("courtyard_board"))
        for i, a in enumerate(refs):
            for b in refs[i + 1:]:
                pa, pb = parts[a]["courtyard_board"], parts[b]["courtyard_board"]
                if poly_area(pa) < 0:
                    pa = pa[::-1]
                if poly_area(pb) < 0:
                    pb = pb[::-1]
                if convex_overlap(pa, pb):
                    errs.append("courtyards of %s and %s overlap" % (a, b))
    return errs, notes


def jsonable(c):
    def fix(o):
        if isinstance(o, set):
            return sorted(o)
        if isinstance(o, tuple):
            return list(o)
        if isinstance(o, dict):
            return {k: fix(v) for k, v in o.items()}
        if isinstance(o, list):
            return [fix(v) for v in o]
        if isinstance(o, float):
            return round(o, 6)
        return o
    return fix(c)

def report(canon, design, finished):
    errs, notes = check(canon, design, finished)
    nparts = len(canon["parts"])
    npads = sum(len(p["pads"]) for p in canon["parts"].values())
    nnets = len({n for n in canon["pin_net"].values() if n})
    print("== %s: %s" % (canon["tool"], canon["file"]))
    print("   %d parts, %d pads, %d nets, %d copper layers, outline %.3f x %.3f mm%s" % (
        nparts, npads, nnets, canon["copper_layers"], canon["outline"]["width"], canon["outline"]["height"],
        "" if canon["outline"]["rect"] else " (not a rectangle)"))
    r = canon["routing"]
    print("   copper drawn: %d tracks, %d vias, %d zones/pours" % (r["tracks"], r["vias"], r["zones"]))
    for n in notes:
        print("   note: " + n)
    if canon.get("loose_holes"):
        print("   note: %d hole(s) on the board that belong to no part (not in design.json)" % canon["loose_holes"])
    fitted = sorted(r_ for r_, p in canon["parts"].items() if p.get("pose_from") == "fitted")
    if fitted:
        print("   note: the tool's stored origin/rotation does not match the pads for %s; their pose was fitted "
              "from the pads" % ", ".join(fitted))
    if finished:
        print("   unrouted: tscircuit reports %d port(s) not connected by copper" % len(r["ports_not_connected"]))
        for line in r["ports_not_connected"][:8]:
            print("     - " + line)
        if len(r["ports_not_connected"]) > 8:
            print("     ... %d more" % (len(r["ports_not_connected"]) - 8))
        if r.get("errors"):
            print("   tscircuit errors in its build: " + ", ".join("%s x%d" % kv for kv in sorted(r["errors"].items())))
    if errs:
        print("FAIL (%s): %d difference(s) from design.json" % (canon["tool"], len(errs)))
        for e in errs:
            print("  - " + e)
    else:
        print("PASS (%s): parts, pads, nets, outline, layers, fixed parts and sides equal design.json%s" % (
            canon["tool"], "; every part inside the outline, no courtyard overlap" if finished else ""))
    return not errs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--tscircuit")
    g.add_argument("--tscircuit-json")
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--design")
    ap.add_argument("--finished", action="store_true")
    ap.add_argument("--dump")
    a = ap.parse_args()
    design = kitlib.load_design(a.design)
    canon = read_tscircuit(a.tscircuit_json or kitlib.tscircuit_circuit_json(a.tscircuit, a.rebuild), design)
    ok = report(canon, design, a.finished)
    if a.dump:
        with open(a.dump, "w") as fh:
            json.dump([jsonable(canon)], fh, indent=1)
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
