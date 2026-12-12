"""Correction point par point a partir du champ de deplacement simule (forme inverse).

Un point imprime en P arrive, une fois la piece froide et decollee, en P + u(P). Pour qu'il arrive
a sa place C, on imprime P = C - k u(C) (au premier ordre ; u varie tres peu sur un deplacement
de quelques centiemes). Avec l'effet de l'adherence appris des mesures, u = k u_libre + c D
(voir model/simulation.py). Tous les points d'une couche d'un objet bougent (murs, remplissage,
deplacements, essuyages), E est recalcule avec la longueur de chaque trait. Z, vitesses,
temperatures, ventilateur et retractions ne changent pas ; jupe et bordure non plus.
Si Orca agrandit deja la piece (filament_shrink), cette part est retiree de la correction.
L'etirement des axes de l'imprimante appris des mesures (s_x, s_y) est compense en plus.
Couches pleines (version 0.8, model/solid_layers.py) : la ou le remplissage plein touche une paroi de
surface, la couche est rentree de la poussee prevue (eta x chevauchement x largeur), sauf la premiere
couche (patte d'elephant d'Orca).
Version 0.8.2 : la poussee depend du nombre de parois entre le plein et la surface (eta pour le
contact direct, eta2 derriere une paroi interieure), et le pied de la piece (premiers millimetres
au-dessus du plateau) est rentre selon une courbe douce (foot x foot_shape(z)).
Version 0.9.1 : le haut de la piece (derniers millimetres sous chaque dessus) est rentre de la meme
facon (top x top_shape(profondeur)). Les couches sont parcourues de haut en bas, chaque couche
apprenant de celle du dessus ou ses parois s'arretent.
Version 0.15, supports : ils suivent le champ de deplacement de la piece pour rester dessous, sans
calcul de plus (ni poussee du plein, ni pied, ni haut, ni ronds), et ne comptent pas dans le retrait
de la couche.
"""
import math

import numpy as np

from ..core.document import Edits
from ..core.lexer import rewrite
from ..core.paths import scan_positions
from ..model import curves
from ..model.analysis import is_support
from ..model.solid_layers import WallPush, foot_shape, layer_segments, under
from ..i18n import N_, T

MARK = "; ORCA_THERMAL: retrait compense (simulation)"
FIXED_TYPES = {"Skirt", "Brim", "Prime tower", "Wipe tower"}
MIN_MM = 0.003


class DisplaceStats:
    def __init__(self):
        self.layers = {}      # index -> dict(mm, strain)
        self.lines = 0
        self.skipped = {}
        self.outside = 0
        self.walls = {}       # couche -> {objet: WallPush} (couches pleines)
        self.curve_mm = 0.0   # plus grand deplacement des parois courbes (mm)
        self.curve_layers = 0
        self.scan = None      # (positions, nature) de chaque ligne, pour le plan de mesure

    def skip(self, why):
        self.skipped[why] = self.skipped.get(why, 0) + 1


def layer_strain(pts, disp, center):
    """Retrait isotrope equivalent (moindres carres) : disp ~ -e (p - c)."""
    r = pts[:, :2] - np.asarray(center)[None, :]
    den = float((r * r).sum())
    if den < 1e-9:
        return 0.0
    return float(-(disp[:, :2] * r).sum() / den)


def solid_push(doc, ana, li, pos, nature, type_of, obj_of, solid):
    """{objet: WallPush} des parois de surface de la couche li touchees par du remplissage plein."""
    L = doc.layers[li]
    out = {}
    for name in ana.layers[li].objects:
        walls, solids, inner, inside = layer_segments(range(L.start, L.end), pos, nature, type_of, obj_of, name, solid)
        if walls:
            out[name] = WallPush(walls, solids, solid, inner, inside)
    return out


def displace(doc, ana, sim, k=1.0, eps_orca=0.0, c=0.0, s_x=0.0, s_y=0.0, eta=0.0, solid=None, eta2=0.0, foot=0.0,
             top=0.0, curve=0.0, foot2=0.0, top2=0.0, r_min=None, skip=()):
    """Renvoie (Edits, DisplaceStats, profil) ; profil : {couche: (z, retrait libre k=1, retrait de D,
    part des parois touchees par du plein, poussee par unite d'eta en mm (contact direct), poussee du
    plein compensee en mm, poussee par unite d'eta2 en mm (derriere des parois), pied compense en mm,
    part moyenne du debord du haut, haut compense en mm)}.
    solid : SolidSettings (None = couches pleines, pied et haut ignores) ; eta, eta2 : parts du
    chevauchement compensees ; foot : debord du pied au niveau du plateau (mm par cote) ; top : debord
    du haut au ras du dessus (mm par cote) ; curve : resserrement des parois courbes (mm2, deplacement
    = curve / rayon, voir model/curves.py) ; foot2, top2 : correction en plus (ou en moins) de la zone
    juste au-dessus du bas et juste sous le dessus (mm par cote, voir solid_layers.under)."""
    lines = doc.lines
    st = DisplaceStats()
    edits = Edits()
    pos, nature, ev = scan_positions(lines)
    st.scan = (pos, nature)
    obj_of, type_of = ana.object_of_line, ana.type_of_line
    sel, sel_layer = [], []
    for L in doc.layers:
        info = ana.layers[L.index]
        if L.index in skip:
            st.skip(T("couche refusee par la verification, laissee telle quelle"))
            continue
        if info.unsafe:
            st.skip(T("couche avec deplacements relatifs (G91)"))
            continue
        if any(o.has_arc for o in info.objects.values()) or info.support_arc:
            st.skip(T("couche avec arcs G2/G3"))
            continue
        for i in range(L.start, L.end):
            if nature[i] in ("e", "t") and obj_of[i] is not None and type_of[i] not in FIXED_TYPES:
                sel.append(i)
                sel_layer.append(L.index)
    profile = {}
    if not sel:
        return edits, st, profile
    sel = np.asarray(sel)
    sel_layer = np.asarray(sel_layer)
    sup = np.array([is_support(type_of[i]) for i in sel], dtype=bool)   # traits de support
    zc = np.array([(L.z or 0.0) - 0.5 * (L.height or 0.2) for L in doc.layers])
    P = np.array([pos[i] for i in sel], dtype=float)
    pts = np.column_stack([P, zc[sel_layer]])
    u, dfield, ok = sim.basis(pts)
    st.outside = int((~ok).sum())
    disp = -(k * u[:, :2] + c * dfield[:, :2])
    # part deja compensee par Orca (agrandissement autour du centre de la section)
    centers = np.zeros((len(sel), 2))
    for j, i in enumerate(sel):
        info = ana.layers[sel_layer[j]]
        ol = info.objects.get(obj_of[i])
        centers[j] = ol.center if (ol is not None and ol.center) else ana.objects.get(obj_of[i], (0.0, 0.0))
    if eps_orca:
        disp -= eps_orca * (P - centers)
    # etirement des axes de l'imprimante appris des mesures (une piece trop grande en X est retrecie en X)
    if s_x or s_y:
        disp[:, 0] -= s_x * (P[:, 0] - centers[:, 0])
        disp[:, 1] -= s_y * (P[:, 1] - centers[:, 1])
    # statistiques par couche, couches sans correction utile laissees telles quelles
    mapping = {}
    first_li = next((L.index for L in doc.layers if ana.layers[L.index].objects), None)
    st.walls = {}
    j_of = {int(i): j for j, i in enumerate(sel)} if curve > 0 else {}
    order = np.argsort(sel_layer, kind="stable")
    bounds = np.flatnonzero(np.diff(sel_layer[order])) + 1
    over, over_h = {}, 0.0        # parois de la couche du dessus, par objet, et son epaisseur
    for grp in reversed(np.split(order, bounds)):
        li = int(sel_layer[grp[0]])
        g_ok = grp[ok[grp] & ~sup[grp]]           # la piece seule pour le retrait de la couche
        if len(g_ok) == 0:
            continue
        ctr = centers[g_ok].mean(axis=0)
        e1 = layer_strain(pts[g_ok], u[g_ok], ctr)        # retrait predit, piece libre, k = 1
        ed = layer_strain(pts[g_ok], dfield[g_ok], ctr)   # part du champ D (adherence)
        sig = bu = bapp = bu2 = gapp = gt = tapp = 0.0
        if solid is not None:
            pushes = solid_push(doc, ana, li, pos, nature, type_of, obj_of, solid)
            h_li = float(doc.layers[li].height or 0.2)
            for name, wp in pushes.items():
                wp.set_top(h_li, over.get(name), over_h)
            for wp in over.values():
                wp.release()
            over, over_h = pushes, h_li
            n_w = sum(len(wp.bu) for wp in pushes.values())
            n_top = sum(int((wp.top > 0).sum()) for wp in pushes.values())
            tp = top if (top > 0 and n_top and li != first_li) else 0.0
            tp2 = top2 if (top2 and n_top and li != first_li) else 0.0
            n_on = sum(int((wp.bu > 0).sum()) for wp in pushes.values())
            g_li = foot_shape(float(zc[li]))
            ft = (foot * g_li + foot2 * under(g_li)) if ((foot > 0 or foot2) and li != first_li) else 0.0
            if n_on:
                sig = n_on / float(n_w)
                bu = sum(float(wp.bu1.sum()) for wp in pushes.values()) / n_on
                bu2 = sum(float(wp.bu2.sum()) for wp in pushes.values()) / n_on
            if n_on or n_top:
                st.walls[li] = pushes
            if n_top and li != first_li:
                gt = sum(float(wp.top.sum()) for wp in pushes.values()) / float(n_w)
            push = n_on and (eta > 0 or eta2 > 0) and li != first_li
            if push or ft != 0 or tp > 0 or tp2:
                objs = np.array([obj_of[i] for i in sel[grp]], dtype=object)
                for name, wp in pushes.items():
                    js = grp[(objs == name) & ~sup[grp]]
                    if len(js):
                        disp[js] += wp.displacement(P[js], eta if push else 0.0, eta2 if push else 0.0, ft, tp, tp2)
                if push:
                    bapp = eta * bu + eta2 * bu2
                gapp = ft
                tapp = tp * gt
                if tp2 and n_w:
                    tapp += tp2 * sum(float(under(wp.top).sum()) for wp in pushes.values()) / float(n_w)
        profile[li] = (float(zc[li] + 0.5 * (doc.layers[li].height or 0.2)), e1, ed, sig, bu, bapp, bu2, gapp,
                       gt, tapp)
        if curve > 0 and li != first_li:
            # parois courbes : chaque point est ecarte de son centre de courbure de curve / rayon ;
            # le remplissage tout proche suit la paroi
            L = doc.layers[li]
            sh, moved = curves.layer_shifts(L.start, L.end, pos, nature, type_of, obj_of, curve, r_min)
            if moved is not None:
                on_wall = np.zeros(len(grp), dtype=bool)
                for n_, j in enumerate(grp):
                    d = sh.get(int(sel[j]))
                    if d is not None:
                        disp[j, 0] += d[0]
                        disp[j, 1] += d[1]
                        on_wall[n_] = True
                rest = grp[~on_wall & ~sup[grp]]
                if len(rest):
                    disp[rest] += curves.follow(P[rest], moved)
                st.curve_mm = max(st.curve_mm, float(np.hypot(moved[1][:, 0], moved[1][:, 1]).max()))
                st.curve_layers += 1
        mm = float(np.hypot(disp[grp, 0], disp[grp, 1]).max())
        if mm < MIN_MM:
            continue
        st.layers[li] = dict(mm=mm, strain=e1 * k + ed * c)
        for j in grp:
            if ok[j]:
                mapping[int(sel[j])] = (P[j, 0] + disp[j, 0], P[j, 1] + disp[j, 1])
    for wp in over.values():
        wp.release()
    if not mapping:
        return edits, st, profile

    old_prev = new_prev = (0.0, 0.0)
    first, last = doc.layers[0].start, doc.layers[-1].end
    for i in range(first, last):
        kd = nature[i]
        if kd in ("e", "t"):
            old_t = pos[i]
            new_t = mapping.get(i, old_t)
            e = None
            if kd == "e" and (new_prev != old_prev or new_t != old_t):
                L0 = math.hypot(old_t[0] - old_prev[0], old_t[1] - old_prev[1])
                L1 = math.hypot(new_t[0] - new_prev[0], new_t[1] - new_prev[1])
                if L0 > 1e-4:
                    e = ev[i] * max(0.5, min(2.0, L1 / L0))
            if new_t != old_t or e is not None:
                nl = rewrite(lines[i], new_t[0], new_t[1], e)
                if nl != lines[i]:
                    edits.replace_line(i, nl)
                    st.lines += 1
            old_prev, new_prev = old_t, new_t
        elif kd in ("a", "r"):
            old_prev = new_prev = pos[i]
    for li, d in sorted(st.layers.items()):
        edits.insert(doc.layers[li].start + 1, ["%s : jusqu'a %.3f mm, retrait %.3f %%" % (MARK, d["mm"], 100 * d["strain"])])
    return edits, st, profile
