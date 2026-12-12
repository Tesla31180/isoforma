"""Calcul mecanique du retrait en chaque point : elasticite lineaire par elements finis (necessite NumPy).

Chaque cellule remplie de la grille thermique devient un element cubique a 8 noeuds (hexaedre
trilineaire). Elle porte une deformation inherente isotrope eps* (retrait libre de la matiere entre
son figeage et l'atelier) et une raideur proportionnelle a son taux de remplissage (le remplissage
leger est plus souple). On resout K u = F (gradient conjugue preconditionne, sans matrice assemblee),
pour la piece libre, une fois decollee du plateau. En elasticite lineaire, l'etat final ne depend pas
de l'ordre des etapes : l'effet du plateau passe par le figeage (la matiere tenue au chaud relaxe).
Le module d'Young se simplifie : seuls le coefficient de Poisson et les rapports de raideur comptent.
"""
import numpy as np

NU = 0.35          # coefficient de Poisson des thermoplastiques (ordre de grandeur 0,33 a 0,4)
F_MIN = 0.03       # remplissage minimal d'une cellule pour qu'elle porte un element

_SX = np.array([-1, 1, 1, -1, -1, 1, 1, -1], dtype=float)
_SY = np.array([-1, -1, 1, 1, -1, -1, 1, 1], dtype=float)
_SZ = np.array([-1, -1, -1, -1, 1, 1, 1, 1], dtype=float)


def element_matrices(dx, nu=NU):
    """Raideur (24x24) et charge pour une deformation isotrope unite (24), module d'Young 1."""
    lam = nu / ((1 + nu) * (1 - 2 * nu))
    mu = 1.0 / (2 * (1 + nu))
    D = np.zeros((6, 6))
    D[:3, :3] = lam
    D[np.arange(3), np.arange(3)] += 2 * mu
    D[3:, 3:] = np.eye(3) * mu
    g = 1.0 / np.sqrt(3.0)
    K = np.zeros((24, 24))
    Fv = np.zeros(24)
    eps0 = np.array([1.0, 1.0, 1.0, 0.0, 0.0, 0.0])
    detJ = (dx / 2.0) ** 3
    for a in (-g, g):
        for b in (-g, g):
            for c in (-g, g):
                dNx = _SX * (1 + _SY * b) * (1 + _SZ * c) / 8.0 * (2.0 / dx)
                dNy = _SY * (1 + _SX * a) * (1 + _SZ * c) / 8.0 * (2.0 / dx)
                dNz = _SZ * (1 + _SX * a) * (1 + _SY * b) / 8.0 * (2.0 / dx)
                Bm = np.zeros((6, 24))
                Bm[0, 0::3] = dNx
                Bm[1, 1::3] = dNy
                Bm[2, 2::3] = dNz
                Bm[3, 1::3] = dNz
                Bm[3, 2::3] = dNy
                Bm[4, 0::3] = dNz
                Bm[4, 2::3] = dNx
                Bm[5, 0::3] = dNy
                Bm[5, 1::3] = dNx
                K += Bm.T @ D @ Bm * detJ
                Fv += Bm.T @ D @ eps0 * detJ
    return K, Fv


def element_loads(dx, nu=NU):
    """Charges (4 x 24) pour une deformation inherente unite selon xx, yy, zz et en cisaillement xy
    (gamma_xy = 2 eps_xy), module d'Young 1 : sert aux matieres dont le retrait depend du sens du trait."""
    lam = nu / ((1 + nu) * (1 - 2 * nu))
    mu = 1.0 / (2 * (1 + nu))
    D = np.zeros((6, 6))
    D[:3, :3] = lam
    D[np.arange(3), np.arange(3)] += 2 * mu
    D[3:, 3:] = np.eye(3) * mu
    g = 1.0 / np.sqrt(3.0)
    E0 = np.zeros((4, 6))
    E0[0, 0] = E0[1, 1] = E0[2, 2] = E0[3, 5] = 1.0
    Fv = np.zeros((4, 24))
    detJ = (dx / 2.0) ** 3
    for a in (-g, g):
        for b in (-g, g):
            for c in (-g, g):
                dNx = _SX * (1 + _SY * b) * (1 + _SZ * c) / 8.0 * (2.0 / dx)
                dNy = _SY * (1 + _SX * a) * (1 + _SZ * c) / 8.0 * (2.0 / dx)
                dNz = _SZ * (1 + _SX * a) * (1 + _SY * b) / 8.0 * (2.0 / dx)
                Bm = np.zeros((6, 24))
                Bm[0, 0::3] = dNx
                Bm[1, 1::3] = dNy
                Bm[2, 2::3] = dNz
                Bm[3, 1::3] = dNz
                Bm[3, 2::3] = dNy
                Bm[4, 0::3] = dNz
                Bm[4, 2::3] = dNx
                Bm[5, 0::3] = dNy
                Bm[5, 1::3] = dNx
                Fv += E0 @ D @ Bm * detJ
    return Fv


class FemResult:
    def __init__(self):
        self.u = None          # (nz+1, ny+1, nx+1, 3) deplacements en mm (0 hors piece)
        self.valid = None      # (nz+1, ny+1, nx+1) noeud porte par au moins un element
        self.iterations = 0
        self.residual = 0.0
        self.elements = 0
        self.warp = 0.0        # ecart de deplacement vertical sur le dessous (soulevement), mm


def solve(fill, eps, dx, tol=2e-5, max_iter=4000, nu=NU, progress=None, fixed_base=False, fixed_nodes=None):
    """fill, eps : tableaux (nz, ny, nx) ; eps = deformation inherente (negative = retrait).
    eps peut aussi etre un tuple de 4 tableaux (eps_xx, eps_yy, eps_zz, gamma_xy) quand le retrait
    depend de la direction (matieres chargees de fibres).

    fixed_base=False : piece libre (decollee), mouvement de corps rigide retire.
    fixed_base=True : piece collee au plateau, noeuds du dessous bloques (sert a calculer l'effet
    de l'adherence : voir simulation.run).
    fixed_nodes : tableau booleen (nz+1, ny+1, nx+1), noeuds bloques en plus avec fixed_base (la piece
    posee sur ses supports, version 0.15)."""
    nz, ny, nx = fill.shape
    res = FemResult()
    el = np.argwhere(fill >= F_MIN)               # (iz, iy, ix)
    ne = len(el)
    res.elements = ne
    Nz, Ny, Nx = nz + 1, ny + 1, nx + 1
    res.u = np.zeros((Nz, Ny, Nx, 3))
    res.valid = np.zeros((Nz, Ny, Nx), dtype=bool)
    if ne == 0:
        return res
    iz, iy, ix = el[:, 0], el[:, 1], el[:, 2]
    # noeuds de chaque element, dans l'ordre de _SX/_SY/_SZ
    cz = iz[:, None] + ((_SZ + 1) / 2).astype(int)[None, :]
    cy = iy[:, None] + ((_SY + 1) / 2).astype(int)[None, :]
    cx = ix[:, None] + ((_SX + 1) / 2).astype(int)[None, :]
    gnode = (cz * Ny + cy) * Nx + cx                     # (ne, 8)
    used, conn = np.unique(gnode, return_inverse=True)
    conn = conn.reshape(ne, 8)
    nn = len(used)
    ndof = 3 * nn
    dof = (3 * conn[:, :, None] + np.arange(3)[None, None, :]).reshape(ne, 24)
    Ke, Fe = element_matrices(dx, nu)
    E = np.minimum(fill[iz, iy, ix], 1.0)
    flat = dof.ravel()
    if isinstance(eps, (tuple, list)):
        Fa = element_loads(dx, nu)
        load = np.zeros((ne, 24))
        for comp, fa in zip(eps, Fa):
            load += (E * comp[iz, iy, ix])[:, None] * fa[None, :]
        b = np.bincount(flat, weights=load.ravel(), minlength=ndof)
    else:
        es = eps[iz, iy, ix]
        b = np.bincount(flat, weights=(E * es)[:, None].repeat(24, 1).ravel() * np.tile(Fe, ne), minlength=ndof)
    diag = np.bincount(flat, weights=np.outer(E, np.diag(Ke)).ravel(), minlength=ndof)
    k_reg = 1e-7 * diag.mean()
    diag = diag + k_reg
    nzc = used // (Ny * Nx)
    fixed = None
    if fixed_base:
        held = nzc == 0
        if fixed_nodes is not None:
            held = held | fixed_nodes.reshape(-1)[used]
        fixed = np.repeat(held, 3)
        b[fixed] = 0.0
        diag[fixed] = 1.0

    def matvec(v):
        if fixed is not None:
            v0 = v
            v = v.copy()
            v[fixed] = 0.0
        ue = v[dof]                                       # (ne, 24)
        fe = (ue @ Ke) * E[:, None]
        out = np.bincount(flat, weights=fe.ravel(), minlength=ndof) + k_reg * v
        if fixed is not None:
            out[fixed] = v0[fixed]
        return out

    x = np.zeros(ndof)
    r = b.copy()
    bn = np.linalg.norm(b) or 1.0
    z = r / diag
    p = z.copy()
    rz = r @ z
    it = 0
    for it in range(1, max_iter + 1):
        Ap = matvec(p)
        alpha = rz / (p @ Ap)
        x += alpha * p
        r -= alpha * Ap
        rn = np.linalg.norm(r) / bn
        if rn < tol:
            break
        z = r / diag
        rz_new = r @ z
        p = z + (rz_new / rz) * p
        rz = rz_new
        if progress and it % 50 == 0:
            progress(it)
    res.iterations, res.residual = it, float(np.linalg.norm(r) / bn)

    U = x.reshape(nn, 3)
    # coordonnees des noeuds (mm, origine de la grille) et retrait du mouvement de corps rigide
    nyc = (used // Nx) % Ny
    nxc = used % Nx
    X = np.stack([nxc * dx, nyc * dx, nzc * dx], axis=1).astype(float)
    if not fixed_base:
        U = remove_rigid(X, U)
    res.u.reshape(-1, 3)[used] = U
    res.valid.reshape(-1)[used] = True
    bottom = nzc == 0
    if bottom.any():
        uz = U[bottom, 2]
        res.warp = float(uz.max() - uz.min())
    return res


def node_coords(valid, dx):
    """(indices a plat, coordonnees en mm) des noeuds valides."""
    Nz, Ny, Nx = valid.shape
    idx = np.flatnonzero(valid.reshape(-1))
    X = np.stack([(idx % Nx) * dx, ((idx // Nx) % Ny) * dx, (idx // (Ny * Nx)) * dx], axis=1).astype(float)
    return idx, X


def remove_rigid(X, U):
    """Retire la translation et la petite rotation qui approchent le mieux U (moindres carres)."""
    c = X.mean(axis=0)
    R = X - c
    n = len(X)
    A = np.zeros((3 * n, 6))
    A[0::3, 0] = 1
    A[1::3, 1] = 1
    A[2::3, 2] = 1
    # omega x r = (wy rz - wz ry, wz rx - wx rz, wx ry - wy rx)
    A[0::3, 4] = R[:, 2]
    A[0::3, 5] = -R[:, 1]
    A[1::3, 3] = -R[:, 2]
    A[1::3, 5] = R[:, 0]
    A[2::3, 3] = R[:, 1]
    A[2::3, 4] = -R[:, 0]
    sol, *_ = np.linalg.lstsq(A, U.reshape(-1), rcond=None)
    return U - (A @ sol).reshape(n, 3)


def interpolate(res, grid_x0, grid_y0, dx, pts):
    """Deplacement (ux, uy, uz) aux points (x, y, z) en mm, interpolation trilineaire sur les noeuds
    valides (les noeuds hors piece sont ignores)."""
    pts = np.asarray(pts, dtype=float)
    Nz, Ny, Nx = res.valid.shape
    gx = (pts[:, 0] - grid_x0) / dx
    gy = (pts[:, 1] - grid_y0) / dx
    gz = pts[:, 2] / dx
    i0 = np.clip(np.floor(gx).astype(int), 0, Nx - 2)
    j0 = np.clip(np.floor(gy).astype(int), 0, Ny - 2)
    k0 = np.clip(np.floor(gz).astype(int), 0, Nz - 2)
    fx = np.clip(gx - i0, 0, 1)
    fy = np.clip(gy - j0, 0, 1)
    fz = np.clip(gz - k0, 0, 1)
    num = np.zeros((len(pts), 3))
    den = np.zeros(len(pts))
    for dk in (0, 1):
        wz = fz if dk else 1 - fz
        for dj in (0, 1):
            wy = fy if dj else 1 - fy
            for di in (0, 1):
                wx = fx if di else 1 - fx
                w = wx * wy * wz * res.valid[k0 + dk, j0 + dj, i0 + di]
                num += w[:, None] * res.u[k0 + dk, j0 + dj, i0 + di]
                den += w
    out = np.zeros((len(pts), 3))
    ok = den > 1e-9
    out[ok] = num[ok] / den[ok, None]
    # points en bordure (cellule voisine sans element) : moyenne des noeuds valides proches
    # (fenetre de 4 x 4 x 4 noeuds, poids en inverse du carre de la distance)
    bad = np.flatnonzero(~ok)
    if bad.size:
        num2 = np.zeros((bad.size, 3))
        den2 = np.zeros(bad.size)
        for dk in (-1, 0, 1, 2):
            kk = np.clip(k0[bad] + dk, 0, Nz - 1)
            for dj in (-1, 0, 1, 2):
                jj = np.clip(j0[bad] + dj, 0, Ny - 1)
                for di in (-1, 0, 1, 2):
                    ii = np.clip(i0[bad] + di, 0, Nx - 1)
                    d2 = (gx[bad] - ii) ** 2 + (gy[bad] - jj) ** 2 + (gz[bad] - kk) ** 2
                    w = res.valid[kk, jj, ii] / (d2 + 0.25)
                    num2 += w[:, None] * res.u[kk, jj, ii]
                    den2 += w
        got = den2 > 0
        out[bad[got]] = num2[got] / den2[got, None]
        ok = ok.copy()
        ok[bad[got]] = True
    return out, ok
