#!/usr/bin/env python3
"""Intended netlist of a KiCad board -> the checker's common netlist format.

Run with KiCad's own Python (pcbnew), on a scratch copy of the .kicad_pcb:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
      netlist_kicad.py copy/Kestrel.kicad_pcb out.json

Only footprint pads and their net names are read. Tracks, vias and zones are
not read for connectivity (vias are only counted, as a plain fact).

Coordinates: KiCad board files are Y down. KiCad's Gerber and drill export
writes Y negated (no other offset, "SameCoordinates,Original"), so x' = x,
y' = -y.
"""
import json
import sys
from collections import Counter

import pcbnew


def mm(v):
    return round(pcbnew.ToMM(v), 6)


def main(src, dst):
    b = pcbnew.LoadBoard(src)
    cu = [("L1", pcbnew.F_Cu), ("L2", pcbnew.In1_Cu), ("L3", pcbnew.In2_Cu), ("L4", pcbnew.B_Cu)]
    pads, comps, ties = [], [], []
    skipped_no_copper = 0
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        side = "bottom" if fp.IsFlipped() else "top"
        attrs = fp.GetAttributes()
        comps.append(dict(ref=ref, side=side,
                          exclude_from_bom=bool(attrs & pcbnew.FP_EXCLUDE_FROM_BOM),
                          exclude_from_pos=bool(attrs & pcbnew.FP_EXCLUDE_FROM_POS_FILES),
                          board_only=bool(attrs & pcbnew.FP_BOARD_ONLY),
                          dnp=bool(attrs & pcbnew.FP_DNP) if hasattr(pcbnew, "FP_DNP") else False,
                          n_pads=len(list(fp.Pads()))))
        if hasattr(fp, "IsNetTie") and fp.IsNetTie():
            ties.append(ref)
        for pad in fp.Pads():
            a = pad.GetAttribute()
            layers = [n for n, l in cu if pad.IsOnLayer(l)]
            pos = pad.GetPosition()
            drill = pad.GetDrillSize()
            if a == pcbnew.PAD_ATTRIB_NPTH:
                kind = "npth"
            elif a == pcbnew.PAD_ATTRIB_PTH:
                kind = "pth"
            else:
                kind = "smd"
            net = pad.GetNetname() or None
            # copper centre can differ from the anchor when the pad has an offset
            probes = [[mm(pos.x), -mm(pos.y)]]
            for n, l in cu:
                if pad.IsOnLayer(l):
                    try:
                        sp = pad.ShapePos(l)
                    except TypeError:
                        sp = pad.ShapePos()
                    q = [mm(sp.x), -mm(sp.y)]
                    if q not in probes:
                        probes.append(q)
            if kind == "pth":
                layers = [l for l in layers if l in ("L1", "L4")]
            if kind == "smd" and not layers:
                skipped_no_copper += 1  # paste-only / mask-only aperture pads carry no copper
                continue
            try:
                size = pad.GetSize(pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu)
            except TypeError:
                size = pad.GetSize()
            pads.append(dict(ref=ref, pin=pad.GetNumber(), net=net, kind=kind,
                             layers=[] if kind == "npth" else layers,
                             x=probes[0][0], y=probes[0][1], probes=probes,
                             drill=[mm(drill.x), mm(drill.y)] if drill.x else None,
                             size=[mm(size.x), mm(size.y)]))
    vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
    vs = Counter()
    for v in vias:
        try:
            w = v.GetWidth(pcbnew.F_Cu)
        except TypeError:
            w = v.GetWidth()
        vs["%g/%g" % (mm(v.GetDrillValue()), mm(w))] += 1
    out = dict(
        format="judge-netlist-1",
        source=src,
        coordinate_note="KiCad board x kept, y negated, to match KiCad's Gerber export",
        pads=pads,
        components=comps,
        design_counts=dict(vias=len(vias), via_sizes=dict(vs)),
        net_ties=ties,
        design_vias=[dict(x=mm(v.GetPosition().x), y=-mm(v.GetPosition().y), drill=mm(v.GetDrillValue()),
                          net=v.GetNetname()) for v in vias],
        design_vias_note="used only by seed_faults.py to pick which hole to remove; the checker never reads it",
        pads_skipped_no_copper_layer=skipped_no_copper,
    )
    json.dump(out, open(dst, "w"), indent=1)
    nets = Counter(p["net"] for p in pads if p["net"])
    print("pads %d (smd %d, pth %d, npth %d), nets %d, pads without net %d, footprints %d, net ties %s" % (
        len(pads), sum(p["kind"] == "smd" for p in pads), sum(p["kind"] == "pth" for p in pads),
        sum(p["kind"] == "npth" for p in pads), len(nets),
        sum(1 for p in pads if not p["net"] and p["kind"] != "npth"), len(comps), ties))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
