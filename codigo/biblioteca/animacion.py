# BIBLIOTECA DEL CANAL · ayudas de animación que se repetían en cada animar.py:
# tiempos sacados de la voz, puntos en mm sobre la mesa, cámaras pedidas por el ancho que se quiere ver,
# resaltes, flechas que crecen, la línea de tiempo de un giro y claves cuadro por cuadro sin repetir.
#   from animacion import *        (después de nueva_escena())
import bpy, json, math, os, unicodedata
from mathutils import Vector
from ayudas import *


# ---------------------------------------------------------------- tiempos de la voz (words.json)
def _n(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum())


class Voz:
    """Las palabras de la voz con su segundo. words.json = [[inicio, fin, "palabra"], …] en la carpeta del video.
        V = Voz();  T = V.tiempos(bomba='esa es la bomba', sacar=('sacar por eso', 88.0))   # (frase, buscar desde el segundo)"""
    def __init__(s, archivo='words.json'):
        s.palabras = json.load(open(archivo if os.path.isabs(archivo) else os.path.join(HERE, archivo), encoding='utf-8'))
        s._n = [_n(w[2]) for w in s.palabras]; s.fin = s.palabras[-1][1]

    def cuando(s, frase, desde=0.0):
        """El segundo en que empieza la frase (sin acentos ni signos). Si no está en la voz, se detiene con un aviso."""
        f = [_n(p) for p in frase.split()]
        for i in range(len(s.palabras) - len(f) + 1):
            if s.palabras[i][0] >= desde - 0.01 and s._n[i:i + len(f)] == f: return s.palabras[i][0]
        raise SystemExit('No encuentro en la voz: ' + frase)

    def tiempos(s, **frases):
        return {k: s.cuando(*(v if isinstance(v, tuple) else (v,))) for k, v in frases.items()}


# ---------------------------------------------------------------- puntos
def mm(x, y, z): return Vector((x, y, z)) * MM
def de(o, padre): o.parent = padre; return o


def punto_de(base):
    """E = punto_de(ENG_P)  →  E(x, y, z) da un punto del aparato (mm, medido desde su origen) en metros de la mesa."""
    b = Vector(base)
    return lambda x, y, z: tuple(b + Vector((x, y, z)) * MM)


# ---------------------------------------------------------------- cámaras pedidas por ancho (el cuadro es 9:16)
def camara(m, ancho, az, el, lente):
    """Cámara que mira al punto m (metros) dejando ver `ancho` metros de lado a lado.
    az −90 = de frente (desde −Y); el = qué tan arriba, en grados. Con lente de 50 se ve de ancho 0.27 × la distancia."""
    d = ancho * lente / 13.5
    return (tuple(Vector(m) + d * Vector((math.cos(D2R(el)) * math.cos(D2R(az)), math.cos(D2R(el)) * math.sin(D2R(az)), math.sin(D2R(el))))), tuple(m))


def plano(t0, t1, m0, w0, m1=None, w1=None, az=(-90, -90), el=(8, 8), lente=50, f=11.0):
    """Un plano para planos(SHOTS): de t0 a t1 la cámara va de mirar m0 con ancho w0 a mirar m1 con ancho w1.
    Sin m1 se queda en el mismo punto; sin w1 se acerca un 10 % (ningún plano quieto)."""
    return (t0, t1, camara(m0, w0, az[0], el[0], lente), camara(m1 or m0, w1 or w0 * 0.9, az[1], el[1], lente), lente, f)


def orbita(t0, t1, m0, w0, m1, w1, az, el, lente=50, f=11.0, n=8):
    """Como plano(), pero la cámara le da la vuelta al punto: az, el, ancho y punto cambian juntos y suave (con n claves),
    así un giro grande no se corta por en medio como con dos claves en línea recta. Para planos que no se pueden quedar quietos."""
    keys = []
    for i in range(n + 1):
        u = i / n; e = u * u * (3 - 2 * u)
        m = tuple(Vector(m0).lerp(Vector(m1), e)); w = w0 + (w1 - w0) * e
        c, mm_ = camara(m, w, az[0] + (az[1] - az[0]) * e, el[0] + (el[1] - el[0]) * e, lente)
        keys.append((t0 + (t1 - t0) * u, c, mm_))
    return (t0, t1, keys, lente, f)


def revisar_planos(shots, largo_max=4.0):
    """Se detiene si dos planos no empalman o si uno dura menos de 0.2 s; avisa de los que duran más de largo_max."""
    for a, b in zip(shots, shots[1:]):
        assert abs(a[1] - b[0]) < 1e-6, ('planos que no empalman', a[0], a[1], b[0])
    for i, s_ in enumerate(shots):
        assert s_[1] > s_[0] + 0.2, ('plano muy corto', i, s_[0], s_[1])
        if s_[1] - s_[0] > largo_max: print('PLANO LARGO', i, round(s_[0], 2), round(s_[1] - s_[0], 2))
    lado = {n: bpy.data.objects.get(n) for n in ('pared_lado', 'pared_otro_lado')}      # ¿alguna cámara atraviesa una pared del cuarto? (el cuadro sale gris)
    if all(lado.values()):
        x0, x1 = lado['pared_lado'].location.x + 0.02, lado['pared_otro_lado'].location.x - 0.02
        for i, s_ in enumerate(shots):
            fuera = [round(k[0], 2) for k in s_[2] if not x0 < k[1][0] < x1] if isinstance(s_[2], list) else [s_[j] for j in (0, 1) if not x0 < s_[2 + j][0][0] < x1]
            if fuera: print('CAMARA FUERA DEL CUARTO en el plano', i, 'segundos', fuera[0], 'a', fuera[-1], '(menos ancho, lente más corto o az más de frente)')
    print('PLANOS', len(shots), flush=True)


def piso_hasta_la_camara(mesa, cuanto=2.4):
    """Alarga un cartón de piso (o una mesa propia) hacia la cámara sin mover su origen: así nunca se ve su orilla de enfrente.
    La mesa de mesa_y_cuarto() ya viene alargada."""
    for v in mesa.data.vertices:
        if v.co.y < 0: v.co.y -= cuanto


# ---------------------------------------------------------------- resaltes y flechas
def resaltar(objs, t0, t1, fuerza=0.55, color=AMARILLO):
    """La pieza se ilumina (amarillo del canal) entre t0 y t1; cada una con una copia propia de su material.
    Con AgX, más de 0.6 se quema a blanco en piezas claras."""
    for o in objs:
        for x in todos(o):
            if x.type != 'MESH' or not x.data.materials: continue
            m = x.data.materials[0]
            if not m.get('resaltable'):
                m = m.copy(); m['resaltable'] = 1; x.data.materials[0] = m
            b = m.node_tree.nodes.get('Principled BSDF')
            if not b: continue
            ec = b.inputs['Emission Color']; ec.default_value = (*color, 1)
            ec.keyframe_insert('default_value', frame=max(1, fr(t0) - 1)); ec.keyframe_insert('default_value', frame=fr(t1))
            brillo(m, t0, t1, fuerza)


_M_FLECHA = None
def flecha(name, base, dirv, largo, t0, t1, col, grueso=1.6, padre=None, crece=0.25, m=None):
    """Flecha amarilla que nace en base (mm), apunta a dirv, crece al aparecer y solo se ve de t0 a t1."""
    global _M_FLECHA
    if m is None:
        if _M_FLECHA is None or _M_FLECHA.name not in bpy.data.materials: _M_FLECHA = mat_luz('flecha', AMARILLO, 3.2)
        m = _M_FLECHA
    e = flecha3d(name, base, dirv, largo, col, m, grueso=grueso)
    if padre is not None: e.parent = padre
    ver([e], [(t0, t1)]); escala(e, t0, 0.01); escala(e, t0 + crece, 1.0)
    return e


def esconder(obj, t0, t1):
    """La pieza desaparece (escala casi cero) de t0 a t1 y vuelve de golpe. Claves en CONSTANT: con curvas, la escala
    se va inflando sola entre dos claves y quedan piezas chiquitas a la vista."""
    escala(obj, t0, 0.001, 'CONSTANT'); escala(obj, t1, 1.0, 'CONSTANT')


# ---------------------------------------------------------------- línea de tiempo de un giro (o de cualquier número que avanza)
class Giro:
    """Grados contra segundos, armado por tramos:
        G = Giro(0.0, -25.0); G.quieto(3.0); G.suave(4.2, 180); G.lin(8.0, 300)   # 300 grados por segundo hasta el segundo 8
        G.en(5.0) → los grados en el segundo 5"""
    def __init__(s, t, a): s.t = t; s.a = a; s.k = [(t, a)]
    def lin(s, t1, vel): s.a += vel * (t1 - s.t); s.t = t1; s.k.append((t1, s.a))
    def ir(s, t1, a): s.t = t1; s.a = a; s.k.append((t1, a))
    def quieto(s, t1): s.ir(t1, s.a)
    def suave(s, t1, a, n=10):
        t0, a0 = s.t, s.a
        for i in range(1, n + 1):
            x = i / n; e = x * x * (3 - 2 * x); s.k.append((t0 + (t1 - t0) * x, a0 + (a - a0) * e))
        s.t, s.a = t1, a
    def en(s, t):
        k = s.k
        if t <= k[0][0]: return k[0][1]
        for (t0, a0), (t1, a1) in zip(k, k[1:]):
            if t0 <= t <= t1: return a0 + (a1 - a0) * (t - t0) / max(1e-9, t1 - t0)
        return k[-1][1]


class Claves:
    """Para hornear un mecanismo cuadro por cuadro sin llenar de claves repetidas:
        C = Claves()
        for f in range(1, N + 1): C.pon('piston_z', piston, 'location', 2, z, f)
    Solo deja clave cuando el valor cambia (y una justo antes de que algo quieto se empiece a mover)."""
    def __init__(s): s.ant = {}
    def pon(s, clave, obj, path, idx, v, f, tol=1e-7):
        ant = s.ant
        if clave in ant and abs(ant[clave][0] - v) < tol:
            ant[clave] = (v, f, True); return
        if clave in ant and ant[clave][2]:
            getattr(obj, path)[idx] = ant[clave][0]; obj.keyframe_insert(path, index=idx, frame=f - 1)
        getattr(obj, path)[idx] = v; obj.keyframe_insert(path, index=idx, frame=f); ant[clave] = (v, f, False)
