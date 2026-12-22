"""Pieces trop proches sur le plateau (version 0.18) : avertissement seul, la simulation ne change pas.

Deux pieces dont les cellules de la grille se touchent sont calculees comme une seule piece : leur retrait
est alors predit vers un centre commun, donc faux. Le G-code est quand meme corrige et ecrit.
"""
import math

import numpy as np

from .analysis import OUTER_TYPES

SAFE_MM = 3          # mm : ecart conseille au minimum, facile a retenir


def advised_gap(dx):
    """Ecart (mm) qui laisse toujours une cellule vide entre deux pieces."""
    return max(SAFE_MM, math.ceil(2.0 * dx))


def close_parts(ana, pos, nature, grid):
    """Couples (nom, nom) de pieces dont les parois tombent dans des cellules qui se touchent."""
    if not ana.labelled or len(ana.objects) < 2:
        return []
    dx = grid.dx
    z_of = {L.index: max(0.0, (L.z or 0.0) - 0.5 * (L.height or 0.2)) for L in ana.layers}
    seg = {}
    for i in range(1, len(pos)):
        if nature[i] in ("e", "a") and ana.type_of_line[i] in OUTER_TYPES and ana.object_of_line[i]:
            z = z_of.get(ana.layer_of_line[i])
            if z is not None:
                seg.setdefault(ana.object_of_line[i], []).append(pos[i - 1] + pos[i] + (z,))
    cells = {}
    for name, rows in seg.items():
        S = np.asarray(rows, dtype=float)
        n = np.maximum(1, np.ceil(np.hypot(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1]) * 2.0 / dx)).astype(int)
        k = np.repeat(np.arange(len(S)), n)
        t = (np.arange(len(k)) - np.repeat(np.cumsum(n) - n, n) + 0.5) / n[k]
        xyz = np.stack([S[k, 0] + t * (S[k, 2] - S[k, 0]) - grid.x0, S[k, 1] + t * (S[k, 3] - S[k, 1]) - grid.y0,
                        S[k, 4]], 1)
        cells[name] = np.unique((xyz / dx).astype(int), axis=0)
    out = []
    names = sorted(cells)
    size = (grid.nx + 2, grid.ny + 2, grid.nz + 2)
    for a, name in enumerate(names):
        A = cells[name]
        for other in names[a + 1:]:
            B = cells[other]
            if (A.min(0) > B.max(0) + 1).any() or (B.min(0) > A.max(0) + 1).any():
                continue
            key = np.ravel_multi_index((B + 1).T, size, mode="clip")
            if any(np.isin(np.ravel_multi_index((A + d).T, size, mode="clip"), key).any()
                   for d in np.ndindex(3, 3, 3)):
                out.append((name, other))
    return out
