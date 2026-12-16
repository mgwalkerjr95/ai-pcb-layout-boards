"""Odd-mode quasi-static screening on a 5 um dielectric grid, half pair by symmetry."""

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve


def solve(w, g, air):
    dy = 5
    y, x = np.mgrid[-210:956:dy, 0:1451:dy]
    mask = (x >= g / 2) & (x <= g / 2 + w) & (y >= 0) & (y <= 35)
    metal = mask | (x == 0) | (y == -210)
    a = np.arange(x.size).reshape(x.shape)
    start = np.r_[a[:-1].flatten(), a[:, :-1].flatten()]
    end = np.r_[a[1:].flatten(), a[:, 1:].flatten()]
    er = []
    for sign in [-1, 1]:
        xx = (x.flat[start] + x.flat[end] + sign * (y.flat[end] - y.flat[start])) / 2
        yy = (y.flat[start] + y.flat[end] + sign * (x.flat[end] - x.flat[start])) / 2
        coating = (yy < 20) | ((xx >= g / 2 - 10) & (xx <= g / 2 + w + 10) & (yy < 45))
        er.append(np.where(yy < 0, 4.5, np.where(coating, 3.5, 1.0)))
    c = np.ones_like(start, dtype=float) if air else np.mean(er, axis=0)
    A = coo_matrix(
        (
            np.r_[c, c, -c, -c],
            (np.r_[start, end, start, end], np.r_[start, end, end, start]),
        )
    ).tocsr()
    free = ~metal.flatten()
    v = mask.flatten().astype(float)
    v[free] = spsolve(A[free, :][:, free], -(A @ v)[free])
    return (v @ (A @ v)) * 8.85418782e-12


for w, g in [
    (260, 140),
    (265, 135),
    (250, 150),
    (245, 155),
    (220, 180),
    (270, 230),
    (265, 165),
    (250, 180),
]:
    print(w, g, round(2 / 299792458 / (solve(w, g, 0) * solve(w, g, 1)) ** 0.5, 1))
