# HERRAMIENTAS DE MOVIMIENTO (en prueba): cámaras que no frenan en los cortes y piezas con peso.
#   from movimiento import *      (después de nueva_escena() y animacion)
# Todo se hornea cuadro por cuadro con funciones de t (segundos): nada depende de las curvas automáticas de Blender,
# que frenan la cámara al principio y al final de cada plano.
import math, bisect
from mathutils import Vector
from comun_escena import *
from animacion import camara


def suave01(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def amortigua(t, t0, hz=4.5, tau=0.16):
    """Vibración que empieza de golpe en t0 y se apaga sola (−1 a 1)."""
    d = t - t0
    return 0.0 if d < 0 or d > tau * 7 else math.exp(-d / tau) * math.sin(2 * math.pi * hz * d)


def resorte(t, t0, dur=0.35, pasa=0.10):
    """De 0 a 1: llega rápido, se pasa un poco (pasa = cuánto) y se asienta."""
    x = (t - t0) / dur
    if x <= 0: return 0.0
    k = -math.log(max(1e-4, pasa)) / math.pi; w = math.pi * 1.9
    return 1 - math.exp(-k * w * x) * (math.cos(w * x) + k * math.sin(w * x))


def caida(t, t_choque, alto, dur=0.26, rebote=0.05):
    """Altura sobre su lugar de algo que cae con peso: acelera, choca en t_choque, rebota dos veces hacia ARRIBA (nunca atraviesa)."""
    if t < t_choque: x = max(0.0, 1 - (t_choque - t) / dur); return alto * (1 - x * x)
    d = t - t_choque
    for h, T in ((alto * rebote, 0.15), (alto * rebote * 0.25, 0.08)):
        if d < T: x = d / T; return 4 * h * x * (1 - x)
        d -= T
    return 0.0


def hornea(obj, path, idx, fn, t0=0.0, t1=None):
    """obj.path[idx] = fn(t) en cada cuadro (con claves solo donde cambia)."""
    ant = None; puesto = True; f0, f1 = fr(t0), fr(DUR if t1 is None else t1)
    for f in range(f0, f1 + 1):
        v = fn((f - 1) / FPS)
        if ant is not None and abs(v - ant) < 1e-9: puesto = False; continue
        if not puesto: getattr(obj, path)[idx] = ant; obj.keyframe_insert(path, index=idx, frame=f - 1)
        getattr(obj, path)[idx] = v; obj.keyframe_insert(path, index=idx, frame=f); ant = v; puesto = True
    for fc in fcurves_of(obj):
        if fc.data_path == path and fc.array_index == idx:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


def _curva(ts, vs, t):
    """Pasa por todos los puntos sin frenar en las orillas (Hermite con la pendiente del último tramo)."""
    n = len(ts); s = [(vs[i + 1] - vs[i]) / (ts[i + 1] - ts[i]) for i in range(n - 1)]
    m = [s[0]]
    for i in range(1, n - 1):   # media armónica: no se pasa de los puntos
        m.append(0.0 if s[i - 1] * s[i] <= 0 else 2 * s[i - 1] * s[i] / (s[i - 1] + s[i]))
    m.append(s[-1])
    if t <= ts[0]: return vs[0] + m[0] * (t - ts[0])
    if t >= ts[-1]: return vs[-1] + m[-1] * (t - ts[-1])
    i = min(n - 2, bisect.bisect_right(ts, t) - 1); h = ts[i + 1] - ts[i]; x = (t - ts[i]) / h
    return ((1 + 2 * x) * (1 - x) ** 2 * vs[i] + x * (1 - x) ** 2 * h * m[i] + x * x * (3 - 2 * x) * vs[i + 1] + x * x * (x - 1) * h * m[i + 1])


def plano_vivo(paradas, golpes=(), lente=50, f=11.0):
    """Un plano para planos(): paradas = [(t, (x, y, z) que se mira, ancho en m, az, el), …]. La cámara pasa por ellas sin detenerse
    y llega al corte todavía en movimiento. golpes = [(t, fuerza)]: sacudidita de la cámara cuando algo choca (0.02 = 2 % del ancho)."""
    ts = [p[0] for p in paradas]; col = list(zip(*[(*p[1], math.log(p[2]), p[3], p[4]) for p in paradas])); keys = []
    for k in range(fr(ts[0]) - 1, fr(ts[-1]) + 2):     # un cuadro de más en cada orilla, para que el barrido no se corte
        t = (k - 1) / FPS
        x, y, z, w, az, el = (_curva(ts, c, t) for c in col); w = math.exp(w)
        g = sum(-F * w * amortigua(t, tg, 5.0, 0.11) for tg, F in golpes)
        c, m = camara((x, y, z + g), w, az, el, lente); keys.append((t, c, m))
    return (ts[0], ts[-1], keys, lente, f)
