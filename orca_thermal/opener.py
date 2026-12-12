"""Bouton « Charger la piece test dans Orca » de l'onglet Mesures (version 0.17.1).

L'API des plugins d'Orca 2.5 ne fait que lire (orca.host) : un plugin ne peut pas poser une piece sur le
plateau. On passe donc par le chemin qu'Orca utilise deja quand on ouvre un fichier alors qu'Orca est
ouvert (double-clic sur un STL, « Ouvrir avec ») : le fichier est remis a l'Orca deja lancee, qui l'importe.
  Linux    : bus de session D-Bus, objet com.orcaslicer.OrcaSlicer.InstanceCheck.Object<empreinte>,
             methode AnotherInstance(chaine) ; l'empreinte est lue dans la liste des noms du bus.
  Windows  : message WM_COPYDATA (dwData = 1, texte UTF-16) a la fenetre principale d'Orca
             (classe wxWindowNR, titre qui contient « OrcaSlicer »), celle de ce processus d'abord.
  macOS    : open -a <OrcaSlicer.app> <fichier> (evenement « ouvrir des documents »).
Le texte envoye est une ligne de commande : "orca-slicer";"<chemin>" (separateur ;, chaines entre
guillemets, comme escape_strings_cstyle d'Orca).
Orca ne repond jamais a AnotherInstance (elle-meme l'envoie avec « pas de reponse attendue », voir
InstanceCheck.cpp) : on envoie sans attendre de reponse (version 0.17.2). En 0.17.1, l'attente finissait
en echec au bout de TIMEOUT alors que la piece etait arrivee, et le dossier s'ouvrait en plus.
Si rien ne part, ou si la piece n'apparait pas, le dossier du plugin est ouvert dans l'explorateur de
fichiers, avec le fichier selectionne quand le systeme le permet. Rien ici ne touche a la simulation.
"""
import os
import shutil
import subprocess
import sys
import threading

BUS_PREFIX = "com.orcaslicer.OrcaSlicer.InstanceCheck"
PATH_PREFIX = "/com/orcaslicer/OrcaSlicer/InstanceCheck/Object"
WM_COPYDATA = 0x004A
TIMEOUT = 4.0                     # s, pour chaque commande lancee
NO_REPLY_WAIT = 1                 # s : gdbus attend toujours une reponse, qu'Orca n'envoie jamais

_last = {"ok": None, "how": "", "error": ""}     # resultat du dernier envoi (fil d'arriere-plan)


def platform_name():
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "mac"
    return "linux"


def command_line(path):
    """Texte remis a Orca : "orca-slicer";"<chemin>" (barres obliques, guillemets proteges)."""
    p = os.path.abspath(path).replace("\\", "/").replace('"', '\\"')
    return '"orca-slicer";"%s"' % p


# ------------------------------------------------------------------ Linux (D-Bus)
def _run(cmd, timeout=TIMEOUT, env=None):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                          stdin=subprocess.DEVNULL, env=env)


def _c_locale():
    """Messages de gdbus en anglais, quelle que soit la langue du systeme (on y cherche « Timeout »)."""
    env = dict(os.environ)
    env.update(LC_ALL="C", LANG="C", LANGUAGE="C")
    return env


def no_reply(result):
    """gdbus a attendu en vain la reponse : le message est parti, Orca ne repond simplement pas."""
    txt = ((result.stderr or "") + " " + (result.stdout or "")).lower().replace(" ", "")
    return "timeoutwasreached" in txt or "error.noreply" in txt or "timedout" in txt


def parse_names(text):
    """Noms du bus qui commencent par BUS_PREFIX, dans une reponse de gdbus ou de dbus-send."""
    out = []
    for tok in text.replace(",", " ").replace("(", " ").replace(")", " ").replace("[", " ") \
            .replace("]", " ").split():
        tok = tok.strip("'\"")
        if tok.startswith(BUS_PREFIX) and tok not in out:
            out.append(tok)
    return out


def _bus_names():
    if shutil.which("gdbus"):
        r = _run(["gdbus", "call", "--session", "--dest", "org.freedesktop.DBus", "--object-path",
                  "/org/freedesktop/DBus", "--method", "org.freedesktop.DBus.ListNames"])
        return parse_names(r.stdout)
    if shutil.which("dbus-send"):
        r = _run(["dbus-send", "--session", "--print-reply", "--dest=org.freedesktop.DBus",
                  "/org/freedesktop/DBus", "org.freedesktop.DBus.ListNames"])
        return parse_names(r.stdout)
    raise RuntimeError("ni gdbus ni dbus-send")


def _owner_pid(name):
    try:
        if shutil.which("gdbus"):
            r = _run(["gdbus", "call", "--session", "--dest", "org.freedesktop.DBus", "--object-path",
                      "/org/freedesktop/DBus", "--method", "org.freedesktop.DBus.GetConnectionUnixProcessID",
                      name])
        else:
            r = _run(["dbus-send", "--session", "--print-reply", "--dest=org.freedesktop.DBus",
                      "/org/freedesktop/DBus", "org.freedesktop.DBus.GetConnectionUnixProcessID",
                      "string:" + name])
        digits = "".join(c if c.isdigit() else " " for c in r.stdout.replace("uint32", "")).split()
        return int(digits[-1]) if digits else None
    except Exception:
        return None


def pick_name(names, pid_of, me):
    """Le nom de l'Orca de ce processus s'il se reconnait, sinon le premier."""
    for n in names:
        if pid_of(n) == me:
            return n
    return names[0] if names else None


def _send_linux(path):
    names = _bus_names()
    name = pick_name(names, _owner_pid, os.getpid())
    if not name:
        raise RuntimeError("Orca n'est pas visible sur le bus de session")
    obj = PATH_PREFIX + name[len(BUS_PREFIX + ".Object"):] if name.startswith(BUS_PREFIX + ".Object") \
        else "/" + name.replace(".", "/")
    msg = command_line(path)
    # pas de reponse a attendre : dbus-send sans --print-reply envoie et rend la main, comme Orca
    if shutil.which("dbus-send"):
        r = _run(["dbus-send", "--session", "--type=method_call", "--dest=" + name, obj,
                  name + ".AnotherInstance", "string:" + msg])
        if r.returncode != 0:
            raise RuntimeError((r.stderr or r.stdout or "refus du bus").strip()[:200])
        return "D-Bus"
    # gdbus attend toujours une reponse : au bout de NO_REPLY_WAIT, « Timeout was reached » veut dire
    # que le message est parti ; un vrai refus (nom ou objet inconnu) revient tout de suite
    r = _run(["gdbus", "call", "--session", "--timeout", str(NO_REPLY_WAIT), "--dest", name,
              "--object-path", obj, "--method", name + ".AnotherInstance", msg], env=_c_locale())
    if r.returncode != 0 and not no_reply(r):
        raise RuntimeError((r.stderr or r.stdout or "refus du bus").strip()[:200])
    return "D-Bus"


# ------------------------------------------------------------------ Windows (WM_COPYDATA)
def _send_windows(path):
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    me = os.getpid()
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def each(hwnd, _):
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(hwnd, cls, 64)
        if cls.value != "wxWindowNR" or not user32.IsWindowVisible(hwnd):
            return True
        title = ctypes.create_unicode_buffer(512)
        user32.GetWindowTextW(hwnd, title, 512)
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        found.append((pid.value != me, "OrcaSlicer" not in title.value, hwnd))
        return True

    user32.EnumWindows(each, 0)
    found = [f for f in found if not (f[0] and f[1])]      # une fenetre d'un autre programme : son titre
    if not found:
        raise RuntimeError("fenetre d'Orca introuvable")
    hwnd = sorted(found, key=lambda f: (f[0], f[1]))[0][2]

    class COPYDATASTRUCT(ctypes.Structure):
        _fields_ = [("dwData", ctypes.c_size_t), ("cbData", wintypes.DWORD), ("lpData", ctypes.c_void_p)]

    text = ctypes.create_unicode_buffer(command_line(path))
    data = COPYDATASTRUCT(1, ctypes.sizeof(text), ctypes.cast(text, ctypes.c_void_p))
    user32.SendMessageW(hwnd, WM_COPYDATA, 0, ctypes.byref(data))
    return "WM_COPYDATA"


# ------------------------------------------------------------------ macOS
def app_bundle(exe=None):
    """Chemin de OrcaSlicer.app d'apres le programme qui fait tourner le plugin, sinon le nom de l'appli."""
    p = os.path.abspath(exe or sys.executable or "")
    while p and p != os.path.dirname(p):
        if p.endswith(".app"):
            return p
        p = os.path.dirname(p)
    return "OrcaSlicer"


def _send_mac(path):
    r = _run(["open", "-a", app_bundle(), os.path.abspath(path)])
    if r.returncode != 0:
        raise RuntimeError((r.stderr or "open a refuse").strip()[:200])
    return "open -a"


SENDERS = {"linux": _send_linux, "windows": _send_windows, "mac": _send_mac}


def _worker(path, system):
    try:
        how = SENDERS[system](path)
        _last.update(ok=True, how=how, error="")
    except Exception as e:
        _last.update(ok=False, how="", error=("%s: %s" % (type(e).__name__, e))[:300])


def send_to_orca(path, system=None, wait=False):
    """Remet le fichier a l'Orca ouverte, dans un fil a part (Orca reste libre de le recevoir)."""
    _last.update(ok=None, how="", error="")
    system = system or platform_name()
    t = threading.Thread(target=_worker, args=(path, system), daemon=True)
    t.start()
    if wait:
        t.join(TIMEOUT * 3)
    return t


def last_result():
    return dict(_last)


# ------------------------------------------------------------------ repli : ouvrir le dossier
def folder_command(path, system=None):
    system = system or platform_name()
    path = os.path.abspath(path)
    if system == "windows":
        return ["explorer", "/select," + path]
    if system == "mac":
        return ["open", "-R", path]
    return ["xdg-open", os.path.dirname(path)]


def open_folder(path, system=None):
    """Ouvre le dossier du fichier dans l'explorateur de fichiers. Renvoie True si la commande est partie."""
    try:
        subprocess.Popen(folder_command(path, system), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, close_fds=True)
        return True
    except Exception:
        return False


# ------------------------------------------------------------------ la piece est-elle arrivee ?
def object_count():
    """Nombre de pieces sur le plateau d'Orca (orca.host, lecture seule), ou None si Orca ne le dit pas."""
    try:
        import orca             # noqa: F401  (n'existe que dans Orca)
        return len(list(orca.host.model().objects()))
    except Exception:
        return None
