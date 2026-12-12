"""Compensation du retrait en hauteur : toutes les hauteurs au-dessus de la premiere couche sont
etirees du facteur S = 1 + e_z (la premiere couche reste a sa hauteur, pour le reglage du Z offset).

    z' = z1 + (z - z1) S        (z1 : hauteur de la premiere couche)

Chaque couche au-dessus de la premiere devient S fois plus epaisse : son extrusion E est
multipliee par S pour garder le meme remplissage. Les sauts en Z (z-hop) suivent. Le debut et la
fin du G-code (macros START/END) ne changent pas.

Ecrasement de la premiere couche (version 0.17.2) : quand l'apprentissage a vu le meme ecrasement sur
les 2 dernieres impressions d'un filament (model/calibration.py, squish_state), les couches au-dessus de
la premiere montent en plus de lift mm, repartis sur une rampe de R mm :

    z' = z1 + (z - z1) S + lift min(1, (z - z1) / R)      R = max(LIFT_RAMP_MIN, |lift| / LIFT_SLOPE_MAX)

La premiere couche reste ecrasee (accroche). Dans la rampe, chaque couche est au plus LIFT_SLOPE_MAX
plus epaisse et son extrusion suit, comme pour l'etirement : la piece reste pleine, et la
verification (5 % d'extrusion par couche) a de la marge. Sans montee, le calcul est celui d'avant.
"""
from ..core.document import Edits
from ..core.lexer import parse_move, rewrite
from ..i18n import N_, T

MARK = "; ORCA_THERMAL: hauteurs etirees"
MARK_LIFT = "; ORCA_THERMAL: couches du bas montees"
LIFT_SLOPE_MAX = 0.02     # couche au plus 2 % plus epaisse dans la rampe
LIFT_RAMP_MIN = 2.0       # mm : rampe la plus courte


def lift_ramp(lift):
    """Hauteur (mm, au-dessus de la premiere couche) sur laquelle la montee est repartie."""
    return max(LIFT_RAMP_MIN, abs(lift) / LIFT_SLOPE_MAX)


class ScaleZStats:
    def __init__(self):
        self.lines = 0
        self.factor = 1.0
        self.height = 0.0
        self.mm = 0.0
        self.skipped = ""
        self.lift = 0.0           # montee de l'ecrasement demandee (mm), version 0.17.2
        self.ramp = 0.0           # rampe (mm)
        self.z1 = 0.0             # hauteur de la premiere couche
        self.lift_top = 0.0       # montee au sommet : moins que lift si la piece est plus basse que la rampe


def scale_z(doc, ana, e_z, lift=0.0):
    st = ScaleZStats()
    edits = Edits()
    if not doc.layers:
        return edits, st
    if any(info.unsafe for info in ana.layers):
        st.skipped = T("deplacements relatifs (G91) : hauteurs laissees telles quelles")
        return edits, st
    z1 = next((L.z for L in doc.layers if L.z), None)
    z_top = max((L.z or 0.0) for L in doc.layers)
    if not z1 or z_top <= z1:
        return edits, st
    S = 1.0 + e_z
    st.factor = S
    st.height = z_top
    st.mm = (z_top - z1) * e_z
    R = lift_ramp(lift) if lift else 0.0
    if lift:
        st.lift, st.ramp, st.z1 = lift, R, z1
        st.lift_top = lift * min(1.0, (z_top - z1) / R)

    def zmap(z):
        u = z - z1
        if lift:
            return z1 + u * S + lift * min(1.0, u / R)
        return z1 + u * S

    def thickness_factor(z, zp):
        """Epaisseur nouvelle / ancienne d'une couche de zp a z : S, ou plus dans la rampe."""
        if not lift:
            return S
        if zp is not None and zp >= z1 + R - 1e-9:
            return S
        if z <= z1 + R + 1e-9:
            return S + lift / R
        if zp is None:
            return S
        return (zmap(z) - zmap(zp)) / (z - zp)

    prev_z = z1
    for L in doc.layers:
        above = L.index > 0 and (L.z or 0.0) > z1 + 1e-6
        fe = S
        if above and lift:
            zp = prev_z if (prev_z is not None and z1 - 1e-9 <= prev_z < L.z - 1e-9) else None
            fe = thickness_factor(L.z, zp)
        if L.z:
            prev_z = L.z
        for i in range(L.start, L.end):
            line = doc.lines[i]
            if line[:2] not in ("G0", "G1"):
                continue
            cmd, p = parse_move(line)
            if p is None:
                continue
            z = p.get("Z")
            nz = zmap(z) if (z is not None and z > z1 + 1e-6) else None
            ne = p["E"] * fe if (above and p.get("E", 0.0) > 0 and ("X" in p or "Y" in p)) else None
            if nz is None and ne is None:
                continue
            nl = rewrite(line, e=ne, z=nz)
            if nl != line:
                edits.replace_line(i, nl)
                st.lines += 1
    if st.lines and lift:
        edits.insert(doc.layers[0].start + 1, ["%s de %.3f mm sur %.1f mm (ecrasement de la premiere couche)"
                                               % (MARK_LIFT, st.lift_top, R)])
    if st.lines and e_z:
        edits.insert(doc.layers[0].start + 1, ["%s x%.5f (+%.3f mm au sommet)" % (MARK, S, st.mm)])
    return edits, st
