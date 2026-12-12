"""Prediction du retrait par couche et geometrie a imprimer (sections 2.2, 2.5 et 2.6 du document).

Pour chaque couche l et chaque objet :

  refroidissement   tau_l   = rho * cp * h_l / h_conv(fan_l)
                    t_req_l = tau_l * ln((T0 - T_env) / (T_lock - T_env))
                    HAI_l   = t_req_l / t_l           (> 1 : la couche suivante arrive sur du chaud)
  retrait libre     eps*_l  = alpha * [(T_lock - T_piece) + gamma * max(0, HAI_l - 1) * (T_lock - T_env)]
  maintien          beta_l  = exp(- somme_{i<=l} h_i / (c_L * W_i))   (W_i : plus petite largeur de la section)
  retrait reel      e_l     = k_r * eps*_l * (1 - beta_l) - eps_orca
  a imprimer        s_l     = 1 / (1 - e_l) - 1  (agrandissement autour du centre de la section :
                    centre du contour exterieur de l'objet sur cette couche)

T_piece est la temperature de la piece ou elle refroidit a la fin (l'atelier), T_env la temperature
autour de la piece pendant l'impression (atelier si ouverte, caisson si fermee). eps_orca est le retrait
deja compense par Orca (filament_shrink). Le maintien par le plateau s'attenue avec la hauteur sur une
distance de l'ordre de la largeur de la section (principe de Saint-Venant) : pour une bande,
le mode le plus lent decroit en exp(-4,2 z / W), d'ou c_L = 1 / 4,2 par defaut.
"""
import math

DEFAULTS = dict(
    k_r=1.0,          # facteur d'amplitude (appris des mesures)
    gamma=0.5,        # supplement de retrait quand les couches s'empilent a chaud (HAI > 1)
    c_l=0.24,         # longueur de maintien / plus petite largeur (Saint-Venant : 1/4,2)
    h_nat=10.0,       # W/m2.K, convection naturelle
    h_fan=80.0,       # W/m2.K, ventilateur a 100 %
    smooth_mm=0.02,   # ecart maximal de correction entre deux couches
    min_mm=0.01,      # correction ignoree en dessous
)


class LayerPlan:
    __slots__ = ("index", "z", "time", "fan", "t_req", "hai", "eps_free", "objects")

    def __init__(self, index, z):
        self.index, self.z = index, z
        self.time = self.fan = self.t_req = self.hai = self.eps_free = 0.0
        self.objects = {}     # nom -> dict(beta, e, s, mm, rmax, width)


def cooling_time(inp, h_mm, fan, p):
    """Temps pour qu'une couche de h_mm repasse sous T_lock (s) ; inf si l'air est plus chaud que T_lock."""
    if inp.t_lock <= inp.t_env + 0.5:
        return float("inf")
    h_conv = p["h_nat"] + (p["h_fan"] - p["h_nat"]) * max(0.0, min(1.0, fan))
    tau = inp.rho * inp.cp * (h_mm / 1000.0) / h_conv
    t0 = max(inp.t_nozzle, inp.t_lock + 1.0)
    return tau * math.log((t0 - inp.t_env) / (inp.t_lock - inp.t_env))


def predict(inp, ana, params=None):
    """Plan par couche : liste de LayerPlan. inp : Inputs ; ana : Analysis."""
    p = dict(DEFAULTS)
    if params:
        p.update({k: v for k, v in params.items() if v is not None})
    plans = []
    beta_sum = {}
    for info in ana.layers:
        lp = LayerPlan(info.index, info.z)
        lp.time, lp.fan = info.time, info.fan
        h = info.height or inp.layer_height
        lp.t_req = cooling_time(inp, h, info.fan, p)
        lp.hai = lp.t_req / info.time if info.time > 0 else 0.0
        if math.isinf(lp.t_req):
            hot = 0.0     # caisson plus chaud que T_lock : toute la piece se fige ensemble a la fin
        else:
            hot = p["gamma"] * max(0.0, min(lp.hai, 5.0) - 1.0) * (inp.t_lock - inp.t_env)
        lp.eps_free = max(0.0, inp.alpha * ((inp.t_lock - inp.t_room) + hot))
        for name, ol in info.objects.items():
            w = max(ol.width, 1.0)
            beta_sum[name] = beta_sum.get(name, 0.0) + h / (p["c_l"] * w)
            beta = math.exp(-beta_sum[name])
            e = p["k_r"] * lp.eps_free * (1.0 - beta) - inp.eps_orca
            e = max(-0.05, min(0.05, e))
            s = 1.0 / (1.0 - e) - 1.0
            lp.objects[name] = dict(beta=beta, e=e, s=s, rmax=ol.rmax, width=ol.width, arc=ol.has_arc, center=ol.center)
        plans.append(lp)
    _smooth(plans, p)
    return plans


def _smooth(plans, p):
    """Pas plus de smooth_mm d'ecart entre deux couches (au point le plus eloigne du centre),
    corrections sous min_mm ignorees."""
    names = {n for lp in plans for n in lp.objects}
    for name in names:
        seq = [lp.objects[name] for lp in plans if name in lp.objects]
        if not seq:
            continue
        r = max(o["rmax"] for o in seq) or 1.0
        ds = p["smooth_mm"] / r
        # on ne fait que rapprocher de zero : la correction n'est jamais exageree par le lissage
        for order in (seq, seq[::-1]):
            for a, b in zip(order, order[1:]):
                if b["s"] > 0:
                    b["s"] = min(b["s"], max(a["s"], 0.0) + ds)
                elif b["s"] < 0:
                    b["s"] = max(b["s"], min(a["s"], 0.0) - ds)
        for o in seq:
            o["mm"] = o["s"] * o["rmax"]
            if abs(o["mm"]) < p["min_mm"]:
                o["s"], o["mm"] = 0.0, 0.0
