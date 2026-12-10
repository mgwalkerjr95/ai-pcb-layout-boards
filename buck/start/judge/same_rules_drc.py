#!/usr/bin/env python3
"""Same-rules DRC: judge a board, from either tool, by the one rule set in design.json (board.test_rules).

    python3 same_rules_drc.py --kicad board.kicad_pcb
    python3 same_rules_drc.py --tscircuit project_dir
    options: --json [PATH]   write the result as JSON (to PATH, or to stdout instead of the text report)
             --rules DIR     the KiCad project whose rules are applied (default: kits/kicad, the KiCad kit;
                             in a run folder's judge/, test_rules.json beside this script, packed from that kit)

Works in a temporary folder and never writes to the board or project it is given:
  --kicad      copies the board's KiCad files (board, project, library tables, .pretty libraries) there;
  --tscircuit  copies the project there (node_modules linked) and runs its own `tsci export -f kicad_pcb`.
Then gives the board the rule kit's rules: the project's constraints and net classes (.kicad_pro), its custom
rules (.kicad_dru) and its board stackup (the (stackup ...) block of its .kicad_pcb). The KiCad kit carries
test_rules exactly: board minimums, Default net class 0.15 mm clearance / 0.15 mm track / 0.6-0.3 mm via, and the
via and plated-hole values as custom rules. Runs `kicad-cli pcb drc --refill-zones --severity-all`.

Prints the violations by type, the unconnected items and a total. A few violation kinds say nothing about the
board's copper and come from the export or the libraries; they are taken out by the explicit filter FILTERS
below, the same for both tools, and every item taken out is counted in the report under its filter's name.
"""
import argparse
import json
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

# The rule kit: the KiCad kit's folder, or (in a run folder's judge/) the same rules packed into one JSON file, so
# that no KiCad project or board file sits inside the project being judged. pack_rules() writes that file.
PACKED_RULES = os.path.join(HERE, "test_rules.json")
RULE_KIT = PACKED_RULES if os.path.exists(PACKED_RULES) else os.path.join(kitlib.KITS, "kicad")

# Explicit filter: (name, why, test). A violation is set aside only if a test below says so.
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
# a pad that has no number and no net, on paste or mask only: "Pad [<no net>] of U1 on F.Paste"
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


def pcbnew_resave(path):
    code = "import pcbnew,sys\nb=pcbnew.LoadBoard(sys.argv[1])\npcbnew.SaveBoard(sys.argv[1], b)\n" \
           "print('copper layers', b.GetCopperLayerCount())\n"
    rc, out = run([kitlib.KICAD_PY, "-c", code, path])
    if rc:
        raise SystemExit("pcbnew could not load %s:\n%s" % (path, out[-2000:]))
    m = re.search(r"copper layers (\d+)", out)
    return int(m.group(1)) if m else None


def load_rules(rules):
    """The rule kit as {"pro": project JSON, "dru": custom rules text or None, "stackup": the (stackup ...) block}.
    rules is a KiCad project folder (one .kicad_pro, its .kicad_pcb and maybe .kicad_dru) or a packed JSON file."""
    if os.path.isfile(rules):
        r = json.load(open(rules))
        return {"pro": r["pro"], "dru": r.get("dru"), "stackup": r["stackup"]}
    pros = [f for f in os.listdir(rules) if f.endswith(".kicad_pro")]
    if len(pros) != 1:
        raise SystemExit("expected one .kicad_pro in %s" % rules)
    base = pros[0][:-len(".kicad_pro")]
    stackup = sexpr_block(open(os.path.join(rules, base + ".kicad_pcb")).read(), "stackup")
    if not stackup:
        raise SystemExit("no stackup in the rule kit's board")
    dru = os.path.join(rules, base + ".kicad_dru")
    return {"pro": json.load(open(os.path.join(rules, base + ".kicad_pro"))),
            "dru": open(dru).read() if os.path.exists(dru) else None, "stackup": stackup}


def pack_rules(rule_dir, out):
    """Write the rule kit of rule_dir as one JSON file (what a run folder's judge/ carries)."""
    r = load_rules(rule_dir)
    r["packed_from"] = os.path.basename(os.path.abspath(rule_dir))
    with open(out, "w") as fh:
        json.dump(r, fh, indent=1)
        fh.write("\n")


def apply_rules(board, rules):
    """Give board (in its own temporary folder) the rule kit's stackup, project rules and custom rules."""
    kit = load_rules(rules)
    stackup = kit["stackup"]
    folder, name = os.path.split(board)
    stem = name[:-len(".kicad_pcb")]
    for ext in (".kicad_pro", ".kicad_dru", ".kicad_prl"):
        if os.path.exists(os.path.join(folder, stem + ext)):
            os.remove(os.path.join(folder, stem + ext))
    layers = pcbnew_resave(board)  # KiCad 10 form, with a (setup ...) section
    text = open(board).read()
    old = sexpr_block(text, "stackup")
    if old:
        text = text.replace(old, stackup, 1)
    else:
        if "\t(setup\n" not in text:
            raise SystemExit("no (setup) section in %s after pcbnew's rewrite" % board)
        text = text.replace("\t(setup\n", "\t(setup\n" + stackup + "\n", 1)
    open(board, "w").write(text)
    pcbnew_resave(board)
    if sexpr_block(open(board).read(), "stackup") is None:
        raise SystemExit("the stackup did not survive pcbnew's rewrite")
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


def prepare_kicad(board, tmp):
    return kitlib.kicad_copy(board, os.path.join(tmp, "board")), {}


def prepare_tscircuit(project, tmp):
    work = os.path.join(tmp, "project")
    os.makedirs(work)
    main = kitlib.tscircuit_copy(project, work)
    dst = os.path.join(tmp, "board")
    os.makedirs(dst)
    out = os.path.join(dst, "export.kicad_pcb")
    code, log, dt = kitlib.tsci(work, "export", main, "-f", "kicad_pcb", "-o", out)
    if not os.path.exists(out):
        raise SystemExit("tsci export wrote no board (exit %d):\n%s" % (code, log[-3000:]))
    ver = re.search(r"\(version (\d+)\)", open(out).read())
    return out, {"tsci_export_exit": code, "tsci_export_seconds": round(dt, 1),
                 "export_file_version": ver.group(1) if ver else None}


def board_counts(board):
    t = open(board).read()
    return {"tracks": len(re.findall(r"^\s*\((segment|arc)\b", t, re.M)),
            "vias": len(re.findall(r"^\s*\(via\b", t, re.M)),
            "zones": len(re.findall(r"^\s*\(zone\b", t, re.M)),
            "footprints": len(re.findall(r"^\s*\(footprint\b", t, re.M))}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--kicad")
    g.add_argument("--tscircuit")
    ap.add_argument("--rules", default=RULE_KIT)
    ap.add_argument("--json", nargs="?", const="-")
    a = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="same_rules_drc_")
    try:
        if a.kicad:
            board, info = prepare_kicad(a.kicad, tmp)
            source = os.path.abspath(a.kicad)
        else:
            board, info = prepare_tscircuit(a.tscircuit, tmp)
            source = os.path.abspath(a.tscircuit)
        layers, rules, classes, custom = apply_rules(board, os.path.abspath(a.rules))
        counts = board_counts(board)
        rpt = os.path.join(tmp, "drc.json")
        rc, out = run([kitlib.CLI, "pcb", "drc", "--format", "json", "--severity-all", "--refill-zones",
                       "-o", rpt, board])
        if not os.path.exists(rpt):
            raise SystemExit("kicad-cli DRC wrote no report:\n" + out[-2000:])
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
        "tool": "kicad" if a.kicad else "tscircuit",
        "source": source,
        "rules_from": os.path.abspath(a.rules),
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
        **info,
        "violations_by_type": dict(sorted(kept.items())),
        "violations": sum(kept.values()),
        "unconnected": len(unconnected),
        "total": sum(kept.values()) + len(unconnected),
        "set_aside_by_filter": set_aside,
        "filters": [{"name": n, "why": w} for n, w, _ in FILTERS],
        "violation_list": kept_list,
    }
    if a.json:
        txt = json.dumps(result, indent=1)
        if a.json == "-":
            print(txt)
            return
        open(a.json, "w").write(txt + "\n")

    print("== same-rules DRC: %s %s" % (result["tool"], source))
    if "tsci_export_exit" in info:
        print("   tsci export -f kicad_pcb: exit %d after %.1f s (file version %s)"
              % (info["tsci_export_exit"], info["tsci_export_seconds"], info["export_file_version"]))
    r = result["rules"]
    print("   rules from %s: clearance %s, track %s, via diameter %s, hole %s, edge %s, hole clearance %s, "
          "hole to hole %s; Default class clearance/track/via/drill %s; plus %s" % (
              a.rules, r["min_clearance"], r["min_track_width"], r["min_via_diameter"],
              r["min_through_hole_diameter"], r["min_copper_edge_clearance"], r["min_hole_clearance"],
              r["min_hole_to_hole"], "/".join(str(v) for v in r["default_netclass"].values()),
              "the custom rules in its .kicad_dru" if result["custom_rules"] else "no custom rules"))
    print("   board: %d copper layers, %d footprints, %d tracks, %d vias, %d zones"
          % (layers or 0, counts["footprints"], counts["tracks"], counts["vias"], counts["zones"]))
    print("   violations by type: %s" % (", ".join("%s x%d" % kv for kv in sorted(kept.items())) or "none"))
    for v in kept_list[:12]:
        print("     - %s: %s | %s" % (v["type"], v["description"], " / ".join(v["items"])[:200]))
    if len(kept_list) > 12:
        print("     ... %d more" % (len(kept_list) - 12))
    print("   unconnected items: %d" % len(unconnected))
    if set_aside:
        for name, kinds in set_aside.items():
            print("   set aside by filter '%s': %s" % (name, ", ".join("%s x%d" % kv for kv in sorted(kinds.items()))))
    else:
        print("   set aside by the filters: nothing")
    print("TOTAL: %d violations + %d unconnected = %d" % (result["violations"], result["unconnected"],
                                                          result["total"]))


if __name__ == "__main__":
    main()
