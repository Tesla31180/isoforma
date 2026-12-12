"""Simulation thermique en volume, trait par trait, et figeage de la matiere (necessite NumPy).

Grille de cellules cubiques (cote dx) sur la piece. Chaque trait du G-code est depose a son instant
(chronologie recalee sur l'estimation d'Orca) : la cellule recoit la matiere a la temperature de buse.

  conduction      entre cellules voisines, conductance k * dx * min(f_i, f_j)   (f : taux de remplissage)
  convection      sur les faces a l'air : h = h_nat + (h_fan - h_nat) * ventilateur * w(z),
                  w(z) = exp(-(z_haut - z) / portee) : le ventilateur souffle pres de la buse ;
                  h_nat inclut le rayonnement linearise (4 sigma eps T^3, environ 6 a 9 W/m2.K)
  plateau         conduction vers le plateau a T_plateau sous la premiere rangee de cellules ;
                  apres l'impression, le plateau refroidit (constante de temps bed_tau)
  air             T_env : caisson s'il est ferme, sinon l'atelier

Figeage : temperature fictive theta de Tool-Narayanaswamy-Moynihan. theta suit la temperature tant que
la matiere relaxe vite, et se fige quand la relaxation devient trop lente :
    d theta / dt = (T - theta) / tau,   tau = tau_g exp(x B / T + (1 - x) B / theta - B / Tg)   (kelvins)
B = 2,303 C1 Tg^2 / C2 (pente WLF a Tg, constantes universelles C1 = 17,44, C2 = 51,6 K) ;
tau_g = 100 s a Tg (definition usuelle de Tg) ; x = 0,4 (valeur typique des polymeres).
La matiere tenue longtemps au chaud (pres du plateau, zones qui accumulent la chaleur) relaxe plus
et se fige plus bas : elle se retractera moins. La deformation inherente de chaque cellule vaut
    eps* = -alpha (theta_final - T_atelier).

Version 0.9, matieres semi-cristallines (nylon, polypropylene ; materials.py, champ cryst). Elles ne
se figent pas a Tg : elles durcissent en cristallisant, et la cristallisation retrecit la matiere en
plus de la dilatation thermique. Taux de cristallisation relatif X (0 a 1) de chaque cellule, modele
de Nakamura le long de son histoire de temperature :
    X = 1 - exp(-Phi^n),   d Phi / dt = K(T),   K(T) = k_max exp(-4 ln2 (T - t_max)^2 / d^2)  (Ziabicki)
La chaleur de cristallisation rechauffe la cellule (dT = x_inf dh dX / cp). Le retrait compte a mesure
que la matiere durcit : tant qu'elle est fondue il se relache, une fois durcie il reste. Raideur
relative w = X + (1 - X) g(T), g passant de 0 a 1 autour de la transition vitreuse (la part restee
amorphe ne durcit qu'en dessous). Retrait fige S (positif) :
    dS = w (alpha (-dT) + eps_c dX),   eps_c = x_inf (1 - rho_a / rho_c) / 3
On renvoie theta = T_atelier + S / alpha, la temperature de figeage equivalente : le reste du calcul
(eps* = -alpha (theta - T_atelier)) ne change pas. Une zone refroidie vite cristallise plus bas, parfois
moins, et garde donc un autre retrait qu'une zone tenue au chaud.

Version 0.9, sens des traits : part du volume de chaque cellule deposee selon X, selon Y et en diagonale
(tenseur d'orientation a_xx, a_xy ; a_yy = 1 - a_xx). Sert au retrait des matieres chargees de fibres
(simulation.py).

Version 0.15, supports : ils sont deposes et chauffent comme la piece (la chaleur qu'ils apportent
et emportent compte), mais fill_part garde la part de la piece seule : le calcul mecanique ne porte que
sur elle (simulation.py).
"""
import math

import numpy as np
from ..i18n import T as _tr

DEFAULTS = dict(
    max_cells=350_000,   # taille de grille maximale
    min_dx=1.0,          # mm
    dt_max=2.0,          # s, pas de temps pendant l'impression
    h_nat=12.0,          # W/m2.K, convection naturelle + rayonnement
    h_fan=80.0,          # W/m2.K, ventilateur a 100 % pres de la buse
    fan_reach=10.0,      # mm, portee du ventilateur sous la couche en cours
    bed_tau=600.0,       # s, refroidissement du plateau apres l'impression
    cool_max=3 * 3600.0,  # s, duree maximale simulee apres l'impression
    tau_g=100.0,         # s, temps de relaxation a Tg
    x_tnm=0.4,           # parametre de non-linearite TNM
    wlf_c1=17.44,
    wlf_c2=51.6,
    f_empty=0.02,        # remplissage sous lequel une cellule compte comme de l'air
)


N_SUB = 8   # sous-pas du figeage


def tnm_b(tg, p=DEFAULTS):
    """B = Delta_h / R (kelvins), pente WLF a Tg."""
    tgk = tg + 273.15
    return 2.302585 * p["wlf_c1"] * tgk * tgk / p["wlf_c2"]


def tnm_step(t_start, t_end, theta, dt, B, tgk, p=DEFAULTS, n_sub=None):
    """Temperature fictive apres un pas ou la temperature passe lineairement de t_start a t_end (degC)."""
    n = n_sub or N_SUB
    th = np.array(theta, dtype=float, copy=True)
    x_t = p["x_tnm"]
    for s_ in range(1, n + 1):
        ts = t_start + (t_end - t_start) * (s_ / n)
        expo = np.clip(x_t * B / (ts + 273.15) + (1.0 - x_t) * B / np.maximum(th + 273.15, 1.0) - B / tgk,
                       -60.0, 60.0)
        th += (ts - th) * (1.0 - np.exp(-(dt / n) / (p["tau_g"] * np.exp(expo))))
    return th


class Grid:
    def __init__(self, x0, y0, dx, nx, ny, nz):
        self.x0, self.y0, self.dx, self.nx, self.ny, self.nz = x0, y0, dx, nx, ny, nz

    def node_xyz(self):
        return (self.x0 + np.arange(self.nx + 1) * self.dx,
                self.y0 + np.arange(self.ny + 1) * self.dx,
                np.arange(self.nz + 1) * self.dx)


class ThermalResult:
    def __init__(self):
        self.grid = None
        self.fill = None        # (nz, ny, nx) taux de remplissage (piece et supports : sert a la chaleur)
        self.fill_part = None   # (nz, ny, nx) part de la piece seule, None s'il n'y a pas de support
        self.theta = None       # (nz, ny, nx) temperature de figeage, degC
        self.t_end = None       # (nz, ny, nx) temperature a la fin de l'impression, degC
        self.tmax_layer = None
        self.steps = 0
        self.sim_time = 0.0
        self.print_time = 0.0
        self.notes = []
        self.orient = None      # (a_xx, a_xy) : sens des traits de chaque cellule
        self.cryst = None       # taux de cristallisation relatif final (matieres semi-cristallines)
        self.hot = None         # (nz, ny, nx) temps passe au-dessus de Tg apres le depot, s
        self.rest = None        # retrait restant a faire a la fin de l'impression (semi-cristallines)


def crystallinity(phi, c):
    """Taux de cristallisation relatif (0 a 1) pour l'integrale de Nakamura phi."""
    return 1.0 - np.exp(-np.power(np.maximum(phi, 0.0), c["n"]))


def nakamura_phi(x, c):
    """Integrale de Nakamura qui donne le taux x (inverse de crystallinity)."""
    return np.power(-np.log(np.clip(1.0 - x, 1e-12, 1.0)), 1.0 / c["n"])


def ziabicki_k(temp, c):
    """Vitesse de cristallisation (1/s) a la temperature temp (degC)."""
    return c["k_max"] * c.get("flow", 1.0) * np.exp(-4.0 * math.log(2.0) * ((temp - c["t_max"]) / c["d"]) ** 2)


def cryst_step(t_start, t_end, phi, dt, c, lat=0.0, n_sub=None):
    """Un pas de cristallisation, la temperature allant de t_start a t_end (hors chaleur de
    cristallisation, ajoutee ici au fil des sous-pas). Renvoie (phi, taux avant, taux apres)."""
    n = n_sub or N_SUB
    x0 = crystallinity(phi, c)
    x = x0
    for s_ in range(n):
        ts = t_start + (t_end - t_start) * ((s_ + 0.5) / n) + lat * (x - x0)
        phi = phi + ziabicki_k(ts, c) * (dt / n)
        x = crystallinity(phi, c)
    return phi, x0, x


def stiffness(x, temp, c):
    """Raideur relative : le cristal durcit la matiere ; la part amorphe ne durcit que sous Tg."""
    g = np.clip((c["tg"] + 10.0 - temp) / 20.0, 0.0, 1.0)
    return x + (1.0 - x) * g


def stiffness_mean(x, t_a, t_b, c, n=6):
    """Raideur relative moyenne quand la temperature va de t_a a t_b (taux de cristal x constant) :
    rechauffer puis refroidir une matiere durcie doit redonner le meme retrait fige."""
    g = 0.0
    for i in range(n):
        g = g + np.clip((c["tg"] + 10.0 - (t_a + (t_b - t_a) * ((i + 0.5) / n))) / 20.0, 0.0, 1.0)
    return x + (1.0 - x) * (g / n)


def _pieces(ana, dx):
    """Decoupe les traits en morceaux de longueur <= dx/2 : centres, volumes, instants (s), sens,
    et 1 pour un morceau de support (0 pour la piece)."""
    if not ana.segments:
        return None
    S = np.asarray(ana.segments, dtype=float)
    x0, y0, x1, y1, li, vol, t0, dt = S.T[:8]
    sup = S[:, 8] if S.shape[1] > 8 else np.zeros(len(S))
    li = li.astype(int)
    zs = np.array([(L.z or 0.0) - 0.5 * (L.height or 0.2) for L in ana.layers])
    zc = zs[li]
    L = np.hypot(x1 - x0, y1 - y0)
    n = np.maximum(1, np.ceil(L / (0.5 * dx)).astype(int))
    idx = np.repeat(np.arange(len(n)), n)
    start = np.repeat(np.cumsum(n) - n, n)
    frac = (np.arange(idx.size) - start + 0.5) / n[idx]
    scale = ana.time_scale or 1.0
    px = x0[idx] + frac * (x1 - x0)[idx]
    py = y0[idx] + frac * (y1 - y0)[idx]
    pz = zc[idx]
    pv = vol[idx] / n[idx]
    pt = (t0[idx] + frac * dt[idx]) * scale
    order = np.argsort(pt, kind="stable")
    Ls = np.where(L > 1e-9, L, 1.0)
    cx, cy = ((x1 - x0) / Ls)[idx], ((y1 - y0) / Ls)[idx]
    return px[order], py[order], pz[order], pv[order], pt[order], cx[order], cy[order], sup[idx][order]


def choose_dx(px, py, pz, p):
    xr = px.max() - px.min() + 2.0
    yr = py.max() - py.min() + 2.0
    zr = pz.max() + 2.0
    return max(p["min_dx"], (xr * yr * zr / p["max_cells"]) ** (1.0 / 3.0))


def fan_at(ana, times):
    ev = np.asarray(ana.fan_events, dtype=float)
    ev = ev[np.argsort(ev[:, 0], kind="stable")]
    k = np.searchsorted(ev[:, 0] * (ana.time_scale or 1.0), times, side="right") - 1
    return ev[np.clip(k, 0, len(ev) - 1), 1]


def simulate(ana, inp, params=None, progress=None):
    """Simulation thermique complete. inp : Inputs (temperatures, matiere)."""
    from .materials import cryst_strain, prop
    p = dict(DEFAULTS)
    if params:
        p.update({k: v for k, v in params.items() if v is not None})
    res = ThermalResult()
    pcs = _pieces(ana, 1.0)
    if pcs is None:
        res.notes.append(_tr("aucun trait d'objet a simuler"))
        return res
    dx = choose_dx(pcs[0], pcs[1], pcs[2], p)
    px, py, pz, pv, pt, pcx, pcy, psup = _pieces(ana, dx)
    xmin, ymin = px.min() - dx, py.min() - dx
    nx = int(math.ceil((px.max() + dx - xmin) / dx)) + 1
    ny = int(math.ceil((py.max() + dx - ymin) / dx)) + 1
    nz = int(math.ceil((pz.max() + dx) / dx)) + 1
    grid = Grid(xmin, ymin, dx, nx, ny, nz)
    ix = np.clip(((px - xmin) / dx).astype(int), 0, nx - 1)
    iy = np.clip(((py - ymin) / dx).astype(int), 0, ny - 1)
    iz = np.clip((pz / dx).astype(int), 0, nz - 1)
    cell = (iz * ny + iy) * nx + ix
    # sens des traits de chaque cellule (pondere par le volume depose)
    vsum = np.bincount(cell, weights=pv, minlength=nz * ny * nx)
    vs = np.where(vsum > 0, vsum, 1.0)
    res.orient = (
        np.where(vsum > 0, np.bincount(cell, weights=pv * pcx * pcx, minlength=nz * ny * nx) / vs, 0.5
                 ).reshape(nz, ny, nx),
        (np.bincount(cell, weights=pv * pcx * pcy, minlength=nz * ny * nx) / vs).reshape(nz, ny, nx))

    # proprietes (SI)
    rho, cp = inp.rho, inp.cp
    k_th = prop(inp.matiere, "k_th", 0.2)
    dxm = dx * 1e-3
    vcell = dx ** 3                       # mm3
    c_full = rho * cp * dxm ** 3          # J/K d'une cellule pleine
    g_full = k_th * dxm                   # W/K entre deux cellules pleines
    a_face = dxm * dxm
    g_bed = k_th * a_face / (0.5 * dxm)   # W/K vers le plateau (demi-cellule)
    dt_stab = 0.9 * c_full / (6.0 * g_full)
    dt_print = min(p["dt_max"], dt_stab)
    dt_cool = min(20.0, dt_stab)
    t_end = float(pt[-1])
    t_room, t_env = inp.t_room, inp.t_env
    t_bed0 = inp.t_bed
    t0 = inp.t_nozzle
    tg = inp.t_lock
    tgk = tg + 273.15
    B = tnm_b(tg, p)
    layer_top = np.array([(L.z or 0.0) for L in ana.layers])
    li_of_piece_time = None  # (non utilise)
    cr = getattr(inp, "cryst", None)
    alpha = inp.alpha

    N = nz * ny * nx
    # cellules qui ne recevront que du support : leur temperature de figeage ne sert a rien (le calcul
    # mecanique ne porte que sur la piece), on ne la calcule pas (sans effet sur la chaleur)
    part_only = None
    if psup.any():
        part_only = (np.bincount(cell, weights=1.0 - psup, minlength=N) > 0).reshape(nz, ny, nx)
    T = np.full(N, t_env, dtype=np.float32)
    TH = np.full(N, t_env, dtype=np.float32)
    F = np.zeros(N, dtype=np.float32)
    T3 = T.reshape(nz, ny, nx)
    F3 = F.reshape(nz, ny, nx)
    TH3 = TH.reshape(nz, ny, nx)
    HOT = np.zeros(N, dtype=np.float32)         # temps passe au-dessus de Tg apres le depot (s)
    HOT3 = HOT.reshape(nz, ny, nx)
    if cr:
        PH = np.zeros(N, dtype=np.float64)      # integrale de Nakamura
        SS = np.zeros(N, dtype=np.float64)      # retrait fige
        PH3, SS3 = PH.reshape(nz, ny, nx), SS.reshape(nz, ny, nx)
        eps_c = cryst_strain(cr)
        lat = cr["x_inf"] * cr["dh"] / cp       # K de rechauffement pour une cristallisation complete
        s_end = None
        phi_full = float(nakamura_phi(0.9999, cr))

    def exposed(Fb):
        """Nombre de faces a l'air de chaque cellule du bloc (le dessous de la rangee 0 est le plateau).
        Le dessus du bloc est vide : les rangees au-dessus de kz n'ont encore rien recu."""
        e = p["f_empty"]
        air = Fb < e
        n = np.zeros(Fb.shape, dtype=np.float32)
        n[:-1] += air[1:]
        n[-1] += 1.0                      # au-dessus du bloc actif : vide
        n[1:] += air[:-1]
        n[:, :-1] += air[:, 1:]
        n[:, -1] += 1.0
        n[:, 1:] += air[:, :-1]
        n[:, 0] += 1.0
        n[:, :, :-1] += air[:, :, 1:]
        n[:, :, -1] += 1.0
        n[:, :, 1:] += air[:, :, :-1]
        n[:, :, 0] += 1.0
        return n

    # grandeurs qui ne dependent que du remplissage (version 0.15) : gardees d'un pas a l'autre et
    # recalculees seulement a partir de la rangee ou de la matiere vient d'arriver (memes formules,
    # cellule par cellule : resultat identique au calcul complet a chaque pas)
    # (types de nombres : ceux que donnent les memes formules, pour un resultat identique au bit pres)
    c_type = (c_full * np.maximum(F3[:1, :1, :1], 1e-6)).dtype
    g_type = (g_full * np.minimum(F3[:1, :1, :1], F3[:1, :1, :1])).dtype
    FIL = np.zeros((nz, ny, nx), dtype=bool)                 # cellule pleine
    CC = np.zeros((nz, ny, nx), dtype=c_type)                # capacite, J/K
    GZ = np.zeros((max(nz - 1, 0), ny, nx), dtype=g_type)    # conductances entre voisines
    GY = np.zeros((nz, max(ny - 1, 0), nx), dtype=g_type)
    GX = np.zeros((nz, ny, max(nx - 1, 0)), dtype=g_type)
    EXPO = np.zeros((nz, ny, nx), dtype=np.float32)          # faces a l'air
    FAC = np.ones((nz, ny, nx), dtype=np.float64)            # echange avec l'air sur un pas
    fac_key = None                                           # (kz, dt, h) du facteur en cours
    z_dirty = 0                                              # premiere rangee a recalculer
    kz_done = 0
    fan_t = np.asarray(ana.fan_events, dtype=float)
    fan_t = fan_t[np.argsort(fan_t[:, 0], kind="stable")]
    fan_v = fan_t[:, 1]
    fan_t = fan_t[:, 0] * (ana.time_scale or 1.0)

    def refresh(z0, kz):
        """Recalcule les grandeurs du remplissage sur les rangees z0 .. kz - 1."""
        Fs = F3[z0:kz]
        FIL[z0:kz] = Fs >= p["f_empty"]
        CC[z0:kz] = c_full * np.maximum(Fs, 1e-6)
        if kz - 1 > z0:
            GZ[z0:kz - 1] = g_full * np.minimum(F3[z0:kz - 1], F3[z0 + 1:kz])
        if z0 > 0:
            GZ[z0 - 1] = g_full * np.minimum(F3[z0 - 1], F3[z0])
        GY[z0:kz] = g_full * np.minimum(Fs[:, :-1], Fs[:, 1:])
        GX[z0:kz] = g_full * np.minimum(Fs[:, :, :-1], Fs[:, :, 1:])
        s0 = max(z0 - 1, 0)
        EXPO[z0:kz] = exposed(F3[s0:kz])[z0 - s0:]

    t = 0.0
    a = 0
    npc = pt.size
    kz_top = 1
    z_top = 0.0
    steps = 0
    zc_cells = (np.arange(nz) + 0.5) * dx
    fan_ev_t = None
    report_every = max(1, int(t_end / dt_print / 50))
    t_end_field = None
    while True:
        printing = t < t_end
        if not printing and t_end_field is None:
            t_end_field = T3.copy()
            if cr:
                s_end = SS3.copy()
        dt = dt_print if printing else dt_cool
        # depot des morceaux de ce pas
        if a < npc and pt[a] < t + dt:
            b = int(np.searchsorted(pt, t + dt, side="left"))
            cells = cell[a:b]
            u, inv = np.unique(cells, return_inverse=True)
            vol = np.bincount(inv, weights=pv[a:b])
            f_old = F[u]
            f_add = np.minimum(vol / vcell, np.maximum(0.0, 1.0 - f_old))
            f_new = f_old + f_add
            ok = f_new > 0
            w_old = np.where(ok, f_old / np.where(ok, f_new, 1.0), 0.0)
            t_mix = np.where(ok, w_old * T[u] + (1.0 - w_old) * t0, T[u])
            if cr:
                # la matiere neuve arrive fondue : le cristal deja forme est dilue, et la matiere deja
                # durcie est rechauffee (elle se dilate, puis se recontractera)
                x_old = crystallinity(PH[u], cr)
                SS[u] = w_old * (SS[u] - stiffness_mean(x_old, T[u], t_mix, cr) * alpha * (t_mix - T[u]))
                PH[u] = nakamura_phi(w_old * x_old, cr)
            T[u] = t_mix
            TH[u] = np.where(ok, w_old * TH[u] + (1.0 - w_old) * t0, TH[u])
            F[u] = f_new
            z_dirty = min(z_dirty, max(0, int(iz[a:b].min()) - 1))
            kz_top = max(kz_top, int(iz[a:b].max()) + 2)
            z_top = max(z_top, float(pz[a:b].max()))
            a = b
        kz = min(kz_top, nz)
        Tb, Fb, THb = T3[:kz], F3[:kz], TH3[:kz]
        z0 = min(z_dirty, kz_done, kz)
        if z0 < kz or kz != kz_done:
            refresh(z0, kz)
        z_dirty, kz_done = nz, kz
        filled = FIL[:kz]
        T_before = Tb.copy()
        C = CC[:kz]
        # conduction (explicite)
        q = np.zeros(Tb.shape, dtype=np.float32)
        for ax, G in ((0, GZ[:max(kz - 1, 0)]), (1, GY[:kz]), (2, GX[:kz])):
            sl_m = [slice(None)] * 3
            sl_p = [slice(None)] * 3
            sl_m[ax] = slice(None, -1)
            sl_p[ax] = slice(1, None)
            sl_m, sl_p = tuple(sl_m), tuple(sl_p)
            g = G
            flow = g * (Tb[sl_p] - Tb[sl_m])
            q[sl_m] += flow
            q[sl_p] -= flow
        Tb += np.where(filled, dt * q / C, 0.0)
        # convection (exacte sur le pas)
        if printing:
            fan = float(fan_v[min(max(int(np.searchsorted(fan_t, t, side="right")) - 1, 0), len(fan_v) - 1)])
            w = np.exp(-np.maximum(0.0, z_top - zc_cells[:kz]) / p["fan_reach"])
            h = p["h_nat"] + (p["h_fan"] - p["h_nat"]) * fan * w
            t_bed = t_bed0
        else:
            h = np.full(kz, p["h_nat"])
            t_bed = t_room + (t_bed0 - t_room) * math.exp(-(t - t_end) / p["bed_tau"])
        key = (kz, dt, h.tobytes())
        if key != fac_key:
            zf, fac_key = 0, key
        else:
            zf = z0
        if zf < kz:
            hA = EXPO[zf:kz] * a_face * h[zf:, None, None]
            FAC[zf:kz] = np.exp(-hA * dt / CC[zf:kz])
        Tb[:] = np.where(filled, t_env + (Tb - t_env) * FAC[:kz], Tb)
        # plateau
        b0 = Fb[0] >= p["f_empty"]
        gb = g_bed * np.minimum(Fb[0], 1.0)
        Tb[0] = np.where(b0, t_bed + (Tb[0] - t_bed) * np.exp(-gb * dt / C[0]), Tb[0])
        # figeage (TNM), integre le long du trajet de temperature du pas (sous-pas) : une cellule qui
        # traverse Tg pendant le pas se fige au passage, pas a la temperature de fin de pas
        # seules les cellules assez chaudes relaxent encore (sous Tg - 25 degC, tau depasse des jours)
        if cr:
            PHb = PH3[:kz]
            # cellules ou il se passe quelque chose : la temperature bouge, ou le cristal n'est pas fini
            act = filled & ((np.abs(Tb - T_before) > 2e-3) | (PHb < phi_full))
            if act.any():
                ta, tb_ = T_before[act].astype(np.float64), Tb[act].astype(np.float64)
                ph, x0_, x1_ = cryst_step(ta, tb_, PHb[act], dt, cr, lat)
                tb_ = tb_ + lat * (x1_ - x0_)
                xm = 0.5 * (x0_ + x1_)
                SS3[:kz][act] += stiffness_mean(xm, ta, tb_, cr) * (alpha * (ta - tb_) + eps_c * (x1_ - x0_))
                PHb[act] = ph
                Tb[act] = tb_
        else:
            act = filled & (np.maximum(T_before, Tb) > tg - 25.0)
            if part_only is not None:
                act &= part_only[:kz]
            if act.any():
                THb[act] = tnm_step(T_before[act], Tb[act], THb[act], dt, B, tgk, p)
        HOT3[:kz][filled & (Tb > tg)] += np.float32(dt)
        t += dt
        steps += 1
        if progress and steps % report_every == 0 and printing:
            progress(min(0.99, t / t_end))
        if not printing and a >= npc:
            hot = Tb[filled]
            if cr:
                # jusqu'a ce que toute la piece soit durcie (le reste du refroidissement compte alors en
                # entier, voir plus bas), ou revenue pres de la temperature de l'air
                wmin = float(stiffness(crystallinity(PH3[:kz][filled], cr), hot, cr).min()) if hot.size else 1.0
                if (hot.size == 0 or wmin > 0.98 or float(hot.max()) < max(t_env, t_room) + 3.0
                        or t - t_end > p["cool_max"]):
                    break
            elif hot.size == 0 or float(hot.max()) < tg - 20.0 or t - t_end > p["cool_max"]:
                break
    if cr:
        # a l'atelier tout est durci : le reste du refroidissement compte en entier
        s_tot = SS3 + alpha * (T3 - t_room)
        TH3 = (t_room + s_tot / max(alpha, 1e-12)).astype(np.float32)
        res.cryst = crystallinity(PH3, cr).astype(np.float32)
        res.rest = s_tot - (s_end if s_end is not None else SS3)
    res.grid = grid
    res.fill = F3.copy()
    if psup.any():
        # supports : leur chaleur a compte comme celle de la piece, mais ils n'en font pas partie
        v_part = np.bincount(cell, weights=pv * (1.0 - psup), minlength=N) / vcell
        res.fill_part = np.minimum(v_part.astype(np.float32), F).reshape(nz, ny, nx)
    res.theta = TH3.copy()
    res.t_end = t_end_field if t_end_field is not None else T3.copy()
    res.hot = HOT3.copy()
    res.steps = steps
    res.sim_time = t
    res.print_time = t_end
    res.dx = dx
    return res
