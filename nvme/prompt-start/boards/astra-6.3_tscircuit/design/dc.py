"""2D resistive sheet estimate at 20 C. Contacts are equipotential patches on L3.
Represents planes only. Excludes vias, outer copper, contacts, cable and regulator.
"""

from planes import *
from shapely import contains_xy
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve


def study(n, source, sink, amps, step):
    y, x = np.mgrid[0:28:step, 0:58:step]
    g = max([p for l, name, p in planes if name == n], key=lambda a: a.area)
    active = contains_xy(g, x, y)

    def terminal(ps):
        z = np.zeros_like(active)
        for xx, yy in ps:
            z |= (x - xx) ** 2 + (y - yy) ** 2 < 0.255**2
        return z & active

    high, low = terminal(source), terminal(sink)
    a = np.arange(active.size).reshape(x.shape)
    start = np.r_[a[:-1].flatten(), a[:, :-1].flatten()]
    end = np.r_[a[1:].flatten(), a[:, 1:].flatten()]
    edges = active.flat[start] & active.flat[end]
    start, end = start[edges], end[edges]
    c = np.ones(len(start))
    matrix = coo_matrix(
        (
            np.r_[c, c, -c, -c],
            (np.r_[start, end, start, end], np.r_[start, end, end, start]),
        ),
        shape=(active.size, active.size),
    ).tocsr()
    from scipy.sparse.csgraph import connected_components

    _, id = connected_components(matrix)
    assert len(set(id[(high | low).flatten()])) == 1
    free = (active & ~(high | low)).flatten() & (id == id[high.flatten()][0])
    v = high.flatten().astype(float)
    v[free] = spsolve(matrix[free, :][:, free], -(matrix @ v)[free])
    r = 1.724e-8 / 15.2e-6 / (v @ (matrix @ v))
    print(
        n,
        step,
        "mm grid",
        amps,
        "A",
        round(1000 * r, 2),
        "mOhm",
        round(1000 * r * amps, 2),
        "mV",
    )


if __name__ == "__main__":

    def feeds(n, lo, hi):
        return [(v["x"], v["y"]) for v in vias if v["net"] == n and lo < v["x"] < hi]

    for step in [0.1, 0.05]:
        study(B, [pt("J1.16"), pt("J1.21")], feeds(B, 38, 42), 2.4, step)
        study(V, feeds(V, 48, 52), feeds(V, 31.8, 32.6), 3, step)
