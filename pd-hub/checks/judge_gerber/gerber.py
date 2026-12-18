"""Small RS-274X (Gerber) and Excellon reader that turns files into shapely geometry.

One code path for every board. Anything the reader does not implement raises
GerberError instead of being skipped, so a file cannot be half-read silently.

Supported Gerber: FS (leading or trailing zero omission, absolute), MO (mm/inch),
AD with C/R/O/P and aperture macros (primitives 1, 4, 5, 7, 20, 21, variables
and arithmetic), LPD/LPC, G01/G02/G03, G74/G75, G36/G37 regions, D01/D02/D03.
Attributes (TF/TA/TO/TD) are ignored on purpose: the net names some CAD tools
write into Gerber X2 are never used.
Not supported (raises): step-and-repeat with repeats, block apertures, LM/LR/LS
other than the defaults, negative image polarity, incremental coordinates.
"""
import bisect
import math
import re

from shapely import make_valid, union_all
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.geometry.base import BaseGeometry

QS = 24            # segments per quarter circle for round shapes (96-gon)
ARC_TOL = 0.0005   # mm, chord error when arcs are turned into polylines
EMPTY = Polygon()


class GerberError(Exception):
    pass


def polys_of(g):
    """All polygons of any geometry (drops lines/points left by make_valid)."""
    if g is None or g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    if g.geom_type == "MultiPolygon":
        return list(g.geoms)
    if g.geom_type == "GeometryCollection":
        out = []
        for p in g.geoms:
            out.extend(polys_of(p))
        return out
    return []


def only_area(g):
    ps = [p for p in polys_of(g) if p.area > 0]
    if not ps:
        return EMPTY
    return ps[0] if len(ps) == 1 else MultiPolygon(ps)


def circle(x, y, d):
    return Point(x, y).buffer(d / 2.0, quad_segs=QS)


def arc_points(x0, y0, x1, y1, cx, cy, cw):
    r = math.hypot(x0 - cx, y0 - cy)
    a0 = math.atan2(y0 - cy, x0 - cx)
    a1 = math.atan2(y1 - cy, x1 - cx)
    if cw:
        if a1 >= a0 - 1e-12:
            a1 -= 2 * math.pi
    else:
        if a1 <= a0 + 1e-12:
            a1 += 2 * math.pi
    sweep = a1 - a0
    if r <= 0:
        return [(x1, y1)]
    step = 2 * math.acos(max(-1.0, 1 - ARC_TOL / r)) if r > ARC_TOL else math.pi / 4
    n = max(2, int(math.ceil(abs(sweep) / step)))
    pts = [(cx + r * math.cos(a0 + sweep * i / n), cy + r * math.sin(a0 + sweep * i / n)) for i in range(1, n)]
    pts.append((x1, y1))
    return pts


# ---------------------------------------------------------------- apertures

_num_re = re.compile(r"^[0-9.+\-*/() ]*$")


def _expr(s, var):
    s = s.strip()
    s = re.sub(r"\$(\d+)", lambda m: "(%r)" % float(var.get(int(m.group(1)), 0.0)), s)
    s = s.replace("x", "*").replace("X", "*")
    if not _num_re.match(s) or not s:
        raise GerberError("bad macro expression %r" % s)
    return float(eval(s, {"__builtins__": {}}, {}))


class Macro:
    def __init__(self, name, body):
        self.name = name
        self.body = [b.strip() for b in body if b.strip()]

    def build(self, params, scale):
        var = {i + 1: p for i, p in enumerate(params)}
        geom = EMPTY

        def put(shape, exposure, rot):
            nonlocal geom
            if rot:
                shape = rotate(shape, rot, origin=(0, 0))
            geom = geom.union(shape) if exposure else geom.difference(shape)

        for line in self.body:
            if line.startswith("0"):
                if re.match(r"^0(\s|$)", line):
                    continue
            m = re.match(r"^\$(\d+)=(.*)$", line)
            if m:
                var[int(m.group(1))] = _expr(m.group(2), var)
                continue
            f = [_expr(t, var) for t in line.split(",")]
            code = int(f[0])
            if code == 1:
                exp, d, cx, cy = f[1], f[2], f[3], f[4]
                rot = f[5] if len(f) > 5 else 0
                put(circle(cx * scale, cy * scale, d * scale), exp, rot)
            elif code == 20:
                exp, w, x1, y1, x2, y2, rot = f[1:8]
                dx, dy = x2 - x1, y2 - y1
                ln = math.hypot(dx, dy)
                if ln == 0:
                    continue
                nx, ny = -dy / ln * w / 2, dx / ln * w / 2
                p = Polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)])
                put(_scaled(p, scale), exp, rot)
            elif code == 21:
                exp, w, h, cx, cy, rot = f[1:7]
                put(_scaled(box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), scale), exp, rot)
            elif code == 4:
                exp, n = f[1], int(f[2])
                pts = [(f[3 + 2 * i] * scale, f[4 + 2 * i] * scale) for i in range(n + 1)]
                rot = f[3 + 2 * (n + 1)] if len(f) > 3 + 2 * (n + 1) else 0
                put(only_area(make_valid(Polygon(pts))), exp, rot)
            elif code == 5:
                exp, n, cx, cy, d, rot = f[1], int(f[2]), f[3], f[4], f[5], f[6]
                pts = [((cx + d / 2 * math.cos(2 * math.pi * i / n)) * scale,
                        (cy + d / 2 * math.sin(2 * math.pi * i / n)) * scale) for i in range(n)]
                put(Polygon(pts), exp, rot)
            elif code == 7:
                cx, cy, od, idia, gap, rot = f[1:7]
                ring = circle(cx, cy, od).difference(circle(cx, cy, idia))
                cross = box(cx - od, cy - gap / 2, cx + od, cy + gap / 2).union(
                    box(cx - gap / 2, cy - od, cx + gap / 2, cy + od))
                put(_scaled(ring.difference(cross), scale), 1, rot)
            else:
                raise GerberError("aperture macro %s: primitive %d not supported" % (self.name, code))
        return only_area(geom)


def _scaled(g, s):
    if s == 1:
        return g
    from shapely.affinity import scale as _sc
    return _sc(g, s, s, origin=(0, 0))


class Aperture:
    def __init__(self, code, template, params, geom):
        self.code = code
        self.template = template
        self.params = params
        self.geom = geom
        self.is_circle = template == "C" and len(params) == 1
        self.diameter = params[0] if template == "C" else None

    def describe(self):
        return "%s,%s" % (self.template, "x".join("%g" % p for p in self.params[:4]))


def make_aperture(code, template, params, macros, scale):
    p = [v * 1.0 for v in params]

    def hole(g, idx):
        if len(p) > idx and p[idx] > 0:
            return g.difference(circle(0, 0, p[idx] * scale))
        return g

    if template == "C":
        g = hole(circle(0, 0, p[0] * scale), 1)
        return Aperture(code, "C", [v * scale for v in p], g)
    if template == "R":
        g = hole(box(-p[0] * scale / 2, -p[1] * scale / 2, p[0] * scale / 2, p[1] * scale / 2), 2)
        return Aperture(code, "R", [v * scale for v in p], g)
    if template == "O":
        w, h = p[0] * scale, p[1] * scale
        if w >= h:
            g = LineString([(-(w - h) / 2, 0), ((w - h) / 2, 0)]).buffer(h / 2, quad_segs=QS) if w > h else circle(0, 0, w)
        else:
            g = LineString([(0, -(h - w) / 2), (0, (h - w) / 2)]).buffer(w / 2, quad_segs=QS)
        return Aperture(code, "O", [v * scale for v in p], hole(g, 2))
    if template == "P":
        d, n = p[0] * scale, int(p[1])
        rot = p[2] if len(p) > 2 else 0
        pts = [(d / 2 * math.cos(2 * math.pi * i / n + math.radians(rot)),
                d / 2 * math.sin(2 * math.pi * i / n + math.radians(rot))) for i in range(n)]
        return Aperture(code, "P", p, hole(Polygon(pts), 3))
    if template in macros:
        return Aperture(code, template, p, macros[template].build(p, scale))
    raise GerberError("aperture template %r not defined" % template)


# ---------------------------------------------------------------- objects

class Obj:
    """One graphical object of a Gerber file."""
    __slots__ = ("kind", "dark", "ap", "geom", "line", "p0", "p1", "width", "center")

    def __init__(self, kind, dark, ap, geom, line, p0=None, p1=None, width=None, center=None):
        self.kind = kind      # 'flash', 'draw', 'region'
        self.dark = dark
        self.ap = ap          # Aperture or None (regions)
        self.geom = geom
        self.line = line      # 1-based line number in the file of the operation
        self.p0 = p0
        self.p1 = p1
        self.width = width    # stroke width for draws with a round aperture
        self.center = center  # LineString centreline for draws


class GerberFile:
    def __init__(self, path):
        self.path = path
        self.objects = []
        self.apertures = {}
        self.unit = None
        self.notes = []
        self._parse(open(path, "r", errors="replace").read())

    # -- tokenizer: yields (text, is_extended, line_no)
    def _tokens(self, text):
        nl = [i for i, c in enumerate(text) if c == "\n"]
        i, n = 0, len(text)
        while i < n:
            c = text[i]
            if c in "\r\n \t":
                i += 1
                continue
            if c == "%":
                j = text.index("%", i + 1)
                yield text[i + 1:j].replace("\n", "").replace("\r", ""), True, bisect.bisect_left(nl, i) + 1
                i = j + 1
            else:
                j = text.find("*", i)
                if j < 0:
                    break
                yield text[i:j].replace("\n", "").replace("\r", ""), False, bisect.bisect_left(nl, i) + 1
                i = j + 1

    def _parse(self, text):
        macros = {}
        fmt = None           # (int digits, dec digits, zero mode)
        scale = None         # file unit -> mm
        dark = True
        cur_ap = None
        x = y = 0.0
        interp = 1           # 1 linear, 2 cw, 3 ccw
        multiquad = True
        region = False
        contour = []
        contour_line = 0
        last_d = None
        coord_re = re.compile(r"([XYIJ])([+-]?\d+)")

        def conv(s, axis_fmt):
            neg = s.startswith("-")
            digits = s.lstrip("+-")
            ni, nd, mode = axis_fmt
            if mode == "T":
                digits = digits.ljust(ni + nd, "0")
            v = int(digits) / (10.0 ** nd)
            return (-v if neg else v) * scale

        def close_contour():
            nonlocal contour
            if len(contour) >= 3:
                g = only_area(make_valid(Polygon(contour)))
                if not g.is_empty:
                    self.objects.append(Obj("region", dark, None, g, contour_line))
            contour = []

        for tok, ext, line in self._tokens(text):
            if ext:
                cmds = [c for c in tok.split("*") if c]
                if not cmds:
                    continue
                head = cmds[0]
                code = head[:2]
                if code == "FS":
                    m = re.match(r"FS([LT])([AI])X(\d)(\d)Y(\d)(\d)", head)
                    if not m or m.group(2) != "A":
                        raise GerberError("unsupported format statement %r" % head)
                    fmt = (int(m.group(3)), int(m.group(4)), m.group(1))
                    self.notes.append("format %s: %s zero omission, %d.%d" % (
                        head, "leading" if m.group(1) == "L" else "trailing", fmt[0], fmt[1]))
                elif code == "MO":
                    self.unit = head[2:4]
                    scale = 1.0 if self.unit == "MM" else 25.4
                elif code == "AD":
                    m = re.match(r"ADD(\d+)([^,]+)(?:,(.*))?$", head)
                    if not m:
                        raise GerberError("bad aperture definition %r" % head)
                    params = [float(v) for v in m.group(3).split("X")] if m.group(3) else []
                    if scale is None:
                        raise GerberError("aperture defined before the unit")
                    self.apertures[int(m.group(1))] = make_aperture(int(m.group(1)), m.group(2), params, macros, scale)
                elif code == "AM":
                    macros[head[2:]] = Macro(head[2:], cmds[1:])
                elif code == "LP":
                    if region and contour:
                        raise GerberError("polarity change inside a region")
                    dark = head[2] == "D"
                elif code in ("TF", "TA", "TO", "TD"):
                    continue
                elif code == "LM" and head != "LMN":
                    raise GerberError("mirroring not supported: %s" % head)
                elif code == "LR" and float(head[2:] or 0) != 0:
                    raise GerberError("rotation not supported: %s" % head)
                elif code == "LS" and float(head[2:] or 1) != 1:
                    raise GerberError("scaling not supported: %s" % head)
                elif code == "SR":
                    if head not in ("SR", "SRX1Y1I0J0", "SRX1Y1I0.0J0.0"):
                        raise GerberError("step and repeat not supported: %s" % head)
                elif code == "IP":
                    if head != "IPPOS":
                        raise GerberError("negative image polarity not supported")
                elif code in ("LM", "LR", "LS", "IN", "LN"):
                    continue
                elif code == "AB":
                    raise GerberError("block apertures not supported")
                elif code in ("OF", "MI", "SF", "AS", "IR"):
                    if re.search(r"[1-9]", head) and head not in ("SFA1B1", "SFA1.0B1.0", "ASAXBY"):
                        raise GerberError("deprecated transform not supported: %s" % head)
                else:
                    raise GerberError("unknown extended command %r (line %d)" % (head, line))
                continue

            # ---- function codes
            if tok.startswith("G04") or tok.startswith("G4 ") or not tok:
                continue
            if tok in ("M02", "M00", "M01", "M2", "M0"):
                break
            rest = tok
            while True:
                m = re.match(r"^G0*(\d+)", rest)
                if not m:
                    break
                g = int(m.group(1))
                rest = rest[m.end():]
                if g in (1, 2, 3):
                    interp = g
                elif g == 36:
                    region = True
                    contour = []
                elif g == 37:
                    close_contour()
                    region = False
                elif g == 74:
                    multiquad = False
                elif g == 75:
                    multiquad = True
                elif g == 70:
                    scale = 25.4
                elif g == 71:
                    scale = 1.0
                elif g == 90 or g == 54 or g == 55:
                    pass
                elif g == 91:
                    raise GerberError("incremental coordinates not supported")
                else:
                    raise GerberError("unknown G code G%d (line %d)" % (g, line))
            if not rest:
                continue
            if fmt is None or scale is None:
                raise GerberError("coordinates before format/unit")
            vals = dict(coord_re.findall(rest))
            dm = re.search(r"D0*(\d+)$", rest)
            leftover = coord_re.sub("", rest)
            leftover = re.sub(r"D0*\d+$", "", leftover)
            if leftover:
                raise GerberError("cannot read %r (line %d)" % (tok, line))
            d = int(dm.group(1)) if dm else None
            if d is not None and d >= 10:
                if vals:
                    raise GerberError("coordinates with aperture select %r" % tok)
                if d not in self.apertures:
                    raise GerberError("aperture D%d not defined (line %d)" % (d, line))
                cur_ap = self.apertures[d]
                continue
            if d is None:
                d = last_d
                if d is None:
                    raise GerberError("coordinate without operation code (line %d)" % line)
            last_d = d
            nx = conv(vals["X"], fmt) if "X" in vals else x
            ny = conv(vals["Y"], fmt) if "Y" in vals else y
            ci = conv(vals["I"], fmt) if "I" in vals else 0.0
            cj = conv(vals["J"], fmt) if "J" in vals else 0.0
            if d == 2:
                if region:
                    close_contour()
                    contour = [(nx, ny)]
                    contour_line = line
            elif d == 1:
                if interp == 1:
                    pts = [(nx, ny)]
                else:
                    if multiquad:
                        cx, cy = x + ci, y + cj
                    else:
                        best = None
                        for sx in (1, -1):
                            for sy in (1, -1):
                                cx_, cy_ = x + sx * ci, y + sy * cj
                                r0 = math.hypot(x - cx_, y - cy_)
                                r1 = math.hypot(nx - cx_, ny - cy_)
                                a0 = math.atan2(y - cy_, x - cx_)
                                a1 = math.atan2(ny - cy_, nx - cx_)
                                sw = (a0 - a1) if interp == 2 else (a1 - a0)
                                sw %= 2 * math.pi
                                if sw <= math.pi / 2 + 1e-6:
                                    err = abs(r0 - r1)
                                    if best is None or err < best[0]:
                                        best = (err, cx_, cy_)
                        if best is None:
                            raise GerberError("single-quadrant arc has no centre (line %d)" % line)
                        cx, cy = best[1], best[2]
                    pts = arc_points(x, y, nx, ny, cx, cy, interp == 2)
                if region:
                    if not contour:
                        contour = [(x, y)]
                        contour_line = line
                    contour.extend(pts)
                else:
                    if cur_ap is None:
                        raise GerberError("draw without aperture (line %d)" % line)
                    path = [(x, y)] + pts
                    if cur_ap.is_circle:
                        w = cur_ap.diameter
                        if len(path) == 2 and path[0] == path[1]:
                            g = circle(x, y, w)
                        else:
                            g = LineString(path).buffer(w / 2.0, quad_segs=QS)
                        cl = LineString(path) if not (len(path) == 2 and path[0] == path[1]) else None
                        self.objects.append(Obj("draw", dark, cur_ap, g, line, (x, y), (nx, ny), w, cl))
                    elif cur_ap.template == "R" and interp == 1:
                        a = translate(cur_ap.geom, x, y)
                        b = translate(cur_ap.geom, nx, ny)
                        self.objects.append(Obj("draw", dark, cur_ap, a.union(b).convex_hull, line, (x, y), (nx, ny),
                                                min(cur_ap.params[0], cur_ap.params[1]), LineString(path)))
                    else:
                        raise GerberError("draw with aperture %s not supported (line %d)" % (cur_ap.describe(), line))
            elif d == 3:
                if region:
                    raise GerberError("flash inside region (line %d)" % line)
                if cur_ap is None:
                    raise GerberError("flash without aperture (line %d)" % line)
                self.objects.append(Obj("flash", dark, cur_ap, translate(cur_ap.geom, nx, ny), line, (nx, ny), (nx, ny)))
            else:
                raise GerberError("unknown D code %d (line %d)" % (d, line))
            x, y = nx, ny

    def image(self):
        """Final image: objects applied in file order, dark adds, clear removes."""
        img = EMPTY
        group, pol = [], None

        def apply():
            nonlocal img
            if not group:
                return
            u = union_all([o.geom for o in group])
            img = img.union(u) if pol else img.difference(u)

        for o in self.objects:
            if pol is None:
                pol = o.dark
            if o.dark != pol:
                apply()
                group, pol = [], o.dark
            group.append(o)
        apply()
        return only_area(img)

    def summary(self):
        from collections import Counter
        c = Counter((o.kind, "dark" if o.dark else "clear") for o in self.objects)
        return {"%s_%s" % k: v for k, v in sorted(c.items())}


# ---------------------------------------------------------------- Excellon

class Hole:
    __slots__ = ("x", "y", "d", "x2", "y2", "line", "plated", "tool")

    def __init__(self, x, y, d, line, plated, tool, x2=None, y2=None):
        self.x, self.y, self.d, self.line, self.plated, self.tool = x, y, d, line, plated, tool
        self.x2, self.y2 = x2, y2

    @property
    def is_slot(self):
        return self.x2 is not None and (self.x2, self.y2) != (self.x, self.y)

    def shape(self, grow=0.0):
        r = self.d / 2.0 + grow
        if self.is_slot:
            return LineString([(self.x, self.y), (self.x2, self.y2)]).buffer(r, quad_segs=QS)
        return Point(self.x, self.y).buffer(r, quad_segs=QS)

    def axis(self):
        if self.is_slot:
            return LineString([(self.x, self.y), (self.x2, self.y2)])
        return Point(self.x, self.y)

    @property
    def length(self):
        return math.hypot(self.x2 - self.x, self.y2 - self.y) + self.d if self.is_slot else self.d


def read_excellon(path, plated):
    """Excellon drill file -> list of Hole (mm). Coordinates must carry a decimal point."""
    holes, notes = [], []
    scale = None
    tools = {}
    cur = None
    x = y = 0.0
    header = True
    routing = False
    rx = ry = None
    cre = re.compile(r"([XY])([+-]?[0-9]*\.?[0-9]+)")
    for ln, raw in enumerate(open(path, "r", errors="replace"), 1):
        s = raw.strip()
        if not s or s.startswith(";"):
            continue
        if header:
            if s in ("%", "M95"):
                header = False
                continue
            if s == "M48":
                continue
            if s.startswith("METRIC") or s == "M71":
                scale = 1.0
                notes.append("units: %s" % s)
                continue
            if s.startswith("INCH") or s == "M72":
                scale = 25.4
                notes.append("units: %s" % s)
                continue
            m = re.match(r"^T(\d+).*?C([0-9.]+)", s)
            if m:
                if scale is None:
                    raise GerberError("%s: tool before units" % path)
                tools[int(m.group(1))] = float(m.group(2)) * scale
                continue
            if s.startswith("FMAT") or s in ("G90", "ICI,OFF", "ICI OFF") or s.startswith("VER") or s.startswith("DETECT"):
                continue
            raise GerberError("%s line %d: header line %r not understood" % (path, ln, s))
        if s in ("M30", "M00", "M02"):
            break
        if s in ("G90", "G05", "M71", "G81"):
            continue
        m = re.match(r"^T(\d+)$", s)
        if m:
            t = int(m.group(1))
            if t == 0:
                cur = None
                continue
            if t not in tools:
                raise GerberError("%s line %d: tool %d not defined" % (path, ln, t))
            cur = t
            continue
        if s == "M15":
            routing = True
            rx, ry = x, y
            continue
        if s in ("M16", "M17"):
            routing = False
            continue
        g = None
        body = s
        m = re.match(r"^G0*(\d+)(.*)$", s)
        if m and "G85" not in s:
            g, body = int(m.group(1)), m.group(2)
        if "G85" in body:
            a, b = body.split("G85")
            ca, cb = dict(cre.findall(a)), dict(cre.findall(b))
            for v in list(ca.values()) + list(cb.values()):
                if "." not in v:
                    raise GerberError("%s line %d: coordinate without decimal point" % (path, ln))
            x = float(ca["X"]) * scale if "X" in ca else x
            y = float(ca["Y"]) * scale if "Y" in ca else y
            x2 = float(cb["X"]) * scale if "X" in cb else x
            y2 = float(cb["Y"]) * scale if "Y" in cb else y
            # A slot whose start is written on the line before ("X..Y.." then "G85X..Y..", as tscircuit's export
            # does): that line was read as a round hit at the slot's start. It is the same hole, not a second one.
            if not ca and holes and not holes[-1].is_slot and holes[-1].tool == cur and \
                    (holes[-1].x, holes[-1].y) == (x, y):
                holes.pop()
                if "slot start on its own line before G85: read as one slot" not in notes:
                    notes.append("slot start on its own line before G85: read as one slot")
            holes.append(Hole(x, y, tools[cur], ln, plated, cur, x2, y2))
            x, y = x2, y2
            continue
        c = dict(cre.findall(body))
        if cre.sub("", body):
            raise GerberError("%s line %d: %r not understood" % (path, ln, s))
        if not c:
            raise GerberError("%s line %d: %r not understood" % (path, ln, s))
        for v in c.values():
            if "." not in v:
                raise GerberError("%s line %d: coordinate without decimal point (zero-suppressed "
                                  "integer formats are not implemented)" % (path, ln))
        nx = float(c["X"]) * scale if "X" in c else x
        ny = float(c["Y"]) * scale if "Y" in c else y
        if cur is None:
            raise GerberError("%s line %d: hit without tool" % (path, ln))
        if g == 0:
            x, y = nx, ny
            continue
        if g in (1,):
            if not routing:
                raise GerberError("%s line %d: G01 outside a routed slot" % (path, ln))
            holes.append(Hole(x, y, tools[cur], ln, plated, cur, nx, ny))
            x, y = nx, ny
            continue
        if g in (2, 3):
            raise GerberError("%s line %d: routed arcs not supported" % (path, ln))
        if g is not None:
            raise GerberError("%s line %d: G%d not understood" % (path, ln, g))
        holes.append(Hole(nx, ny, tools[cur], ln, plated, cur))
        x, y = nx, ny
    return holes, notes
