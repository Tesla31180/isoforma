"""Langue des textes montres a l'utilisateur : francais (langue d'ecriture du code) ou anglais.

    T("texte francais")   rend le texte dans la langue courante (le francais s'il n'y a pas de traduction)
    N_("texte francais")  marque un texte defini au niveau d'un module ; il se traduit a l'usage, par T(...)
    set_lang("en")        choisit la langue ; resolve(choix, langue d'Orca) decide entre « fr » et « en »

Les traductions sont dans i18n_en.py (dictionnaire texte francais -> texte anglais). Un test verifie que
chaque texte passe a T ou N_ y figure. Le choix de l'utilisateur (automatique, francais, anglais) est
garde dans un petit fichier du dossier du plugin ; « automatique » suit la langue d'Orca
(orca.host.app_language()), et tout ce qui n'est pas du francais donne l'anglais.
"""
import os

LANGS = ("fr", "en")
PREF_NAME = "orca_thermal_langue.txt"
_lang = "fr"
_host = None          # fonction sans argument qui rend la langue d'Orca (« fr_FR », « en_US »...), posee par le plugin
_last_host = None
_source = "code"      # d'ou vient la derniere langue d'Orca lue : orca, memoire, systeme, code
_error = ""           # derniere erreur en demandant la langue a Orca
_probe = None         # fonction qui decrit ce qu'Orca offre (diagnostic), posee par le plugin


def set_probe(fn):
    global _probe
    _probe = fn


def process_locale():
    """Langue du programme en cours (Orca regle la sienne au demarrage), ou None."""
    try:
        import locale
        for cat in ("LC_MESSAGES", "LC_CTYPE"):
            v = locale.setlocale(getattr(locale, cat), None)      # simple lecture
            if v and v not in ("C", "POSIX") and not v.startswith("C."):
                return v
    except Exception:
        pass
    return None


def lang():
    return _lang


def set_lang(code):
    global _lang
    _lang = code if code in LANGS else "fr"
    return _lang


def T(text):
    if _lang == "en":
        from .i18n_en import EN
        return EN.get(text, text)
    return text


def N_(text):
    return text


def num(v, fmt="%.2f"):
    """Nombre pour un texte montre a l'utilisateur : virgule en francais, point en anglais."""
    s = fmt % v
    return s if _lang == "en" else s.replace(".", ",")


def set_host(fn):
    global _host
    _host = fn


def host_language():
    """Langue d'Orca, ou celle du systeme si Orca ne la donne pas (hors d'Orca, ou trop tot)."""
    global _last_host, _source, _error
    if _host is None:
        _source = "code"
        return "fr"           # hors d'Orca (essais, ligne de commande) : la langue du code
    try:
        code = _host()
        _error = "" if code else "reponse vide"
    except Exception as e:
        code = None
        _error = ("%s: %s" % (type(e).__name__, e))[:300]
    if code:
        _last_host = str(code)
        _source = "orca"
        return _last_host
    if _last_host:
        _source = "memoire"
        return _last_host
    v = process_locale()
    if v:
        _source = "systeme"
        return v
    for key in ("LC_ALL", "LC_MESSAGES", "LANG"):
        v = os.environ.get(key)
        if v and v not in ("C", "POSIX"):
            _source = "systeme"
            return v
    _source = "code"
    return "fr"


def detected():
    """(langue d'Orca lue ou langue de repli, source, derniere erreur) : pour l'afficher dans l'onglet."""
    code = host_language()
    return code, _source, _error


def info():
    """Message d'Orca quand sa langue n'a pas pu etre lue (vide sinon), a montrer sous le menu Langue."""
    code, src, err = detected()
    if src in ("orca", "memoire") or not err:
        return ""
    extra = ""
    if _probe is not None:
        try:
            extra = " || " + str(_probe())[:1400]
        except Exception as e:
            extra = " || probe: %s" % e
    return (T("Réponse d'Orca : %s") % err.split(" | ")[0]) + extra


def auto_label():
    """Texte du choix « Automatique » : dit quelle langue d'Orca le plugin a lue."""
    code, src, _ = detected()
    if src in ("orca", "memoire"):
        return T("Automatique (Orca : %s)") % code
    if src == "systeme":
        return T("Automatique (langue d'Orca non lue ; système : %s)") % code
    return T("Automatique (celle d'Orca)")


def resolve(choice, host=None):
    """« fr » ou « en » d'apres le choix (auto, fr, en) et la langue d'Orca."""
    choice = (choice or "auto").strip().lower()
    if choice in LANGS:
        return choice
    code = (host if host is not None else host_language()) or ""
    return "fr" if code.strip().lower().startswith("fr") else "en"


def read_choice(folder):
    try:
        with open(os.path.join(folder, PREF_NAME), "r", encoding="utf-8") as f:
            v = f.read().strip().lower()
    except OSError:
        return "auto"
    return v if v in LANGS else "auto"


def write_choice(folder, choice):
    choice = (choice or "auto").strip().lower()
    path = os.path.join(folder, PREF_NAME)
    if choice not in LANGS:
        try:
            os.remove(path)
        except OSError:
            pass
        return "auto"
    with open(path, "w", encoding="utf-8") as f:
        f.write(choice + "\n")
    return choice


def use(folder):
    """Applique la langue voulue pour le dossier du plugin ; rend « fr » ou « en »."""
    return set_lang(resolve(read_choice(folder)))
