"""Assemble le plugin OrcaSlicer en un seul fichier : dist/orca_thermal/orca_thermal.py

Les modules du paquet sont embarques tels quels (sources en texte) et charges par un petit
importateur sous le nom 'orca_thermal_lib', pour garder leurs espaces de noms separes.
Usage : python3 tools/build_plugin.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "orca_thermal")
OUT = os.path.join(ROOT, "dist", "orca_thermal", "orca_thermal.py")
LIB = "orca_thermal_lib"
SKIP = {"__main__.py"}

sys.path.insert(0, ROOT)
from orca_thermal import __version__  # noqa: E402

HEADER = '''# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
#
# [tool.orcaslicer.plugin]
# name = "IsoForma"
# description = "Pre-compense le retrait de la piece au refroidissement : simulation thermique trait par trait et calcul mecanique du retrait en chaque point, puis chaque point est imprime a l'oppose de son deplacement prevu (trapeze inverse). Tout automatique ; mesures apres impression en option, dans l'onglet IsoForma Mesures."
# author = "Tesla31 (pour l'idée) et notre ami Claude pour le code"
# version = "%(version)s"
# thumbnail = '%(icon_svg)s'
# ///
"""
orca_thermal.py - plugin OrcaSlicer 2.5 (capacites "Slicing Pipeline" et "Pages"), version %(version)s

Fichier genere par tools/build_plugin.py a partir du paquet orca_thermal : ne pas modifier a la main.
Installation : dossier <dossier de donnees d'Orca>/orca_plugins/orca_thermal/orca_thermal.py
Prerequis du profil : extrusion relative (M83), arc fitting desactive.
Hors d'Orca : python3 orca_thermal.py piece.gcode [-o sortie.gcode] [--rapport]

Auteurs : Tesla31 (pour l'idee) et notre ami Claude pour le code.
Licence : GNU GPL version 3 (fichier LICENSE, https://github.com/Tesla31180/isoforma).
"""
import importlib.abc
import importlib.util
import sys

_SOURCES = {
%(sources)s
}
_PACKAGES = {%(packages)s}


class _Loader(importlib.abc.Loader):
    def create_module(self, spec):
        return None

    def exec_module(self, module):
        name = module.__name__
        module.__file__ = globals().get("__file__", "orca_thermal.py")
        if name in _PACKAGES:
            module.__path__ = []
        code = compile(_SOURCES[name], "<%%s>" %% name, "exec")
        exec(code, module.__dict__)


class _Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname in _SOURCES:
            return importlib.util.spec_from_loader(fullname, _Loader(), is_package=fullname in _PACKAGES)
        return None


# une nouvelle version du fichier remplace l'ancienne (Orca peut recharger le plugin)
sys.meta_path[:] = [f for f in sys.meta_path if getattr(f, "_lib", None) != "%(lib)s"]
for _m in [m for m in sys.modules if m == "%(lib)s" or m.startswith("%(lib)s.")]:
    del sys.modules[_m]
_f = _Finder()
_f._lib = "%(lib)s"
sys.meta_path.insert(0, _f)

from %(lib)s.plugin import CONFIG_DEFAULTS, PLUGIN_NAME, config_page, run  # noqa: E402
from %(lib)s.pipeline import run_on_file  # noqa: E402
from %(lib)s.tab import TAB_NAME, handle_message, info_page, tab_name, tab_page  # noqa: E402
from %(lib)s import i18n as _i18n  # noqa: E402

# icone (vignette de Plugin Info et onglet Mesures) : ecrite a cote du plugin au premier besoin
_ICON_SVG = %(icon_svg_repr)s
_ICON_PNG = %(icon_png_repr)s


def icon_path():
    """Chemin de l'icone de l'onglet (png 40 px, avec un .svg du meme nom a cote) ; "" si impossible."""
    import base64
    import os
    try:
        folder = os.path.dirname(os.path.abspath(globals().get("__file__", "orca_thermal.py")))
        png = os.path.join(folder, "orca_thermal_icone.png")
        svg = os.path.join(folder, "orca_thermal_icone.svg")
        data = base64.b64decode(_ICON_PNG)
        for path, content, mode in ((png, data, "wb"), (svg, _ICON_SVG.encode("utf-8"), "wb")):
            try:
                with open(path, "rb") as f:
                    if f.read() == content:
                        continue
            except OSError:
                pass
            with open(path, mode) as f:
                f.write(content)
        return png
    except Exception:
        return ""

# ----------------------------------------------------------------------------
# Partie plugin OrcaSlicer
# ----------------------------------------------------------------------------
try:
    import orca
except ImportError:  # lance a la main, hors d'OrcaSlicer
    orca = None

if orca is not None:
    # langue des textes : celle d'Orca (le choix fait dans l'onglet passe avant). Plusieurs chemins
    # vers app_language() : le module orca.host, son import explicite, puis l'hote donne a l'export.
    _CTX_HOST = [None]

    def _orca_language():
        errors = []
        def _by_name(obj):
            # autre nom possible selon la version d'Orca : toute fonction dont le nom parle de langue
            for n in dir(obj):
                if not n.startswith("_") and ("lang" in n.lower() or "locale" in n.lower()):
                    v = getattr(obj, n)
                    v = v() if callable(v) else v
                    if isinstance(v, str) and v:
                        return v
            raise AttributeError("aucun nom de langue")

        def _from_info():
            # Orca plus ancien : orca.host.app_info() (dictionnaire ou objet) peut contenir la langue
            info = orca.host.app_info
            info = info() if callable(info) else info
            return _find_lang(info, 0)

        getters = (lambda: orca.host.app_language(),
                   _from_info,
                   lambda: _CTX_HOST[0].app_language(),
                   lambda: _by_name(orca.host),
                   lambda: _by_name(orca),
                   lambda: _by_name(_CTX_HOST[0]) if _CTX_HOST[0] is not None else None)
        for get in getters:
            try:
                v = get()
            except Exception as e:
                errors.append("%%s: %%s" %% (type(e).__name__, e))
                continue
            if v:
                return str(v)
        raise RuntimeError(" | ".join(errors) or "reponse vide")

    def _find_lang(o, depth):
        """Cherche une valeur de langue (cle ou attribut dont le nom parle de langue) dans o."""
        if depth > 3 or o is None:
            raise AttributeError("pas de langue dans app_info")
        if isinstance(o, dict):
            items = list(o.items())
        else:
            items = []
            for n in dir(o):
                if n.startswith("_"):
                    continue
                try:
                    v = getattr(o, n)
                    if callable(v) and ("lang" in n.lower() or "locale" in n.lower()):
                        v = v()
                except Exception:
                    continue
                items.append((n, v))
        for k, v in items:
            if isinstance(k, str) and ("lang" in k.lower() or "locale" in k.lower()) and isinstance(v, str) and v:
                return v
        for k, v in items:
            if isinstance(v, (dict, list, tuple)) or (hasattr(v, "__dict__") and not callable(v)):
                for x in (v if isinstance(v, (list, tuple)) else [v]):
                    try:
                        return _find_lang(x, depth + 1)
                    except AttributeError:
                        pass
        raise AttributeError("pas de langue dans app_info")

    _i18n.set_host(_orca_language)

    def _orca_probe():
        import locale
        import os
        pub = lambda o: ",".join(n for n in dir(o) if not n.startswith("_"))
        env = " ".join("%%s=%%s" %% (k, os.environ.get(k)) for k in ("LANG", "LANGUAGE", "LC_ALL", "LC_MESSAGES") if os.environ.get(k))
        loc = []
        for cat in ("LC_MESSAGES", "LC_CTYPE", "LC_NUMERIC"):
            try:
                loc.append("%%s=%%s" %% (cat, locale.setlocale(getattr(locale, cat), None)))
            except Exception:
                pass
        try:
            ai = orca.host.app_info
            ai = ai() if callable(ai) else ai
            ai = repr(ai if isinstance(ai, dict) else {n: getattr(ai, n, None) for n in dir(ai) if not n.startswith("_")})
        except Exception as e:
            ai = "erreur %%s" %% e
        return "app_info: %%s || host: %%s || orca: %%s || ctx.host: %%s || %%s || %%s" %% (
            ai[:700], pub(orca.host), pub(orca), pub(_CTX_HOST[0]) if _CTX_HOST[0] is not None else "-", " ".join(loc), env)

    _i18n.set_probe(_orca_probe)

    class OrcaThermal(orca.slicing.SlicingPipelineCapabilityBase):
        def get_name(self):
            return PLUGIN_NAME

        def get_default_config(self):
            return dict(CONFIG_DEFAULTS)

        def has_config_ui(self):
            return True

        def get_config_ui(self):
            return config_page()

        def execute(self, ctx):
            if getattr(ctx, "host", None) is not None:
                _CTX_HOST[0] = ctx.host
            if ctx.step != orca.slicing.Step.psGCodePostProcess:
                return orca.ExecutionResult.success()
            try:
                raw = self.get_config()
            except Exception:
                raw = None
            status, msg = run(ctx.gcode_path, raw)
            if status == "error":
                return orca.ExecutionResult.failure(orca.PluginResult.RecoverableError, msg)
            if status == "skip":
                return orca.ExecutionResult.skipped(msg)
            return orca.ExecutionResult.success(msg)

    # onglet "IsoForma Mesures" de la fenetre principale (capacite Pages) : saisie des mesures
    _PagesBase = getattr(getattr(orca, "pages", None), "PagesPluginCapabilityBase", None)
    if _PagesBase is not None:
        class OrcaThermalMesures(_PagesBase):
            def get_name(self):
                try:
                    return tab_name()
                except Exception:
                    return TAB_NAME

            def get_icon(self):
                return icon_path()

            def get_ui(self):
                return tab_page()

            # fenetre des reglages de cette capacite : une phrase au lieu de « {} »
            def has_config_ui(self):
                return True

            def get_config_ui(self):
                return info_page()

            def on_message(self, data):
                try:
                    reply = handle_message(data, post=self.post_message)
                except Exception as e:  # ne jamais faire planter Orca
                    reply = {"type": "erreur", "message": "IsoForma : %%s" %% e}
                try:
                    self.post_message(reply)
                except Exception:
                    pass

    @orca.plugin
    class OrcaThermalPlugin(orca.base):
        def register_capabilities(self):
            orca.register_capability(OrcaThermal)
            if _PagesBase is not None:
                try:
                    orca.register_capability(OrcaThermalMesures)
                except Exception:  # Orca sans onglets de plugin : le reste marche quand meme
                    pass


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Pre-compensation du retrait (IsoForma).")
    ap.add_argument("gcode")
    ap.add_argument("-o", "--output", help="fichier de sortie (defaut : remplace le fichier)")
    ap.add_argument("--rapport", action="store_true", help="calculer seulement, sans modifier")
    a = ap.parse_args()
    cfg = dict(CONFIG_DEFAULTS)
    if a.rapport:
        cfg["mode"] = "rapport"
    res = run_on_file(a.gcode, cfg, out_path=a.output)
    print("\\n".join(res.report))


if __name__ == "__main__":
    main()
'''


def modules():
    out = []
    for dirpath, dirnames, filenames in os.walk(PKG):
        dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
        for fn in sorted(filenames):
            if not fn.endswith(".py") or fn in SKIP:
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), PKG)[:-3].replace(os.sep, ".")
            is_pkg = rel.endswith("__init__")
            name = LIB if rel == "__init__" else LIB + "." + (rel[:-9] if is_pkg else rel)
            with open(os.path.join(dirpath, fn), "r", encoding="utf-8") as f:
                src = f.read()
            if "from orca_thermal" in src or "import orca_thermal" in src:
                raise SystemExit("%s : import absolu du paquet, utiliser un import relatif" % fn)
            out.append((name, is_pkg, src))
    return out


def build():
    mods = modules()
    sources = ",\n".join("    %r: %r" % (name, src) for name, _, src in mods)
    packages = ", ".join(repr(n) for n, p, _ in mods if p)
    import base64
    assets = os.path.join(ROOT, "tools", "assets")
    with open(os.path.join(assets, "orca_thermal_icone.svg"), encoding="utf-8") as f:
        svg = " ".join(f.read().split())
    assert "'" not in svg and "%" not in svg
    with open(os.path.join(assets, "orca_thermal_icone_40.png"), "rb") as f:
        png = base64.b64encode(f.read()).decode("ascii")
    text = HEADER % {"version": __version__, "sources": sources, "packages": packages, "lib": LIB,
                     "icon_svg": svg, "icon_svg_repr": repr(svg), "icon_png_repr": repr(png)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    compile(text, OUT, "exec")
    return OUT


if __name__ == "__main__":
    print(build())
