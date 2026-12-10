#!/usr/bin/env python3
"""Referee: prove a board is the circuit and land patterns of design.json, whichever tool drew it.

    python3 referee.py --kicad board.kicad_pcb
    python3 referee.py --tscircuit project_dir          (reads dist/**/circuit.json written by `tsci build`;
                                                          with no dist/, builds a temporary copy first)
    python3 referee.py --tscircuit-json circuit.json
    python3 referee.py --kicad A.kicad_pcb --tscircuit dir   (checks both, then compares the two directly)
    options: --finished   also require every part inside the outline and no courtyard overlap; report unrouted
             --design PATH   another design.json
             --dump PATH     write the canonical form(s) as JSON

Each board is read into one canonical form, in design.json's frame (mm, +y up, origin at the outline's
lower-left corner, each pad in its part's own frame at rotation 0), and compared with design.json:
  - the same references;
  - for each part, the same pads: name, position in the part frame, size, shape, corner radius, drill, plating,
    and copper side (a mirrored land pattern fails here: its pads land in the wrong places);
  - the same courtyard;
  - each pad on the same net: the pads are split into the same groups as design.json's nets, and each group
    carries the design.json name exactly (a leading '/' from a KiCad local label is dropped); the no-connect
    pins are on no net;
  - a rectangular outline of the same size; the copper layer count (2 in round 2); the fixed parts (J1-J4 and the
    mounting holes H1-H4) where design.json fixes them; all parts on the top side.
  - non-plated holes (design.json pad type np_thru_hole: KiCad np_thru_hole pads, tscircuit <hole> elements inside
    a part's footprint) are compared like pads (position, size, drill, not plated) and are on no net.
The part's position and rotation are found from its pads (a least-squares fit of the design pads, rotation only,
no mirror), so the result does not depend on how a tool stores its origin. Prints PASS or FAIL and every
difference. Exit code 1 on FAIL.
"""
import argparse
import atexit
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True  # no __pycache__ beside the script: it may sit inside the project it judges
import kitlib  # noqa: E402

TOL = 0.002      # mm, positions and sizes
TOL_FIX = 0.01   # mm, fixed-part positions
TOL_ROT = 0.05   # degrees
EDGE_ALLOW = 0.0  # mm a courtyard may reach past the outline in --finished (touching the edge is allowed)


# ================================================================ geometry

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


# ================================================================ canonical form
#
# board = {"tool", "file", "outline": {"rect": bool, "width", "height", "note"}, "copper_layers",
#          "parts": {ref: {"pose": (x, y, deg) in design frame, "fit_rms", "side",
#                          "pads": [pad...], "courtyard": [x0, y0, x1, y1] part frame or None}},
#          "pin_net": {"REF.PAD": name or None}, "routing": {...}}
# pad (raw, board frame) = {"name", "x", "y", "w", "h", "angle", "shape", "radius", "drill", "plated",
#                           "kind": smd|thru, "layer": top|bottom|all, "points": [(x, y)] absolute or None}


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


# ================================================================ KiCad reader

def read_kicad(path, design):
    tree = kitlib.parse_sexpr(open(path).read())
    # copper layers
    cu = [L for L in kitlib.kid(tree, "layers")[1:] if isinstance(L, list) and len(L) > 2 and L[1].endswith(".Cu")
          and L[2] in ("signal", "power", "mixed", "jumper")]
    # outline: every Edge.Cuts shape on the board and in footprints
    pts, segs, curved = [], [], False
    for g in tree[1:]:
        if not isinstance(g, list) or g[0] not in ("gr_line", "gr_rect", "gr_poly", "gr_arc", "gr_circle",
                                                   "gr_curve"):
            continue
        if kitlib.val(g, "layer") != "Edge.Cuts":
            continue
        if g[0] in ("gr_arc", "gr_circle", "gr_curve"):
            curved = True
            continue
        if g[0] == "gr_line":
            a, b = kitlib.kid(g, "start"), kitlib.kid(g, "end")
            segs.append(((float(a[1]), float(a[2])), (float(b[1]), float(b[2]))))
        elif g[0] == "gr_rect":
            a, b = kitlib.kid(g, "start"), kitlib.kid(g, "end")
            x0, y0, x1, y1 = float(a[1]), float(a[2]), float(b[1]), float(b[2])
            c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            segs += [(c[i], c[(i + 1) % 4]) for i in range(4)]
        else:
            ps = [(float(xy[1]), float(xy[2])) for xy in kitlib.kids(kitlib.kid(g, "pts"), "xy")]
            segs += [(ps[i], ps[(i + 1) % len(ps)]) for i in range(len(ps))]
    for s in segs:
        pts += list(s)
    if not pts:
        raise SystemExit("no board outline on Edge.Cuts in %s" % path)
    xmin, xmax = min(p[0] for p in pts), max(p[0] for p in pts)
    ymin, ymax = min(p[1] for p in pts), max(p[1] for p in pts)
    rect = not curved and all(
        (abs(a[0] - b[0]) < 1e-6 and min(abs(a[0] - xmin), abs(a[0] - xmax)) < 1e-6) or
        (abs(a[1] - b[1]) < 1e-6 and min(abs(a[1] - ymin), abs(a[1] - ymax)) < 1e-6) for a, b in segs)
    dob = design["board"]["outline"]

    def origin(x, y):  # KiCad (y down) -> design frame, outline lower-left corner at design's (x_min, y_min)
        return x - xmin + dob["x_min"], (ymax - y) + dob["y_min"]

    parts_raw, pin_net, apertures = {}, {}, []
    for fp in kitlib.kids(tree, "footprint"):
        ref = None
        for pr in kitlib.kids(fp, "property"):
            if pr[1] == "Reference":
                ref = pr[2]
        if ref is None:
            ref = kitlib.val(kitlib.kid(fp, "fp_text"), "reference") if kitlib.kid(fp, "fp_text") else "?"
        at = kitlib.kid(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        fdeg = float(at[3]) if len(at) > 3 else 0.0
        side = "top" if kitlib.val(fp, "layer") == "F.Cu" else "bottom"
        flip = -1.0 if side == "bottom" else 1.0

        def board_pt(lx, ly):
            # KiCad stores pad positions in the footprint frame (y down), rotated by the footprint angle on screen
            bx, by = rot(lx, -ly, fdeg)  # to y-up, rotate counter-clockwise
            return fx + bx, fy - by     # back to KiCad's y-down board coordinates
        pads = []
        for p in kitlib.kids(fp, "pad"):
            name, kind, shape = p[1], p[2], p[3]
            pat = kitlib.kid(p, "at")
            lx, ly = float(pat[1]), float(pat[2])
            pdeg = float(pat[3]) if len(pat) > 3 else 0.0
            size = kitlib.kid(p, "size")
            w, h = float(size[1]), float(size[2])
            layers = kitlib.kid(p, "layers")[1:]
            if kind in ("thru_hole", "np_thru_hole"):
                layer = "all"
            elif "F.Cu" in layers:
                layer = "top"
            elif "B.Cu" in layers:
                layer = "bottom"
            elif any(L.endswith(".Cu") for L in layers):
                layer = "inner"
            else:
                layer = "none"
            bx, by = board_pt(lx, ly)
            q = {"name": name, "x": bx, "y": by, "w": w, "h": h, "angle": pdeg, "kind":
                 "thru" if kind in ("thru_hole", "np_thru_hole") else "smd", "plated": kind == "thru_hole",
                 "layer": layer, "radius": 0.0, "drill": None, "points": None}
            dr = kitlib.kid(p, "drill")
            if dr is not None:
                nums = [x for x in dr[1:] if isinstance(x, str) and re.match(r"^-?[\d.]+$", x)]
                q["drill"] = float(nums[0]) if nums else None
                if "oval" in dr:
                    q["drill_oval"] = True
            if shape == "roundrect":
                q["shape"] = "roundrect"
                q["radius"] = float(kitlib.val(p, "roundrect_rratio", 0)) * min(w, h)
            elif shape == "oval":
                q["shape"] = "circle" if abs(w - h) < 1e-9 else "oval"
            elif shape == "custom":
                q["shape"] = "polygon"
                polys = []
                prim = kitlib.kid(p, "primitives")
                for gp in kitlib.kids(prim, "gr_poly") if prim else []:
                    polys.append([(float(xy[1]), float(xy[2])) for xy in kitlib.kids(kitlib.kid(gp, "pts"), "xy")])
                if len(polys) != 1:
                    q["shape"] = "custom(%d polygons)" % len(polys)
                else:
                    # primitives are relative to the pad, in the pad's own frame (y down)
                    prel = pdeg - fdeg
                    ab = []
                    for a, b in polys[0]:
                        ra, rb = rot(a, -b, prel)                     # pad frame -> footprint frame (y up)
                        ab.append(board_pt(lx + ra, ly - rb))
                    q["points"] = ab
                    xs = [rot(a, -b, 0)[0] for a, b in polys[0]]
                    ys = [-b for a, b in polys[0]]
                    q["w"], q["h"] = max(xs) - min(xs), max(ys) - min(ys)
                    anchor = kitlib.val(kitlib.kid(p, "options"), "anchor") if kitlib.kid(p, "options") else "rect"
                    hw, hh = w / 2, h / 2
                    if not (min(xs) - 1e-6 <= -hw and hw <= max(xs) + 1e-6 and min(ys) - 1e-6 <= -hh
                            and hh <= max(ys) + 1e-6):
                        q["shape"] = "polygon+anchor(%s %gx%g outside the polygon)" % (anchor, w, h)
            else:
                q["shape"] = shape
            # board-frame pad angle, y-up sense (KiCad's on-screen angle is counter-clockwise too)
            q["angle"] = pdeg * flip
            net = kitlib.kid(p, "net")
            nname = None
            if net is not None:
                nname = [x for x in net[1:] if isinstance(x, str)][-1]
            if layer == "none":  # paste or mask aperture with no copper: not a land
                apertures.append("%s pad '%s' on %s" % (ref, name, " ".join(layers)))
                continue
            pads.append(q)
            pin_net["%s.%s" % (ref, name)] = nname
        court = None
        cpts = []
        for g in fp[1:]:
            if isinstance(g, list) and g[0] in ("fp_rect", "fp_line", "fp_poly") and \
                    kitlib.val(g, "layer") in ("F.CrtYd", "B.CrtYd"):
                if g[0] == "fp_poly":
                    cpts += [(float(xy[1]), float(xy[2])) for xy in kitlib.kids(kitlib.kid(g, "pts"), "xy")]
                else:
                    a, b = kitlib.kid(g, "start"), kitlib.kid(g, "end")
                    cpts += [(float(a[1]), float(a[2])), (float(b[1]), float(b[2]))]
        if cpts:
            x0, x1 = min(p[0] for p in cpts), max(p[0] for p in cpts)
            y0, y1 = min(p[1] for p in cpts), max(p[1] for p in cpts)
            court = [board_pt(x0, y0), board_pt(x1, y0), board_pt(x1, y1), board_pt(x0, y1)]
        parts_raw[ref] = {"pads": pads, "courtyard_poly": court, "side": side, "tool_pose": (fx, fy, fdeg)}
    # KiCad's y-down board frame: a counter-clockwise on-screen angle stays counter-clockwise in y-up, so pad
    # angles carry over unchanged; positions go through origin().
    canon = {"tool": "kicad", "file": os.path.abspath(path),
             "outline": {"rect": rect, "width": xmax - xmin, "height": ymax - ymin,
                         "note": "" if rect else "outline is not an axis-aligned rectangle"},
             "copper_layers": len(cu)}
    canon["parts"] = finish_parts(parts_raw, design, origin)
    clean = {}
    for k, v in pin_net.items():
        if v is None or v == "" or v.startswith("unconnected-("):
            clean[k] = None
        else:
            clean[k] = v.lstrip("/")
    canon["pin_net"] = clean
    canon["apertures"] = apertures
    canon["routing"] = {"tracks": len(kitlib.kids(tree, "segment")) + len(kitlib.kids(tree, "arc")),
                        "vias": len(kitlib.kids(tree, "via")), "zones": len(kitlib.kids(tree, "zone"))}
    return canon


def kicad_unrouted(path):
    if not os.path.exists(kitlib.CLI):
        return None, "kicad-cli not found"
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        # DRC runs on a copy: kicad-cli leaves a .kicad_prl and an fp-info-cache beside the board it checks.
        board = kitlib.kicad_copy(path, os.path.join(tmp, "board"))
        out = os.path.join(tmp, "drc.json")
        subprocess.run([kitlib.CLI, "pcb", "drc", "--format", "json", "--severity-all", "-o", out, board],
                       capture_output=True, text=True)
        if not os.path.exists(out):
            return None, "kicad-cli DRC did not run"
        d = json.load(open(out))
    items = d.get("unconnected_items", [])
    lines = []
    for u in items:
        lines.append(" / ".join(i.get("description", "") for i in u.get("items", [])))
    other = {}
    for v in d.get("violations", []):
        other[v["type"]] = other.get(v["type"], 0) + 1
    return {"unrouted": len(items), "list": lines, "drc": other}, None


# ================================================================ tscircuit reader

def find_circuit_json(d):
    """The project's dist/**/circuit.json; with none, `tsci build` in a temporary copy (the project is not touched)."""
    if os.path.isfile(d):
        return d
    cands = sorted(glob.glob(os.path.join(d, "dist", "**", "circuit.json"), recursive=True))
    if cands:
        return cands[0]
    tmp = tempfile.mkdtemp(prefix="referee_tsci_")
    atexit.register(shutil.rmtree, tmp, True)
    main = kitlib.tscircuit_copy(d, tmp)
    code, out, dt = kitlib.tsci(tmp, "build", main)
    print("(no dist/ in %s: built a temporary copy, tsci build exit %d after %.1f s)" % (d, code, dt))
    cands = sorted(glob.glob(os.path.join(tmp, "dist", "**", "circuit.json"), recursive=True))
    if not cands:
        raise SystemExit("tsci build wrote no circuit.json:\n" + out[-3000:])
    return cands[0]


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

    def origin(x, y):
        return x - xmin + dob["x_min"], y - ymin + dob["y_min"]

    src = {e["source_component_id"]: e["name"] for e in by.get("source_component", [])}
    comp = {e["pcb_component_id"]: e for e in by.get("pcb_component", [])}
    pcb_port = {e["pcb_port_id"]: e for e in by.get("pcb_port", [])}
    sport = {e["source_port_id"]: e for e in by.get("source_port", [])}

    def pad_name(e):
        ids = [e.get("pcb_port_id")] + list(e.get("pcb_port_ids", []) or [])
        for i in ids:
            if i and i in pcb_port and pcb_port[i].get("source_port_id") in sport:
                sp = sport[pcb_port[i]["source_port_id"]]
                if sp.get("pin_number") is not None:
                    return str(sp["pin_number"]), sp["source_port_id"]
                m = re.match(r"^pin(\d+)$", sp.get("name", ""))
                if m:
                    return m.group(1), sp["source_port_id"]
                return sp.get("name"), sp["source_port_id"]
        for h in e.get("port_hints", []) or []:
            m = re.match(r"^pin(\d+)$", h)
            if m:
                return m.group(1), None
        return "?", None

    parts_raw, port_of_pad = {}, {}
    for cid, c in comp.items():
        ref = src.get(c["source_component_id"], cid)
        parts_raw[ref] = {"pads": [], "courtyard_poly": None, "side": c.get("layer", "top"),
                          "tool_pose": (c["center"]["x"], c["center"]["y"], float(c.get("rotation", 0)))}
    for e in by.get("pcb_smtpad", []):
        ref = src[comp[e["pcb_component_id"]]["source_component_id"]]
        name, spid = pad_name(e)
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
        port_of_pad["%s.%s" % (ref, name)] = spid
    for e in by.get("pcb_plated_hole", []):
        if e.get("pcb_component_id") not in comp:
            continue
        ref = src[comp[e["pcb_component_id"]]["source_component_id"]]
        name, spid = pad_name(e)
        q = {"name": name, "kind": "thru", "plated": True, "layer": "all", "radius": 0.0, "points": None,
             "x": e["x"], "y": e["y"], "angle": 0.0}
        if e["shape"] == "circle":
            q.update(shape="circle", w=e["outer_diameter"], h=e["outer_diameter"], drill=e["hole_diameter"])
        elif e["shape"] == "circular_hole_with_rect_pad":
            r = float(e.get("rect_border_radius") or 0)
            q.update(shape="roundrect" if r > 0 else "rect", radius=r, w=e["rect_pad_width"],
                     h=e["rect_pad_height"], drill=e["hole_diameter"],
                     angle=float(e.get("rect_ccw_rotation", 0) or 0))
            if abs(e.get("hole_offset_x", 0) or 0) > 1e-9 or abs(e.get("hole_offset_y", 0) or 0) > 1e-9:
                q["shape"] += "(hole offset)"
        else:
            q.update(shape="plated_hole:" + e["shape"], w=e.get("outer_width", 0), h=e.get("outer_height", 0),
                     drill=e.get("hole_diameter"))
        parts_raw[ref]["pads"].append(q)
        port_of_pad["%s.%s" % (ref, name)] = spid
    loose_holes = 0
    for e in by.get("pcb_hole", []):
        if e.get("pcb_component_id") not in comp:
            loose_holes += 1
            continue
        ref = src[comp[e["pcb_component_id"]]["source_component_id"]]
        d = e.get("hole_diameter") or e.get("hole_width") or 0
        q = {"name": "", "kind": "thru", "plated": False, "layer": "all", "radius": 0.0, "points": None,
             "x": e["x"], "y": e["y"], "angle": 0.0, "w": d, "h": e.get("hole_height") or d, "drill": d,
             "shape": "circle" if e.get("hole_shape", "circle") == "circle" else "hole:" + str(e.get("hole_shape"))}
        parts_raw[ref]["pads"].append(q)
    for e in by.get("pcb_courtyard_rect", []):
        if e.get("pcb_component_id") not in comp:
            continue
        ref = src[comp[e["pcb_component_id"]]["source_component_id"]]
        cx, cy, w, h = e["center"]["x"], e["center"]["y"], e["width"], e["height"]
        a = float(e.get("ccw_rotation", 0) or 0)
        corners = [rot(sx * w / 2, sy * h / 2, a) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        parts_raw[ref]["courtyard_poly"] = [(cx + x, cy + y) for x, y in corners]
    for e in by.get("pcb_courtyard_outline", []) + by.get("pcb_courtyard_polygon", []):
        if e.get("pcb_component_id") in comp:
            ref = src[comp[e["pcb_component_id"]]["source_component_id"]]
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
    for n in by.get("source_net", []):
        netname.setdefault(find(n["source_net_id"]), set()).add(n["name"])
    pin_net = {}
    groups = {}
    for key, spid in port_of_pad.items():
        if spid is None:
            pin_net[key] = None
            continue
        root = find(spid)
        groups.setdefault(root, []).append(key)
    for root, keys in groups.items():
        names = netname.get(root)
        if names:
            name = "+".join(sorted(names))
        elif len(keys) == 1:
            name = None
        else:
            name = "(unnamed %s)" % "/".join(sorted(keys))
        for k in keys:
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
    routed = {t["source_trace_id"] for t in by.get("pcb_trace", []) if t.get("source_trace_id")}
    unrouted = [t.get("display_name", t["source_trace_id"]) for t in by.get("source_trace", [])
                if t["source_trace_id"] not in routed]
    not_conn = [e.get("message", "") for e in by.get("pcb_port_not_connected_error", [])]
    canon["routing"] = {"tracks": len(by.get("pcb_trace", [])), "vias": len(by.get("pcb_via", [])),
                        "zones": len(by.get("pcb_copper_pour", [])), "errors": errs,
                        "source_traces_without_pcb_trace": len(unrouted),
                        "source_trace_count": len(by.get("source_trace", [])),
                        "ports_not_connected": not_conn}
    return canon


# ================================================================ comparison with design.json

def design_pads_frame(p):
    q = {"name": p["name"], "x": p["x"], "y": p["y"], "w": p["width"], "h": p["height"], "shape": p["shape"],
         "radius": kitlib.corner_radius(p), "kind": "thru" if p["type"] in ("thru_hole", "np_thru_hole") else "smd",
         "drill": p.get("drill"), "plated": bool(p.get("plated", False)) if p["type"] == "thru_hole" else False,
         "points": None}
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
        if got.get("drill") is None or abs(got["drill"] - want["drill"]) > TOL:
            errs.append("%s: drill %s, design.json %.4f" % (tag, got.get("drill"), want["drill"]))
        if got.get("drill_oval"):
            errs.append("%s: oval drill" % tag)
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
        for ref in sorted(parts):
            cyb = parts[ref].get("courtyard_board")
            if not cyb:
                continue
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


def compare_canon(a, b):
    """Compare two canonical forms directly: outline, layers, parts and pads in the part frame, fixed parts,
    and the net partition (names compared where both are real names)."""
    diffs = []
    for key in ("width", "height"):
        if abs(a["outline"][key] - b["outline"][key]) > TOL:
            diffs.append("outline %s %.4f vs %.4f" % (key, a["outline"][key], b["outline"][key]))
    if a["outline"]["rect"] != b["outline"]["rect"]:
        diffs.append("outline shape differs")
    if a["copper_layers"] != b["copper_layers"]:
        diffs.append("copper layers %d vs %d" % (a["copper_layers"], b["copper_layers"]))
    ra, rb = set(a["parts"]), set(b["parts"])
    for r in sorted(ra ^ rb):
        diffs.append("%s only in %s" % (r, a["tool"] if r in ra else b["tool"]))
    for r in sorted(ra & rb):
        pa, pb = a["parts"][r], b["parts"][r]
        if pa["side"] != pb["side"]:
            diffs.append("%s side %s vs %s" % (r, pa["side"], pb["side"]))
        ka = sorted(pa["pads"], key=lambda p: (p["name"], round(p["x"], 3), round(p["y"], 3)))
        kb = sorted(pb["pads"], key=lambda p: (p["name"], round(p["x"], 3), round(p["y"], 3)))
        if [p["name"] for p in ka] != [p["name"] for p in kb]:
            diffs.append("%s pad names differ" % r)
            continue
        for p, q in zip(ka, kb):
            tag = "%s pad %s" % (r, p["name"])
            for fld in ("kind", "shape", "layer", "plated"):
                if p[fld] != q[fld]:
                    diffs.append("%s %s %s vs %s" % (tag, fld, p[fld], q[fld]))
            if p["shape"] == "polygon" and q["shape"] == "polygon":
                if not same_cycle(p["points"], q["points"], TOL):
                    diffs.append("%s polygon differs" % tag)
            else:
                for fld in ("x", "y", "w", "h", "radius"):
                    if abs(p[fld] - q[fld]) > TOL:
                        diffs.append("%s %s %.4f vs %.4f" % (tag, fld, p[fld], q[fld]))
            if (p.get("drill") is None) != (q.get("drill") is None) or \
                    (p.get("drill") is not None and abs(p["drill"] - q["drill"]) > TOL):
                diffs.append("%s drill %s vs %s" % (tag, p.get("drill"), q.get("drill")))
        if (pa["courtyard"] is None) != (pb["courtyard"] is None) or (
                pa["courtyard"] and any(abs(x - y) > TOL for x, y in zip(pa["courtyard"], pb["courtyard"]))):
            diffs.append("%s courtyard %s vs %s" % (r, pa["courtyard"], pb["courtyard"]))
    # fixed parts: compare poses of parts both place identically by design (J1, J2): caller passes design
    # net partition
    def partition(c):
        g = {}
        for pin, n in c["pin_net"].items():
            if n is not None:
                g.setdefault(n, set()).add(pin)
        return g
    ga, gb = partition(a), partition(b)
    sa = {frozenset(v): k for k, v in ga.items() if len(v) > 1}
    sb = {frozenset(v): k for k, v in gb.items() if len(v) > 1}
    for s in set(sa) - set(sb):
        diffs.append("net %s %s only in %s" % (sa[s], sorted(s), a["tool"]))
    for s in set(sb) - set(sa):
        diffs.append("net %s %s only in %s" % (sb[s], sorted(s), b["tool"]))
    for s in set(sa) & set(sb):
        na, nb = sa[s], sb[s]
        if na != nb:
            diffs.append("net named %s in %s, %s in %s" % (na, a["tool"], nb, b["tool"]))
    return diffs


def fixed_pose_diffs(a, b, design):
    out = []
    for p in design["parts"]:
        if p.get("fixed") and p["ref"] in a["parts"] and p["ref"] in b["parts"]:
            xa, ya, da = a["parts"][p["ref"]]["pose"]
            xb, yb, db = b["parts"][p["ref"]]["pose"]
            if abs(xa - xb) > TOL_FIX or abs(ya - yb) > TOL_FIX or abs((da - db + 180) % 360 - 180) > TOL_ROT:
                out.append("%s at (%.3f, %.3f, %.1f) vs (%.3f, %.3f, %.1f)" % (p["ref"], xa, ya, da, xb, yb, db))
    return out


# ================================================================ main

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
    if canon.get("apertures"):
        print("   note: %d paste/mask-only pads with no copper were not counted as lands" % len(canon["apertures"]))
    fitted = sorted(r_ for r_, p in canon["parts"].items() if p.get("pose_from") == "fitted")
    if fitted:
        print("   note: the tool's stored origin/rotation does not match the pads for %s; their pose was fitted "
              "from the pads" % ", ".join(fitted))
    if finished:
        if canon["tool"] == "kicad":
            u, why = kicad_unrouted(canon["file"])
            if u is None:
                print("   unrouted: not checked (%s)" % why)
            else:
                print("   unrouted connections (KiCad DRC): %d" % u["unrouted"])
                for line in u["list"][:8]:
                    print("     - " + line)
                if len(u["list"]) > 8:
                    print("     ... %d more" % (len(u["list"]) - 8))
                if u["drc"]:
                    print("   other KiCad DRC findings: " + ", ".join("%s x%d" % kv for kv in sorted(u["drc"].items())))
        else:
            print("   unrouted: tscircuit reports %d port(s) not connected by copper (%d of %d source traces have no "
                  "pcb_trace of their own; routes are shared within a net)" % (
                      len(r["ports_not_connected"]), r["source_traces_without_pcb_trace"], r["source_trace_count"]))
            for line in r["ports_not_connected"][:8]:
                print("     - " + line)
            if len(r["ports_not_connected"]) > 8:
                print("     ... %d more" % (len(r["ports_not_connected"]) - 8))
            if r.get("errors"):
                print("   tscircuit errors in circuit.json: " + ", ".join("%s x%d" % kv for kv in sorted(r["errors"].items())))
    if errs:
        print("FAIL (%s): %d difference(s) from design.json" % (canon["tool"], len(errs)))
        for e in errs:
            print("  - " + e)
    else:
        print("PASS (%s): parts, pads, nets, outline, layers, fixed parts and sides equal design.json%s" % (
            canon["tool"], "; every part inside the outline, no courtyard overlap" if finished else ""))
    return not errs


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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kicad")
    ap.add_argument("--tscircuit")
    ap.add_argument("--tscircuit-json")
    ap.add_argument("--design")
    ap.add_argument("--finished", action="store_true")
    ap.add_argument("--dump")
    a = ap.parse_args()
    design = kitlib.load_design(a.design)
    canons = []
    if a.kicad:
        canons.append(read_kicad(a.kicad, design))
    if a.tscircuit or a.tscircuit_json:
        canons.append(read_tscircuit(a.tscircuit_json or find_circuit_json(a.tscircuit), design))
    if not canons:
        ap.error("give --kicad and/or --tscircuit")
    ok = all([report(c, design, a.finished) for c in canons])
    if len(canons) == 2:
        diffs = compare_canon(canons[0], canons[1])
        diffs += fixed_pose_diffs(canons[0], canons[1], design)
        print("== direct comparison, %s vs %s" % (canons[0]["tool"], canons[1]["tool"]))
        print("   (free parts' positions are not compared: placing them is the layout agents' job)")
        if diffs:
            print("DIFFERENT: %d difference(s)" % len(diffs))
            for d in diffs:
                print("  - " + d)
            ok = False
        else:
            print("EQUAL: same outline, layers, parts, pads in each part's frame, courtyards, fixed parts, nets")
    if a.dump:
        with open(a.dump, "w") as fh:
            json.dump([jsonable(c) for c in canons], fh, indent=1)
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
