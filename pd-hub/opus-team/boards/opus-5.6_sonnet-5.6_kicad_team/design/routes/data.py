"""DATA-PATH copper (owner: data): host port, hub1, hub2, card reader, USB-A ports, all USB pairs.
Order: explicit 90 ohm pairs -> pair fan-outs -> power pours -> SD bus -> local single tracks and plane vias (data_lib)."""
import pcbnew
from build_board import OX, OY
from data_lib import Router, pathlen, reserved_copper
from pairs import offset

SS_W = 0.2
EXT = {}                                  # hand-routed fan-out lengths, for the report


def route(c):
    pair0 = c.pair
    c.pair = lambda *a, **k: pair0(*a, **dict({"g": 0.129}, **k))     # 0.127 rule: keep corners legal after rounding
    R = Router(c, reserved_copper(c))
    pd_runs(c)
    host(c)
    hubs(c)
    card_pairs(c)
    usba_pairs(c)
    pours(c)
    sd_bus(c)
    hub_xtal(c)
    hub1_right(c)
    a1_ctl(c)
    gnd_return(c)
    pin49(c)
    gl_sides(c)
    escapes(c)
    gnd_mid(c)
    local(c, R)
    report(c)
    if R.fail:
        print("data: NOT ROUTED (net, from, to):")
        for f in R.fail:
            print("     ", f[0], f[1], f[2])


# --------------------------------------------------------------------------- helpers
def T(c, net, *pts, w=SS_W, layer="F"):
    c.track(net, list(pts), w, layer)


def plen(p):
    return sum(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5 for a, b in zip(p, p[1:]))


def PN(c, stem, p, n, w=SS_W, layer="F"):
    """hand-routed pair section; returns P - N length"""
    c.track(stem + "_P", p, w, layer)
    c.track(stem + "_N", n, w, layer)
    return plen(p) - plen(n)


def pend(c, ref, stem, d):
    return c.ends(ref, stem, d)


def bumps(p, i, a, n, side, top=0.2, lead=0.15):
    """insert n 45-degree trapezoid detours of height a into segment i of polyline p; side +1 = right of travel"""
    (x0, y0), (x1, y1) = p[i], p[i + 1]
    l = plen([p[i], p[i + 1]])
    d = ((x1 - x0) / l, (y1 - y0) / l)
    q = (-d[1] * side, d[0] * side)
    at = lambda t, h: (x0 + d[0] * t + q[0] * h, y0 + d[1] * t + q[1] * h)
    o = []
    t = lead
    for _ in range(n):
        o += [at(t, 0), at(t + a, a), at(t + a + top, a), at(t + 2 * a + top, 0)]
        t += 2 * a + top + lead
    return p[:i + 1] + o + p[i + 1:]


# --------------------------------------------------------------------------- hub1 -> PD ports (L1, no vias)
def pd_runs(c):
    # corridor x (outer = west): 45.6 46.53 47.46 48.39 49.32 50.25 ; band y: 53.15 .. 57.65
    def a(stem):
        return pend(c, "U801", stem, 4)

    def mux(stem, ref):
        return pend(c, ref, stem, 6)

    c.pair("PD1_D", "F", a("PD1_D"), ((14.3365, 60.0), (14.6635, 60.0), 6), lead=(0.35, 0.0), bump=0.15,
           pts=[(52.6, 25.6), (51.8, 24.8), (46.4, 24.8), (45.6, 25.6), (45.6, 52.35), (44.8, 53.15), (36.75, 53.15),
                (34.6, 55.3), (15.3, 55.3), (14.5, 56.1)])
    c.pair("PD1_SSTX", "F", a("PD1_SSTX"), mux("PD1_SSTX", "U502"), lead=(0.35, 0.8), bump=0.15,
           pts=[(52.25, 26.4), (51.65, 25.8), (47.33, 25.8), (46.53, 26.6), (46.53, 53.25), (45.73, 54.05), (37.1, 54.05),
                (34.95, 56.2), (17.8, 56.2), (17.0, 57.0)])
    c.pair("PD1_SSRX", "F", a("PD1_SSRX"), mux("PD1_SSRX", "U502"), lead=(0.35, 0.8), bump=0.15,
           pts=[(48.26, 27.6), (47.46, 28.4), (47.46, 54.15), (46.66, 54.95), (37.45, 54.95), (35.3, 57.1),
                (19.8, 57.1), (19.0, 57.9)])
    c.pair("PD2_D", "F", a("PD2_D"), ((37.2365, 60.0), (37.5635, 60.0), 6), lead=(0.35, 0.0), bump=0.15,
           pts=[(51.9, 28.4), (51.65, 28.65), (49.19, 28.65), (48.39, 29.45), (48.39, 55.05), (47.59, 55.85),
                (38.2, 55.85), (37.4, 56.65)])
    c.pair("PD2_SSTX", "F", a("PD2_SSTX"), mux("PD2_SSTX", "U602"), lead=(0.35, 0.8), bump=0.15,
           pts=[(52.6, 29.2), (52.2, 29.6), (49.97, 29.6), (49.32, 30.25), (49.32, 55.95), (48.52, 56.75),
                (40.7, 56.75), (39.9, 57.55)])
    c.pair("PD2_SSRX", "F", a("PD2_SSRX"), mux("PD2_SSRX", "U602"), lead=(0.25, 0.8), bump=0.15,
           pts=[(52.72, 30.4), (51.92, 31.2), (51.05, 31.2), (50.25, 32.0), (50.25, 56.85), (49.45, 57.65),
                (42.3, 57.65), (41.9, 58.05)])


# --------------------------------------------------------------------------- USB-C computer port
def host(c):
    n = lambda s: "host/" + s
    # ---- TX1: A2/A3 -> D701 -> C701/C702 -> mux
    PN(c, n("CTX1"), [(62.25, 9.03), (62.25, 10.55), (62.7, 11.0), (62.7, 12.9), (62.95, 13.15), (62.95, 13.75)],
       [(61.75, 9.03), (61.75, 10.6), (62.2, 11.05), (62.2, 12.7), (61.95, 12.95), (61.95, 13.75)])
    c.pair(n("MTX1"), "F", ((62.95, 14.71), (61.95, 14.71), 2), pend(c, "U701", n("MTX1"), 6),
           pts=[(62.45, 15.25), (62.1, 15.6), (61.0, 15.6), (60.8, 15.8)], tune=False, lead=(0.54, 0.35), g=0.14)
    # ---- TX2: B2/B3 -> vias between the pad rows -> L4 -> via pair -> D702
    PN(c, n("CTX2"), [(58.0, 7.33), (58.0, 8.18)], [(58.5, 7.33), (58.5, 8.06), (58.62, 8.18)])
    c.via(n("CTX2") + "_P", 58.0, 8.18)
    c.via(n("CTX2") + "_N", 58.62, 8.18)
    C = [(58.31, 8.5), (58.31, 8.65), (57.21, 9.75), (56.45, 9.75), (56.05, 10.15), (56.05, 10.3)]
    PN(c, n("CTX2"), [(58.0, 8.18), (58.0, 8.355)] + offset(C, 0.1645) + [(55.725, 10.35)],
       [(58.62, 8.18), (58.62, 8.355)] + offset(C, -0.1645) + [(56.375, 10.35)], layer="B")
    c.via_pair(n("CTX2"), 56.05, 10.35, 2, sp=0.65, gndv=False, p_right=True)
    c.vias("GND", [(55.1, 10.35), (57.12, 10.45)], 0.45, 0.2)
    PN(c, n("CTX2"), [(55.725, 10.35), (55.8, 10.43), (55.8, 12.9), (55.55, 13.15), (55.55, 13.75)],
       [(56.375, 10.35), (56.3, 10.43), (56.3, 12.9), (56.55, 13.15), (56.55, 13.75)])
    c.pair(n("MTX2"), "F", ((55.55, 14.71), (56.55, 14.71), 2), pend(c, "U701", n("MTX2"), 6),
           pts=[(56.05, 15.15), (56.5, 15.6), (59.0, 15.6), (59.2, 15.8)], tune=False)
    # ---- RX1: B10/B11 -> vias between the pad rows -> L4 -> via pair -> D701 -> mux right side
    k = PN(c, n("CRX1"), [(62.5, 7.33), (62.5, 8.18)], [(62.0, 7.33), (62.0, 8.08), (61.9, 8.18)])
    c.via(n("CRX1") + "_P", 62.5, 8.18)
    c.via(n("CRX1") + "_N", 61.9, 8.18)
    k += PN(c, n("CRX1"), [(62.5, 8.18), (62.5, 8.55), (64.275, 10.325), (64.275, 10.35)],
            [(61.9, 8.18), (61.9, 8.614), (63.5, 10.214), (63.625, 10.35)], layer="B")
    c.via_pair(n("CRX1"), 63.95, 10.35, 2, sp=0.65, gndv=False, p_right=False)
    c.vias("GND", [(63.17, 10.77), (64.95, 10.35)], 0.45, 0.2)
    s1 = PN(c, n("CRX1"), [(64.275, 10.35), (64.2, 10.43), (64.2, 12.015)], [(63.625, 10.35), (63.7, 10.43), (63.7, 12.015)])
    s1 += k
    C = [(63.95, 12.45), (63.95, 12.6), (64.2, 12.85), (64.2, 16.2), (63.37, 17.03), (61.8, 17.03)]
    cp = [(64.2, 12.015)] + offset(C, -0.1645) + [(61.45, 17.23)]     # P: east / outer
    cn = [(63.7, 12.015)] + offset(C, 0.1645) + [(61.45, 16.83)]
    need = s1 + plen(cp) - plen(cn)
    cn = bumps(cn, 3, need / (2 * 0.828), 2, 1, top=0.15, lead=0.1)
    c.track(n("CRX1") + "_P", cp, SS_W, "F")
    c.track(n("CRX1") + "_N", cn, SS_W, "F")
    # ---- RX2: A10/A11 -> D702 -> mux top
    PN(c, n("CRX2"), [(57.75, 9.03), (57.75, 10.5), (57.3, 10.95), (57.3, 12.015)],
       [(58.25, 9.03), (58.25, 10.5), (57.8, 10.95), (57.8, 12.015)])
    c.pair(n("CRX2"), "F", ((57.3, 12.015), (57.8, 12.015), 2), pend(c, "U701", n("CRX2"), 6),
           pts=[(57.55, 12.9), (60.0, 15.35)], tune=False)
    # ---- D+/D- : B6 drops straight onto A6; B7 reaches A7 on L4; then D703
    T(c, "UP_D_P", (60.0, 7.33), (60.0, 8.45), (60.25, 8.7), (60.25, 9.03), w=0.15)
    T(c, "UP_D_P", (60.25, 9.03), (60.25, 9.95))
    T(c, "UP_D_N", (59.75, 9.03), (59.75, 10.0))
    T(c, "UP_D_N", (60.5, 7.33), (60.5, 7.9), (60.65, 8.05), (60.65, 8.18), w=0.15)
    c.via("UP_D_N", 60.65, 8.18)
    T(c, "UP_D_N", (60.65, 8.18), (60.65, 9.1), (59.75, 10.0), w=0.15, layer="B")
    c.via("UP_D_N", 59.75, 10.0)
    PN(c, "UP_D", [(60.25, 9.95), (60.25, 10.2), (59.5, 10.95), (59.5, 12.015)],
       [(59.75, 10.0), (59.75, 10.2), (59.0, 10.95), (59.0, 12.015)])
    # ---- D703 -> hub1 (L4 under the mux)
    c.via_pair("UP_D", 59.25, 12.9, 2, sp=0.65, gndv=False, p_right=False)
    PN(c, "UP_D", [(59.5, 12.015), (59.575, 12.5), (59.575, 12.9)], [(59.0, 12.015), (58.925, 12.5), (58.925, 12.9)])
    c.via("GND", 58.35, 12.55)
    c.via("GND", 60.33, 12.9)
    c.via_pair("UP_D", 58.15, 22.8, 2, sp=0.6, gndv=False, p_right=False)
    c.pair("UP_D", "B", ((59.575, 12.9), (58.925, 12.9), 2), ((58.45, 22.8), (57.85, 22.8), 6), lead=(0.35, 0.35), tune=False,
           pts=[(59.25, 14.0), (63.4, 18.15), (63.4, 19.7), (61.1, 22.0), (58.5, 22.0), (58.15, 22.35)])
    PN(c, "UP_D", [(58.45, 22.8), (58.3, 22.95), (58.3, 24.6)], [(57.85, 22.8), (57.9, 22.85), (57.9, 24.6)])
    # ---- upstream SuperSpeed: TX (mux -> hub RX) on L1, RX (hub TX -> mux) on L4 with vias
    c.pair("UP_SSTX", "F", pend(c, "U701", "UP_SSTX", 2), pend(c, "U801", "UP_SSTX", 6), lead=(0.42, 0.35), bump=0.15,
           pts=[(59.6, 20.0), (57.22, 22.38), (57.22, 23.8), (57.32, 23.9)])
    c.via_pair("UP_SSRX", 60.95, 20.3, 2, sp=0.65, gndv=False, p_right=False)
    c.via("GND", 61.89, 20.3)
    s1 = c.pair("UP_SSRX", "F", pend(c, "U701", "UP_SSRX", 2), ((61.275, 20.3), (60.625, 20.3), 6), lead=(0.35, 0.3),
                tune=False, pts=[(60.8, 19.35), (60.95, 19.5)])
    c.via_pair("UP_SSRX", 55.75, 21.6, 2, sp=0.65, gndv=False, p_right=False)
    s3 = c.pair("UP_SSRX", "F", ((56.075, 21.6), (55.425, 21.6), 2), pend(c, "U801", "UP_SSRX", 6), lead=(0.35, 0.35),
                tune=False, sprev=s1, pts=[(55.75, 23.75), (56.1, 24.1)])
    c.pair("UP_SSRX", "B", ((61.275, 20.3), (60.625, 20.3), 2), ((56.075, 21.6), (55.425, 21.6), 6), lead=(0.25, 0.0),
           pts=[(60.95, 20.65), (60.5, 21.1), (56.2, 21.08), (55.95, 21.08), (55.75, 21.28), (55.75, 21.4)], sprev=s3, bump=0.2)
    c.vias("GND", [(56.75, 21.75)], 0.45, 0.2)
    host_low(c)


def host_low(c):
    """connector side of CC1/CC2, the VBUS pins and the shell-row grounds (before anything is auto-routed around them)"""
    T(c, "host/CC1", (60.75, 9.03), (60.75, 10.35), (61.0, 10.6), (61.0, 12.015), w=0.15)
    T(c, "host/CC2", (59.5, 7.33), (59.55, 8.13), (59.55, 8.18), w=0.15)
    c.via("host/CC2", 59.55, 8.18)
    T(c, "host/CC2", (59.55, 8.18), (59.3, 8.43), (59.3, 10.45), (59.85, 11.0), (60.41, 11.0), (60.51, 10.87), w=0.15, layer="B")
    c.via("host/CC2", 60.51, 10.87)
    T(c, "host/CC2", (60.51, 10.87), (60.5, 10.95), (60.5, 12.015), w=0.15)
    T(c, "host/CC2", (57.4, 18.88), (57.4, 19.56), (57.36, 19.6), w=0.15)
    c.via("host/CC2", 57.36, 19.6)
    T(c, "host/CC1", (57.8, 18.88), (57.8, 19.9), (57.85, 19.95), w=0.15)
    c.via("host/CC1", 57.85, 19.95)
    v = "VBUS_HOST"
    T(c, v, (59.0, 7.33), (59.09, 7.6), (59.09, 8.35), (58.75, 8.69), (58.75, 9.03), w=0.18)
    T(c, v, (61.5, 7.33), (61.43, 7.6), (61.43, 8.45), (61.25, 8.63), (61.25, 9.03), w=0.2)
    for xa, xv in ((58.75, 58.8), (61.25, 61.2)):
        T(c, v, (xa, 9.03), (xv, 9.4), (xv, 10.0), w=0.25)
        c.via(v, xv, 10.0)
    T(c, v, (58.8, 10.0), (59.24, 10.44), (60.76, 10.44), (61.2, 10.0), w=0.15, layer="L3")
    T(c, v, (58.8, 10.0), (58.3, 10.0), (57.75, 10.55), (57.75, 14.25), (58.0, 14.5), w=0.2, layer="L3")
    c.via(v, 58.0, 14.5)
    # ground pins of both rows
    T(c, "GND", (57.5, 7.33), (57.5, 8.08), (57.4, 8.18), w=0.2)
    T(c, "GND", (57.4, 8.18), (57.36, 8.3), (57.36, 8.64), (57.25, 8.75), (57.25, 9.03), w=0.15)
    c.via("GND", 57.4, 8.18)
    T(c, "GND", (63.0, 7.33), (62.97, 7.9), (62.97, 8.48), (62.75, 8.7), (62.75, 9.03), w=0.19)
    T(c, "GND", (62.75, 9.03), (62.75, 10.44), (63.17, 10.77), c.pad("D701", "8"), w=0.2)
    T(c, "host/DIR", (61.45, 18.43), (62.1, 18.43), (62.3, 18.63), (62.69, 18.63), w=0.15)
    T(c, "+3V3", (60.2, 18.88), (60.2, 19.7), (60.25, 19.75), w=0.18)
    c.via("+3V3", 60.25, 19.75)
    T(c, "+3V3", (60.25, 19.75), (62.15, 19.75), (62.4, 19.5), w=0.25, layer="B")
    c.via("+3V3", 62.4, 19.5)
    T(c, "+3V3", (62.4, 19.5), (63.35, 19.5), (63.4, 19.55), w=0.3)
    # 5 V of U701: C707 and pin 30 on to power's L4 track end
    T(c, "+5V", (56.28, 20.63), (56.28, 18.43), w=0.3)
    T(c, "+5V", (55.68, 18.43), (55.68, 18.92), (55.4, 19.17), (54.4, 19.17), (54.0, 18.8), w=0.3)
    # shell tabs of J701 together
    for xa, xb in ((55.87, 55.51), (64.13, 64.49)):
        T(c, "host/SHIELD", (xa, 7.12), (xa, 6.0), (xb, 5.64), (xb, 1.17), w=0.4, layer="B")
    T(c, "host/SHIELD", (55.87, 6.0), (56.4, 5.47), (63.6, 5.47), (64.13, 6.0), w=0.4, layer="B")


# --------------------------------------------------------------------------- hub1 <-> hub2
def hubs(c):
    # hub1 port 3 -> hub2 upstream
    c.pair("hub1/H1P3_TX", "F", pend(c, "U801", "hub1/H1P3_TX", 2), ((54.8, 34.72), (55.85, 34.72), 6), lead=(0.35, 0.5),
           pts=[(55.7, 33.1), (55.325, 33.475)])
    c.pair("H2UP_RX", "F", ((54.8, 35.68), (55.85, 35.68), 2), pend(c, "U901", "H2UP_RX", 4), lead=(0.5, 0.35), bump=0.15,
           pts=[(55.325, 36.5), (53.2, 38.625), (53.2, 48.6), (54.4, 49.8), (56.6, 49.8), (57.0, 49.4)])
    # hub2 upstream -> hub1 port 3
    sa = c.pair("hub2/H2UP_TX", "F", pend(c, "U901", "hub2/H2UP_TX", 4), ((54.1, 43.08), (55.1, 43.08), 2), lead=(0.35, 0.5),
           pts=[(56.95, 48.15), (55.9, 48.15), (54.6, 46.85)], tune=False)
    c.pair("H1P3_RX", "F", ((54.1, 42.12), (55.1, 42.12), 6), pend(c, "U801", "H1P3_RX", 2), lead=(0.5, 0.35), bump=0.45, sprev=sa,
           pts=[(54.6, 38.6), (57.16, 36.04), (57.16, 32.4)], g=0.14)
    # USB 2.0 part of the same link: L4, with the D+/D- twist at the hub1 end (hub pinouts are mirrored)
    p = [(54.7, 31.4), (54.7, 32.2), (54.45, 32.45)]
    q = [(55.1, 31.4), (55.1, 32.9), (54.4, 33.6), (53.8, 33.6)]
    sk = PN(c, "H2UP_D", p, q)
    c.via("H2UP_D_P", 54.45, 32.45)
    c.via("H2UP_D_N", 53.8, 33.6)
    sk += PN(c, "H2UP_D", [(54.45, 32.45), (54.45, 33.72), (54.27, 33.9)], [(53.8, 33.6), (53.93, 33.73), (53.93, 33.9)], layer="B")
    c.via_pair("H2UP_D", 56.45, 47.22, 0, sp=0.58, gndv=False, p_right=False)
    PN(c, "H2UP_D", [(56.45, 46.93), (56.75, 46.93), (57.02, 47.2), (57.6, 47.2)], [(56.45, 47.51), (56.54, 47.6), (57.6, 47.6)])
    c.pair("H2UP_D", "B", ((54.27, 33.9), (53.93, 33.9), 2), ((56.45, 46.93), (56.45, 47.51), 4), lead=(0.0, 0.35),
           pts=[(54.1, 45.9), (55.42, 47.22)], sprev=sk)


# --------------------------------------------------------------------------- card reader
def card_pairs(c):
    sg = PN(c, "card/GLTX", [(62.9, 38.04), (62.9, 39.0), (62.45, 39.45), (62.45, 39.72)],
            [(62.4, 38.04), (62.4, 38.7), (61.45, 39.65), (61.45, 39.72)])
    c.pair("H2P4_RX", "F", ((62.45, 40.68), (61.45, 40.68), 2), pend(c, "U901", "H2P4_RX", 6), lead=(0.42, 0.35), bump=0.2, sprev=sg,
           pts=[(62.1, 41.3), (62.1, 43.55), (63.4, 44.85)])
    s0 = PN(c, "hub2/H2P4_TX", [(64.4, 47.2), (64.9, 47.2), (64.935, 47.165), (65.05, 47.165)],
            [(64.4, 46.8), (64.9, 46.8), (64.935, 46.835), (65.05, 46.835)])
    s1 = c.pair("CARD_RX", "F", ((64.62, 41.72), (63.62, 41.72), 6), pend(c, "U1001", "CARD_RX", 2), lead=(0.45, 0.35),
                tune=False, pts=[(64.15, 41.0), (64.15, 38.7)])
    # turn north, then north-west, into the AC caps next to the card reader
    C = [(65.05, 47.0), (65.25, 47.0), (65.75, 46.5), (65.75, 45.35), (64.15, 43.75), (64.15, 43.13)]
    cp = offset(C, 0.1645) + [(64.62, 42.68)]          # P: right of travel
    cn = offset(C, -0.1645) + [(63.62, 42.68)]
    need = s0 + s1 + plen(cp) - plen(cn)
    cn = bumps(cn, 3, need / (4 * 0.4142), 2, -1, top=0.15, lead=0.1)
    c.track("hub2/H2P4_TX_P", cp, SS_W, "F")
    c.track("hub2/H2P4_TX_N", cn, SS_W, "F")
    # card USB 2.0 pair on L4
    c.via("CARD_D_P", 65.15, 48.35)
    c.via("CARD_D_N", 65.15, 47.65)
    sk = PN(c, "CARD_D", [(64.4, 48.0), (64.8, 48.0), (65.15, 48.35)], [(64.4, 47.6), (65.1, 47.6), (65.15, 47.65)])
    c.via("CARD_D_P", 61.0, 37.55)
    c.via("CARD_D_N", 61.0, 36.85)
    sk += PN(c, "CARD_D", [(61.71, 37.35), (61.2, 37.35), (61.0, 37.55)], [(61.71, 36.85), (61.0, 36.85)])
    c.pair("CARD_D", "B", ((65.15, 48.35), (65.15, 47.65), 4), ((61.0, 37.55), (61.0, 36.85), 0), lead=(0.35, 0.35),
           pts=[(64.5, 48.0), (63.6, 47.1), (63.6, 45.6), (62.2, 44.2), (62.2, 37.98), (61.42, 37.2)], sprev=sk)


# --------------------------------------------------------------------------- USB-A ports
def usba_pairs(c):
    for k, (dx, pre, tx, rx, dstem, caps, d1, d2, j) in enumerate((
            (0.0, "H2P1", "usba/A1_TX", "usba/A1_RX", "A1_D", ("C1106", "C1107", "C1108", "C1109"), "D1101", "D1102", "J1101"),
            (19.0, "H2P2", "usba/A2_TX", "usba/A2_RX", "A2_D", ("C1116", "C1117", "C1118", "C1119"), "D1103", "D1104", "J1102"))):
        X = lambda x, y, dx=dx: (x + dx, y)
        hubtx, hubrx = pre + "_TX", pre + "_RX"
        # caps -> ESD array (flow-through) -> connector (their skew is taken out on the hub side)
        st = PN(c, tx, [X(59.95, 57.68), X(59.95, 57.75), X(60.45, 58.25), X(60.75, 58.25), X(61.0, 58.5), X(61.0, 59.485)],
                [X(61.0, 57.68), X(61.0, 57.75), X(61.5, 58.25), X(61.5, 59.485)])
        sr = PN(c, rx, [X(62.55, 57.68), X(62.55, 58.05), X(62.5, 58.1), X(62.5, 59.485)],
                [X(63.5, 57.68), X(63.5, 57.8), X(63.0, 58.3), X(63.0, 59.485)])
        st += c.pair(tx, "F", (X(61.0, 59.485), X(61.5, 59.485), 2), (X(58.835, 63.3), X(59.165, 63.3), 6), lead=(0.35, 0.0),
                     pts=[X(61.25, 59.95), X(59.0, 62.2)], tune=False)
        st += PN(c, tx, [X(58.835, 63.3), X(58.0, 64.14), X(58.0, 64.6)], [X(59.165, 63.3), X(60.0, 64.14), X(60.0, 64.6)])
        sr += c.pair(rx, "F", (X(62.5, 59.485), X(63.0, 59.485), 2), (X(65.185, 63.2), X(65.515, 63.2), 6), lead=(0.25, 0.0),
                     pts=[X(62.75, 59.95), X(63.0, 60.2), X(63.4, 60.2), X(65.35, 62.15)], tune=False, g=0.14)
        sr += PN(c, rx, [X(65.185, 63.2), X(64.0, 64.385), X(64.0, 64.6)], [X(65.515, 63.2), X(66.0, 63.685), X(66.0, 64.6)])
        ra, rb = ("R1105", "R1106") if k == 0 else ("R1115", "R1116")   # 220k RX bleed, on the pair (no stub)
        T(c, rx + "_P", X(65.185, 62.45), c.pad(ra, "1"))
        T(c, rx + "_N", X(65.515, 62.45), c.pad(rb, "1"))
        capt = (X(59.95, 56.72), X(61.0, 56.72), 6)
        capr = (X(62.55, 56.72), X(63.5, 56.72), 6)
        if k == 0:
            c.pair(hubtx, "F", pend(c, "U901", hubtx, 2), capt, lead=(0.35, 0.3), bump=0.5, sprev=st,
                   pts=[(59.4, 55.2), (60.47, 56.27)])
            c.pair(hubrx, "F", pend(c, "U901", hubrx, 2), capr, lead=(0.35, 0.3), bump=0.2, sprev=sr,
                   pts=[(60.6, 53.9), (63.02, 56.32)])
        else:
            c.pair(hubtx, "F", pend(c, "U901", hubtx, 2), capt, lead=(0.3, 0.3), bump=0.15, sprev=st,
                   pts=[(62.2, 52.85), (62.34, 52.99), (62.34, 54.0), (62.75, 54.4), (79.05, 54.4), (79.47, 54.82)])
            c.pair(hubrx, "F", pend(c, "U901", hubrx, 2), capr, lead=(0.3, 0.3), bump=0.15, sprev=sr,
                   pts=[(63.4, 52.95), (63.85, 53.4), (81.6, 53.4), (82.02, 53.82)])
        # GND pads in the middle of the flow-through arrays
        T(c, "GND", X(62.0, 59.485), X(62.0, 58.715), X(62.0, 58.3), w=0.2)
        c.via("GND", *X(62.0, 58.3))
        gx, gy = X(62.0, 62.9) if k else X(61.55, 62.95)
        if k:
            T(c, "GND", X(62.0, 61.515), X(62.0, 62.285), (gx, gy), w=0.2)
        else:
            T(c, "GND", X(62.0, 61.515), X(62.0, 62.285), X(62.0, 62.7), X(61.75, 62.95), (gx, gy), w=0.2)
        c.via("GND", gx, gy)
        T(c, "GND", c.pad("R1115" if k else "R1105", "2"), (c.pad("R1115" if k else "R1105", "2")[0], 61.7), w=0.2)
        c.via("GND", c.pad("R1115" if k else "R1105", "2")[0], 61.7)
        # USB 2.0: connector -> ESD (L1), via pair, L4 to the hub
        pleg = [X(63.0, 66.1), X(63.0, 62.285), X(63.0, 61.515)]
        nleg = [X(61.0, 66.1), X(61.0, 63.8), X(61.35, 63.45), X(62.14, 63.45), X(62.5, 63.09), X(62.5, 61.515)]
        if k == 0:
            pleg = [X(63.0, 66.1), X(63.0, 63.85), X(63.0, 62.285), X(63.0, 61.515)]
            nleg = [X(61.0, 66.1), X(61.0, 64.3), X(62.5, 62.8), X(62.5, 61.515)]
        sk = plen(pleg) - plen(nleg)
        c.track(dstem + "_N", nleg, SS_W, "F")
        if k == 1:
            c.track(dstem + "_P", pleg, SS_W, "F")
        c.via(dstem + "_P", *X(62.85, 60.85))
        c.via(dstem + "_N", *X(61.75 if k else 62.1, 60.85))
        sk += PN(c, dstem, [X(63.0, 61.515), X(63.0, 61.0), X(62.85, 60.85)], [X(62.5, 61.515), X(62.5, 61.25), X(62.1, 60.85)] if k == 0 else [X(62.5, 61.515), X(62.5, 61.15), X(62.2, 60.85), X(61.75, 60.85)])
        if k == 0:
            # twist at the hub: N gets its via first, P passes beside it
            sk += PN(c, dstem, [(58.4, 52.4), (58.4, 52.78), (58.2, 52.98), (58.2, 53.95), (58.7, 54.45)],
                     [(58.8, 52.4), (58.8, 53.35), (58.7, 53.45)])
            c.via(dstem + "_N", 58.7, 53.45)
            c.via(dstem + "_P", 58.7, 54.45)
            sk += PN(c, dstem, [(58.7, 54.45), (58.365, 54.785), (58.365, 55.4)], [(58.7, 53.45), (58.035, 54.115), (58.035, 55.4)], layer="B")
            r = c.pair(dstem, "B", ((58.365, 55.4), (58.035, 55.4), 2), ((62.85, 60.85), (62.1, 60.85), 6), lead=(0.0, 0.15),
                       pts=[(58.2, 56.0), (62.475, 60.275), (62.475, 60.45)], sprev=sk, tune=False)
            if r < -0.08:
                pleg = bumps(pleg, 1, min(-r / 0.828, 0.64), 1, 1, top=0.1, lead=0.08)
            c.track(dstem + "_P", pleg, SS_W, "F")
        else:
            sk += PN(c, dstem, [(61.2, 52.4), (61.15, 52.6), (61.15, 53.55), (61.65, 54.05)], [(61.6, 52.4), (61.6, 53.3), (61.65, 53.35)])
            c.via(dstem + "_N", 61.65, 53.35)
            c.via(dstem + "_P", 61.65, 54.05)
            sk += PN(c, dstem, [(61.65, 54.05), (61.765, 54.165), (61.765, 55.4)],
                     [(61.65, 53.35), (61.19, 53.81), (61.19, 54.795), (61.435, 55.04), (61.435, 55.4)], layer="B")
            c.pair(dstem, "B", ((61.765, 55.4), (61.435, 55.4), 2), ((81.85, 60.85), (80.75, 60.85), 6), lead=(0.0, 0.35),
                   pts=[(61.6, 56.6), (62.4, 57.4), (81.2, 57.4), (81.75, 57.95), (81.75, 59.55), (81.3, 60.0)], sprev=sk, bump=0.7)


# --------------------------------------------------------------------------- USB-A power
def pours(c):
    B = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    # shunt -> switch (L1)
    c.zone("usba/A1_IN", "F", [(92.2, 59.3), (95.95, 59.3), (95.95, 60.65), (94.05, 60.65), (94.05, 64.45), (94.95, 64.45),
                               (94.95, 65.6), (92.2, 65.6)], prio=2, clear=0.2)
    c.zone("usba/A2_IN", "F", [(93.35, 51.0), (96.4, 51.0), (96.4, 53.4), (97.3, 53.4), (97.3, 54.4), (95.95, 54.4),
                               (95.95, 53.5), (93.35, 53.5)], prio=2, clear=0.2)
    # switch outputs (L1) to vias
    c.zone("usba/VBUS_A1", "F", B(97.1, 64.45, 99.1, 65.55), prio=2, clear=0.15)
    c.vias("usba/VBUS_A1", [(98.05, 64.65), (98.05, 65.35), (98.75, 65.0)])
    c.zone("usba/VBUS_A2", "F", B(96.1, 56.7, 97.3, 59.0), prio=2, clear=0.15)
    c.vias("usba/VBUS_A2", [(96.25, 57.8), (96.95, 57.8), (96.6, 58.5)])
    c.zone("usba/VBUS_A1", "B", [(52.3, 63.9), (59.8, 63.9), (59.8, 69.9), (66.9, 69.9), (66.9, 59.6), (72.8, 59.6),
                                 (72.8, 69.9), (93.0, 69.9), (93.0, 63.9), (99.4, 63.9), (99.4, 73.6), (52.3, 73.6)], prio=2)
    c.zone("usba/VBUS_A2", "B", [(75.3, 59.4), (86.0, 59.4), (86.0, 56.8), (97.6, 56.8), (97.6, 63.6), (86.3, 63.6),
                                 (86.3, 63.3), (76.3, 63.3), (76.3, 65.4), (78.4, 65.4), (78.4, 67.0), (75.3, 67.0)], prio=2)
    # bulk capacitor pads into the output pours
    c.vias("usba/VBUS_A1", [(68.0, 60.6), (68.85, 60.6), (69.7, 60.6)])
    T(c, "usba/VBUS_A1", c.pad("C1103", "1"), (68.85, 60.6), w=0.8)
    c.vias("usba/VBUS_A2", [(87.95, 61.55), (89.45, 61.55)])
    # L4 spine switch -> bulk caps, drawn so that the sense and ILIM lines cannot cut the pour
    T(c, "usba/VBUS_A2", (96.6, 58.5), (96.6, 59.6), (94.65, 61.55), (89.45, 61.55), w=1.4, layer="B")
    c.vias("GND", [(73.4, 60.6), (74.25, 60.6), (75.1, 60.6)])
    c.vias("GND", [(87.9, 53.7), (89.5, 53.7)])
    # +5V side of the shunts into the L3 band / finger
    c.vias("+5V", [(94.75, 62.78), (95.55, 62.78), (96.35, 62.78)])
    c.vias("+5V", [(91.4, 53.05), (92.1, 53.05), (92.8, 53.05)])
    for x in (94.75, 95.55):
        T(c, "+5V", (x, 61.9), (x, 62.78), w=0.6)
    for x in (91.6, 92.1, 92.6):
        T(c, "+5V", (x, 52.3), (x, 53.05), w=0.4)


# --------------------------------------------------------------------------- SD card bus (L1)
def sd_bus(c):
    W = 0.15
    t = lambda net, *p: c.track("card/" + net, list(p), W, "F")
    y = 33.16
    t("SD_D2", (62.9, y), (62.9, 26.4), (63.85, 25.45), (67.02, 25.45), (67.78, 25.45), (68.75, 25.45), (68.92, 25.62), (70.25, 25.62))
    t("SD_D3", (63.4, y), (63.4, 26.85), (64.3, 25.95), (67.02, 25.95), (67.78, 25.95), (68.6, 25.95), (68.85, 26.2),
      (68.85, 26.72), (70.25, 28.12))
    t("SD_CMD", (63.9, y), (63.9, 29.2), (64.6, 28.5), (67.02, 28.5), (67.78, 28.5), (68.95, 28.5), (69.9, 29.45),
      (69.9, 30.62), (70.25, 30.62))
    t("SD_CLK", (64.4, y), (64.4, 29.7), (65.1, 29.0), (67.02, 29.0), (67.78, 29.0), (69.0, 29.0), (69.25, 29.25),
      (69.25, 37.9), (69.47, 38.12), (70.25, 38.12))
    t("SD_D0", (64.9, y), (64.9, 30.7), (65.6, 30.0), (67.02, 30.0), (67.78, 30.0), (68.65, 30.0), (68.95, 30.3),
      (68.95, 42.8), (69.2, 43.05), (70.25, 43.05))
    t("SD_D1", (65.4, y), (65.4, 31.4), (66.3, 30.5), (67.02, 30.5), (67.78, 30.5), (68.3, 30.5), (68.65, 30.85),
      (68.65, 44.45), (68.95, 44.75), (70.25, 44.75))
    # ESD array ground pads (flow-through middle): own via on the chip side
    for yy in (26.45, 29.5):
        T(c, "GND", (67.785, yy), (67.015, yy), (66.3, yy), w=0.2)
        c.via("GND", 66.3, yy)


def hub_xtal(c):
    """25 MHz crystals, RBIAS and the hub-pin supply stubs next to them"""
    T_ = lambda net, *p: T(c, net, *p, w=0.15)
    # hub1 (top side of U801)
    T_("+3V3", (54.3, 24.6), (54.3, 25.33))
    c.via("+3V3", 54.3, 25.33)
    T_("+3V3", (54.3, 24.6), (54.3, 23.9), (54.12, 23.72), (54.12, 23.38))
    T_("hub1/H1_RBIAS", (53.9, 24.6), (53.9, 24.05), (53.36, 23.51), (52.8, 23.51))
    T_("hub1/H1_XTALI", (54.7, 24.6), (54.7, 24.2), (54.66, 24.0), (54.66, 22.0), (54.46, 21.8), (51.5, 21.8),
       (50.65, 20.95), (50.4, 20.95), (49.12, 20.95), (48.9, 20.73))
    T_("hub1/H1_XTALO", (55.1, 24.6), (55.1, 23.9), (54.98, 23.78), (54.98, 21.38), (54.35, 20.75), (54.3, 20.73),
       (53.75, 20.73), (53.55, 20.53), (53.55, 19.5), (53.3, 19.25), (52.6, 19.25))
    # hub2 (left side of U901)
    T_("+3V3", (57.6, 51.2), (58.33, 51.2))
    c.via("+3V3", 58.33, 51.2)
    T_("+3V3", (57.6, 51.2), (56.95, 51.2), (56.75, 51.4), (56.48, 51.4))
    T_("hub2/H2_RBIAS", (57.6, 51.6), (57.25, 51.6), (56.55, 52.3), (56.51, 52.5))
    X = lambda net, *p: T(c, net, *p, w=0.127)
    X("hub2/H2_XTALI", (57.6, 50.8), (55.15, 50.8), (54.98, 50.97), (54.98, 53.45), (54.73, 53.7), (54.05, 53.7))
    X("hub2/H2_XTALI", (54.98, 53.45), (54.98, 54.2), (55.6, 54.82))
    X("hub2/H2_XTALO", (57.6, 50.4), (57.2, 50.45), (52.55, 50.45), (52.35, 50.65), (52.35, 51.5))
    X("hub2/H2_XTALO", (52.55, 50.45), (51.37, 50.45), (51.0, 50.82))
    T_("+1V2", (56.52, 55.75), (56.52, 55.12), (56.3, 54.9))
    c.via("+1V2", 56.3, 54.9)
    # hub1 pin 12 cap (C807): the two SS pairs leave no channel from pin to cap, so it gets its own plane vias
    T_("+3V3", (61.3, 44.08), (61.3, 44.75))
    c.via("+3V3", 61.3, 44.75)
    T_("GND", (56.425, 33.68), (56.48, 34.27))
    c.via("GND", 56.48, 34.27)
    T_("+1V2", (51.38, 30.38), (51.9, 30.31))
    c.via("+1V2", 51.9, 30.31)
    T_("GND", (50.42, 30.38), (50.42, 30.47), (49.97, 30.92))
    c.via("GND", 49.97, 30.92)


def hub1_right(c):
    """reset pin of hub1 and R804.1, escaped before the ground vias close in"""
    # L4 spines that tie the three parts of the hub 3V3 pour together (the long L4 signals cut it);
    # drawn before the slow signals so that those hop over them on L1
    T(c, "+3V3", (54.3, 25.33), (57.2, 25.33), (59.35, 23.18), (59.6, 22.93), (61.7, 22.93), (63.08, 21.55), (63.33, 21.55), w=0.3, layer="B")
    c.via("+3V3", 63.33, 21.55)
    T(c, "+3V3", (60.3, 24.03), (60.3, 22.93), w=0.3, layer="B")
    T(c, "+3V3", (63.4, 19.55), (63.71, 18.63), w=0.3)                             # C705 to its L3 via
    T(c, "GND", c.pad("C817", "2"), (54.75, 19.93), (55.32, 19.93), w=0.2)          # to C707's ground via
    T(c, "+3V3", c.pad("R805", "1"), (62.8, 24.75), w=0.2)
    c.via("+3V3", 62.8, 24.75)
    T(c, "hub1/H1_VBUS_DET", c.pad("R806", "2"), (61.71, 27.35), (61.71, 24.7), (61.26, 24.25), c.pad("R807", "1"), w=0.15)
    T(c, "GND", c.pad("C811", "2"), (62.18, 29.5), c.pad("C802", "2"), w=0.2)      # ground via of the C802/C811 pair
    T(c, "GND", (62.18, 29.5), (62.45, 29.5), w=0.2)
    c.via("GND", 62.45, 29.5)
    # short ties from hub1's ground pads to a ground via
    T(c, "GND", c.pad("C813", "2"), (56.75, 21.75), w=0.25)
    T(c, "GND", c.pad("C814", "2"), (61.89, 20.3), w=0.25)
    T(c, "GND", c.pad("R807", "2"), c.pad("R803", "2"), (62.3, 25.9), w=0.2)
    c.via("GND", 62.3, 25.9)
    T(c, "HUBS_RESET_N", (59.9, 25.4), (60.5, 25.4), (60.55, 25.35), w=0.15)
    c.via("HUBS_RESET_N", 60.55, 25.35)
    T(c, "HUB_RST_N", (63.49, 23.7), (62.95, 23.7), (62.9, 23.65), w=0.15)
    c.via("HUB_RST_N", 62.9, 23.65)
    T(c, "VBUS_HOST", c.pad("R806", "1"), (60.63, 27.85), w=0.18)
    c.via("VBUS_HOST", 60.63, 27.85)
    c.via("+1V2", 58.98, 25.73)


def a1_ctl(c):
    """A1 port power control (hub2 PRT_CTL1 = switch EN + FAULT). Drawn by hand before the card area closes in: it
    leaves on L4 north of the VBUS_A2 pour and comes back down the board edge, so no USB-A power pour is cut."""
    n = "USBA1_FAULT_N"
    T(c, n, (60.7, 42.5), (60.7, 42.6), (59.15, 44.15), (58.85, 44.45), (58.85, 51.9), (59.25, 52.3),
      (64.2, 52.3), (64.6, 52.7), (64.6, 54.6), (65.95, 55.95), (93.9, 55.95),
      (94.65, 56.7), (97.9, 56.7), (98.6, 57.4), (98.6, 62.7), (97.58, 63.72), (96.85, 63.72), (95.35, 63.72),
      (94.6, 64.47), (94.6, 66.42), w=0.127, layer="B")
    c.via(n, 96.85, 63.72)
    T(c, n, (96.85, 63.72), (97.1, 63.72), c.pad("U1101", "8"), w=0.15)
    c.via(n, 94.6, 66.42)
    T(c, n, (94.6, 66.42), c.pad("U1101", "4"), w=0.15)


def pin49(c):
    """hub2 pin 49 (+1V2): its plane via goes inside the pin ring, ahead of the searches"""
    T(c, "+1V2", (57.6, 48.8), (58.3, 48.8), w=0.18)
    c.via("+1V2", 58.3, 48.8)


def gnd_return(c):
    """extra ground vias beside USB 2.0 layer changes"""
    for p in ((63.05, 53.7), (57.65, 53.25), (65.85, 47.85), (61.35, 38.2), (82.6, 59.5), (63.6, 59.5)):
        c.via("GND", *p)


def gl_sides(c):
    T_ = lambda net, *p, **k: T(c, net, *p, **dict({"w": 0.15}, **k))
    # left side: supply pins to the capacitor column, WP/CD/D+/D- to vias
    T_("card/CARD_3V3", (61.71, 33.85), (61.0, 33.85), (60.3, 34.55), (59.77, 34.62), (59.7, 34.62))
    T_("card/CARD_VDD", (61.71, 34.35), (60.9, 34.35), (60.25, 35.0), (60.25, 36.2), (59.93, 36.52), (59.7, 36.52))
    T_("card/CARD_VDD", (59.7, 36.52), (58.95, 36.52), (58.0, 36.72), w=0.4)
    c.via("card/CARD_VDD", 58.95, 36.52, 0.6, 0.3)
    T_("card/CARD_3V3", (58.25, 34.58), (59.7, 34.62), w=0.25)
    T_("card/GL_SPI_MISO", (58.25, 35.54), (58.71, 35.08), (58.95, 35.08))
    c.via("card/GL_SPI_MISO", 58.95, 35.08)
    T_("GND", (59.7, 35.58), (59.6, 35.62), (59.15, 35.72), (59.05, 35.72), w=0.2)
    c.via("GND", 59.05, 35.72)
    T_("GND", (59.7, 37.48), (59.0, 37.55), (58.3, 38.25), (58.0, 38.27), w=0.2)
    c.via("GND", 59.0, 37.55)
    T_("card/SD_WP", (61.71, 35.35), (60.8, 35.35), (60.75, 35.3))
    c.via("card/SD_WP", 60.75, 35.3)
    T_("card/SD_CD_N", (61.71, 35.85), (60.8, 35.85), (60.75, 35.9))
    c.via("card/SD_CD_N", 60.75, 35.9)
    T_("card/CARD_3V3", (61.71, 36.35), (60.75, 36.35), (60.35, 36.75), (60.35, 37.9), (59.93, 38.32), (59.7, 38.32))
    # right side
    T_("card/CARD_3V3", (66.59, 33.85), (67.1, 33.85), (67.68, 34.43), (68.05, 34.43))
    T_("+5V", (66.59, 34.35), (67.0, 34.35), (67.41, 34.76), (67.41, 35.45), w=0.18)
    c.via("+5V", 67.41, 35.45)
    T_("+5V", (67.41, 35.45), (67.68, 35.72), (68.05, 35.72), w=0.3)
    T_("card/GL_SPI_MISO", (66.59, 36.85), (67.05, 36.85), (67.4, 37.2))
    c.via("card/GL_SPI_MISO", 67.4, 37.2)
    T_("card/CARD_3V3", (65.9, 38.04), (65.9, 38.3), (66.35, 38.75), (66.6, 38.75), w=0.2)
    c.via("card/CARD_3V3", 66.6, 38.75)
    # 1.2 V: pin 17 to pin 3 round the inside of the package, between pad ring and exposed pad
    T_("card/CARD_1V2", (65.9, 33.16), (65.9, 33.5), (65.92, 33.52), (65.92, 37.28), (65.82, 37.38), (63.54, 37.38), (63.42, 37.5), (63.4, 38.04), w=0.127)
    # ground vias of the two cramped capacitor columns
    for x0, y0, x1, y1 in ((68.05, 36.68, 67.4, 36.55), (68.05, 31.57, 67.3, 31.6), (68.05, 38.76, 67.35, 38.76),
                           (68.05, 33.47, 67.3, 33.2), (63.42, 40.68, 63.15, 41.12), (60.18, 43.22, 59.62, 43.0), (70.25, 33.92, 71.55, 33.92)):
        T_("GND", (x0, y0), (x1, y1), w=0.2)
        c.via("GND", x1, y1)


def gnd_mid(c):
    T(c, "GND", c.pad("C1001", "2"), (59.16, 39.6), w=0.2)
    T(c, "GND", c.pad("C1007", "2"), (59.16, 39.6), w=0.2)
    c.via("GND", 59.16, 39.6)


def escapes(c):
    """hub2 top-side pins hemmed in by the card pairs and caps: vias under the chip or between capacitors"""
    T_ = lambda net, *p: T(c, net, *p, w=0.15)
    for net, x in (("USBA2_FAULT_N", 61.2), ("HUB2_VBUS_DET", 60.4), ("I2C2_SDA", 59.6)):
        T_(net, (x, 45.6), (x, 46.32))
        c.via(net, x, 46.32)
    T_("I2C2_SCL", (60.0, 45.6), (60.0, 44.85))
    c.via("I2C2_SCL", 60.0, 44.85)
    T_("+1V2", (60.18, 44.18), (59.77, 44.18), (59.6, 44.35))
    c.via("+1V2", 59.6, 44.35)
    T_("HUBS_RESET_N", (58.4, 45.6), (58.4, 45.15), (57.75, 44.5))
    c.via("HUBS_RESET_N", 57.75, 44.5)
    T_("USBA1_FAULT_N", (60.8, 45.6), (60.8, 44.8), (60.725, 44.7), (60.725, 42.55), (60.7, 42.5))
    c.via("USBA1_FAULT_N", 60.7, 42.5)
    T_("+1V2", (62.0, 45.6), (62.0, 46.27), (61.95, 46.32))
    c.via("+1V2", 61.95, 46.32)
    T_("+3V3", (62.8, 45.6), (62.8, 46.32))
    c.via("+3V3", 62.8, 46.32)
    # USB-A IMON filter (both nodes sit between the sense amplifier and the connector)
    T_("USBA2_IMON", (90.86, 71.0), (90.86, 71.4), (90.56, 71.6), (90.17, 71.6), (89.87, 71.9), (89.87, 72.2))


# --------------------------------------------------------------------------- everything local (A* + plane vias)
def local(c, R):
    P = lambda ref, num, i=0: c.pad(ref, num, i)

    def link(net, a, b, w=0.15, layers=("F",), margin=2.5, **k):
        pa, pb = P(*a), P(*b)
        return R.run(net, pa, pb, w=w, layers=layers, margin=margin, **k)

    def chain(net, pairs, **k):
        for a, b in pairs:
            link(net, a, b, **k)

    # QFN ground pins go straight into the exposed pad
    for ref, num in (("U701", "4"), ("U701", "12"), ("U701", "13"), ("U701", "28"), ("U701", "29"), ("U801", "52"),
                     ("U901", "52"), ("U1001", "27")):
        x, y = P(ref, num)
        q = c.fp[ref].GetPosition()
        cx, cy = q.x / 1e6 - OX, q.y / 1e6 - OY
        ep = max((l[0] for l in c.pads(ref).values()), key=lambda p: p[2] * p[3])
        half = min(ep[2], ep[3]) / 2
        if abs(x - cx) > abs(y - cy):
            T(c, "GND", (x, y), (cx + (half - 0.1) * (1 if x > cx else -1), y), w=0.15)
        else:
            T(c, "GND", (x, y), (x, cy + (half - 0.1) * (1 if y > cy else -1)), w=0.15)
    for x in (60.0, 62.8):                                      # hub2 pins 5 and 12: via under the chip (pairs outside)
        T(c, "+1V2", (x, 52.4), (x, 51.68), w=0.18)
        c.via("+1V2", x, 51.68)

    def drop(net, a, w=0.2, via=(0.45, 0.2), margin=2.0, pt=None, **k):
        p = pt or P(*a)
        r = R.run(net, p, None, w=w, via=via, margin=margin, quiet=True, **k)
        if r is None:
            r = R.run(net, p, None, w=0.15, via=(0.45, 0.2), margin=margin + 1.0, layers=("F",), **k)
        return r

    FB = ("F", "B")
    def run(net, a, b, **k):
        k.setdefault("w", 0.15)
        k.setdefault("layers", FB)
        k.setdefault("margin", 5.0)
        k.setdefault("maxn", 2500000)
        return R.run(net, P(*a), P(*b), **k)

    # Kelvin sense lines taken at the shunt pads
    run("usba/A1_IN", ("U1103", "2"), ("R1101", "2"), margin=6.0)
    run("+5V", ("U1103", "3"), ("R1101", "1"), margin=6.0)
    run("+5V", ("U1103", "5"), ("R1111", "1"), margin=8.0)
    run("usba/A2_IN", ("U1103", "6"), ("R1111", "2"), margin=8.0, maxn=4000000)
    # ---- IC supply pins to their decoupling capacitors (L1)
    ics = {"U801": None, "U901": None, "U701": None, "U1001": None}
    caps = {"U801": ["C%d" % i for i in range(801, 816)], "U901": ["C%d" % i for i in range(901, 916)],
            "U701": ["C705", "C706", "C707"], "U1001": ["C%d" % i for i in range(1001, 1013)]}
    padnet = {}
    for ref in list(ics) + sum(caps.values(), []):
        for num, l in c.pads(ref).items():
            padnet[(ref, num)] = l[0][4]
    local_nets = [c.net("card/CARD_3V3"), c.net("card/CARD_1V2"), c.net("card/CARD_VUHSI"), c.net("card/CARD_VDD")]
    done = set()
    pinfail = []
    for ic in ics:
        for num, l in c.pads(ic).items():
            x, y, w, h, net = l[0]
            if net not in ("+3V3", "+1V2", "+5V") and net not in local_nets or max(w, h) > 1.5:
                continue
            cand = sorted((((c.pad(cp, "1")[0] - x) ** 2 + (c.pad(cp, "1")[1] - y) ** 2) ** .5, cp)
                          for cp in caps[ic] if padnet.get((cp, "1")) == net)
            ok = False
            for d, cp in cand[:2]:
                if d > 4.5:
                    break
                if R.run(net, (x, y), c.pad(cp, "1"), w=0.15, margin=1.5, quiet=True):
                    ok = True
                    done.add(cp)
                    break
            if not ok:
                pinfail.append((ic, num, net, (x, y)))
    # ---- crystals, bias, short analog
    for a, b in ((("U1001", "6"), ("C1013", "1")), (("C1013", "1"), ("Y1001", "1")), (("U1001", "7"), ("C1014", "1")),
                 (("C1014", "1"), ("Y1001", "3")), (("U1001", "9"), ("R1001", "1"))):
        net = P_net(c, *a)
        R.run(net, P(*a), P(*b), w=0.15, margin=2.5) or R.run(net, P(*a), P(*b), w=0.15, margin=5.0, layers=FB)

    def wired(net, pt):
        """does the copper drawn so far lead from this pad to a via?"""
        near = lambda q: abs(q.x / 1e6 - OX - front[0]) < 0.06 and abs(q.y / 1e6 - OY - front[1]) < 0.06
        segs = [t for t in c.b.GetTracks() if t.GetNetname() == c.net(net)]
        todo, seen = [pt], set()
        while todo:
            front = todo.pop()
            for i, t in enumerate(segs):
                if i in seen:
                    continue
                if t.GetClass() == "PCB_VIA":
                    if near(t.GetPosition()):
                        return True
                    continue
                for p, q in ((t.GetStart(), t.GetEnd()), (t.GetEnd(), t.GetStart())):
                    if near(p):
                        seen.add(i)
                        todo.append((q.x / 1e6 - OX, q.y / 1e6 - OY))
                        break
        return False

    # ---- capacitor power pads into the planes
    planes = ("+3V3", "+1V2", "+5V")
    for ref, num in [(cp, "1") for cp in sum(caps.values(), [])]:
        net = padnet.get((ref, num))
        if net in ("+3V3", "+1V2") and not wired(net, c.pad(ref, num)):   # +5V caps are tracked to their source
            drop(net, (ref, num), w=0.3, via=(0.6, 0.3))
    # ---- IC supply pins that could not reach a capacitor: own via
    for ic, num, net, pt in pinfail:
        if net in planes and not wired(net, pt):
            drop(net, None, w=0.15, pt=pt)
    # VBUS_HOST to hub1's detect divider has to hop the 3V3 spine: before the card rails take the gaps
    R.run("host/CC1", P("D703", "5"), (57.85, 19.95), w=0.15, layers=FB, margin=6.0, maxn=3000000)
    R.run("host/CC2", P("D703", "4"), (57.36, 19.6), w=0.15, layers=FB, margin=6.0, maxn=3000000)
    run("host/HVBUS_DET", ("U701", "5"), ("R701", "2"), margin=4.0)
    R.run("VBUS_HOST", (58.0, 14.5), P("D704", "1"), w=0.2, layers=FB, margin=10.0, maxn=4000000)
    R.run("VBUS_HOST", (58.0, 14.5), (60.63, 27.85), w=0.15, layers=FB, margin=10.0, maxn=4000000)
    # ---- card reader internal rails
    n = "card/CARD_3V3"
    for a, b in ((("C1005", "1"), ("C1007", "1")), (("C1007", "1"), ("C1003", "1")), (("C1007", "1"), ("C1006", "1")),
                 (("C1005", "1"), ("R1002", "1")), (("C1004", "1"), ("C1005", "1"))):
        if not R.run(n, P(*a), P(*b), w=0.25, margin=2.5, quiet=True):
            R.run(n, P(*a), P(*b), w=0.15, margin=8.0, layers=FB, maxn=1500000)
    R.run("card/CARD_1V2", P("U1001", "3"), P("C1009", "1"), w=0.2, margin=2.0)
    R.run("card/CARD_1V2", P("U1001", "17"), P("C1008", "1"), w=0.15, margin=3.0)
    R.run("card/CARD_3V3", (66.6, 38.75), P("C1004", "1"), w=0.2, margin=8.0, layers=FB, maxn=2000000)
    R.run("card/CARD_VUHSI", P("U1001", "24"), P("C1010", "1"), w=0.2, margin=2.5, layers=FB)
    R.run("+5V", P("C1001", "1"), (67.41, 35.45), w=0.3, margin=8.0, layers=FB, maxn=1500000)
    R.run("card/CARD_VDD", (58.95, 36.52), P("J1001", "4"), w=0.4, margin=10.0, layers=FB, via=(0.6, 0.3), maxn=2500000)
    R.run("card/GL_SPI_MISO", (58.95, 35.08), (67.4, 37.2), w=0.15, margin=8.0, layers=FB, maxn=3000000)
    R.run("card/SD_WP", (60.75, 35.3), P("D1002", "5"), w=0.15, margin=8.0, layers=FB, maxn=3000000)
    R.run("card/SD_CD_N", (60.75, 35.9), P("D1002", "4"), w=0.15, margin=8.0, layers=FB, maxn=3000000)
    R.run("card/SD_CD_N", P("D1002", "7"), P("J1001", "10"), w=0.15, margin=4.0, layers=FB)
    R.run("card/SD_WP", P("D1002", "6"), P("J1001", "11"), w=0.15, margin=6.0, layers=FB, maxn=2500000)

    # ---- ground pads (own via each) and remaining plane pads
    T(c, "GND", c.pad("C812", "2"), c.pad("C803", "2"), w=0.2)
    refs = [f for f in c.fp if f[0] in "CRDUYJQ" and f[1:].isdigit() and (701 <= int(f[1:]) <= 1199) and not f.startswith("J2")]
    big = {"U701", "U801", "U901", "U1001", "U1101", "U1102"}
    seen = set()
    ends = []
    for t in c.b.GetTracks():
        if t.GetClass() != "PCB_VIA" and t.GetNetname() == "GND":
            for q in (t.GetStart(), t.GetEnd()):
                ends.append((q.x / 1e6 - OX, q.y / 1e6 - OY))
    for ref in sorted(refs):
        for num, l in c.pads(ref).items():
            x, y, w, h, net = l[0]
            if net != "GND" or max(w, h) > 1.5 and ref in big:
                continue
            tht = any(p.GetNumber() == num and p.GetDrillSizeX() > 0 for p in c.fp[ref].Pads())
            if tht or (ref, num) in seen or any(abs(x - e[0]) < 0.06 and abs(y - e[1]) < 0.06 for e in ends):
                continue
            via = (0.6, 0.3) if ref[0] in "CY" else (0.45, 0.2)
            if not R.run("GND", (x, y), None, w=0.2 if min(w, h) > 0.35 else 0.15, via=via, margin=1.5, quiet=True):
                drop("GND", None, pt=(x, y), margin=2.0)
    if not wired("GND", c.pad("C817", "2")):
        drop("GND", ("C817", "2"), w=0.2, margin=2.5)
    # hub1 pin 43 / C812 / C814: their spot is in the power keep-clear, so hop to the via under the chip
    R.run("+1V2", (59.4, 23.98), (58.98, 25.73), w=0.2, layers=FB, margin=4.0)
    R.run("+1V2", P("C813", "1"), (58.98, 25.73), w=0.2, layers=FB, margin=6.0, maxn=3000000)
    R.run("+1V2", P("C814", "1"), (59.4, 23.98), w=0.2, layers=FB, margin=6.0, maxn=3000000)
    # plane supply pads of the other parts
    for ref in sorted(refs):
        if ref in ics or any(ref in v for v in caps.values()):
            continue
        for num, l in c.pads(ref).items():
            x, y, w, h, net = l[0]
            if net in planes and ref not in ("R1101", "R1111", "U1103"):
                drop(net, None, w=0.2, pt=(x, y))

    R.run("HUBS_RESET_N", (60.55, 25.35), P("R804", "2"), w=0.15, layers=FB, margin=5.0, maxn=2500000)
    R.run("HUB2_VBUS_DET", (60.4, 46.35), P("U801", "34"), w=0.15, layers=FB, margin=10.0, maxn=5000000)
    R.run("HUBS_RESET_N", (60.55, 25.35), (57.75, 44.5), w=0.15, layers=FB, margin=10.0, maxn=5000000)
    # ---- east side of the L4 3V3 pour: ties the hub2 island to the powered part
    R.run("+3V3", (65.77, 52.25), (66.5, 23.2), w=0.3, via=(0.6, 0.3), layers=FB, margin=8.0, maxn=5000000)
    # small islands left by the slow signals: tie each to a powered one
    for a, b in (((56.9, 43.92), (58.33, 51.2)), ((52.45, 32.17), (54.3, 25.33)), ((61.22, 30.75), (63.33, 21.55)),
                 ((61.3, 44.75), (65.77, 52.25)), ((56.9, 43.92), (52.45, 32.17))):
        R.run("+3V3", a, b, w=0.25, via=(0.45, 0.2), layers=FB, margin=10.0, maxn=4000000)
    # ---- hub / host straps and small signals
    run("hub1/H1_CFG_BC_EN", ("U801", "40"), ("R802", "1"))
    run("hub1/H1_CFG_NON_REM", ("U801", "41"), ("R803", "1"))
    run("hub1/H1_VBUS_DET", ("U801", "37"), ("R806", "2"))
    run("hub2/H2_CFG_BC_EN", ("U901", "40"), ("R902", "1"))
    run("hub2/H2_CFG_NON_REM", ("U901", "41"), ("R903", "1"))
    run("HUBS_RESET_N", ("R804", "2"), ("R805", "2"))
    run("HUBS_RESET_N", ("R805", "2"), ("C818", "1"))
    v = "VBUS_HOST"
    run(v, ("D704", "1"), ("C708", "1"), w=0.2)
    run(v, ("C708", "1"), ("R703", "1"), w=0.2)
    run(v, ("R703", "1"), ("R701", "1"), w=0.15)
    run("host/SHIELD", ("J701", "SH"), ("R705", "1"), margin=4.0, w=0.25)
    run("host/SHIELD", ("R705", "1"), ("C710", "1"), w=0.25)
    run("VBUS_HOST_DET", ("R703", "2"), ("R704", "1"))
    run("VBUS_HOST_DET", ("R704", "1"), ("C709", "1"))

    # ---- USB-A power control and protection
    run("usba/A1_SHIELD", ("J1101", "SH"), ("R1107", "1"), w=0.25)
    run("usba/A1_SHIELD", ("R1107", "1"), ("C1110", "1"), w=0.25)
    run("usba/A2_SHIELD", ("J1102", "SH"), ("R1117", "1"), w=0.25)
    run("usba/A2_SHIELD", ("R1117", "1"), ("C1120", "1"), w=0.25)
    run("Net-(U1101-ILIM)", ("U1101", "5"), ("R1102", "1"), margin=3.0)
    run("Net-(U1102-ILIM)", ("U1102", "5"), ("R1112", "1"), margin=3.0)
    run("usba/A1_IN", ("C1101", "1"), ("R1101", "2"), w=0.3, margin=2.0, layers=("F",))
    run("usba/A1_ISNS", ("U1103", "1"), ("R1104", "1"), margin=2.0)
    run("usba/A2_ISNS", ("U1103", "7"), ("R1114", "1"), margin=4.0)
    run("USBA1_IMON", ("R1104", "2"), ("C1105", "1"), margin=2.0)
    run("USBA2_IMON", ("R1114", "2"), ("C1115", "1"), margin=2.0)
    run("+3V3", ("U1103", "8"), ("C1121", "1"), margin=4.0)
    drop("+3V3", ("C1121", "1"), w=0.3, via=(0.6, 0.3))
    for net, ref in (("usba/VBUS_A1", "C1104"), ("usba/VBUS_A1", "R1103"), ("usba/VBUS_A2", "R1113"), ("usba/VBUS_A2", "C1114")):
        drop(net, (ref, "1"), w=0.3)

    # ---- long slow hub signals
    # ---- ends left for the autorouter: a via next to the pad
    for net, a in (("USBA1_IMON", ("R1104", "2")), ("USBA2_IMON", ("R1114", "2")),
                   ("VBUS_HOST_DET", ("C709", "1")), ("USBA2_FAULT_N", ("U1102", "4"))):
        drop(net, a, w=0.15)
    # ---- the port power control nets (hub2 PRT_CTL = switch EN + FAULT) are not MCU nets: route them too
    R.run("USBA2_FAULT_N", P("U1102", "8"), (95.18, 54.06), w=0.15, layers=FB, margin=6.0, maxn=4000000)
    R.run("USBA2_FAULT_N", (61.2, 46.32), (95.18, 54.06), w=0.127, via=(0.45, 0.2), layers=FB, margin=14.0, maxn=12000000)


def P_net(c, ref, num):
    return c.pads(ref)[num][0][4]


# --------------------------------------------------------------------------- length / skew table
def report(c):
    def L(net, a, b):
        return pathlen(c, net, a, b)

    P = lambda ref, num, i=0: c.pad(ref, num, i)

    def pair(label, segs):
        tp = tn = 0.0
        for stem, pa, pb, na, nb in segs:
            x, y = L(stem + "_P", pa, pb), L(stem + "_N", na, nb)
            if x is None or y is None:
                print("    %-26s OPEN in %s %s" % (label, stem, "P" if x is None else "N"))
                return
            tp += x
            tn += y
        print("    %-26s P %7.2f  N %7.2f  skew %+.3f" % (label, tp, tn, tp - tn))

    print("data: link lengths (connector/IC pad to pad, both sides of AC caps)")
    pair("TX1 J701-mux", [("host/CTX1", P("J701", "A2"), P("C701", "2"), P("J701", "A3"), P("C702", "2")),
                          ("host/MTX1", P("C701", "1"), P("U701", "16"), P("C702", "1"), P("U701", "17"))])
    pair("TX2 J701-mux", [("host/CTX2", P("J701", "B2"), P("C703", "2"), P("J701", "B3"), P("C704", "2")),
                          ("host/MTX2", P("C703", "1"), P("U701", "21"), P("C704", "1"), P("U701", "20"))])
    pair("RX1 J701-mux", [("host/CRX1", P("J701", "B11"), P("U701", "14"), P("J701", "B10"), P("U701", "15"))])
    pair("RX2 J701-mux", [("host/CRX2", P("J701", "A11"), P("U701", "19"), P("J701", "A10"), P("U701", "18"))])
    pair("UP D (A row)", [("UP_D", P("J701", "A6"), P("U801", "45"), P("J701", "A7"), P("U801", "46"))])
    pair("UP SSTX mux-hub1", [("UP_SSTX", P("U701", "7"), P("U801", "47"), P("U701", "6"), P("U801", "48"))])
    pair("UP SSRX hub1-mux", [("UP_SSRX", P("U801", "50"), P("U701", "10"), P("U801", "51"), P("U701", "9"))])
    for port, mux, a, b, d, e in ((1, "U502", "1", "2", "14.3365", "14.6635"), (2, "U602", "8", "9", "37.2365", "37.5635")):
        s = "PD%d" % port
        pair(s + " D hub1-handoff", [(s + "_D", P("U801", a), (float(d), 60.0), P("U801", b), (float(e), 60.0))])
        t1, t2 = ("3", "4") if port == 1 else ("10", "11")
        r1, r2 = ("6", "7") if port == 1 else ("13", "14")
        pair(s + " SSTX hub1-mux", [(s + "_SSTX", P("U801", t1), P(mux, "8"), P("U801", t2), P(mux, "7"))])
        pair(s + " SSRX mux-hub1", [(s + "_SSRX", P("U801", r1), P(mux, "4"), P("U801", r2), P(mux, "3"))])
    pair("H1P3 TX -> H2 up RX", [("hub1/H1P3_TX", P("U801", "19"), P("C819", "1"), P("U801", "20"), P("C820", "1")),
                                  ("H2UP_RX", P("C819", "2"), P("U901", "51"), P("C820", "2"), P("U901", "50"))])
    pair("H2 up TX -> H1P3 RX", [("hub2/H2UP_TX", P("U901", "48"), P("C919", "1"), P("U901", "47"), P("C920", "1")),
                                  ("H1P3_RX", P("C919", "2"), P("U801", "22"), P("C920", "2"), P("U801", "23"))])
    pair("H2 up D", [("H2UP_D", P("U801", "17"), P("U901", "45"), P("U801", "18"), P("U901", "46"))])
    pair("card TX (GL->hub2)", [("card/GLTX", P("U1001", "2"), P("C1016", "1"), P("U1001", "1"), P("C1017", "1")),
                                 ("H2P4_RX", P("C1016", "2"), P("U901", "29"), P("C1017", "2"), P("U901", "30"))])
    pair("card RX (hub2->GL)", [("hub2/H2P4_TX", P("U901", "26"), P("C921", "1"), P("U901", "27"), P("C922", "1")),
                                 ("CARD_RX", P("C921", "2"), P("U1001", "5"), P("C922", "2"), P("U1001", "4"))])
    pair("card D", [("CARD_D", P("U901", "24"), P("U1001", "32"), P("U901", "25"), P("U1001", "31"))])
    for k, (h, a, caps, j, dp, dn) in enumerate((("H2P1", "usba/A1", ("C1106", "C1107", "C1108", "C1109"), "J1101", "1", "2"),
                                                  ("H2P2", "usba/A2", ("C1116", "C1117", "C1118", "C1119"), "J1102", "8", "9"))):
        tp, tn, rp, rn = ("3", "4", "6", "7") if k == 0 else ("10", "11", "13", "14")
        A = "A%d" % (k + 1)
        pair(A + " SSTX hub2-conn", [(h + "_TX", P("U901", tp), P(caps[0], "1"), P("U901", tn), P(caps[1], "1")),
                                      (a + "_TX", P(caps[0], "2"), P(j, "9"), P(caps[1], "2"), P(j, "8"))])
        pair(A + " SSRX conn-hub2", [(a + "_RX", P(j, "6"), P(caps[2], "2"), P(j, "5"), P(caps[3], "2")),
                                      (h + "_RX", P(caps[2], "1"), P("U901", rp), P(caps[3], "1"), P("U901", rn))])
        pair(A + " D", [(A + "_D", P("U901", dp), P(j, "3"), P("U901", dn), P(j, "2"))])
