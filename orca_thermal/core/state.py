"""Etat machine suivi ligne par ligne.

State reprend la classe des plugins (x, y, z, f, ;TYPE/;WIDTH/;HEIGHT, retraction).
Machine ajoute ce dont le moteur thermique a besoin : G90/G91, M82/M83, G92,
outil actif, ventilateur, temperatures de consigne et extrusion cumulee.
"""
from .lexer import RE_CSTATE, RETRACT, UNRETRACT, code_part, kind, parse_move, parse_params


class State:
    __slots__ = ("x", "y", "z", "f", "cst", "retracted")

    def __init__(self):
        self.x = self.y = self.z = 0.0
        self.f = None
        self.cst = {}
        self.retracted = False

    def copy(self):
        s = State()
        s.x, s.y, s.z, s.f, s.retracted = self.x, self.y, self.z, self.f, self.retracted
        s.cst = dict(self.cst)
        return s

    def feed(self, line):
        m = RE_CSTATE.match(line)
        if m:
            self.cst[m.group(1)] = m.group(2).strip()
            return
        k = kind(line)
        if k == RETRACT:
            self.retracted = True
        elif k == UNRETRACT:
            self.retracted = False
        c, p = parse_move(line)
        if c:
            self.x, self.y, self.z = p.get("X", self.x), p.get("Y", self.y), p.get("Z", self.z)
            if "F" in p:
                self.f = p["F"]


def _s_value(code):
    """Valeur S d'une commande M (M104 S215 -> 215.0), ou None."""
    for tok in code.split()[1:]:
        if tok[:1].upper() == "S":
            try:
                return float(tok[1:])
            except ValueError:
                return None
    return None


class Machine:
    """Etat complet apres chaque ligne. feed(line) renvoie la longueur XY parcourue
    et l'extrusion de la ligne (dE, toujours en relatif)."""
    __slots__ = ("x", "y", "z", "e", "f", "rel_xyz", "rel_e", "tool", "fan",
                 "nozzle_target", "bed_target", "cst", "retracted", "e_total")

    def __init__(self):
        self.x = self.y = self.z = 0.0
        self.e = 0.0
        self.f = 3000.0
        self.rel_xyz = False
        self.rel_e = False
        self.tool = 0
        self.fan = 0.0           # 0..1
        self.nozzle_target = None
        self.bed_target = None
        self.cst = {}
        self.retracted = False
        self.e_total = 0.0

    def feed(self, line):
        m = RE_CSTATE.match(line)
        if m:
            self.cst[m.group(1)] = m.group(2).strip()
            return 0.0, 0.0
        code = code_part(line)
        if not code:
            return 0.0, 0.0
        head = code.split(None, 1)[0].upper()
        c, p = parse_move(line)
        if c:
            if "F" in p:
                self.f = p["F"]
            if self.rel_xyz:
                nx, ny, nz = self.x + p.get("X", 0.0), self.y + p.get("Y", 0.0), self.z + p.get("Z", 0.0)
            else:
                nx, ny, nz = p.get("X", self.x), p.get("Y", self.y), p.get("Z", self.z)
            de = 0.0
            if "E" in p:
                de = p["E"] if self.rel_e else p["E"] - self.e
                self.e = self.e + de if self.rel_e else p["E"]
            d = ((nx - self.x) ** 2 + (ny - self.y) ** 2) ** 0.5
            self.x, self.y, self.z = nx, ny, nz
            self.e_total += de
            if de < 0 and d == 0:
                self.retracted = True
            elif de > 0 and d == 0:
                self.retracted = False
            return d, de
        if head == "G10":
            self.retracted = True
        elif head == "G11":
            self.retracted = False
        elif head == "G90":
            self.rel_xyz = False
        elif head == "G91":
            self.rel_xyz = True
        elif head == "M82":
            self.rel_e = False
        elif head == "M83":
            self.rel_e = True
        elif head == "G92":
            q = parse_params(code[3:])
            self.x, self.y, self.z = q.get("X", self.x), q.get("Y", self.y), q.get("Z", self.z)
            if "E" in q:
                self.e = q["E"]
        elif head in ("M104", "M109"):
            v = _s_value(code)
            if v is not None:
                self.nozzle_target = v
        elif head in ("M140", "M190"):
            v = _s_value(code)
            if v is not None:
                self.bed_target = v
        elif head == "M106":
            v = _s_value(code)
            self.fan = 1.0 if v is None else max(0.0, min(1.0, v / 255.0))
        elif head == "M107":
            self.fan = 0.0
        elif len(head) >= 2 and head[0] == "T" and head[1:].isdigit():
            self.tool = int(head[1:])
        return 0.0, 0.0
