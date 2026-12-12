#!/usr/bin/env python3
"""Referee: prove a KiCad board is the circuit and land patterns of design.json.

    python3 referee.py --kicad board.kicad_pcb [--finished] [--design PATH] [--dump PATH]
    --finished   also require every free part inside the outline, clear of the keep-out areas, with no courtyard
                 overlap; and report what KiCad finds unrouted

The board is read into one canonical form, in design.json's frame (mm, +y up, origin at the outline's lower-left
corner, each pad in its part's own frame at rotation 0), and compared with design.json:
  - the same references;
  - for each part, the same pads: name, position in the part frame, size, shape, corner radius, drill (round or
    oval, with its offset), plating, and copper side (a mirrored land pattern fails here: its pads land in the
    wrong places);
  - the same courtyard;
  - each pad on the same net: the pads are split into the same groups as design.json's nets, and each group
    carries the design.json name exactly (a leading '/' from a KiCad local label is dropped); the no-connect
    pins are on no net;
  - a rectangular outline of the same size; 4 copper layers; the fixed parts (J1 USB-C, J2 M.2 socket, H1
    standoff) where design.json fixes them; all parts on the top side.
  - non-plated holes are compared like pads (position, size, drill, not plated) and are on no net.
With --finished: every part that is not fixed lies inside the outline (its courtyard), outside every keep-out
area of design.json (board.keepouts: no courtyard area inside it), and no two courtyards overlap. (J1's courtyard
reaches past the left edge by design: the receptacle overhangs the edge; fixed parts are only checked for being
where design.json fixes them.)
The part's position and rotation are found from its pads (a least-squares fit of the design pads, rotation only,
no mirror), so the result does not depend on how KiCad stores its origin. Prints PASS or FAIL and every
difference. Exit code 1 on FAIL.
"""
import argparse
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
                nums = [float(x) for x in dr[1:] if isinstance(x, str) and re.match(r"^-?[\d.]+$", x)]
                if "oval" in dr and len(nums) >= 2:
                    q["drill"] = [nums[0], nums[1]]
                else:
                    q["drill"] = nums[0] if nums else None
                off = kitlib.kid(dr, "offset")
                if off is not None:
                    q["drill_offset"] = [float(off[1]), -float(off[2])]   # pad frame, y up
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
                       capture_output=True, text=True, timeout=900)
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


# ================================================================ comparison with design.json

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
        if True:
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
    ap.add_argument("--kicad", required=True)
    ap.add_argument("--design")
    ap.add_argument("--finished", action="store_true")
    ap.add_argument("--dump")
    a = ap.parse_args()
    design = kitlib.load_design(a.design)
    canon = read_kicad(a.kicad, design)
    ok = report(canon, design, a.finished)
    if a.dump:
        with open(a.dump, "w") as fh:
            json.dump([jsonable(canon)], fh, indent=1)
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
