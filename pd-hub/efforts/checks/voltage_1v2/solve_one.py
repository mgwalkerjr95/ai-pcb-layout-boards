"""solve.py's sheet-of-resistors calculation for any board of the hub circuit (same code for the model: the function below
is solve.py's run() with the geometry file and the net name passed in). Box only.
    python solve_one.py NAME GEO.json NET HUB1,HUB2      -> v12_NAME.json, v_NAME.npz
Source: the inductor's pad on NET (the only L pad on it), held at 1.200 V."""
import json, math, sys
from pathlib import Path
import numpy as np, skia, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.ndimage import label
H = Path(__file__).resolve().parent; PX = 50; RHO = 1.72e-8; LAY = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]; TH = [35e-6, 15.2e-6, 15.2e-6, 35e-6]; ZL = [0, .21, 1.39, 1.6]
W = skia.ColorWHITE
def run(side, geo, net, src, hubs):
    g = json.loads(Path(geo).read_text()); ren = dict(zip(g["copper_layers"], LAY)); assert len(g["copper_layers"]) == 4 and not [a for a in g["arcs"] if a["net"] == net]   # a board may name its inner layers itself
    for t in g["tracks"]: t["layer"] = ren.get(t["layer"], t["layer"])
    for z in g["zones"]: z["filled"] = {ren.get(k, k): v for k, v in z["filled"].items()}
    for p in g["pads"]: p["layers"] = [ren.get(x, x) for x in p["layers"]]
    f = lambda k: [q for q in g[k] if q["net"] == net]
    pads, vias = f("pads"), f("vias"); pts = [q for p in pads for q in p["poly"]] + [q for t in f("tracks") for q in (t["start"], t["end"])] + [q for z in f("zones") for v in z["filled"].values() for a in v for q in a["outline"]]
    x0, y0 = (min(p[i] for p in pts) - 1 for i in (0, 1)); nx, ny = (int((max(p[i] for p in pts) + 1 - o) * PX) for i, o in ((0, x0), (1, y0)))
    cov = []
    for l in LAY:
        s = skia.Surface(nx, ny); c = s.getCanvas(); c.clear(skia.ColorBLACK); c.scale(PX, PX); c.translate(-x0, -y0); P = lambda w=None: skia.Paint(AntiAlias=True, Color=W, **(dict(Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap) if w else {}))
        for z in f("zones"):
            for a in z["filled"].get(l, []):
                p = skia.Path()
                for q in (a["outline"], *a["holes"]): p.addPoly([skia.Point(*v) for v in q], True)
                p.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(p, P())
        for t in f("tracks"):
            if t["layer"] == l: c.drawLine(*t["start"], *t["end"], P(t["width"]))
        for v in vias: c.drawCircle(*v["pos"], v["size"] / 2, P())
        for q in pads:
            if l in q["layers"] or "*.Cu" in q["layers"]:
                p = skia.Path(); p.addPoly([skia.Point(*v) for v in q["poly"]], True); c.drawPath(p, P())
        cov.append(s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(float) / 255)
    cov = np.array(cov); idx = -np.ones(cov.shape, int); on = cov > .08; n = on.sum(); idx[on] = np.arange(n); I, J, G = [], [], []
    for l in range(4):
        gs = TH[l] / RHO
        for a, b in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
            ca, cb, ia, ib = cov[l][a], cov[l][b], idx[l][a], idx[l][b]; m = (ia >= 0) & (ib >= 0)
            I.append(ia[m]); J.append(ib[m]); G.append(gs * 2 * ca[m] * cb[m] / (ca[m] + cb[m]))
    yy, xx = np.mgrid[0:ny, 0:nx]; disk = lambda x, y, r: np.hypot(xx / PX + x0 - x + .5 / PX, yy / PX + y0 - y + .5 / PX) <= r
    nv = n; ex = []
    for v in vias:                                                      # each via: one node a layer, tied to its pad, joined down the wall
        area = math.pi * (v["drill"] * 1e-3) * 20e-6; m = disk(*v["pos"], v["size"] / 2)
        for l in range(4):
            q = idx[l][m & on[l]]; I.append(np.full(len(q), nv + l)); J.append(q); G.append(np.full(len(q), 1e5 / max(len(q), 1)))
        for l in range(3): I.append([nv + l]); J.append([nv + l + 1]); G.append([area / (RHO * (ZL[l + 1] - ZL[l]) * 1e-3)])
        nv += 4
    pn = {}
    for p in pads:                                                      # a pad is one node (solder and lead)
        l = LAY.index(next((x for x in p["layers"] if x in LAY), "F.Cu")); w = max(abs(q[0] - p["pos"][0]) for q in p["poly"]); h = max(abs(q[1] - p["pos"][1]) for q in p["poly"])
        m = (np.abs(xx / PX + x0 - p["pos"][0]) < w) & (np.abs(yy / PX + y0 - p["pos"][1]) < h) & on[l]; q = idx[l][m]; pn[p["ref"] + "." + p["number"]] = nv
        I.append(np.full(len(q), nv)); J.append(q); G.append(np.full(len(q), 1e5 / len(q))); nv += 1
    I, J, G = map(np.concatenate, (I, J, G)); A = sp.coo_matrix((G, (I, J)), (nv, nv)).tocsr(); A = A + A.T; L = sp.diags(np.asarray(A.sum(1)).ravel()) - A
    nc, lab = sp.csgraph.connected_components(A); s0 = pn[src]; keep = np.where((lab == lab[s0]) & (np.arange(nv) != s0))[0]
    lu = sl.splu(L[keep][:, keep].tocsc()); pin = {u: [pn[k] for k in pn if k.split(".")[0] == u] for u in hubs}
    assert all(lab[q] == lab[s0] for v in pin.values() for q in v), "a hub pin is not joined to the source"
    out = {}
    for name, amp in (("0.683 A a hub (datasheet, four ports)", .683), ("0.515 A a hub (three ports, interpolated)", .515), ("0.2 A a hub", .2)):
        b = np.zeros(nv)
        for q in pin.values():
            for k in q: b[k] -= amp / len(q)
        V = np.full(nv, 1.2); V[keep] = lu.solve(b[keep] + 1.2 * np.asarray(L[keep][:, [s0]].todense()).ravel() * -1)
        r = {u: (round(min(V[k] for k in q), 3), round(max(V[k] for k in q), 3)) for u, q in pin.items()}; out[name] = r; print(side, name, r, flush=True)
        if amp == .515: np.savez_compressed(H / f"v_{side}.npz", V=np.where(on, V[np.maximum(idx, 0)], np.nan).astype(np.float32), cov=cov.astype(np.float16), x0=x0, y0=y0, px=PX); pins = {k: round(float(V[v]), 4) for k, v in pn.items()}; vv = [[v["pos"], [round(float(V[n + 4 * i + l]), 4) for l in range(4)]] for i, v in enumerate(vias)]
    one = np.zeros(nv)
    return dict(min_max_V=out, pads_at_515mA=pins, vias_at_515mA=vv)
name, geo, net, hubs = sys.argv[1:5]; hubs = hubs.split(",")
k = json.loads(Path(geo).read_text()); ind = [p for p in k["pads"] if p["net"] == net and p["ref"][0] == "L"]; print(name, "source", [(p["ref"], p["number"]) for p in ind], flush=True); assert len(ind) == 1
for u in hubs: assert len([p for p in k["pads"] if p["net"] == net and p["ref"] == u]) == 8, u
R = run(name, geo, net, f"{ind[0]['ref']}.{ind[0]['number']}", hubs); R["source"] = f"{ind[0]['ref']}.{ind[0]['number']}"; R["net"] = net
(H / f"v12_{name}.json").write_text(json.dumps(R, indent=1))
