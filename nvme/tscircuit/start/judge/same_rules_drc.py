#!/usr/bin/env python3
"""Rule check: judge the board of a tscircuit project by the one rule set in design.json (board.test_rules).

    python3 judge/same_rules_drc.py --tscircuit .  [--rebuild] [--json [PATH]]
    --tscircuit  the project's built Circuit JSON (its dist/<main>/circuit.json when that is newer than every
                 source file; otherwise, or with --rebuild, its own `tsci build` in a temporary copy)
    --json       write the result as JSON (to PATH, or to stdout instead of the text report)

Works in a temporary folder and never writes to the project: the project's own `tsci export` converts the build
into a board file there, the rules of test_rules.json (beside this script) are given to that converted board, and
a design-rule checker checks it. The rules: clearance and track 0.10 mm, via 0.5 / 0.2 mm with a 0.15 mm ring,
copper to the board edge 0.2 mm, hole clearances and hole-to-hole spacing as design.json gives them, and the USB-C
receptacle's own land pattern (its 0.125 mm ring and 0.40 mm hole spacing, for J1's pads only).

Prints the violations by type, the unconnected items and a total. A few kinds of finding say nothing about the
board's copper and come from the conversion; they are set aside by the explicit FILTERS below, and every item set
aside is counted in the report under its filter's name.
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
sys.dont_write_bytecode = True  # no __pycache__ beside the script: it sits inside the project it judges
import kitlib  # noqa: E402

RULES = os.path.join(HERE, "test_rules.json")

FILTERS = [
    ("library links",
     "the board names footprint libraries this check does not load (a tscircuit export names libraries that "
     "exist nowhere); this compares a footprint with its library copy, not the board with the rules",
     lambda v: v["type"] in ("lib_footprint_issues", "lib_footprint_mismatch")),
    ("text sizes",
     "silkscreen and fabrication text height and stroke are not in test_rules",
     lambda v: v["type"] in ("text_height", "text_thickness")),
    ("paste-only pads",
     "a pad with no copper (tscircuit exports a paste aperture as a separate pad with no number); it cannot "
     "break a copper rule, so a finding about it alone is an export artefact",
     lambda v: v.get("items") and all(PASTE_ONLY.search(i.get("description", "")) for i in v["items"])),
]


PASTE_ONLY = re.compile(r"^Pad\s+\[<no net>\] of \S+ on [FB]\.(Paste|Mask)")


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    return r.returncode, r.stdout + r.stderr


def sexpr_block(text, head):
    """The balanced '(head ...)' block of text, or None."""
    i = text.find("(" + head)
    if i < 0:
        return None
    depth, j, inq = 0, i, False
    while j < len(text):
        c = text[j]
        if inq:
            if c == "\\":
                j += 1
            elif c == '"':
                inq = False
        elif c == '"':
            inq = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
        j += 1
    return None


def resave_board(path):
    code = "import pcbnew,sys\nb=pcbnew.LoadBoard(sys.argv[1])\npcbnew.SaveBoard(sys.argv[1], b)\n" \
           "print('copper layers', b.GetCopperLayerCount())\n"
    rc, out = run([kitlib.BOARD_PY, "-c", code, path], timeout=300)
    if rc:
        raise SystemExit("the converted board could not be loaded (%s):\n%s" % (path, out[-2000:]))
    m = re.search(r"copper layers (\d+)", out)
    return int(m.group(1)) if m else None


def apply_rules(board, rules):
    """Give board (in its own temporary folder) the rule kit's stackup, project rules and custom rules."""
    kit = load_rules(rules)
    stackup = kit["stackup"]
    folder, name = os.path.split(board)
    stem = name[:-len(".kicad_pcb")]
    for ext in (".kicad_pro", ".kicad_dru", ".kicad_prl"):
        if os.path.exists(os.path.join(folder, stem + ext)):
            os.remove(os.path.join(folder, stem + ext))
    layers = resave_board(board)
    text = open(board).read()
    old = sexpr_block(text, "stackup")
    if old:
        text = text.replace(old, stackup, 1)
    else:
        if "\t(setup\n" not in text:
            raise SystemExit("no (setup) section in %s after the rewrite" % board)
        text = text.replace("\t(setup\n", "\t(setup\n" + stackup + "\n", 1)
    open(board, "w").write(text)
    resave_board(board)
    if sexpr_block(open(board).read(), "stackup") is None:
        raise SystemExit("the stackup did not survive the rewrite")
    pro = kit["pro"]
    pro.setdefault("meta", {})["filename"] = stem + ".kicad_pro"
    with open(os.path.join(folder, stem + ".kicad_pro"), "w") as fh:
        json.dump(pro, fh, indent=2)
    if kit["dru"] is not None:
        with open(os.path.join(folder, stem + ".kicad_dru"), "w") as fh:
            fh.write(kit["dru"])
    elif os.path.exists(os.path.join(folder, stem + ".kicad_dru")):
        os.remove(os.path.join(folder, stem + ".kicad_dru"))
    return layers, pro["board"]["design_settings"]["rules"], pro["net_settings"]["classes"], kit["dru"] is not None


def prepare_tscircuit(project, tmp, rebuild=False):
    cj = kitlib.tscircuit_circuit_json(project, rebuild)
    work = os.path.join(tmp, "project")
    os.makedirs(work)
    kitlib.tscircuit_copy(project, work)
    shutil.copy2(cj, os.path.join(work, "board.circuit.json"))
    dst = os.path.join(tmp, "board")
    os.makedirs(dst)
    out = os.path.join(dst, "export.kicad_pcb")
    code, log, dt = kitlib.tsci(work, "export", "board.circuit.json", "-f", "kicad_pcb", "-o", out)
    if not os.path.exists(out):
        raise SystemExit("tsci export wrote no board (exit %d):\n%s" % (code, log[-3000:]))
    text, fixed = fix_drill_offsets(open(out).read())
    text, rounded = fix_rounded_hole_pads(text, json.load(open(cj)))
    with open(out, "w") as fh:
        fh.write(text)
    ver = re.search(r"\(version (\d+)\)", text)
    return out, {"tsci_export_exit": code, "tsci_export_seconds": round(dt, 1),
                 "export_file_version": ver.group(1) if ver else None, "drill_offsets_fixed": fixed,
                 "rounded_hole_pads_fixed": rounded}


def fix_rounded_hole_pads(text, circuit):
    """tsci's board export (0.1.2511) drops the corner radius of a plated hole's rectangular pad
    (pill_hole_with_rect_pad and its rotated form, rect_border_radius) and writes a square-cornered pad: more
    copper than the design has, so tracks that clear the real pad can fail clearance at its corners. Gives each such
    pad its rounding back (an oval when the radius is half the short side). Returns (text, pads fixed)."""
    names = {e["source_component_id"]: e["name"] for e in circuit if e.get("type") == "source_component"}
    comp = {e["pcb_component_id"]: names.get(e.get("source_component_id")) for e in circuit
            if e.get("type") == "pcb_component"}
    want = {}
    for e in circuit:
        if e.get("type") == "pcb_plated_hole" and e.get("rect_border_radius") and e.get("pad_shape", "rect") == "rect":
            pins = [h[3:] for h in e.get("port_hints", []) if re.match(r"^pin\d+$", str(h))]
            short = min(e["rect_pad_width"], e["rect_pad_height"])
            if pins and comp.get(e.get("pcb_component_id")):
                want[(comp[e["pcb_component_id"]], pins[0])] = min(0.5, e["rect_border_radius"] / short)
    n = [0]
    out, pos = [], 0
    for a, b in footprint_spans(text):
        block = text[a:b]
        r = re.search(r'\(property "Reference" "([^"]*)"', block)
        ref = r.group(1) if r else None

        def pad(pm, ref=ref):
            ratio = want.get((ref, pm.group(1)))
            if ratio is None:
                return pm.group(0)
            n[0] += 1
            if ratio >= 0.5 - 1e-9:
                return pm.group(0).replace(" thru_hole rect", " thru_hole oval", 1)
            return (pm.group(0).replace(" thru_hole rect", " thru_hole roundrect", 1)
                    + "\n      (roundrect_rratio %.4f)" % ratio)
        block = re.sub(r'\(pad "(\d+)" thru_hole rect\s*\(at [^)]*\)\s*\(size [^)]*\)', pad, block)
        out.append(text[pos:a])
        out.append(block)
        pos = b
    out.append(text[pos:])
    return "".join(out), n[0]


def footprint_spans(text):
    """(start, end) of every top-level (footprint ...) block of a converted board."""
    out = []
    for m in re.finditer(r'\n  \(footprint\b', text):
        a = m.start() + 1
        depth, i = 0, a
        while True:
            c = text[i]
            if c == '"':
                i += 1
                while text[i] != '"':
                    i += 2 if text[i] == "\\" else 1
            elif c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        out.append((a, i + 1))
    return out


def fix_drill_offsets(text):
    """tsci's board export (0.1.2511) gets plated holes that sit off their pad's centre wrong. circuit.json puts the
    pad's copper at the pad position and the hole at hole_offset from it; the export writes the pad position as the
    board file's pad position, which the board file takes as the HOLE position, and the offset in board axes, which
    the board file takes as the COPPER's offset in the pad's own (turned) axes. So the copper and the hole trade
    places, and on a turned pad the hole also moves sideways (J1's two rear shield pads: 0.14 mm). This moves the
    pad position onto the hole and writes the copper's offset in the pad's axes, so the converted board has copper
    and hole where circuit.json has them. Returns (text, pads fixed)."""
    pad_re = re.compile(r'(\(pad "[^"]*" thru_hole \w+\s*\(at )(\S+) (\S+) (\S+)(\)(?:(?!\(pad ).)*?\(offset )(\S+) (\S+)\)',
                        re.S)
    n = [0]

    def rk(x, y, deg):
        # the board file's turn of a vector by deg (counter-clockwise on screen, y down)
        r = math.radians(deg)
        return x * math.cos(r) + y * math.sin(r), -x * math.sin(r) + y * math.cos(r)

    out, pos = [], 0
    for a, b in footprint_spans(text):
        block = text[a:b]
        fm = re.search(r"^    \(at (\S+) (\S+)(?: (\S+))?\)", block, re.M)
        f = float(fm.group(3) or 0) if fm else 0.0

        def fix(m):
            bx, by = float(m.group(6)), float(m.group(7))
            if abs(bx) < 1e-12 and abs(by) < 1e-12:
                return m.group(0)
            n[0] += 1
            px, py, ang = float(m.group(2)), float(m.group(3)), float(m.group(4))
            dx, dy = rk(bx, by, -f)                 # the hole's offset in the footprint's own axes
            lx, ly = rk(-bx, -by, -ang)             # the copper's offset from the hole, in the pad's axes
            z = lambda v: 0.0 if abs(v) < 1e-9 else v
            return "%s%.6f %.6f %s%s%.6f %.6f)" % (m.group(1), z(px + dx), z(py + dy), m.group(4), m.group(5),
                                                    z(lx), z(ly))
        block = pad_re.sub(fix, block)
        out.append(text[pos:a])
        out.append(block)
        pos = b
    out.append(text[pos:])
    return "".join(out), n[0]


def board_counts(board):
    t = open(board).read()
    return {"tracks": len(re.findall(r"^\s*\((segment|arc)\b", t, re.M)),
            "vias": len(re.findall(r"^\s*\(via\b", t, re.M)),
            "zones": len(re.findall(r"^\s*\(zone\b", t, re.M)),
            "footprints": len(re.findall(r"^\s*\(footprint\b", t, re.M))}

def load_rules(rules):
    """The packed rule set: {"pro": project settings, "dru": custom rules text or None, "stackup": layer stack}."""
    r = json.load(open(rules))
    return {"pro": r["pro"], "dru": r.get("dru"), "stackup": r["stackup"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tscircuit", required=True)
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--rules", default=RULES)
    ap.add_argument("--json", nargs="?", const="-")
    a = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="rule_check_")
    try:
        board, info = prepare_tscircuit(a.tscircuit, tmp, a.rebuild)
        source = os.path.abspath(a.tscircuit)
        layers, rules, classes, custom = apply_rules(board, os.path.abspath(a.rules))
        counts = board_counts(board)
        rpt = os.path.join(tmp, "report.json")
        rc, out = run([kitlib.CHECK_CLI, "pcb", "drc", "--format", "json", "--severity-all", "--refill-zones",
                       "-o", rpt, board], timeout=900)
        if not os.path.exists(rpt):
            raise SystemExit("the rule check wrote no report:\n" + out[-2000:])
        drc = json.load(open(rpt))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    kept, set_aside = {}, {}
    kept_list = []
    for v in drc.get("violations", []):
        hit = next((f for f in FILTERS if f[2](v)), None)
        if hit:
            set_aside.setdefault(hit[0], {}).setdefault(v["type"], 0)
            set_aside[hit[0]][v["type"]] += 1
        else:
            kept[v["type"]] = kept.get(v["type"], 0) + 1
            kept_list.append({"type": v["type"], "severity": v.get("severity"), "description": v.get("description"),
                              "items": [i.get("description") for i in v.get("items", [])]})
    unconnected = drc.get("unconnected_items", [])
    default = next((c for c in classes if c["name"] == "Default"), {})
    result = {
        "tool": "tscircuit",
        "source": source,
        "rules": {"min_clearance": rules.get("min_clearance"), "min_track_width": rules.get("min_track_width"),
                  "min_via_diameter": rules.get("min_via_diameter"),
                  "min_through_hole_diameter": rules.get("min_through_hole_diameter"),
                  "min_copper_edge_clearance": rules.get("min_copper_edge_clearance"),
                  "min_hole_clearance": rules.get("min_hole_clearance"),
                  "min_hole_to_hole": rules.get("min_hole_to_hole"),
                  "default_netclass": {k: default.get(k) for k in ("clearance", "track_width", "via_diameter",
                                                                    "via_drill")}},
        "custom_rules": custom,
        "copper_layers": layers,
        "board": counts,
        "export": info,
        "violations_by_type": dict(sorted(kept.items())),
        "violations": sum(kept.values()),
        "unconnected": len(unconnected),
        "total": sum(kept.values()) + len(unconnected),
        "set_aside_by_filter": set_aside,
        "filters": [{"name": n, "why": w} for n, w, _ in FILTERS],
        "violation_list": kept_list,
        "unconnected_list": [" / ".join(i.get("description", "") for i in u.get("items", [])) for u in unconnected],
    }
    if a.json:
        txt = json.dumps(result, indent=1)
        if a.json == "-":
            print(txt)
            return
        open(a.json, "w").write(txt + "\n")

    print("== rule check: tscircuit %s" % source)
    print("   tsci export: exit %d after %.1f s" % (info["tsci_export_exit"], info["tsci_export_seconds"]))
    if info.get("drill_offsets_fixed"):
        print("   hole offsets put back in the pad's axes on %d turned pad(s) (an export error; see fix_drill_offsets)"
              % info["drill_offsets_fixed"])
    if info.get("rounded_hole_pads_fixed"):
        print("   corner rounding given back to %d plated-hole pad(s) (an export error; see fix_rounded_hole_pads)"
              % info["rounded_hole_pads_fixed"])
    r = result["rules"]
    print("   rules: clearance %s, track %s, via diameter %s, hole %s, edge %s, hole clearance %s, hole to hole %s; "
          "default clearance/track/via/drill %s; plus %s" % (
              r["min_clearance"], r["min_track_width"], r["min_via_diameter"], r["min_through_hole_diameter"],
              r["min_copper_edge_clearance"], r["min_hole_clearance"], r["min_hole_to_hole"],
              "/".join(str(v) for v in r["default_netclass"].values()),
              "the custom rules" if result["custom_rules"] else "no custom rules"))
    print("   converted board: %d copper layers, %d parts, %d tracks, %d vias, %d zones"
          % (layers or 0, counts["footprints"], counts["tracks"], counts["vias"], counts["zones"]))
    print("   violations by type: %s" % (", ".join("%s x%d" % kv for kv in sorted(kept.items())) or "none"))
    for v in kept_list[:12]:
        print("     - %s: %s | %s" % (v["type"], v["description"], " / ".join(v["items"])[:200]))
    if len(kept_list) > 12:
        print("     ... %d more" % (len(kept_list) - 12))
    print("   unconnected items: %d" % len(unconnected))
    for line in result["unconnected_list"][:12]:
        print("     - " + line[:200])
    if len(unconnected) > 12:
        print("     ... %d more" % (len(unconnected) - 12))
    if set_aside:
        for name, kinds in set_aside.items():
            print("   set aside by filter '%s': %s" % (name, ", ".join("%s x%d" % kv for kv in sorted(kinds.items()))))
    else:
        print("   set aside by the filters: nothing")
    print("TOTAL: %d violations + %d unconnected = %d" % (result["violations"], result["unconnected"],
                                                          result["total"]))


if __name__ == "__main__":
    main()
