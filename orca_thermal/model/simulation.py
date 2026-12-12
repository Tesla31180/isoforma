"""Simulation complete : thermique en volume -> figeage -> elasticite -> deplacement de chaque point.

Deux calculs mecaniques :
  - piece libre (u_libre) : retrait une fois la piece decollee, sans relaxation pendant qu'elle
    etait collee ;
  - piece collee au plateau (u_colle) : forme tant qu'elle tient au plateau.
Si une fraction b des contraintes accumulees pendant qu'elle est collee relaxe avant le
decollage, la forme finale est (elasticite lineaire) u = (1 - b) u_libre + b u_colle, a un
mouvement de corps rigide pres. b ("maintien du plateau") est appris des mesures (0 au depart).
Le champ D = u_colle - u_libre est garde : u = k u_libre + c D, avec c = k b.

Retrait en hauteur : un trait est depose a la hauteur commandee, en comblant le retrait deja fait
par la matiere en dessous. Seule compte donc la contraction qui reste a faire a la fin de
l'impression : f_z = moyenne de alpha (min(T_fin, theta) - T_atelier) sur la piece.

Version 0.9, matieres chargees de fibres courtes (inp.aniso) : les fibres se couchent le long du trait,
la matiere retrecit peu dans ce sens et beaucoup en travers. La deformation inherente devient un tenseur
dans le plan de la couche, a partir du sens des traits de chaque cellule (a_xx, a_yy, a_xy) :
    eps_ij = eps (r_t delta_ij + (r_l - r_t) a_ij),   eps_zz = eps r_z,   r = alpha_direction / alpha
Version 0.9, matieres semi-cristallines : le retrait en hauteur restant a la fin de l'impression vient
du champ thermal.rest.

Version 0.15, supports : ils chauffent la piece (simulation thermique) mais ne sont pas calcules comme
elle. Le calcul mecanique ne porte que sur la piece (thermal.fill_part) ; la ou elle est posee sur un
support qui descend jusqu'au plateau, il la tient comme le plateau dans le calcul de la piece collee
(noeuds bloques, voir support_contact).

Resultat utilise par actions/displace_layers.py (correction point par point), actions/scale_z.py
et par le rapport.
"""
import time

import numpy as np

from . import fem
from .thermal_sim import simulate as simulate_thermal
from ..i18n import N_, T


class SimResult:
    def __init__(self):
        self.thermal = None
        self.fem = None
        self.eps = None
        self.layers = {}          # index de couche -> dict(z, theta_moy, retrait (k=1), mm, n)
        self.timings = {}
        self.notes = []
        self.ok = False
        self.coarsen = 1
        self.fem_bond = None      # piece collee au plateau
        self.diff = None          # FemResult portant D = u_colle - u_libre
        self.f_z = 0.0            # retrait en hauteur predit (k = 1)
        self.aniso = None         # (r_l, r_t, r_z) si le retrait depend du sens du trait
        self.support_nodes = 0    # noeuds de la piece tenus par des supports (calcul de la piece collee)

    def displacement(self, pts):
        """(u, ok) aux points (x, y, z) en mm, retrait predit avec k = 1 (piece libre)."""
        g = self.thermal.grid
        return fem.interpolate(self.fem, g.x0, g.y0, g.dx * self.coarsen, pts)

    def basis(self, pts):
        """(u_libre, D, ok) aux points : le deplacement corrige vaut k u_libre + c D."""
        g = self.thermal.grid
        dxm = g.dx * self.coarsen
        u, ok = fem.interpolate(self.fem, g.x0, g.y0, dxm, pts)
        if self.diff is None:
            return u, np.zeros_like(u), ok
        d, ok2 = fem.interpolate(self.diff, g.x0, g.y0, dxm, pts)
        return u, d, ok & ok2


def coarsen(fill, eps, c):
    """Regroupe les cellules par blocs c x c x c : remplissage moyen, deformation moyenne ponderee."""
    if c == 1:
        return fill, eps
    nz, ny, nx = fill.shape
    pz, py, px = (-nz) % c, (-ny) % c, (-nx) % c
    f = np.pad(fill, ((0, pz), (0, py), (0, px)))
    e = np.pad(eps * fill, ((0, pz), (0, py), (0, px)))
    sh = (f.shape[0] // c, c, f.shape[1] // c, c, f.shape[2] // c, c)
    fs = f.reshape(sh).sum(axis=(1, 3, 5))
    es = e.reshape(sh).sum(axis=(1, 3, 5))
    eps_c = np.where(fs > 0, es / np.where(fs > 0, fs, 1.0), 0.0)
    return fs / c ** 3, eps_c


def support_contact(part, sup):
    """Noeuds (nz+1, ny+1, nx+1) du dessous des elements de la piece poses sur un support relie au
    plateau. part, sup : remplissage de la piece et des supports par cellule (meme grille)."""
    s = sup >= fem.F_MIN
    p = part >= fem.F_MIN
    nz, ny, nx = s.shape
    # supports relies au plateau : de proche en proche vers le haut, en tolerant un pas de cote
    # (supports en arbre inclines)
    g = np.zeros_like(s)
    g[0] = s[0]
    for z in range(1, nz):
        below = g[z - 1]
        if not below.any():
            break
        d = below.copy()
        d[1:] |= below[:-1]
        d[:-1] |= below[1:]
        d[:, 1:] |= d[:, :-1].copy()
        d[:, :-1] |= d[:, 1:].copy()
        g[z] = s[z] & d & ~p[z]
    touch = np.zeros_like(p)
    touch[1:] = p[1:] & g[:-1]
    out = np.zeros((nz + 1, ny + 1, nx + 1), dtype=bool)
    iz, iy, ix = np.nonzero(touch)
    for dy in (0, 1):
        for dx in (0, 1):
            out[iz, iy + dy, ix + dx] = True
    return out


def run(ana, inp, params=None, progress=None):
    res = SimResult()
    t0 = time.time()
    th = simulate_thermal(ana, inp, params, progress=(lambda f: progress("thermique", f)) if progress else None)
    res.thermal = th
    res.timings["thermique"] = time.time() - t0
    if th.grid is None:
        res.notes += th.notes
        return res
    part = th.fill if th.fill_part is None else th.fill_part     # supports exclus du calcul mecanique
    filled = part >= fem.F_MIN
    eps = np.where(filled, -inp.alpha * (th.theta - inp.t_room), 0.0)
    res.eps = eps
    # grille mecanique : celle de la thermique, regroupee par blocs de c x c x c cellules si elle est
    # trop grosse (le champ de deplacement varie lentement : il n'a pas besoin d'etre aussi fin)
    max_el = (params or {}).get("max_elements", 40_000)
    c = 1
    while c < 4 and filled.sum() / (c ** 3) > max_el:
        c += 1
    an = getattr(inp, "aniso", None)
    r_z = 1.0
    if an and th.orient is not None and inp.alpha > 0:
        r_l, r_t, r_z = (a / inp.alpha for a in an)
        axx, axy = th.orient
        comps = (eps * (r_t + (r_l - r_t) * axx), eps * (r_t + (r_l - r_t) * (1.0 - axx)),
                 eps * r_z, 2.0 * eps * (r_l - r_t) * axy)
        cs = [coarsen(part, e, c) for e in comps]
        fill_m, eps_m = cs[0][0], tuple(e for _, e in cs)
        res.aniso = (r_l, r_t, r_z)
    else:
        fill_m, eps_m = coarsen(part, eps, c)
    res.coarsen = c
    contact = None
    if th.fill_part is not None:
        sup_m, _ = coarsen(np.maximum(th.fill - th.fill_part, 0.0), np.zeros_like(eps), c)
        contact = support_contact(fill_m, sup_m)
        res.support_nodes = int(contact.sum())
        if not contact.any():
            contact = None
    t1 = time.time()
    dxm = th.grid.dx * c
    res.fem = fem.solve(fill_m, eps_m, dxm)
    if res.fem.residual > 1e-3:
        res.timings["mecanique"] = time.time() - t1
        res.notes.append(T("calcul mecanique mal converge (residu %.1e)") % res.fem.residual)
        return res
    fb = fem.solve(fill_m, eps_m, dxm, fixed_base=True, fixed_nodes=contact)
    res.timings["mecanique"] = time.time() - t1
    if fb.residual <= 1e-3 and fb.valid.any():
        res.fem_bond = fb
        idx, X = fem.node_coords(res.fem.valid, dxm)
        d = fb.u.reshape(-1, 3)[idx] - res.fem.u.reshape(-1, 3)[idx]
        d = fem.remove_rigid(X, d)
        diff = fem.FemResult()
        diff.u = np.zeros_like(res.fem.u)
        diff.valid = res.fem.valid.copy()
        diff.u.reshape(-1, 3)[idx] = d
        res.diff = diff
    else:
        res.notes.append(T("calcul piece collee non converge : effet de l'adherence non disponible"))
    # retrait en hauteur restant a la fin de l'impression
    w = np.where(filled, part, 0.0)
    if w.sum() > 0:
        if th.rest is not None:
            res.f_z = float(r_z * (w * np.maximum(0.0, th.rest)).sum() / w.sum())
        else:
            rest = np.maximum(0.0, np.minimum(th.t_end, th.theta) - inp.t_room)
            res.f_z = float(r_z * inp.alpha * (w * rest).sum() / w.sum())
    # statistiques par hauteur de couche
    dz = th.grid.dx
    for L in ana.layers:
        if L.z is None:
            continue
        k = int((L.z - 0.5 * (L.height or 0.2)) / dz)
        if 0 <= k < th.fill.shape[0]:
            m = filled[k]
            if m.any():
                res.layers[L.index] = dict(z=L.z, theta=float(th.theta[k][m].mean()),
                                           cryst=(float(th.cryst[k][m].mean()) if th.cryst is not None
                                                  else None),
                                           theta_p5=float(np.percentile(th.theta[k][m], 5)),
                                           theta_p95=float(np.percentile(th.theta[k][m], 95)))
    res.ok = True
    return res
