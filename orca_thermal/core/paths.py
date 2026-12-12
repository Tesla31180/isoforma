"""Decoupage d'une couche en traits d'extrusion.

Deux vues, reprises telles quelles des plugins :
- split_layer / find_cuts / split_tail (Overlap, Extra Walls, Infill First) :
  la couche devient prefixe + [Path(lead, run, tail)] + suffixe, sans perte :
  prefixe + somme(lead + run + tail) + suffixe == lignes de la couche ;
- scan_positions / strokes (Top EFC) : position apres chaque ligne et traits
  par index de ligne, pour les actions qui deplacent des points.
"""
from .lexer import (EXT, FEED, MOVE, OTHER, RETRACT, UNRETRACT, ZMOVE, kind, parse_move,
                    parse_params)
from .state import State

WALL_TYPES = {"Inner wall", "Outer wall", "Overhang wall"}


class Path:
    """Un trait continu d'extrusion : amorce (lead), trait (run), fin (tail)."""
    __slots__ = ("idx", "lead", "run", "tail", "sa", "s0", "s1", "sz", "pts", "types",
                 "has_arc", "lead_move")

    def lines(self):
        return self.lead + self.run + self.tail


def find_cuts(lines, kinds=None):
    """Indices (debut amorce, debut trait, fin trait) de chaque trait d'extrusion."""
    kinds = kinds or [kind(l) for l in lines]
    n = len(lines)
    runs = []
    i = 0
    while i < n:
        if kinds[i] == EXT:
            j = last = i
            while j < n and kinds[j] in (EXT, OTHER, FEED):
                if kinds[j] == EXT:
                    last = j
                j += 1
            runs.append((i, last + 1))
            i = last + 1
        else:
            i += 1
    cuts = []
    prev_end = 0
    for (a, b) in runs:
        gap = range(prev_end, a)
        last_wipe_end = prev_end - 1
        for g in gap:
            if lines[g].startswith(";WIPE_END"):
                last_wipe_end = g
        in_wipe = False
        found = None
        for g in gap:
            s = lines[g]
            if s.startswith(";WIPE_START"):
                in_wipe = True
            elif s.startswith(";WIPE_END"):
                in_wipe = False
            if g <= last_wipe_end or in_wipe:
                continue
            k = kinds[g]
            if k == MOVE:
                _, p = parse_move(s)
                if "F" in p or "Z" in p:
                    found = g
                    break
            elif k in (ZMOVE, UNRETRACT):
                found = g
                break
        if found is None:
            for g in reversed(gap):
                if kinds[g] == MOVE and g > last_wipe_end:
                    found = g
                    break
        if found is None:
            g = a
            while g - 1 >= prev_end and kinds[g - 1] in (OTHER, FEED) \
                    and not lines[g - 1].startswith(";WIPE_END"):
                g -= 1
            found = g
        cuts.append((found, a, b))
        prev_end = b
    return cuts


def split_tail(tail):
    """Separe la fin d'un trait : (deplacements de fin de boucle, bloc retrait+essuyage, reste)."""
    geo, ret = [], []
    i = 0
    n = len(tail)
    while i < n and kind(tail[i]) == MOVE and "F" not in parse_move(tail[i])[1] \
            and "Z" not in parse_move(tail[i])[1]:
        geo.append(tail[i])
        i += 1
    j = i
    if j < n and (kind(tail[j]) == RETRACT or tail[j].startswith(";WIPE_START")):
        while j < n:
            s = tail[j]
            ret.append(s)
            j += 1
            if s.startswith(";WIPE_END"):
                break
            if kind(s) == RETRACT and not (j < n and tail[j].startswith(";WIPE_START")):
                break
        i = j
    return geo, ret, tail[i:]


def split_layer(lines, st=None):
    """Decoupe une couche en (prefixe, [Path], suffixe). `st` (State) est avance jusqu'a la fin."""
    st = st if st is not None else State()
    cuts = find_cuts(lines)
    if not cuts:
        for l in lines:
            st.feed(l)
        return lines, [], []
    prefix = lines[:cuts[0][0]]
    for l in prefix:
        st.feed(l)
    paths = []
    for idx, (ls, a, b) in enumerate(cuts):
        p = Path()
        p.idx = idx
        p.lead = lines[ls:a]
        p.run = lines[a:b]
        nxt = cuts[idx + 1][0] if idx + 1 < len(cuts) else len(lines)
        p.tail = lines[b:nxt]
        p.sa = st.copy()
        for l in p.lead:
            st.feed(l)
        p.s0 = st.copy()
        p.pts = [(st.x, st.y)]
        p.types = {st.cst.get("TYPE")}
        p.has_arc = False
        for l in p.run:
            st.feed(l)
            if l.startswith(";TYPE:"):
                p.types.add(st.cst.get("TYPE"))
            else:
                c, _ = parse_move(l)
                if c:
                    p.pts.append((st.x, st.y))
                    if c in ("G2", "G3"):
                        p.has_arc = True
        p.s1 = st.copy()
        p.lead_move = any(kind(l) == MOVE for l in p.lead)
        paths.append(p)
        if idx + 1 < len(cuts):
            for l in p.tail:
                st.feed(l)
            p.sz = st.copy()
    # le dernier trait garde sa fin de boucle et son retrait ; le reste est le suffixe
    last = paths[-1]
    geo, ret, rest = split_tail(last.tail)
    last.tail = geo + ret
    for l in last.tail:
        st.feed(l)
    last.sz = st.copy()
    for l in rest:
        st.feed(l)
    return prefix, paths, rest


# ---------------------------------------------------------------- vue Top EFC
class Stroke:
    """Trait d'extrusion vu par index de lignes (vue de top_efc_layers)."""
    __slots__ = ("type", "types", "width", "lead", "idx", "pts", "has_arc")

    def __init__(self, typ, width, start, lead):
        self.type, self.types, self.width = typ, {typ}, width
        self.lead, self.idx, self.pts, self.has_arc = lead, [], [start], False


def scan_positions(lines):
    """Position (x, y) apres chaque ligne, nature et E de chaque ligne.
    nature : 'e' extrusion G0/G1 avec XY, 't' deplacement, 'a' arc, 'r' XY en relatif, None."""
    n = len(lines)
    pos = [None] * n
    nature = [None] * n
    ev = [0.0] * n
    x = y = 0.0
    rel = False
    for i, l in enumerate(lines):
        c, p = parse_move(l)
        if c is None:
            code = l.split(";", 1)[0].strip().upper()
            if code.startswith("G90"):
                rel = False
            elif code.startswith("G91"):
                rel = True
            elif code.startswith("G92"):
                q = parse_params(code[3:])
                x, y = q.get("X", x), q.get("Y", y)
        elif "X" in p or "Y" in p:
            if rel:
                x += p.get("X", 0.0); y += p.get("Y", 0.0)
                nature[i] = "r"
            else:
                x, y = p.get("X", x), p.get("Y", y)
                if c in ("G2", "G3"):
                    nature[i] = "a"
                else:
                    nature[i] = "e" if p.get("E", 0.0) > 0 else "t"
            ev[i] = p.get("E", 0.0)
        pos[i] = (x, y)
    return pos, nature, ev


def strokes(lines, a, b, pos, nature, ev, wall_types=WALL_TYPES):
    """Traits (Stroke) et lignes d'essuyage des lignes [a, b) ; unsafe si XY relatif."""
    out, wipes = [], []
    cur = None
    typ, width = None, 0.45
    in_wipe = False
    last_travel = None
    unsafe = False

    def close():
        nonlocal cur
        if cur is not None and cur.idx:
            out.append(cur)
        cur = None

    for i in range(a, b):
        l = lines[i]
        if l.startswith(";TYPE:"):
            nt = l[6:].strip()
            if not (cur is not None and nt in wall_types and cur.type in wall_types):
                close()
            elif cur is not None:
                cur.types.add(nt)
            typ = nt
            continue
        if l.startswith(";WIDTH:"):
            try:
                width = float(l[7:])
            except ValueError:
                pass
            continue
        if l.startswith(";WIPE_START"):
            close(); in_wipe = True; continue
        if l.startswith(";WIPE_END"):
            in_wipe = False; continue
        k = nature[i]
        if k is None:
            if kind(l) == RETRACT:
                close()
            continue
        if k == "r":
            unsafe = True
            close()
            continue
        if in_wipe:
            if k in ("e", "t"):
                wipes.append(i)
            close()
            continue
        if k == "e":
            if cur is None:
                start = pos[i - 1] if i > 0 else (0.0, 0.0)
                lead = last_travel if (last_travel is not None and pos[last_travel] == start) else None
                cur = Stroke(typ, width, start, lead)
            cur.idx.append(i)
            cur.pts.append(pos[i])
        elif k == "a":
            if ev[i] > 0:
                if cur is None:
                    cur = Stroke(typ, width, pos[i - 1], None)
                cur.has_arc = True
                cur.idx.append(i)
                cur.pts.append(pos[i])
            else:
                close()
                last_travel = None
        else:  # 't'
            close()
            last_travel = i
    close()
    return out, wipes, unsafe
