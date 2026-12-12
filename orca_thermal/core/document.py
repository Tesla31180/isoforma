"""Document G-code OrcaSlicer : blocs, reglages, couches, ecriture sans perte.

Principe : le fichier est garde tel quel sous forme de liste de lignes
(separateur d'origine \\n ou \\r\\n conserve). Les modifications passent par
un objet Edits ; toute ligne non modifiee est reecrite octet pour octet.
"""
import os
import re
import tempfile

from .lexer import head_of, parse_move
from ..i18n import N_, T

# Commentaires de marquage poses par les plugins existants (fichier deja traite)
SCRIPT_MARKS = {
    "; TEFC:": "Top EFC Layers",
    "; OVL:": "Overlap Top Layers",
    "; IFL:": "Infill First Top Layers",
    "; IOI:": "IOI Top Layers",
    "; EWT:": "Extra Walls Top Layers",
    "; ORCA_THERMAL": "orca_thermal",
}

BLOCKS = ("HEADER_BLOCK", "THUMBNAIL_BLOCK", "EXECUTABLE_BLOCK", "CONFIG_BLOCK")
RE_SETTING = re.compile(r"^; ([A-Za-z0-9_]+) = (.*)$")
RE_HEADER = re.compile(r"^; ([^:=]+?): (.*)$")


class Layer:
    """Une couche : lignes [start, end) du document, a partir de ;LAYER_CHANGE."""
    __slots__ = ("index", "start", "end", "z", "height")

    def __init__(self, index, start, end, z, height):
        self.index, self.start, self.end, self.z, self.height = index, start, end, z, height

    def __repr__(self):
        return "Layer(%d, z=%s, lignes %d-%d)" % (self.index + 1, self.z, self.start, self.end)


class GcodeDocument:
    def __init__(self, text, path=None):
        self.path = path
        self.newline = "\r\n" if "\r\n" in text else "\n"
        self.lines = text.split(self.newline)
        self.blocks = self._find_blocks()
        self.settings, self.settings_all = self._read_settings()
        self.header = self._read_header()
        self.layers = self._find_layers()

    # ------------------------------------------------------------------ lecture
    @classmethod
    def load(cls, path):
        with open(path, "r", encoding="utf-8", newline="") as f:
            return cls(f.read(), path)

    @property
    def text(self):
        return self.newline.join(self.lines)

    def _find_blocks(self):
        """{nom: [(debut, fin)]} ; debut = ligne START, fin = ligne END (incluses)."""
        found = {}
        opened = {}
        for i, l in enumerate(self.lines):
            if not l.startswith("; ") or "_BLOCK_" not in l:
                continue
            tag = l[2:].strip()
            for b in BLOCKS:
                if tag == b + "_START":
                    opened[b] = i
                elif tag == b + "_END" and b in opened:
                    found.setdefault(b, []).append((opened.pop(b), i))
        return found

    def block(self, name):
        """(debut, fin) du premier bloc de ce nom, ou None."""
        r = self.blocks.get(name)
        return r[0] if r else None

    def _read_settings(self):
        """Reglages '; cle = valeur' du bloc de configuration.
        settings : premiere valeur de chaque cle ; settings_all : toutes les valeurs."""
        first, every = {}, {}
        rng = self.block("CONFIG_BLOCK")
        if rng is None:
            return first, every
        for l in self.lines[rng[0] + 1:rng[1]]:
            m = RE_SETTING.match(l)
            if m:
                k, v = m.group(1), m.group(2).strip()
                every.setdefault(k, []).append(v)
                first.setdefault(k, v)
        return first, every

    def _read_header(self):
        h = {}
        rng = self.block("HEADER_BLOCK")
        if rng is None:
            return h
        for l in self.lines[rng[0] + 1:rng[1]]:
            m = RE_HEADER.match(l)
            if m:
                h[m.group(1).strip()] = m.group(2).strip()
        return h

    def setting(self, key, default=None, cast=str):
        """Valeur d'un reglage du profil, convertie ; '15%' -> 15.0 avec cast=float ;
        pour une liste '0.4,0.4' renvoie le premier element."""
        v = self.settings.get(key)
        if v is None:
            return default
        v = v.strip().strip('"')
        if cast in (float, int):
            v = v.split(",")[0].strip().rstrip("%")
            try:
                return cast(float(v))
            except ValueError:
                return default
        if cast is bool:
            return v.lower() in ("1", "true", "enabled", "yes")
        return cast(v)

    def _find_layers(self):
        """Couches a partir de ;LAYER_CHANGE. La derniere s'arrete au G-code de fin
        (meme regle que les plugins : '; filament end gcode', fin du bloc executable
        ou ';TYPE:Custom' apres la derniere couche)."""
        idx = [i for i, l in enumerate(self.lines) if l.startswith(";LAYER_CHANGE")]
        if not idx:
            return []
        end = len(self.lines)
        ex = self.block("EXECUTABLE_BLOCK")
        if ex is not None:
            end = ex[1]
        for i in range(idx[-1], end):
            l = self.lines[i]
            if l.startswith("; filament end gcode") or l.startswith("; EXECUTABLE_BLOCK_END") \
                    or l.startswith(";TYPE:Custom"):
                end = i
                break
        bounds = idx + [end]
        layers = []
        for n in range(len(idx)):
            a, b = bounds[n], bounds[n + 1]
            z = h = None
            for l in self.lines[a:min(a + 12, b)]:
                if z is None and l.startswith(";Z:"):
                    z = _num(l[3:])
                elif h is None and l.startswith(";HEIGHT:"):
                    h = _num(l[8:])
            layers.append(Layer(n, a, b, z, h))
        return layers

    def layer_lines(self, layer):
        return self.lines[layer.start:layer.end]

    def layer_types(self, layer):
        """Types de traits (;TYPE:) presents dans la couche."""
        return {l[6:].strip() for l in self.lines[layer.start:layer.end] if l.startswith(";TYPE:")}

    # ------------------------------------------------------- informations utiles
    def bottom_layers(self, n_manual=0):
        """Indices des couches de fond (meme regle que couches_de_fond des plugins)."""
        if n_manual and n_manual > 0:
            return set(range(int(n_manual)))
        n = self.setting("bottom_shell_layers", 3, int)
        th = self.setting("bottom_shell_thickness", 0.0, float)
        skip, z_prev = set(), 0.0
        for layer in self.layers:
            if layer.index < n or (th > 0 and z_prev < th - 1e-4):
                skip.add(layer.index)
            if layer.z is not None:
                z_prev = layer.z
        return skip

    def already_processed(self):
        """Plugins dont le marquage est present dans le fichier."""
        found = set()
        for l in self.lines:
            if l.startswith("; "):
                for mark, name in SCRIPT_MARKS.items():
                    if l.startswith(mark):
                        found.add(name)
        return sorted(found)

    def check_requirements(self):
        """Liste des problemes bloquants pour le traitement (vide = OK)."""
        pb = []
        if not self.layers:
            pb.append(T("aucun ;LAYER_CHANGE trouve"))
        head = self.lines[:self.layers[0].start] if self.layers else self.lines[:5000]
        if not any((head_of(l) or "") == "M83" for l in head):
            pb.append(T("extrusion relative (M83) introuvable avant la premiere couche"))
        if self.setting("enable_arc_fitting", "", str).lower() in ("1", "true", "enabled"):
            pb.append(T("'Arc fitting' active (G2/G3)"))
        return pb

    def uses_firmware_retraction(self):
        return self.setting("use_firmware_retraction", False, bool)

    # ---------------------------------------------------------------- ecriture
    def render(self, edits=None):
        """Texte du document, avec les modifications appliquees."""
        lines = self.lines if edits is None else edits.apply(self.lines)
        return self.newline.join(lines)

    def save(self, path=None, edits=None):
        """Ecrit le document (remplacement atomique : en cas d'erreur l'original reste intact)."""
        path = path or self.path
        data = self.render(edits)
        d = os.path.dirname(os.path.abspath(path))
        fd, tmp = tempfile.mkstemp(prefix=".orca_thermal_", suffix=".tmp", dir=d)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
                f.write(data)
            os.replace(tmp, path)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise
        return path


class EditConflict(ValueError):
    pass


class Edits:
    """Modifications sur les lignes d'un document, appliquees en une passe.

    - replace(a, b, lignes) : remplace les lignes [a, b) ;
    - insert(i, lignes) : insere avant la ligne i (i = len pour la fin).
    Deux remplacements qui se chevauchent sont refuses (EditConflict).
    Plusieurs insertions au meme endroit gardent leur ordre d'appel."""

    def __init__(self):
        self._repl = []   # (a, b, lignes, ordre)
        self._ins = []    # (i, lignes, ordre)
        self._n = 0
        self._covered = set()   # lignes deja remplacees (controle des chevauchements en O(1))

    def __len__(self):
        return len(self._repl) + len(self._ins)

    def replace(self, a, b, new_lines):
        if b < a:
            raise ValueError("plage inversee")
        span = range(a, b) if b > a else ()
        if any(j in self._covered for j in span) or (b == a and a in self._covered and a - 1 in self._covered):
            raise EditConflict("remplacements qui se chevauchent a [%d,%d)" % (a, b))
        self._covered.update(span)
        self._repl.append((a, b, list(new_lines), self._n))
        self._n += 1

    def replace_line(self, i, new_line):
        self.replace(i, i + 1, [new_line])

    def insert(self, i, new_lines):
        self._ins.append((i, list(new_lines), self._n))
        self._n += 1

    def apply(self, lines):
        ops = [(a, 1, o, b, nl) for (a, b, nl, o) in self._repl] + \
              [(i, 0, o, i, nl) for (i, nl, o) in self._ins]
        ops.sort(key=lambda t: (t[0], t[1], t[2]))     # a position egale : insertions d'abord
        out, pos = [], 0
        for (a, is_repl, _, b, nl) in ops:
            if a < pos:
                if is_repl:
                    raise EditConflict("remplacement a la ligne %d deja couvert" % a)
                raise EditConflict("insertion a la ligne %d dans une plage remplacee" % a)
            out.extend(lines[pos:a])
            out.extend(nl)
            pos = b if is_repl else a
        out.extend(lines[pos:])
        return out


def _num(s):
    try:
        return float(s.strip())
    except ValueError:
        return None
