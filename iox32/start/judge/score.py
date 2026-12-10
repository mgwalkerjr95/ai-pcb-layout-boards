#!/usr/bin/env python3
"""Score a finished round-2 board from either tool: total track length, tracks, vias, copper zones/pours.

    python3 score.py --kicad board.kicad_pcb
    python3 score.py --tscircuit project_dir     (exported to a KiCad board in a temporary folder with the project's
                                                  own `tsci export -f kicad_pcb`, as same_rules_drc.py does)
    python3 score.py --selftest                  (a board with tracks of known length; checks the sums)
    options: --json [PATH]   write the result as JSON (to PATH, or to stdout instead of the text report)

Reads the KiCad board file as text and counts, at the top level of the board (not inside footprints):
  - every (segment ...): length = distance from start to end;
  - every (arc ...): length = radius x swept angle of the circle through its start, mid and end points;
  - track length by copper layer and in total, in mm; track count = segments + arcs;
  - every (via ...); every (zone ...) on a copper layer (a tscircuit pour exports as a filled zone).
Nothing is merged or cleaned: two tracks drawn over each other count twice. Never writes to the board or project.
Ranking among boards that pass (TASK.md): lower total track length first, then fewer vias.
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True  # no __pycache__ beside the script: it may sit inside the project it judges
import kitlib  # noqa: E402


def arc_length(s, m, e):
    """Length of the circular arc from s through m to e (points as (x, y)). Collinear points: the straight line."""
    (x1, y1), (x2, y2), (x3, y3) = s, m, e
    d = 2.0 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-12:
        return math.hypot(x3 - x1, y3 - y1)
    ux = ((x1 * x1 + y1 * y1) * (y2 - y3) + (x2 * x2 + y2 * y2) * (y3 - y1) + (x3 * x3 + y3 * y3) * (y1 - y2)) / d
    uy = ((x1 * x1 + y1 * y1) * (x3 - x2) + (x2 * x2 + y2 * y2) * (x1 - x3) + (x3 * x3 + y3 * y3) * (x2 - x1)) / d
    r = math.hypot(x1 - ux, y1 - uy)
    a1, a2, a3 = (math.atan2(p[1] - uy, p[0] - ux) for p in (s, m, e))
    two_pi = 2.0 * math.pi
    ccw_se = (a3 - a1) % two_pi        # sweep from s to e counter-clockwise
    ccw_sm = (a2 - a1) % two_pi
    sweep = ccw_se if ccw_sm <= ccw_se else two_pi - ccw_se
    return r * sweep


def xy(node, name):
    k = kitlib.kid(node, name)
    return float(k[1]), float(k[2])


def score_kicad_file(path):
    tree = kitlib.parse_sexpr(open(path).read())
    by_layer, n_seg, n_arc = {}, 0, 0
    for node in tree[1:]:
        if not isinstance(node, list) or node[0] not in ("segment", "arc"):
            continue
        layer = kitlib.val(node, "layer")
        if node[0] == "segment":
            (ax, ay), (bx, by) = xy(node, "start"), xy(node, "end")
            ln = math.hypot(bx - ax, by - ay)
            n_seg += 1
        else:
            ln = arc_length(xy(node, "start"), xy(node, "mid"), xy(node, "end"))
            n_arc += 1
        by_layer[layer] = by_layer.get(layer, 0.0) + ln
    vias = len(kitlib.kids(tree, "via"))
    zones = 0
    for z in kitlib.kids(tree, "zone"):
        layers = [kitlib.val(z, "layer")] if kitlib.kid(z, "layer") else []
        if kitlib.kid(z, "layers"):
            layers += kitlib.kid(z, "layers")[1:]
        if any(isinstance(L, str) and L.endswith(".Cu") for L in layers):
            zones += 1
    return {"track_length_mm": round(sum(by_layer.values()), 4),
            "track_length_by_layer_mm": {k: round(v, 4) for k, v in sorted(by_layer.items())},
            "tracks": n_seg + n_arc, "segments": n_seg, "arcs": n_arc, "vias": vias, "zones": zones}


def score(kicad=None, tscircuit=None):
    if kicad:
        r = score_kicad_file(kicad)
        r.update(tool="kicad", source=os.path.abspath(kicad))
        return r
    import same_rules_drc
    tmp = tempfile.mkdtemp(prefix="score_")
    try:
        board, info = same_rules_drc.prepare_tscircuit(tscircuit, tmp)
        r = score_kicad_file(board)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    r.update(tool="tscircuit", source=os.path.abspath(tscircuit), **info)
    return r


def report(r):
    print("== score: %s %s" % (r["tool"], r["source"]))
    if "tsci_export_exit" in r:
        print("   tsci export -f kicad_pcb: exit %d after %.1f s" % (r["tsci_export_exit"], r["tsci_export_seconds"]))
    print("   track length: %.3f mm total; by layer: %s" % (
        r["track_length_mm"], ", ".join("%s %.3f" % kv for kv in r["track_length_by_layer_mm"].items()) or "none"))
    print("   tracks: %d (%d segments, %d arcs); vias: %d; copper zones/pours: %d" % (
        r["tracks"], r["segments"], r["arcs"], r["vias"], r["zones"]))


SELFTEST = r'''
import math, pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.FromMM
def seg(x1, y1, x2, y2, layer):
    t = pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
    t.SetWidth(mm(0.2)); t.SetLayer(layer); b.Add(t)
seg(10, 10, 13, 14, pcbnew.F_Cu)            # 5 mm (3-4-5)
seg(20, 10, 30, 10, pcbnew.B_Cu)            # 10 mm
seg(20, 20, 20, 22.5, pcbnew.B_Cu)          # 2.5 mm
a = pcbnew.PCB_ARC(b)                       # quarter circle, radius 2: pi mm
a.SetStart(pcbnew.VECTOR2I(mm(42), mm(10))); a.SetMid(pcbnew.VECTOR2I(mm(40 + 2 * math.cos(math.pi / 4)), mm(10 + 2 * math.sin(math.pi / 4))))
a.SetEnd(pcbnew.VECTOR2I(mm(40), mm(12))); a.SetWidth(mm(0.2)); a.SetLayer(pcbnew.F_Cu); b.Add(a)
a2 = pcbnew.PCB_ARC(b)                      # three quarters of a circle, radius 1: 1.5 pi mm (sweep > 180 deg)
a2.SetStart(pcbnew.VECTOR2I(mm(51), mm(20))); a2.SetMid(pcbnew.VECTOR2I(mm(49), mm(20)))
a2.SetEnd(pcbnew.VECTOR2I(mm(50), mm(19))); a2.SetWidth(mm(0.2)); a2.SetLayer(pcbnew.B_Cu); b.Add(a2)
for x in (15, 25):
    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(25))); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); b.Add(v)
z = pcbnew.ZONE(b); z.SetLayer(pcbnew.B_Cu)
ol = z.Outline(); ol.NewOutline()
for x, y in ((5, 5), (15, 5), (15, 8), (5, 8)):
    ol.Append(mm(x), mm(y))
b.Add(z)
pcbnew.SaveBoard(sys.argv[1], b)
'''


def selftest():
    want_f = 5.0 + math.pi
    want_b = 10.0 + 2.5 + 1.5 * math.pi
    tmp = tempfile.mkdtemp(prefix="score_selftest_")
    try:
        board = kitlib.kicad_copy(os.path.join(kitlib.KITS, "kicad", "iox32.kicad_pcb"), os.path.join(tmp, "b"))
        r = subprocess.run([kitlib.KICAD_PY, "-c", SELFTEST, board], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("could not draw the test tracks:\n" + r.stdout + r.stderr)
        got = score_kicad_file(board)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    got.update(tool="kicad (self-test board)", source="the KiCad kit plus 3 segments, 2 arcs, 2 vias, 1 zone")
    report(got)
    checks = [
        ("F.Cu length %.4f, by hand 5 + pi = %.4f" % (got["track_length_by_layer_mm"].get("F.Cu", 0), want_f),
         abs(got["track_length_by_layer_mm"].get("F.Cu", 0) - want_f) < 1e-3),
        ("B.Cu length %.4f, by hand 10 + 2.5 + 1.5 pi = %.4f" % (got["track_length_by_layer_mm"].get("B.Cu", 0),
                                                                 want_b),
         abs(got["track_length_by_layer_mm"].get("B.Cu", 0) - want_b) < 1e-3),
        ("total %.4f, by hand %.4f" % (got["track_length_mm"], want_f + want_b),
         abs(got["track_length_mm"] - want_f - want_b) < 1e-3),
        ("tracks %d (want 5), vias %d (want 2), zones %d (want 1)" % (got["tracks"], got["vias"], got["zones"]),
         (got["tracks"], got["vias"], got["zones"]) == (5, 2, 1)),
    ]
    ok = True
    for text, good in checks:
        print("   %s  %s" % ("ok  " if good else "FAIL", text))
        ok &= good
    print("SELFTEST PASS" if ok else "SELFTEST FAIL")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--kicad")
    g.add_argument("--tscircuit")
    g.add_argument("--selftest", action="store_true")
    ap.add_argument("--json", nargs="?", const="-")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    r = score(a.kicad, a.tscircuit)
    if a.json:
        txt = json.dumps(r, indent=1)
        if a.json == "-":
            print(txt)
            return
        open(a.json, "w").write(txt + "\n")
    report(r)


if __name__ == "__main__":
    main()
