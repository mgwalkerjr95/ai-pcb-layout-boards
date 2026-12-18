#!/usr/bin/env python3
"""Neutral fabrication-file checker: same script, same limits, for every board.

  judge.py MANIFEST.json --limits limits_jlcpcb.json --out result.json [--root DIR]

Inputs are only what a fabricator gets (Gerber copper/mask/paste/profile and
Excellon drills) plus the intended netlist in the common format written by
netlist_tscircuit.py / netlist_kicad.py (pad position, layer, net name).

1. Connectivity: each copper layer is rendered to polygons (dark adds, clear
   removes, in file order). Every separate polygon is one copper island. A
   plated hole joins the islands it touches on all layers. The resulting copper
   nets are compared with the intended nets at the pad positions.
2. Geometry: measured on the rendered copper and holes against the limits file.
3. Plain facts for a comparison table.

Single process, no threads.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict

import shapely
from shapely import STRtree
from shapely.geometry import LineString, Point
from shapely.ops import nearest_points, polygonize, unary_union
from shapely.prepared import prep

from gerber import EMPTY, GerberFile, only_area, polys_of, read_excellon

TOL = 0.001          # mm: measurement tolerance used for pass/fail (round shapes are 96-gons)
SEARCH = 1.0         # mm: spacing search radius; wider gaps are reported as "> SEARCH"
LAYERS = ["L1", "L2", "L3", "L4"]
OUTER = ("L1", "L4")


def r4(v):
    return None if v is None else round(float(v), 4)


def pt(p):
    return [round(p.x, 4), round(p.y, 4)]


def opening(g, r):
    """Remove everything narrower than 2r."""
    return only_area(g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8))


class UF:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, a):
        p = self.p
        while p[a] != a:
            p[a] = p[p[a]]
            a = p[a]
        return a

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[ra] = rb


class Layer:
    def __init__(self, name, path):
        self.name = name
        self.path = path
        self.gf = GerberFile(path)
        self.image = self.gf.image()
        self.set_image(self.image)

    def set_image(self, img):
        self.islands = polys_of(img)
        self.tree = STRtree(self.islands) if self.islands else None
        self._bnd = {}

    def boundary(self, k):
        if k not in self._bnd:
            self._bnd[k] = self.islands[k].boundary
        return self._bnd[k]

    def at(self, geom):
        """Indices of islands touching geom."""
        if self.tree is None:
            return []
        return [int(i) for i in self.tree.query(geom, predicate="intersects")]

    def near(self, geom, dist):
        if self.tree is None:
            return []
        return [int(i) for i in self.tree.query(geom, predicate="dwithin", distance=dist)]


class Board:
    def __init__(self, manifest, root=None):
        self.m = manifest
        self.root = root or manifest["root"]
        self.t0 = time.time()
        f = lambda n: os.path.join(self.root, n)
        self.layers = [Layer(n, f(manifest["copper"][n])) for n in LAYERS]
        self.plated, self.nonplated, self.drill_notes = [], [], {}
        for n in manifest["plated_drills"]:
            h, notes = read_excellon(f(n), True)
            self.plated += h
            self.drill_notes[n] = notes
        for n in manifest["nonplated_drills"]:
            h, notes = read_excellon(f(n), False)
            self.nonplated += h
            self.drill_notes[n] = notes
        self.profile = GerberFile(f(manifest["profile"]))
        self.mask = {s: GerberFile(f(p)) for s, p in manifest.get("mask", {}).items()}
        self.paste = {s: GerberFile(f(p)) for s, p in manifest.get("paste", {}).items()}
        self.mask_img = {s: g.image() for s, g in self.mask.items()}
        self.paste_img = {s: g.image() for s, g in self.paste.items()}
        self.net = json.load(open(manifest["netlist"]))
        self.outline()
        self.connect()

    # ------------------------------------------------------------ outline
    def outline(self):
        lines = [o.center for o in self.profile.objects if o.kind == "draw" and o.center is not None]
        if not lines:
            raise SystemExit("profile layer has no drawn outline")
        polys = list(polygonize(unary_union(lines)))
        if not polys:
            raise SystemExit("profile outline is not closed")
        polys.sort(key=lambda p: -p.area)
        board = polys[0]
        for p in polys[1:]:
            if board.contains(p.representative_point()):
                board = board.difference(p)   # inner cut-outs
        self.board_poly = board
        self.edge = board.boundary
        self.bx0, self.by0, self.bx1, self.by1 = board.bounds
        self.profile_pen = sorted({o.width for o in self.profile.objects if o.kind == "draw"})

    def rel(self, xy):
        """Position measured from the lower-left corner of the outline box."""
        return [round(xy[0] - self.bx0, 3), round(xy[1] - self.by0, 3)]

    def where(self, p, layer=None):
        xy = pt(p) if not isinstance(p, (list, tuple)) else [round(p[0], 4), round(p[1], 4)]
        d = {"file_xy": xy, "from_lower_left": self.rel(xy)}
        if layer:
            d["layer"] = layer
        return d

    # ------------------------------------------------------------ connectivity
    def connect(self):
        self.off = []
        n = 0
        for L in self.layers:
            self.off.append(n)
            n += len(L.islands)
        self.n_nodes = n
        self.uf = UF(n)
        self.hole_nodes = []
        for h in self.plated:
            shp = h.shape()
            nodes = []
            for li, L in enumerate(self.layers):
                nodes += [self.off[li] + k for k in L.at(shp)]
            for a in nodes[1:]:
                self.uf.union(nodes[0], a)
            self.hole_nodes.append(nodes)
        # pads -> nodes
        self.pads = [p for p in self.net["pads"] if p["kind"] != "npth"]
        self.pad_nodes = []
        self.pad_missing = []
        for p in self.pads:
            nodes = []
            for ln in p["layers"]:
                li = LAYERS.index(ln)
                L = self.layers[li]
                hit = []
                for q in p.get("probes") or [[p["x"], p["y"]]]:
                    hit = L.at(Point(q[0], q[1]))
                    if hit:
                        break
                if hit:
                    nodes.append(self.off[li] + hit[0])
                else:
                    self.pad_missing.append((p, ln))
            self.pad_nodes.append(nodes)

    def node_layer(self, node):
        li = max(i for i in range(4) if self.off[i] <= node)
        return li, node - self.off[li]

    def pad_name(self, p):
        return "%s.%s" % (p["ref"], p["pin"])

    def pad_net(self, p):
        return p["net"] or "unconnected-(%s)" % self.pad_name(p)

    def compare(self):
        uf = self.uf
        net_roots = defaultdict(lambda: defaultdict(list))   # net -> root -> [(pad, layer)]
        root_nets = defaultdict(lambda: defaultdict(list))   # root -> net -> [(pad, node)]
        for p, nodes in zip(self.pads, self.pad_nodes):
            net = self.pad_net(p)
            for nd in nodes:
                r = uf.find(nd)
                net_roots[net][r].append((p, nd))
                root_nets[r][net].append((p, nd))
        self.root_label = {r: "+".join(sorted(v)) for r, v in root_nets.items()}
        members = defaultdict(list)
        for nd in range(self.n_nodes):
            members[uf.find(nd)].append(nd)
        self.members = members

        opens = []
        for net, roots in sorted(net_roots.items()):
            if len(roots) < 2:
                continue
            pieces = sorted(roots.items(), key=lambda kv: -len(kv[1]))
            main_root = pieces[0][0]
            rec = {"net": net, "pieces": len(pieces), "detail": []}
            for r, plist in pieces[1:]:
                names = sorted({self.pad_name(p) for p, _ in plist})
                p0, nd0 = plist[0]
                gap = self.nearest_gap(members[main_root], members[r])
                stacked = self.stacked_without_hole(main_root, r)
                rec["detail"].append({
                    "separated_pads": names[:12], "n_pads": len(names),
                    "pad_at": self.where([p0["x"], p0["y"]], LAYERS[self.node_layer(nd0)[0]]),
                    "nearest_same_layer_gap": gap,
                    "stacked_pads_without_plated_hole": stacked,
                })
            opens.append(rec)
        for p, ln in self.pad_missing:
            opens.append({"net": self.pad_net(p), "pieces": None,
                          "detail": [{"pad_has_no_copper": self.pad_name(p),
                                      "pad_at": self.where([p["x"], p["y"]], ln)}]})

        shorts = []
        for r, nets in root_nets.items():
            if len(nets) < 2:
                continue
            names = sorted(nets)
            rec = {"nets": names, "examples": {}, "same_island_contacts": []}
            for n in names:
                p, nd = nets[n][0]
                rec["examples"][n] = {"pad": self.pad_name(p), "at": self.where([p["x"], p["y"]], LAYERS[self.node_layer(nd)[0]])}
            # where: pads of different nets sitting on the very same island
            by_node = defaultdict(dict)
            for n in names:
                for p, nd in nets[n]:
                    by_node[nd].setdefault(n, p)
            for nd, d in by_node.items():
                if len(d) > 1:
                    li, k = self.node_layer(nd)
                    items = sorted(d.items())
                    best = None
                    for i in range(len(items)):
                        for j in range(i + 1, len(items)):
                            a, b = items[i][1], items[j][1]
                            dist = math.hypot(a["x"] - b["x"], a["y"] - b["y"])
                            if best is None or dist < best[0]:
                                best = (dist, items[i], items[j])
                    _, (na, pa), (nb, pb) = best
                    rec["same_island_contacts"].append({
                        "layer": LAYERS[li], "nets_on_island": sorted(d),
                        "closest_pads": [self.pad_name(pa), self.pad_name(pb)],
                        "between": [self.where([pa["x"], pa["y"]]), self.where([pb["x"], pb["y"]])]})
            if not rec["same_island_contacts"]:
                rec["note"] = "nets meet through plated holes, not on one island"
            shorts.append(rec)
        shorts.sort(key=lambda s: s["nets"])
        unlabeled = [r for r in members if r not in root_nets]
        return opens, shorts, len(net_roots), len(unlabeled)

    def nearest_gap(self, nodes_a, nodes_b):
        best = None
        by_a, by_b = defaultdict(list), defaultdict(list)
        for nd in nodes_a:
            li, k = self.node_layer(nd)
            by_a[li].append(k)
        for nd in nodes_b:
            li, k = self.node_layer(nd)
            by_b[li].append(k)
        for li in by_a:
            if li not in by_b:
                continue
            L = self.layers[li]
            ga = [L.islands[k] for k in by_a[li]]
            tree = STRtree(ga)
            for k in by_b[li]:
                g = L.islands[k]
                idx, dist = tree.query_nearest(g, return_distance=True, all_matches=False)
                if len(idx) and (best is None or dist[0] < best[0]):
                    best = (float(dist[0]), li, ga[int(idx[0])], g)
        if best is None:
            return None
        a, b = nearest_points(best[2], best[3])
        mid = Point((a.x + b.x) / 2, (a.y + b.y) / 2)
        return {"gap_mm": r4(best[0]), **self.where(mid, LAYERS[best[1]])}

    def stacked_without_hole(self, ra, rb):
        """Round flashes with one centre on different layers that belong to the two pieces."""
        if not hasattr(self, "_flash_index"):
            idx = defaultdict(list)
            for li, L in enumerate(self.layers):
                for o in L.gf.objects:
                    if o.kind == "flash" and o.dark:
                        hit = L.at(Point(o.p0))
                        if hit:
                            idx[(round(o.p0[0], 3), round(o.p0[1], 3))].append((li, self.off[li] + hit[0]))
            self._flash_index = idx
        out = []
        for c, items in self._flash_index.items():
            roots = {self.uf.find(nd) for _, nd in items}
            if ra in roots and rb in roots:
                out.append(self.where(list(c)))
        return out[:6]

    # ------------------------------------------------------------ hole classes
    def classify_holes(self):
        pth_pads = [p for p in self.net["pads"] if p["kind"] == "pth"]
        self.hole_class = []
        used = set()
        for h in self.plated:
            ax = h.axis()
            cls = "via"
            for i, p in enumerate(pth_pads):
                if ax.distance(Point(p["x"], p["y"])) <= h.d / 2:
                    cls = "component"
                    used.add(i)
                    break
            if h.is_slot:
                cls = "component"
            self.hole_class.append(cls)
        missing = [p for i, p in enumerate(pth_pads) if i not in used]
        np_pads = [p for p in self.net["pads"] if p["kind"] == "npth"]
        np_missing = [p for p in np_pads
                      if not any(h.axis().distance(Point(p["x"], p["y"])) <= h.d / 2 for h in self.nonplated)]
        return missing, np_missing

    # ------------------------------------------------------------ lands
    def find_lands(self):
        """Copper land of every SMD pad: the flashed (or small region) object under its centre."""
        self.lands = {"L1": [], "L4": []}       # (geom, pad, root)
        n_none = 0
        src = Counter()
        via_xy = {(round(h.x, 3), round(h.y, 3)) for h, c in zip(self.plated, self.hole_class) if c == "via"}
        idx = {}
        for ln in OUTER:
            L = self.layers[LAYERS.index(ln)]
            objs = [o for o in L.gf.objects if o.dark and (o.kind == "flash" or (o.kind == "region" and o.geom.area < 60))]
            idx[ln] = (objs, STRtree([o.geom for o in objs]) if objs else None, any(not o.dark for o in L.gf.objects))
        for p, nodes in zip(self.pads, self.pad_nodes):
            if p["kind"] != "smd" or not nodes:
                continue
            ln = p["layers"][0]
            objs, tree, has_clear = idx[ln]
            q = (p.get("probes") or [[p["x"], p["y"]]])[0]
            cand = [objs[int(i)] for i in tree.query(Point(q), predicate="intersects")] if tree is not None else []
            if not cand:
                n_none += 1
                continue
            # the pad's own flash is centred on the pad; a via pad that merely sits inside the pad is not the land
            centred = [o for o in cand if o.kind == "flash" and math.hypot(o.p0[0] - q[0], o.p0[1] - q[1]) < 0.002]
            if centred:
                g = max(centred, key=lambda o: o.geom.area).geom
                src["flash centred on pad"] += 1
            else:
                rest = [o for o in cand if not (o.kind == "flash" and (round(o.p0[0], 3), round(o.p0[1], 3)) in via_xy)]
                if not rest:
                    n_none += 1
                    continue
                rest.sort(key=lambda o: (o.kind != "flash", o.geom.area))
                g = rest[0].geom
                src["%s under pad centre" % rest[0].kind] += 1
            if has_clear:
                g = only_area(g.intersection(self.layers[LAYERS.index(ln)].image))
            self.lands[ln].append((g, p, self.uf.find(nodes[0])))
        self.land_sources = dict(src)
        return n_none

    # ------------------------------------------------------------ measures
    def spacing(self, limits):
        res = {}
        lim = limits["min_spacing"]
        for li, L in enumerate(self.layers):
            best = None
            viol = []
            for k, g in enumerate(L.islands):
                rk = self.uf.find(self.off[li] + k)
                for j in L.near(g, SEARCH):
                    if j <= k:
                        continue
                    rj = self.uf.find(self.off[li] + j)
                    if rj == rk:
                        continue
                    d = g.distance(L.islands[j])
                    if best is None or d < best[0]:
                        best = (d, k, j)
                    if d < lim - TOL:
                        viol.append((d, k, j))
            rec = {"limit": lim}
            if best is None:
                rec.update(value=None, value_note="> %.1f mm" % SEARCH, ok=True)
            else:
                rec.update(value=r4(best[0]), ok=best[0] >= lim - TOL, **self.pair_info(li, best[1], best[2]))
            viol.sort()
            rec["violations"] = len(viol)
            rec["violation_list"] = [dict(value=r4(d), **self.pair_info(li, k, j)) for d, k, j in viol[:10]]
            res[L.name] = rec
        return res

    def pair_info(self, li, k, j):
        L = self.layers[li]
        a, b = nearest_points(L.islands[k], L.islands[j])
        mid = Point((a.x + b.x) / 2, (a.y + b.y) / 2)
        la = self.root_label.get(self.uf.find(self.off[li] + k), "(copper without pad)")
        lb = self.root_label.get(self.uf.find(self.off[li] + j), "(copper without pad)")
        return {"between": [la, lb], "objects": [self.object_at(li, a), self.object_at(li, b)], **self.where(mid, L.name)}

    def object_at(self, li, p):
        """Describe the Gerber object whose edge is at point p (for the report)."""
        L = self.layers[li]
        if not hasattr(L, "_otree"):
            L._objs = [o for o in L.gf.objects if o.dark]
            L._otree = STRtree([o.geom for o in L._objs])
        best = None
        for i in L._otree.query(p.buffer(0.002), predicate="intersects"):
            o = L._objs[int(i)]
            d = o.geom.boundary.distance(p)
            if best is None or d < best[0]:
                best = (d, o)
        if best is None:
            return "?"
        o = best[1]
        return "%s %s (file line %d)" % (o.kind, o.ap.describe() if o.ap else "polygon", o.line)

    def pad_spacing(self, limits):
        out = {}
        lp, lc = limits["smd_pad_to_pad_different_net"], limits["pad_to_track"]
        best_pp, best_pc = None, None
        npp = npc = 0
        pp_list = []
        for ln in OUTER:
            li = LAYERS.index(ln)
            L = self.layers[li]
            lands = self.lands[ln]
            if not lands:
                continue
            tree = STRtree([g for g, _, _ in lands])
            for a, (g, p, r) in enumerate(lands):
                for b in tree.query(g, predicate="dwithin", distance=SEARCH):
                    b = int(b)
                    if b <= a or lands[b][2] == r:
                        continue
                    d = g.distance(lands[b][0])
                    if d < lp - TOL:
                        npp += 1
                        pp_list.append((d, ln, self.pad_name(p), self.pad_name(lands[b][1]), self.pad_net(p), self.pad_net(lands[b][1])))
                    if best_pp is None or d < best_pp[0]:
                        x, y = nearest_points(g, lands[b][0])
                        best_pp = (d, ln, self.pad_name(p), self.pad_name(lands[b][1]), Point((x.x + y.x) / 2, (x.y + y.y) / 2))
                for k in L.near(g, SEARCH):
                    if self.uf.find(self.off[li] + k) == r:
                        continue
                    d = g.distance(L.islands[k])
                    if d < lc - TOL:
                        npc += 1
                    if best_pc is None or d < best_pc[0]:
                        x, y = nearest_points(g, L.islands[k])
                        best_pc = (d, ln, self.pad_name(p), self.root_label.get(self.uf.find(self.off[li] + k), "(copper without pad)"),
                                   Point((x.x + y.x) / 2, (x.y + y.y) / 2))
        if best_pp:
            out["smd_pad_to_pad"] = dict(value=r4(best_pp[0]), limit=lp, ok=best_pp[0] >= lp - TOL, violations=npp,
                                         between=[best_pp[2], best_pp[3]], **self.where(best_pp[4], best_pp[1]))
            out["smd_pad_to_pad"]["violation_list"] = [
                {"value": r4(d), "layer": ln, "pads": [a, b], "nets": [na, nb]} for d, ln, a, b, na, nb in sorted(pp_list)[:30]]
        if best_pc:
            out["smd_pad_to_other_copper"] = dict(value=r4(best_pc[0]), limit=lc, ok=best_pc[0] >= lc - TOL, violations=npc,
                                                  between=[best_pc[2], best_pc[3]], **self.where(best_pc[4], best_pc[1]))
        return out

    def track_width(self, limits):
        """Smallest drawn track that is not buried in wider copper, and copper narrower than the limit."""
        lim = limits["min_track_width"]
        res = {}
        for li, L in enumerate(self.layers):
            draws = [o for o in L.gf.objects if o.kind == "draw" and o.dark and o.center is not None]
            hist = Counter(round(o.width, 4) for o in draws)
            rec = {"limit": lim, "stroke_widths_used": {("%g" % w): c for w, c in sorted(hist.items())}}
            found = None
            below = 0
            for w in sorted(hist):
                if found is not None and w >= lim:
                    break
                wide = opening(L.image, w / 2 + 0.005)
                prep_wide = prep(wide)
                alone = [o for o in draws if round(o.width, 4) == w and not prep_wide.contains(o.center)]
                if alone:
                    if found is None:
                        found = (w, alone[0], len(alone))
                    if w < lim - TOL:
                        below += len(alone)
            if found is None:
                rec.update(value=None, value_note="no drawn track stands alone on this layer", ok=True)
            else:
                o = found[1]
                mid = o.center.interpolate(0.5, normalized=True)
                rec.update(value=r4(found[0]), ok=found[0] >= lim - TOL, count_at_this_width=found[2],
                           object="draw %s (file line %d)" % (o.ap.describe(), o.line), **self.where(mid, L.name))
            rec["tracks_below_limit"] = below
            # any copper (pour neck, sliver, spoke) narrower than the limit
            resid = L.image.difference(opening(L.image, lim / 2 - TOL / 2))
            necks = [p for p in polys_of(resid) if p.area > lim * lim]
            necks.sort(key=lambda p: -p.area)
            rec["copper_narrower_than_limit"] = {
                "count": len(necks),
                "note": "pieces of copper that vanish when everything narrower than the limit is removed "
                        "(larger than limit x limit in area, so sharp corners are not counted)",
                "largest": [dict(area_mm2=r4(p.area), **self.where(p.representative_point(), L.name)) for p in necks[:5]],
            }
            res[L.name] = rec
        return res

    def robust_connectivity(self, limits):
        """Connectivity again after removing all copper narrower than the minimum track width."""
        lim = limits["min_track_width"]
        saved = [(L.image, L.islands, L.tree) for L in self.layers]
        base_opens, _, _, _ = self.compare()
        base = {o["net"] for o in base_opens}
        for L in self.layers:
            L.set_image(opening(L.image, lim / 2 - TOL / 2))
        self.connect()
        if hasattr(self, "_flash_index"):
            del self._flash_index
        opens, shorts, _, _ = self.compare()
        new = [o for o in opens if o["net"] not in base]
        for L, (img, isl, tree) in zip(self.layers, saved):
            L.image = img
            L.set_image(img)
        self.connect()
        if hasattr(self, "_flash_index"):
            del self._flash_index
        self.compare()
        return {"limit": lim, "nets_that_open": [o["net"] for o in new], "ok": not new,
                "detail": new[:10],
                "note": "nets listed here are joined only through copper narrower than the minimum track width"}

    def rings(self, limits):
        """Annular ring per plated hole and layer; hole wall to other copper."""
        ring = {"via": {}, "component": {}}
        ring_bad = {"via": {}, "component": {}}
        lim_ring = {"via": limits["via_annular_ring_min"], "component": limits["pth_annular_ring_abs_min"]}
        lim_c = {("via", "outer"): limits["via_hole_to_track"], ("via", "inner"): limits["inner_via_hole_to_copper"],
                 ("component", "outer"): limits["pth_to_track_min"], ("component", "inner"): limits["inner_pth_hole_to_copper"],
                 ("npth", "outer"): limits["npth_to_track"], ("npth", "inner"): limits["npth_to_track"]}
        clear = {}
        clear_bad = defaultdict(set)
        landless_outer = []
        via_pad_d = []
        per_hole = []
        for hi, h in enumerate(self.plated):
            cls = self.hole_class[hi]
            ax = h.axis()
            r = h.d / 2
            root = self.uf.find(self.hole_nodes[hi][0]) if self.hole_nodes[hi] else None
            minring = None
            for li, L in enumerate(self.layers):
                hit = L.at(ax if not h.is_slot else ax)
                grp = "outer" if L.name in OUTER else "inner"
                if hit:
                    k = hit[0]
                    rg = L.boundary(k).distance(ax) - r
                    cur = ring[cls].get(L.name)
                    if cur is None or rg < cur[0]:
                        ring[cls][L.name] = (rg, h)
                    if minring is None or rg < minring:
                        minring = rg
                    if rg < lim_ring[cls] - TOL:
                        ring_bad[cls][hi] = min(rg, ring_bad[cls].get(hi, 9))
                elif L.name in OUTER:
                    landless_outer.append((h, L.name))
                # other copper near the hole wall
                for k in L.near(ax, r + SEARCH):
                    if root is not None and self.uf.find(self.off[li] + k) == root:
                        continue
                    d = L.islands[k].distance(ax) - r
                    key = (cls, grp)
                    if d < lim_c[key] - TOL:
                        clear_bad[key].add(hi)
                    if key not in clear or d < clear[key][0]:
                        clear[key] = (d, h, li, k)
            if cls == "via":
                via_pad_d.append((h.d, None if minring is None else h.d + 2 * minring, h))
            per_hole.append(minring)
        for ni, h in enumerate(self.nonplated):
            ax = h.axis()
            r = h.d / 2
            for li, L in enumerate(self.layers):
                grp = "outer" if L.name in OUTER else "inner"
                for k in L.near(ax, r + SEARCH):
                    d = L.islands[k].distance(ax) - r
                    key = ("npth", grp)
                    if d < lim_c[key] - TOL:
                        clear_bad[key].add(ni)
                    if key not in clear or d < clear[key][0]:
                        clear[key] = (d, h, li, k)
        out = {}
        rec_ring = {"via": limits["via_annular_ring_preferred"], "component": limits["pth_annular_ring_recommended"]}
        for cls in ("via", "component"):
            per = {}
            for ln, (rg, h) in sorted(ring[cls].items()):
                per[ln] = dict(value=r4(rg), limit=lim_ring[cls], recommended=rec_ring[cls], ok=rg >= lim_ring[cls] - TOL,
                               below_recommended=rg < rec_ring[cls] - TOL, hole_d=h.d, **self.where([h.x, h.y], ln))
            out["annular_ring_" + cls] = per
            out["annular_ring_%s_holes_below_limit" % cls] = {
                "count": len(ring_bad[cls]),
                "by_size_and_ring": dict(Counter("%g hole, ring %.3f" % (self.plated[hi].d, rg) for hi, rg in ring_bad[cls].items()))}
        cl = {}
        for key, (d, h, li, k) in sorted(clear.items()):
            cl["%s_%s" % key] = dict(value=r4(d), limit=lim_c[key], ok=d >= lim_c[key] - TOL, hole_d=h.d,
                                     holes_below_limit=len(clear_bad[key]),
                                     other_copper=self.root_label.get(self.uf.find(self.off[li] + k), "(copper without pad)"),
                                     **self.where([h.x, h.y], LAYERS[li]))
        out["hole_wall_to_other_copper"] = cl
        out["plated_holes_without_land_on_outer_layer"] = [dict(hole_d=h.d, **self.where([h.x, h.y], ln)) for h, ln in landless_outer]
        # via size classes
        dmin, Dmin = limits["via_hole_min"], limits["via_diameter_min"]
        extra, vsz = [], Counter()
        worst_d = None
        for d, D, h in via_pad_d:
            vsz["%g/%s" % (d, "?" if D is None else "%.2f" % D)] += 1
            if D is not None and (worst_d is None or D < worst_d[0]):
                worst_d = (D, d, h)
            if d < limits["extra_cost_hole_below"] - TOL or (D is not None and d < limits["extra_cost_small_hole_upto"] + TOL and D < limits["extra_cost_via_diameter_below"] - TOL):
                extra.append((d, D, h))
        out["via_sizes_measured_hole/pad"] = dict(sorted(vsz.items()))
        if worst_d:
            out["via_pad_diameter"] = dict(value=r4(worst_d[0]), limit=Dmin, ok=worst_d[0] >= Dmin - TOL, hole_d=worst_d[1],
                                           **self.where([worst_d[2].x, worst_d[2].y]))
        out["vias_in_extra_cost_size_class"] = {
            "count": len(extra),
            "rule": limits["extra_cost_rule_text"],
            "sizes": dict(Counter("%g/%.2f" % (d, D) for d, D, _ in extra)),
        }
        self.hole_minring = per_hole
        return out

    def drills(self, limits):
        out = {}
        allh = [(h, c) for h, c in zip(self.plated, self.hole_class)] + [(h, "npth") for h in self.nonplated]
        vias = [h for h, c in allh if c == "via"]
        comp = [h for h, c in allh if c == "component"]
        np_ = [h for h, c in allh if c == "npth"]

        def smallest(hs, lim, name, maxlim=None):
            if not hs:
                return
            h = min(hs, key=lambda x: x.d)
            big = max(hs, key=lambda x: x.d)
            ok = h.d >= lim - TOL and (maxlim is None or big.d <= maxlim + TOL)
            out[name] = dict(value=r4(h.d), limit=lim, ok=ok, largest=r4(big.d), max_limit=maxlim, **self.where([h.x, h.y]))
        smallest(vias, limits["via_hole_min"], "smallest_via_drill", limits["drill_max"])
        smallest(comp, limits["drill_min"], "smallest_component_plated_drill", limits["drill_max"])
        smallest(np_, limits["npth_min"], "smallest_nonplated_drill", limits["drill_max"])
        slots = [h for h, _ in allh if h.is_slot]
        if slots:
            h = min(slots, key=lambda x: x.d)
            lim = limits["plated_slot_min_width_multilayer"]
            short = [s for s in slots if s.length < 2 * s.d - TOL]
            out["plated_slot_width"] = dict(value=r4(h.d), limit=lim, ok=h.d >= lim - TOL, count=len(slots),
                                            lengths=sorted({r4(s.length) for s in slots}),
                                            slots_shorter_than_2x_width=len(short), **self.where([h.x, h.y]))
        # hole to hole
        shapes = [h.axis() for h, _ in allh]
        tree = STRtree(shapes)
        best = {}
        nviol = Counter()
        hlist = defaultdict(list)
        for a, (h, c) in enumerate(allh):
            for b in tree.query(shapes[a], predicate="dwithin", distance=h.d / 2 + 3.5 + SEARCH):
                b = int(b)
                if b <= a:
                    continue
                h2, c2 = allh[b]
                d = shapes[a].distance(shapes[b]) - h.d / 2 - h2.d / 2
                key = "via_to_via" if c == "via" and c2 == "via" else "pad_hole_involved"
                lim = limits["via_hole_to_hole"] if key == "via_to_via" else limits["pad_hole_to_hole"]
                if d < lim - TOL:
                    nviol[key] += 1
                    hlist[key].append((d, "%s %g" % (c, h.d), "%s %g" % (c2, h2.d), self.rel([h.x, h.y]), self.rel([h2.x, h2.y])))
                if key not in best or d < best[key][0]:
                    best[key] = (d, h, h2, c, c2, lim)
        hh = {}
        for key, (d, h, h2, c, c2, lim) in best.items():
            hh[key] = dict(value=r4(d), limit=lim, ok=d >= lim - TOL, violations=nviol[key],
                           holes=["%s %g" % (c, h.d), "%s %g" % (c2, h2.d)],
                           **self.where([(h.x + h2.x) / 2, (h.y + h2.y) / 2]),
                           hole_centres=[self.rel([h.x, h.y]), self.rel([h2.x, h2.y])],
                           violation_list=[{"value": r4(v[0]), "holes": [v[1], v[2]], "centres_from_lower_left": [v[3], v[4]]}
                                           for v in sorted(hlist[key])[:30]])
        out["hole_to_hole"] = hh
        # hole to board edge (fact)
        if allh:
            d, h = min(((self.edge.distance(hh_.axis()) - hh_.d / 2, hh_) for hh_, _ in allh), key=lambda t: t[0])
            out["hole_wall_to_board_edge"] = dict(value=r4(d), limit=None, **self.where([h.x, h.y]))
        return out

    def edge_clearance(self, limits):
        lim = limits["copper_to_board_edge_routed"]
        res = {}
        for L in self.layers:
            if L.image.is_empty:
                continue
            outside = L.image.difference(self.board_poly)
            d = L.image.distance(self.edge)
            a, b = nearest_points(L.image, self.edge)
            rec = dict(value=r4(d), limit=lim, ok=d >= lim - TOL and outside.area < 1e-6, **self.where(a, L.name))
            if outside.area >= 1e-6:
                rec["copper_outside_outline_mm2"] = r4(outside.area)
            res[L.name] = rec
        return res

    # ------------------------------------------------------------ facts
    def facts(self):
        f = {}
        w, h = self.bx1 - self.bx0, self.by1 - self.by0
        f["outline"] = {"width_mm": r4(w), "height_mm": r4(h), "area_mm2": r4(self.board_poly.area),
                        "measured_on": "centre line of the profile stroke", "profile_pen_mm": self.profile_pen,
                        "file_origin_of_lower_left_corner": [r4(self.bx0), r4(self.by0)]}
        f["copper_area"] = {L.name: {"mm2": round(L.image.area, 2), "percent_of_board": round(100 * L.image.area / self.board_poly.area, 1),
                                     "islands": len(L.islands)} for L in self.layers}
        f["plated_holes_by_size"] = dict(sorted(Counter("%g%s" % (h_.d, " slot" if h_.is_slot else "") for h_ in self.plated).items()))
        f["nonplated_holes_by_size"] = dict(sorted(Counter("%g" % h_.d for h_ in self.nonplated).items()))
        f["plated_holes"] = len(self.plated)
        f["vias"] = sum(c == "via" for c in self.hole_class)
        f["component_plated_holes"] = sum(c == "component" for c in self.hole_class)
        f["vias_in_design_file"] = self.net.get("design_counts", {}).get("vias")
        # via in pad
        inpad, touch = [], []
        trees = {ln: (STRtree([g for g, _, _ in self.lands[ln]]) if self.lands[ln] else None) for ln in OUTER}
        tent = Counter()
        paste_hit = 0
        for h_, c in zip(self.plated, self.hole_class):
            if c != "via":
                continue
            p = Point(h_.x, h_.y)
            disc = h_.shape()
            state = None
            for ln in OUTER:
                if trees[ln] is None:
                    continue
                for i in trees[ln].query(disc, predicate="intersects"):
                    g, pad, _ = self.lands[ln][int(i)]
                    inside = g.contains(p)
                    if inside or state is None:
                        state = ("in" if inside else "touch", pad, ln)
                    if inside:
                        break
                if state and state[0] == "in":
                    break
            if state:
                rec = dict(pad=self.pad_name(state[1]), net=self.pad_net(state[1]), hole_d=h_.d, **self.where([h_.x, h_.y], state[2]))
                (inpad if state[0] == "in" else touch).append(rec)
            for side, ln in (("top", "L1"), ("bottom", "L4")):
                if side in self.mask_img and self.mask_img[side].intersects(disc):
                    tent[side] += 1
            if any(img.intersects(disc) for img in self.paste_img.values()):
                paste_hit += 1
        f["via_in_pad"] = {
            "hole_centre_inside_smd_pad": len(inpad),
            "hole_overlapping_pad_edge": len(touch),
            "by_pad": dict(Counter(r["pad"] for r in inpad + touch).most_common(40)),
            "vias_whose_hole_is_under_a_paste_opening": paste_hit,
            "needs_filled_and_capped_vias": bool(inpad or touch),
            "examples": (inpad + touch)[:8],
        }
        f["via_holes_with_mask_opening"] = {"top": tent.get("top", 0), "bottom": tent.get("bottom", 0),
                                            "note": "0 means every via is tented on that side; vias in pads are open by nature"}
        comps = self.net["components"]
        f["parts"] = {"top": sum(c["side"] == "top" for c in comps), "bottom": sum(c["side"] == "bottom" for c in comps),
                      "total": len(comps),
                      "not_fitted_or_mechanical": [c["ref"] for c in comps if c.get("exclude_from_pos") or c.get("dnp") or c.get("board_only")]}
        f["pads_in_netlist"] = Counter(p["kind"] for p in self.net["pads"])
        return f


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def run(manifest_path, limits_path, root=None, quick=False):
    t0 = time.time()
    manifest = json.load(open(manifest_path))
    lim_doc = json.load(open(limits_path))
    limits = lim_doc["values"]
    b = Board(manifest, root)
    res = {"board": manifest["name"], "checked_on": lim_doc["retrieved"], "checker": "judge_gerber/judge.py",
           "limits_source": lim_doc["source_url"], "measurement_tolerance_mm": TOL}
    files = {}
    for L in b.layers:
        files[L.name] = {"file": os.path.basename(L.path), "sha256_16": sha(L.path), "objects": L.gf.summary(),
                         "notes": L.gf.notes, "unit": L.gf.unit}
    for n in manifest["plated_drills"] + manifest["nonplated_drills"]:
        files[n] = {"sha256_16": sha(os.path.join(b.root, n)), "notes": b.drill_notes[n]}
    files["profile"] = {"file": manifest["profile"], "sha256_16": sha(os.path.join(b.root, manifest["profile"]))}
    res["inputs"] = {"root": b.root, "files": files, "netlist": manifest["netlist"],
                     "netlist_coordinate_note": b.net.get("coordinate_note"),
                     "special_handling": manifest.get("special_handling", [])}
    opens, shorts, n_nets, n_unlabeled = b.compare()
    pth_missing, np_missing = b.classify_holes()
    res["connectivity"] = {
        "intended_nets": n_nets,
        "intended_nets_with_two_or_more_pads": sum(1 for n, c in Counter(b.pad_net(p) for p in b.pads).items() if c > 1),
        "pads_checked": len(b.pads),
        "opens": opens, "open_count": len({o["net"] for o in opens}),
        "shorts": shorts, "short_count": len(shorts),
        "copper_pieces_with_no_pad": n_unlabeled,
        "through_hole_pads_with_no_plated_hole_in_drill_file": [
            dict(pad=b.pad_name(p), net=b.pad_net(p), **b.where([p["x"], p["y"]])) for p in pth_missing],
        "nonplated_holes_expected_but_missing": [dict(pad=b.pad_name(p), **b.where([p["x"], p["y"]])) for p in np_missing],
        "net_ties_declared_by_design": b.net.get("net_ties", []),
    }
    n_noland = b.find_lands()
    geo = {}
    geo["copper_spacing_different_nets"] = b.spacing(limits)
    if not quick:
        geo.update(b.pad_spacing(limits))
        geo["track_width"] = b.track_width(limits)
        res["connectivity"]["after_removing_copper_narrower_than_min_width"] = b.robust_connectivity(limits)
        geo.update(b.rings(limits))
        geo.update(b.drills(limits))
        geo["copper_to_board_edge"] = b.edge_clearance(limits)
        res["facts"] = b.facts()
        res["facts"]["smd_pads_without_identified_land"] = n_noland
        res["facts"]["smd_land_identified_from"] = b.land_sources
    res["geometry"] = geo
    res["verdict"] = verdict(res)
    res["seconds"] = round(time.time() - t0, 1)
    return res


def walk_checks(geo, prefix=""):
    """Yield (name, record) for every record that has an 'ok' key."""
    for k, v in geo.items():
        if isinstance(v, dict):
            if "ok" in v:
                yield prefix + k, v
            else:
                yield from walk_checks(v, prefix + k + ".")


def verdict(res):
    fails = [n for n, v in walk_checks(res["geometry"]) if v["ok"] is False]
    c = res["connectivity"]
    conn_fail = bool(c["open_count"] or c["short_count"] or c["through_hole_pads_with_no_plated_hole_in_drill_file"])
    rob = c.get("after_removing_copper_narrower_than_min_width")
    return {"connectivity_ok": not conn_fail, "opens": c["open_count"], "shorts": c["short_count"],
            "geometry_failures": fails, "geometry_ok": not fails,
            "robust_connectivity_ok": None if rob is None else rob["ok"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--limits", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "limits_jlcpcb.json"))
    ap.add_argument("--root", help="read the fabrication files from this folder instead of the manifest's")
    ap.add_argument("--out")
    ap.add_argument("--quick", action="store_true", help="connectivity and copper spacing only")
    a = ap.parse_args()
    res = run(a.manifest, a.limits, a.root, a.quick)
    txt = json.dumps(res, indent=1, default=str)
    if a.out:
        open(a.out, "w").write(txt + "\n")
    v = res["verdict"]
    print("%s: opens %d, shorts %d, geometry failures %d %s (%.1f s)" % (
        res["board"], v["opens"], v["shorts"], len(v["geometry_failures"]), v["geometry_failures"], res["seconds"]))


if __name__ == "__main__":
    main()
