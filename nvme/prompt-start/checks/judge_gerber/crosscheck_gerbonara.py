#!/usr/bin/env python3
"""Second opinion on the Gerber reader: render every copper layer again with the
independent parser gerbonara (PyPI) and compare with gerber.py's image.

  crosscheck_gerbonara.py MANIFEST.json [MANIFEST.json ...]

Prints, per layer, both copper areas and the area where the two images differ.
gerbonara is used for this comparison only; the checker itself does not use it.
"""
import json
import math
import os
import sys
import warnings

from shapely import union_all
from shapely.affinity import rotate
from shapely.geometry import LineString, Point, Polygon, box
from shapely import make_valid

from gerber import EMPTY, GerberFile, only_area

warnings.filterwarnings("ignore")
from gerbonara import GerberFile as GF  # noqa: E402
from gerbonara import graphic_primitives as gp  # noqa: E402
from gerbonara.utils import MM  # noqa: E402


def prim_geom(p):
    if isinstance(p, gp.Circle):
        return Point(p.x, p.y).buffer(p.r, quad_segs=24)
    if isinstance(p, gp.Rectangle):
        g = box(p.x - p.w / 2, p.y - p.h / 2, p.x + p.w / 2, p.y + p.h / 2)
        return rotate(g, p.rotation, origin=(p.x, p.y), use_radians=True) if p.rotation else g
    if isinstance(p, gp.Line):
        if (p.x1, p.y1) == (p.x2, p.y2):
            return Point(p.x1, p.y1).buffer(p.width / 2, quad_segs=24)
        return LineString([(p.x1, p.y1), (p.x2, p.y2)]).buffer(p.width / 2, quad_segs=24)
    if isinstance(p, gp.ArcPoly):
        if p.arc_centers and any(c is not None for c in p.arc_centers):
            raise SystemExit("arc in polygon: not handled by this cross-check")
        return only_area(make_valid(Polygon(list(p.outline))))
    raise SystemExit("primitive %s not handled by this cross-check" % type(p).__name__)


def render(path):
    gf = GF.open(path)
    img, group, pol = EMPTY, [], None

    def apply():
        nonlocal img
        if group:
            u = union_all(group)
            img = img.union(u) if pol else img.difference(u)

    for obj in gf.objects:
        for p in obj.to_primitives(unit=MM):
            if pol is None:
                pol = p.polarity_dark
            if p.polarity_dark != pol:
                apply()
                group, pol = [], p.polarity_dark
            group.append(prim_geom(p))
    apply()
    return only_area(img)


def main(paths):
    out = {}
    for mp in paths:
        m = json.load(open(mp))
        rows = {}
        for ln, fn in m["copper"].items():
            p = os.path.join(m["root"], fn)
            mine = GerberFile(p).image()
            theirs = render(p)
            diff = mine.symmetric_difference(theirs).area
            rows[ln] = {"file": fn, "area_gerber_py_mm2": round(mine.area, 4), "area_gerbonara_mm2": round(theirs.area, 4),
                        "area_where_images_differ_mm2": round(diff, 5),
                        "islands_gerber_py": len(getattr(mine, "geoms", [mine])),
                        "islands_gerbonara": len(getattr(theirs, "geoms", [theirs]))}
            print("%-22s %s  mine %.4f  gerbonara %.4f  differ %.5f mm2  islands %d / %d" % (
                m["name"], ln, mine.area, theirs.area, diff, rows[ln]["islands_gerber_py"], rows[ln]["islands_gerbonara"]))
        out[m["name"]] = rows
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "crosscheck_gerbonara.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
