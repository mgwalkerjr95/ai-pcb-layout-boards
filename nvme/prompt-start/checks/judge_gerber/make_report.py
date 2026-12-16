#!/usr/bin/env python3
"""Run the checker on both boards and write the three result files.

  make_report.py SCRATCH_DIR

Reads faults_A.json / faults_B.json from SCRATCH_DIR if seed_faults.py has been
run, and crosscheck_gerbonara.json / hand_checks.json from this folder.
Writes ../gerber_check_tscircuit.json, ../gerber_check_kicad.json and ../gerber_check.md.
"""
import json
import os
import sys

import judge

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.dirname(HERE)
BOARDS = [("A", "manifest_A_tscircuit.json", "tscircuit"), ("B", "manifest_B_kicad.json", "kicad")]
LIMITS = os.path.join(HERE, "limits_jlcpcb.json")


NOT_COVERED = [
    "Whether the netlist itself is right (schematic errors, wrong pin numbers, wrong footprints): the intended nets come from each design's own file.",
    "Solder mask (slivers, bridges between pads, openings over tracks), silkscreen over pads, paste volume. Mask and paste are read only to find vias in pads and untented vias.",
    "Impedance, stack-up, return paths, current capacity, thermal relief quality, acid traps, copper balance.",
    "Same-net spacing (JLCPCB lists 0.25 mm) and narrow copper smaller in area than limit x limit (sharp corners are not told apart from tiny slivers).",
    "Annular rings and hole clearances use the finished hole size in the drill file, with no drill or registration tolerance added.",
    "Pads are found as the copper flash centred on the pad position; a pad drawn as a polygon is taken from the polygon under its centre. Pad-to-pad figures cover SMD pads only.",
    "Hole to board edge is reported as a fact; JLCPCB's page gives no general limit for it.",
    "Blind or buried vias, back-drilling, castellated holes, panelisation, assembly (courtyards, part spacing, fiducials).",
    "Gerber features neither board uses: step-and-repeat, block apertures, mirrored or rotated objects. The reader stops with an error on these and on drill coordinates without a decimal point, so nothing is skipped silently.",
    "Round shapes are 96-sided polygons and pass/fail uses a 0.001 mm tolerance, so a value within 0.001 mm of a limit counts as meeting it.",
]


def load(p):
    return json.load(open(p)) if os.path.exists(p) else None


def pf(ok):
    return "n/a" if ok is None else ("pass" if ok else "**FAIL**")


def num(v, note=None):
    if v is None:
        return note or "none"
    return "%.3f" % v


def at(rec):
    if not rec or "from_lower_left" not in rec:
        return ""
    x, y = rec["from_lower_left"]
    return "%s(%.2f, %.2f)" % ((rec["layer"] + " ") if rec.get("layer") else "", x, y)


def worst(per_layer):
    """Worst layer of a per-layer measure -> (record, layer)."""
    vals = [(v["value"], k) for k, v in per_layer.items() if v.get("value") is not None]
    if not vals:
        k = sorted(per_layer)[0]
        return per_layer[k], None
    _, k = min(vals)
    return per_layer[k], k


def cell(rec, extra=""):
    if rec is None:
        return "not present"
    s = "%s %s" % (num(rec.get("value"), rec.get("value_note")), pf(rec.get("ok")))
    w = at(rec)
    if w:
        s += " at " + w
    return s + extra


def main(scratch):
    limdoc = json.load(open(LIMITS))
    L = limdoc["values"]
    cross = load(os.path.join(HERE, "crosscheck_gerbonara.json")) or {}
    hand = load(os.path.join(HERE, "hand_checks.json")) or {}
    res = {}
    for tag, man, folder in BOARDS:
        r = judge.run(os.path.join(HERE, man), LIMITS)
        r["limits"] = limdoc
        faults = load(os.path.join(scratch, "faults_%s.json" % tag))
        r["seeded_faults"] = faults or "not run"
        r["reader_crosscheck_gerbonara"] = cross.get(r["board"], "not run")
        r["hand_checks_of_failures"] = {"note": hand.get("note"), "items": hand.get(r["board"], [])}
        json.dump(r, open(os.path.join(RESULTS, "gerber_check_%s.json" % folder), "w"), indent=1, default=str)
        res[tag] = r
    A, B = res["A"], res["B"]
    rows = []

    def row(name, limit, fa, fb=None):
        fb = fb or fa
        rows.append("| %s | %s | %s | %s |" % (name, limit, fa(A), fb(B)))

    def sect(title):
        rows.append("| **%s** | | | |" % title)

    sect("Connectivity (copper from Gerbers + plated holes, against the intended netlist)")
    row("Intended nets with 2+ pads / pads checked", "", lambda r: "%d / %d" % (
        r["connectivity"]["intended_nets_with_two_or_more_pads"], r["connectivity"]["pads_checked"]))
    row("Opens", "0", lambda r: "%d %s" % (r["connectivity"]["open_count"], pf(r["connectivity"]["open_count"] == 0)))
    row("Shorts", "0", lambda r: "%d %s" % (r["connectivity"]["short_count"], pf(r["connectivity"]["short_count"] == 0)))
    row("Through-hole pads with no plated hole", "0", lambda r: "%d %s" % (
        len(r["connectivity"]["through_hole_pads_with_no_plated_hole_in_drill_file"]),
        pf(not r["connectivity"]["through_hole_pads_with_no_plated_hole_in_drill_file"])))
    row("Nets that open if copper narrower than %.2f mm is removed" % L["min_track_width"], "0", lambda r: "%d %s" % (
        len(r["connectivity"]["after_removing_copper_narrower_than_min_width"]["nets_that_open"]),
        pf(r["connectivity"]["after_removing_copper_narrower_than_min_width"]["ok"])))
    row("Copper pieces touching no pad", "", lambda r: str(r["connectivity"]["copper_pieces_with_no_pad"]))

    sect("Geometry (mm; worst layer shown; position is x, y from the lower-left board corner)")
    g = lambda r: r["geometry"]
    row("Copper spacing, different nets", ">= %.2f" % L["min_spacing"], lambda r: cell(worst(g(r)["copper_spacing_different_nets"])[0]))
    row("SMD pad to SMD pad, different nets", ">= %.2f" % L["smd_pad_to_pad_different_net"],
        lambda r: cell(g(r).get("smd_pad_to_pad"), " (%d pairs under)" % g(r)["smd_pad_to_pad"]["violations"]))
    row("SMD pad to other-net copper", ">= %.2f" % L["pad_to_track"], lambda r: cell(g(r).get("smd_pad_to_other_copper")))
    row("Track width (narrowest drawn track)", ">= %.2f" % L["min_track_width"], lambda r: cell(worst(g(r)["track_width"])[0]))
    row("Copper pieces narrower than the track limit", "0", lambda r: "%d %s" % (
        sum(v["copper_narrower_than_limit"]["count"] for v in g(r)["track_width"].values()),
        pf(sum(v["copper_narrower_than_limit"]["count"] for v in g(r)["track_width"].values()) == 0)))
    row("Via annular ring", ">= %.2f (%.3f preferred)" % (L["via_annular_ring_min"], L["via_annular_ring_preferred"]),
        lambda r: cell(worst(g(r)["annular_ring_via"])[0]))
    row("Via pad diameter (smallest)", ">= %.2f" % L["via_diameter_min"], lambda r: cell(g(r).get("via_pad_diameter")))
    row("Component-hole annular ring", ">= %.2f (%.2f recommended)" % (L["pth_annular_ring_abs_min"], L["pth_annular_ring_recommended"]),
        lambda r: cell(worst(g(r)["annular_ring_component"])[0], " (%d holes under)" % g(r)["annular_ring_component_holes_below_limit"]["count"]))
    row("Smallest via drill", ">= %.2f" % L["via_hole_min"], lambda r: cell(g(r).get("smallest_via_drill")))
    row("Smallest component plated drill", "%.2f to %.1f" % (L["drill_min"], L["drill_max"]), lambda r: cell(g(r).get("smallest_component_plated_drill")))
    row("Smallest non-plated drill", ">= %.2f" % L["npth_min"], lambda r: cell(g(r).get("smallest_nonplated_drill")))
    row("Plated slot width", ">= %.2f, length >= 2 x width" % L["plated_slot_min_width_multilayer"], lambda r: cell(g(r).get("plated_slot_width")))
    hh = lambda k: (lambda r: cell(g(r)["hole_to_hole"].get(k), " (%d pairs under)" % g(r)["hole_to_hole"][k]["violations"]
                                   if k in g(r)["hole_to_hole"] else ""))
    row("Hole to hole, via to via", ">= %.2f" % L["via_hole_to_hole"], hh("via_to_via"))
    row("Hole to hole, component or non-plated hole involved", ">= %.2f" % L["pad_hole_to_hole"], hh("pad_hole_involved"))
    hc = lambda k: (lambda r: cell(g(r)["hole_wall_to_other_copper"].get(k),
                                   " (%d holes under)" % g(r)["hole_wall_to_other_copper"][k]["holes_below_limit"]
                                   if k in g(r)["hole_wall_to_other_copper"] else ""))
    row("Via hole wall to other-net copper, outer", ">= %.2f" % L["via_hole_to_track"], hc("via_outer"))
    row("Via hole wall to other-net copper, inner", ">= %.2f" % L["inner_via_hole_to_copper"], hc("via_inner"))
    row("Component hole wall to other-net copper, outer", ">= %.2f (%.2f recommended)" % (L["pth_to_track_min"], L["pth_to_track_recommended"]), hc("component_outer"))
    row("Component hole wall to other-net copper, inner", ">= %.2f" % L["inner_pth_hole_to_copper"], hc("component_inner"))
    row("Non-plated hole wall to copper, outer", ">= %.2f" % L["npth_to_track"], hc("npth_outer"))
    row("Non-plated hole wall to copper, inner", ">= %.2f" % L["npth_to_track"], hc("npth_inner"))
    row("Copper to board edge", ">= %.2f" % L["copper_to_board_edge_routed"], lambda r: cell(worst(g(r)["copper_to_board_edge"])[0]))
    row("Geometry measures failed", "", lambda r: "%d" % len(r["verdict"]["geometry_failures"]))

    sect("Plain facts")
    f = lambda r: r["facts"]
    row("Outline from the profile layer", "110 x 28", lambda r: "%.2f x %.2f mm, %.1f mm2" % (
        f(r)["outline"]["width_mm"], f(r)["outline"]["height_mm"], f(r)["outline"]["area_mm2"]))
    for ln in judge.LAYERS:
        row("Copper area %s" % ln, "", lambda r, ln=ln: "%.0f mm2 (%.1f %%), %d pieces" % (
            f(r)["copper_area"][ln]["mm2"], f(r)["copper_area"][ln]["percent_of_board"], f(r)["copper_area"][ln]["islands"]))
    row("Plated holes by size (mm: count)", "", lambda r: ", ".join("%s: %d" % kv for kv in f(r)["plated_holes_by_size"].items())
        + " (total %d)" % f(r)["plated_holes"])
    row("Non-plated holes by size", "", lambda r: ", ".join("%s: %d" % kv for kv in f(r)["nonplated_holes_by_size"].items()))
    row("Vias (plated holes with no component pad)", "", lambda r: "%d (design file: %s)" % (f(r)["vias"], f(r)["vias_in_design_file"]))
    row("Via sizes, hole/pad", "", lambda r: ", ".join("%s: %d" % kv for kv in g(r)["via_sizes_measured_hole/pad"].items()))
    row("Vias in the extra-cost size class", "hole 0.2-0.25 with pad < 0.45, or hole < 0.2",
        lambda r: "%d" % g(r)["vias_in_extra_cost_size_class"]["count"])
    row("Via in pad: hole centre inside an SMD pad", "", lambda r: "%d" % f(r)["via_in_pad"]["hole_centre_inside_smd_pad"])
    row("Via in pad: hole overlapping a pad edge", "", lambda r: "%d" % f(r)["via_in_pad"]["hole_overlapping_pad_edge"])
    row("Needs filled and capped vias", "an option to select on 4 layers", lambda r: "yes" if f(r)["via_in_pad"]["needs_filled_and_capped_vias"] else "no")
    row("Via holes with a solder-mask opening, top / bottom", "", lambda r: "%d / %d" % (
        f(r)["via_holes_with_mask_opening"]["top"], f(r)["via_holes_with_mask_opening"]["bottom"]))
    row("Parts top / bottom (design file)", "", lambda r: "%d / %d (total %d%s)" % (
        f(r)["parts"]["top"], f(r)["parts"]["bottom"], f(r)["parts"]["total"],
        ", of which mechanical: " + ", ".join(f(r)["parts"]["not_fitted_or_mechanical"]) if f(r)["parts"]["not_fitted_or_mechanical"] else ""))

    md = []
    md.append("# Gerber check of both boards, one checker\n")
    md.append("Checked on %s with `judge_gerber/judge.py`: the same script, the same limits and the same kinds of "
              "input for both boards (Gerber copper, mask, paste and profile layers, Excellon drills, and the pad-to-net list "
              "from each design's own file). Neither tool's rule checker is used.\n" % limdoc["retrieved"])
    md.append("Limits: JLCPCB, %s, read %s. %s.\n" % (limdoc["source_url"], limdoc["retrieved"], limdoc["applies_to"]))
    md.append("| Measure | Limit | A: tscircuit (NVMe-A1) | B: KiCad (Kestrel A1) |")
    md.append("|---|---|---|---|")
    md.extend(rows)
    md.append("")
    md.append("## Per layer\n")
    md.append("| Layer | Board | Spacing, different nets | Between | Narrowest track | Copper to edge |")
    md.append("|---|---|---|---|---|---|")
    for ln in judge.LAYERS:
        for tag, r in (("A", A), ("B", B)):
            s = r["geometry"]["copper_spacing_different_nets"][ln]
            t = r["geometry"]["track_width"][ln]
            e = r["geometry"]["copper_to_board_edge"][ln]
            md.append("| %s | %s | %s | %s | %s | %s |" % (
                ln, tag, cell(s), " / ".join(s.get("between", [])), cell(t), cell(e)))
    md.append("")
    md.append("## Failures on the unaltered files, checked by hand\n")
    md.append(hand.get("note", "") + "\n")
    for tag, r in (("A", A), ("B", B)):
        md.append("**%s**\n" % r["board"])
        for h in hand.get(r["board"], []):
            md.append("- %s: %s. %s" % (h["finding"], h["verdict"], h["by_hand"]))
        md.append("")
    md.append("## Seeded faults (altered copies in a scratch folder)\n")
    md.append("Each fault is chosen by a fixed rule and applied once (`seed_faults.py`).\n")
    md.append("| Fault | Board | What was changed | Must report | Caught | What the checker said |")
    md.append("|---|---|---|---|---|---|")
    for tag, r in (("A", A), ("B", B)):
        sf = r["seeded_faults"]
        if not isinstance(sf, dict):
            continue
        for x in sf["faults"]:
            w = x["what_was_changed"]
            if "old" in w:
                what = "%s line %d: `%s` -> `%s`" % (w["file"], w["line"], w["old"], w["new"] if isinstance(w["new"], str) else " ".join(w["new"])) \
                    if "new" in w else "%s line %d: `%s` removed" % (w["file"], w["line"], w["old"])
            else:
                what = "%s: added `%s`" % (w["file"], " ".join(w["added_before_M02"]))
            ev = json.dumps(x["evidence"]).replace("|", "/")
            md.append("| %s | %s | %s | %s | %s | %s |" % (x["fault"], tag, what, x["must_report"], "yes" if x["caught"] else "**NO**", ev[:330]))
    md.append("")
    md.append("## Second reader\n")
    md.append("Each copper layer was also rendered with gerbonara, an independent Gerber parser, and compared with the checker's own reader.\n")
    md.append("| Board | Layer | Area, checker (mm2) | Area, gerbonara (mm2) | Area that differs (mm2) | Pieces |")
    md.append("|---|---|---|---|---|---|")
    for tag, r in (("A", A), ("B", B)):
        c = r["reader_crosscheck_gerbonara"]
        if isinstance(c, dict):
            for ln in judge.LAYERS:
                md.append("| %s | %s | %.4f | %.4f | %.5f | %d / %d |" % (
                    tag, ln, c[ln]["area_gerber_py_mm2"], c[ln]["area_gerbonara_mm2"], c[ln]["area_where_images_differ_mm2"],
                    c[ln]["islands_gerber_py"], c[ln]["islands_gerbonara"]))
    md.append("")
    md.append("## Limits used\n")
    for k, v in limdoc["quotes"].items():
        md.append("- %s: %s" % (k, v))
    md.append("\nExtra cost or special option:\n")
    for v in limdoc["extra_cost_or_special_option"]:
        md.append("- " + v)
    md.append("\nDerived:\n")
    for k, v in limdoc["derived_notes"].items():
        md.append("- %s: %s" % (k, v))
    md.append("")
    md.append("## Handled differently between the boards\n")
    for tag, r in (("A", A), ("B", B)):
        md.append("**%s**\n" % r["board"])
        for s in r["inputs"]["special_handling"]:
            md.append("- " + s)
        md.append("")
    md.append("Both: Gerber format 4.6, millimetres, leading zeros omitted; drill files metric with explicit decimal points "
              "(A's header says `METRIC,TZ`, B's `METRIC`; with decimal points zero suppression does not matter). "
              "Each board's Gerber zip was compared byte for byte with its folder: identical.\n")
    md.append("## Not covered\n")
    md.extend("- " + t for t in NOT_COVERED)
    md.append("")
    open(os.path.join(RESULTS, "gerber_check.md"), "w").write("\n".join(md))
    for tag, r in res.items():
        print(tag, r["verdict"])


if __name__ == "__main__":
    main(sys.argv[1])
