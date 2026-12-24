"""Small two-layer (L1/L4) grid router and length measurement used by data.py (owner: data)."""
import heapq
import math
import ctypes
import os
import pcbnew
from pairs import L, F, LAY
from build_board import OX, OY

RES = 0.05
NB = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


class Recorder:
    """runs another owner's route() without drawing anything, to learn where its copper will be"""
    def __init__(r, c):
        r._c = c
        r.items = []          # ("via", net, x, y, d) / ("track", net, a, b, w, layer)
        r.report = []

    def __getattr__(r, n):
        return getattr(r._c, n)

    def via(r, net, x, y, d=0.45, h=0.2):
        r.items.append(("via", r._c.net(net), x, y, d))

    def vias(r, net, pts, d=0.6, h=0.3):
        for x, y in pts:
            r.via(net, x, y, d, h)

    def track(r, net, pts, w=0.2, layer="F"):
        for a, b in zip(pts, pts[1:]):
            r.items.append(("track", r._c.net(net), a, b, w, layer))

    def arc(r, net, s, m, e, w, layer="F"):
        r.track(net, [s, m, e], w, layer)

    def zone(r, *a, **k):
        pass

    def keepout(r, *a, **k):
        pass

    def pair(r, stem, layer, a, z, *args, **k):
        return 0.0

    def via_pair(r, stem, x, y, d, sp=0.7, dia=0.45, drill=0.2, gndv=True, p_right=True, gsp=0.75):
        return (x, y), (x, y), d


def reserved_copper(c, owners=("power", "pd")):
    import importlib.util
    here = os.path.dirname(os.path.abspath(__file__))
    out = []
    for m in owners:
        p = os.path.join(here, m + ".py")
        if not os.path.exists(p):
            continue
        try:
            sp = importlib.util.spec_from_file_location("reserve_" + m, p)
            mod = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(mod)
            rec = Recorder(c)
            mod.route(rec)
            out += rec.items
        except Exception as e:                       # their file may be mid-edit
            print("  data: could not read copper of", m, "-", e)
    return out


class Router:
    def __init__(s, c, reserved=()):
        s.c = c
        s.fail = []
        s.reserved = list(reserved)

    def _grids(s, net, win, w, clr, via):
        c = s.c
        x0, y0 = win[0], win[1]
        nets = {net}
        blk = {}
        for lay in ("F", "B"):
            g, W, H = c.obstacles(nets, lay, win, RES, w / 2 + clr)
            blk[lay] = bytes(g)
        vg = None
        for lay in ("F", "B"):
            vg, W, H = c.obstacles(nets, lay, win, RES, via[0] / 2 + clr, grid=vg)

        def disc(x, y, r):
            a = (F * 4)(x, y, x, y)
            L.rast_poly(W, H, x0, y0, RES, vg, a, 2, r, 2)

        # no via in any SMD pad (own net included); hole spacing to own-net holes
        for f in c.b.GetFootprints():
            bb = f.GetBoundingBox()
            if bb.GetRight() / 1e6 - OX < x0 - 2 or bb.GetLeft() / 1e6 - OX > win[2] + 2 or \
               bb.GetBottom() / 1e6 - OY < y0 - 2 or bb.GetTop() / 1e6 - OY > win[3] + 2:
                continue
            for p in f.Pads():
                if p.GetNetname() != net:
                    continue
                q = p.GetBoundingBox()
                a0, b0 = q.GetLeft() / 1e6 - OX, q.GetTop() / 1e6 - OY
                a1, b1 = q.GetRight() / 1e6 - OX, q.GetBottom() / 1e6 - OY
                poly = (F * 8)(a0, b0, a1, b0, a1, b1, a0, b1)
                L.rast_poly(W, H, x0, y0, RES, vg, poly, 4, via[0] / 2 + 0.06, 2)
        for it in s.reserved:
            if it[0] == "via":
                _, n, x, y, d = it
                if not (x0 - 2 < x < win[2] + 2 and y0 - 2 < y < win[3] + 2):
                    continue
                disc(x, y, d / 2 + via[0] / 2 + 0.16)
                if n != net:
                    for lay in ("F", "B"):
                        g = (ctypes.c_uint8 * (W * H)).from_buffer_copy(blk[lay])
                        a = (F * 4)(x, y, x, y)
                        L.rast_poly(W, H, x0, y0, RES, g, a, 2, d / 2 + w / 2 + clr, 2)
                        blk[lay] = bytes(g)
            else:
                _, n, p, q, tw, layer = it
                if n == net or layer not in ("F", "B", "L3") or max(p[0], q[0]) < x0 - 1 or min(p[0], q[0]) > win[2] + 1 \
                   or max(p[1], q[1]) < y0 - 1 or min(p[1], q[1]) > win[3] + 1:
                    continue
                a = (F * 4)(p[0], p[1], q[0], q[1])
                if layer != "L3":
                    g = (ctypes.c_uint8 * (W * H)).from_buffer_copy(blk[layer])
                    L.rast_poly(W, H, x0, y0, RES, g, a, 2, tw / 2 + w / 2 + clr, 2)
                    blk[layer] = bytes(g)
                L.rast_poly(W, H, x0, y0, RES, vg, a, 2, tw / 2 + via[0] / 2 + clr, 2)
        for t in c.b.GetTracks():                              # own drawing: hand tracks on L3 also bar new vias
            if t.GetClass() != "PCB_VIA" and t.GetLayer() == pcbnew.In2_Cu and t.GetNetname() != net:
                p, q = t.GetStart(), t.GetEnd()
                a = (F * 4)(p.x / 1e6 - OX, p.y / 1e6 - OY, q.x / 1e6 - OX, q.y / 1e6 - OY)
                L.rast_poly(W, H, x0, y0, RES, vg, a, 2, t.GetWidth() / 2e6 + via[0] / 2 + clr, 2)
        for t in c.b.GetTracks():
            if t.GetClass() == "PCB_VIA" and t.GetNetname() == net:
                q = t.GetPosition()
                disc(q.x / 1e6 - OX, q.y / 1e6 - OY, (t.GetDrillValue() / 2e6) + via[1] / 2 + 0.26)
        own = set()
        for t in c.b.GetTracks():
            if t.GetClass() == "PCB_VIA" and t.GetNetname() == net:
                q = t.GetPosition()
                i, j = round((q.x / 1e6 - OX - x0) / RES), round((q.y / 1e6 - OY - y0) / RES)
                if 0 <= i < W and 0 <= j < H:
                    own.add(j * W + i)
        s._own = own
        return blk, bytes(vg), W, H

    def run(s, net, a, b=None, w=0.15, layers=("F",), via=(0.45, 0.2), margin=3.0, clr=0.155,
            win=None, maxn=400000, quiet=False):
        """A* from point a (on F) to point b (on F), or, with b=None, to the nearest place a via fits
        (the via is then placed). Returns True / the via position, or None."""
        c = s.c
        full = c.net(net)
        if win is None:
            pts = [a] + ([b] if b else [])
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            win = (min(xs) - margin, min(ys) - margin, max(xs) + margin, max(ys) + margin)
        x0 = a[0] - math.ceil((a[0] - win[0]) / RES) * RES
        y0 = a[1] - math.ceil((a[1] - win[1]) / RES) * RES
        win = (x0, y0, win[2], win[3])
        blk, vg, W, H = s._grids(full, win, w, clr, via)
        layers = list(layers)
        if b is None:
            goal = None
        else:
            gx, gy = round((b[0] - x0) / RES), round((b[1] - y0) / RES)
            goal = gy * W + gx
        sx, sy = round((a[0] - x0) / RES), round((a[1] - y0) / RES)
        N = W * H
        start = sy * W + sx  # layer 0 = F
        best = {start: 0.0}
        par = {start: -1}
        pdir = {start: -1}
        h0 = lambda i: 0.0
        if goal is not None:
            def h0(i):
                dx, dy = abs(i % W - gx), abs(i // W - gy)
                return max(dx, dy) + 0.4142 * min(dx, dy)
        q = [(h0(start), 0.0, start)]
        grids = [blk["F"], blk["B"]]
        own = s._own
        use_b = "B" in layers
        found = None
        it = 0
        while q:
            _, g, k = heapq.heappop(q)
            if g > best[k] + 1e-9:
                continue
            it += 1
            if it > maxn:
                break
            lay, i = divmod(k, N)
            x, y = i % W, i // W
            if goal is None:
                if lay == 0 and not vg[i]:
                    found = k
                    break
            elif i == goal and lay == 0:
                found = k
                break
            G = grids[lay]
            pd = pdir[k]
            for d, (dx, dy) in enumerate(NB):
                nx, ny = x + dx, y + dy
                if nx < 0 or ny < 0 or nx >= W or ny >= H:
                    continue
                j = ny * W + nx
                v = G[j]
                if v == 2 and j != goal:
                    continue
                if pd >= 0:
                    turn = min((d - pd) % 8, (pd - d) % 8)
                    if turn > 2:
                        continue
                else:
                    turn = 0
                step = 1.41421356 if d & 1 else 1.0
                ng = g + step * (1.8 if v == 1 else 1.0) + (0, 2.0, 7.0)[turn]
                nk = lay * N + j
                if ng < best.get(nk, 1e18):
                    best[nk] = ng
                    par[nk] = k
                    pdir[nk] = d
                    heapq.heappush(q, (ng + h0(j), ng, nk))
            if use_b and (not vg[i] or i in own):
                nk = (1 - lay) * N + i
                ng = g + 1.2 / RES
                if ng < best.get(nk, 1e18):
                    best[nk] = ng
                    par[nk] = k
                    pdir[nk] = -1
                    heapq.heappush(q, (ng + h0(i), ng, nk))
        if found is None:
            if os.environ.get("DATA_DBG") and not quiet:
                xs = [x0 + (k % N % W) * RES for k in best]
                ys = [y0 + (k % N // W) * RES for k in best]
                print("  dbg", net, a, b, "cells", len(best), "it", it, "reach x %.2f..%.2f y %.2f..%.2f" % (min(xs), max(xs), min(ys), max(ys)),
                      "goal", None if goal is None else (grids[0][goal], grids[1][goal]))
            if not quiet:
                s.fail.append((net, a, b))
            return None
        path = []
        k = found
        while k >= 0:
            lay, i = divmod(k, N)
            path.append((lay, x0 + (i % W) * RES, y0 + (i // W) * RES))
            k = par[k]
        path.reverse()
        path[0] = (path[0][0], a[0], a[1])
        if b is not None:
            path[-1] = (path[-1][0], b[0], b[1])
        seg = [path[0][1:]]
        lay = path[0][0]
        for n in range(1, len(path)):
            l2, x, y = path[n]
            if l2 != lay:
                c.track(net, _simp(seg), w, "FB"[lay])
                if round((seg[-1][1] - y0) / RES) * W + round((seg[-1][0] - x0) / RES) not in own:
                    c.via(net, seg[-1][0], seg[-1][1], via[0], via[1])
                lay = l2
                seg = [(x, y)]
            else:
                seg.append((x, y))
        c.track(net, _simp(seg), w, "FB"[lay])
        if b is None:
            end = seg[-1]
            c.via(net, end[0], end[1], via[0], via[1])
            return end
        return True


def _simp(p):
    if len(p) < 3:
        return p
    o = [p[0]]
    for i in range(1, len(p) - 1):
        a, b, d = o[-1], p[i], p[i + 1]
        if abs((b[0] - a[0]) * (d[1] - b[1]) - (b[1] - a[1]) * (d[0] - b[0])) > 1e-7:
            o.append(b)
    o.append(p[-1])
    return o


def pathlen(c, net, a, b):
    """shortest copper length along this net's tracks from point a to point b (vias count 0)."""
    full = c.net(net)
    adj = {}
    key = lambda x, y, l: (round(x, 3), round(y, 3), l)
    vias = []
    for t in c.b.GetTracks():
        if t.GetNetname() != full:
            continue
        if t.GetClass() == "PCB_VIA":
            q = t.GetPosition()
            vias.append((q.x / 1e6 - OX, q.y / 1e6 - OY))
            continue
        p, q = t.GetStart(), t.GetEnd()
        l = t.GetLayer()
        u = key(p.x / 1e6 - OX, p.y / 1e6 - OY, l)
        v = key(q.x / 1e6 - OX, q.y / 1e6 - OY, l)
        d = math.hypot(p.x - q.x, p.y - q.y) / 1e6
        adj.setdefault(u, []).append((v, d))
        adj.setdefault(v, []).append((u, d))
    nodes = list(adj)

    def near(pt, r):
        return [n for n in nodes if math.hypot(n[0] - pt[0], n[1] - pt[1]) <= r]

    for v in vias:
        ns = near(v, 0.02)
        for u in ns:
            for w in ns:
                if u != w:
                    adj[u].append((w, 0.0))
    # pads join tracks of the same layer that end inside them
    for f in c.b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname() != full:
                continue
            bb = p.GetBoundingBox()
            x0, y0, x1, y1 = bb.GetLeft() / 1e6 - OX, bb.GetTop() / 1e6 - OY, bb.GetRight() / 1e6 - OX, bb.GetBottom() / 1e6 - OY
            tht = p.GetDrillSizeX() > 0
            ns = [n for n in nodes if (tht or n[2] == pcbnew.F_Cu)
                  and x0 - .001 <= n[0] <= x1 + .001 and y0 - .001 <= n[1] <= y1 + .001]
            for u in ns:
                for w in ns:
                    if u != w:
                        adj[u].append((w, math.hypot(u[0] - w[0], u[1] - w[1])))
    src, dst = near(a, 0.03), set(near(b, 0.03))
    if not src or not dst:
        return None
    q = [(0.0, n) for n in src]
    best = {n: 0.0 for n in src}
    while q:
        d, u = heapq.heappop(q)
        if u in dst:
            return d
        if d > best[u]:
            continue
        for v, w in adj[u]:
            if d + w < best.get(v, 1e18):
                best[v] = d + w
                heapq.heappush(q, (d + w, v))
    return None
