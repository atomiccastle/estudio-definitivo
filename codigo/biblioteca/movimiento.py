# BIBLIOTECA DEL CANAL · movimiento: cámaras que no frenan en los cortes y piezas con peso (aprobado el 4-dic-2026 con la
# prueba de «La serie navideña», codigo/ejemplo-movimiento). Las reglas de cuándo usar cada cosa están en LEEME.md, «Movimiento».
#   from movimiento import *      (después de nueva_escena() y animacion)
# Todo se hornea cuadro por cuadro con funciones de t (segundos): nada depende de las curvas automáticas de Blender,
# que frenan la cámara al principio y al final de cada plano.
import math, bisect, json, os, bpy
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


def hornea_prop(obj, prop, fn, t0=0.0, t1=None):
    """Igual que hornea(), para una propiedad propia del objeto (obj['luz'], que lee su material)."""
    ant = None
    for f in range(fr(t0), fr(DUR if t1 is None else t1) + 1):
        v = round(float(fn((f - 1) / FPS)), 4)
        if v == ant: continue
        if ant is not None: obj[prop] = ant; obj.keyframe_insert(f'["{prop}"]', frame=f - 1)
        obj[prop] = v; obj.keyframe_insert(f'["{prop}"]', frame=f); ant = v
    for fc in fcurves_of(obj):
        if fc.data_path == f'["{prop}"]':
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


def cae(obj, t_choque, alto=0.10, dur=0.28, rebote=0.04, gira=0.0):
    """La pieza cae a su lugar (donde ya está) y choca justo en t_choque, con su rebotito. Antes de caer no se ve.
    alto en metros; gira = grados que da en el aire. La posición se toma de donde la pieza esté al llamar."""
    z, a = obj.location.z, obj.rotation_euler.z
    hornea(obj, 'location', 2, lambda t: z + caida(t, t_choque, alto, dur, rebote))
    if gira: hornea(obj, 'rotation_euler', 2, lambda t: a + math.radians(gira) * (1 - suave01((t - t_choque + dur) / dur)))
    visible_ranges(obj, [(t_choque - dur, DUR + 1)])


def se_mece(obj, golpes, hz=4.2, tau=0.15):
    """Lo que recibe el golpe se mece y se calma. golpes = [(t, grados)]; obj = un vacío en el punto donde toca la mesa."""
    a = tuple(obj.rotation_euler)
    hornea(obj, 'rotation_euler', 1, lambda t: a[1] + sum(math.radians(g) * amortigua(t, t0, hz, tau) for t0, g in golpes))
    hornea(obj, 'rotation_euler', 0, lambda t: a[0] + sum(math.radians(g * 0.5) * amortigua(t, t0, hz * 0.87, tau) for t0, g in golpes))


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


# ================================================================ LA CÁMARA DE STUPY DOO (5-dic-2026, medido en 3 de sus Shorts)
# Una sola toma: la cámara VIAJA rápido (0.7 a 1.3 s) a la pieza que nombra la voz, llega cuando se dice y se QUEDA casi quieta
# mientras la pieza hace lo suyo (1 a 2.5 s). Lo que se mueve en la pausa es la pieza. Ver «Cámara que sigue la voz» en LEEME.md.
ENCUADRE = {'detalle': 1.5, 'cerca': 2.0, 'medio': 3.2, 'abierto': 5.5}   # ancho del cuadro = tamaño de la pieza × esto


def _mallas(o):
    return [x for x in ([o] + list(o.children_recursive)) if x.type == 'MESH']


def _caja(objetivo):
    """Centro y tamaño (m) de lo que se mira: una pieza (con sus hijas), una lista de piezas o un punto (x, y, z)."""
    if isinstance(objetivo, (tuple, list, Vector)) and len(objetivo) == 3 and all(isinstance(v, (int, float)) for v in objetivo):
        return Vector(objetivo), None
    objs = objetivo if isinstance(objetivo, (list, tuple)) else [objetivo]
    bpy.context.view_layer.update()
    pts = [x.matrix_world @ Vector(c) for o in objs for x in _mallas(o) for c in x.bound_box]
    if not pts: return Vector(objs[0].matrix_world.translation), None
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return (lo + hi) / 2, max(hi - lo)


def _suave5(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (6 * x - 15) + 10)


def recorrido(paradas, viaje=0.8, fin=None, lente=50, f=11.0, golpes=(), acerca=0.04):
    """Un plano para planos() con la cámara que viaja y se detiene. paradas = [(t, objetivo, encuadre, az, el), …]
      t: el segundo en que la voz nombra lo que se ve (V.cuando('esa es la guia')). La cámara llega 0.15 s después.
      objetivo: la pieza (con sus hijas), una lista de piezas o un punto (x, y, z) en metros.
      encuadre: 'detalle' | 'cerca' | 'medio' | 'abierto' (según el tamaño de la pieza) o el ancho en metros (obligatorio con un punto).
      az, el: desde dónde se ve (az −90 = de frente). Entre paradas lejanas la cámara se abre un poco al viajar, para ubicar.
    Mientras espera se acerca `acerca` (4 %) muy despacio: casi quieta, pero no congelada. golpes = [(t, fuerza)] como en plano_vivo."""
    P = []
    for t, obj, enc, az, el in paradas:
        c, tam = _caja(obj)
        if isinstance(enc, str):
            if tam is None: raise SystemExit(f'recorrido: con un punto, el encuadre va en metros (segundo {t})')
            w = tam * ENCUADRE[enc]
        else: w = float(enc)
        P.append((t + 0.15, c, w, az, el))
    P.sort(key=lambda p: p[0]); t_fin = DUR if fin is None else fin
    tramos = []                                   # (sale, llega) de cada viaje: la cámara nunca sale antes de llegar a la anterior
    for i in range(1, len(P)):
        llega = P[i][0]; sale = max(P[i - 1][0] + 0.25, llega - viaje); tramos.append((sale, llega))
    def estado(t):
        k = 0
        for i, (sale, llega) in enumerate(tramos):
            if t >= sale: k = i + 1
        if k == 0 or t >= tramos[k - 1][1]:      # esperando en la parada k
            _, c, w, az, el = P[k]; fin_k = tramos[k][0] if k < len(tramos) else t_fin
            x = max(0.0, min(1.0, (t - P[k][0]) / max(0.3, fin_k - P[k][0])))
            return c, w * (1 - acerca * x), az, el
        sale, llega = tramos[k - 1]; a, b = P[k - 1], P[k]
        x = _suave5((t - sale) / (llega - sale))
        wa, wb = a[2] * (1 - acerca), b[2]
        d = (b[1] - a[1]).length; abre = 1 + min(1.2, d / (wa + wb)) * math.sin(math.pi * x)
        c = a[1].lerp(b[1], x); w = math.exp(math.log(wa) + (math.log(wb) - math.log(wa)) * x) * abre
        return c, w, a[3] + (b[3] - a[3]) * x, a[4] + (b[4] - a[4]) * x
    t0 = max(0.0, P[0][0] - 0.15); keys = []
    for k in range(fr(t0), fr(t_fin) + 2):
        t = (k - 1) / FPS; c, w, az, el = estado(t)
        g = sum(-F * w * amortigua(t, tg, 5.0, 0.11) for tg, F in golpes)
        cc, m = camara((c.x, c.y, c.z + g), w, az, el, lente); keys.append((t, cc, m))
    return (t0, t_fin, keys, lente, f)


def revisar_que_se_vea(paradas, minimo=0.30, ignora=()):
    """Después de planos(): en cada parada, ¿la pieza está dentro del cuadro, se ve grande y nada la tapa? Imprime una tabla
    y devuelve los problemas. minimo = qué parte del ancho (o del alto) debe ocupar como mínimo. ignora = piezas que no cuentan
    como estorbo (un vidrio, por ejemplo). Se corrige todo lo que diga NO SE VE antes de renderizar."""
    from bpy_extras.object_utils import world_to_camera_view as en_cuadro
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); malos = []
    nombres_ign = {x.name for o in ignora for x in ([o] + list(o.children_recursive))}
    print('REVISAR QUE SE VEA (segundo · pieza · ocupa · problema)')
    for t, obj, enc, az, el in paradas:
        if not hasattr(obj, 'name') and not isinstance(obj, (list, tuple)): continue
        if isinstance(obj, (list, tuple)) and not all(hasattr(o, 'name') for o in obj): continue
        objs = obj if isinstance(obj, (list, tuple)) else [obj]
        f = fr(t + 0.45); sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = camara_en(f)
        familia = {x.name for o in objs for x in ([o] + list(o.children_recursive))}
        pts = [x.matrix_world @ Vector(c) for o in objs for x in _mallas(o) for c in x.bound_box]
        if not pts: continue
        v = [en_cuadro(sc, cam, p) for p in pts]
        x0, x1 = min(p.x for p in v), max(p.x for p in v); y0, y1 = min(p.y for p in v), max(p.y for p in v)
        ocupa = max(min(x1, 1) - max(x0, 0), min(y1, 1) - max(y0, 0)); prob = []
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if not (0.12 < cx < 0.88 and 0.12 < cy < 0.88): prob.append('fuera del centro')
        if x0 < -0.08 or x1 > 1.08 or y0 < -0.08 or y1 > 1.08: prob.append('cortada')
        if ocupa < minimo: prob.append(f'chica ({ocupa:.0%} del cuadro)')
        # ¿la tapa algo? rayos de la cámara a 9 puntos de la pieza
        o_cam = cam.matrix_world.translation; c = sum(pts, Vector()) / len(pts); tapan = {}
        for p in [c] + [c.lerp(q, 0.5) for q in pts[:8]]:
            dirv = p - o_cam; hit, loc, _, _, ob, _ = sc.ray_cast(dg, o_cam, dirv.normalized(), distance=dirv.length * 0.98)
            if hit and ob and ob.original.name not in familia and ob.original.name not in nombres_ign:
                tapan[ob.original.name] = tapan.get(ob.original.name, 0) + 1
        if sum(tapan.values()) >= 5: prob.append('la tapa ' + max(tapan, key=tapan.get))
        nombre = objs[0].name + (f' +{len(objs) - 1}' if len(objs) > 1 else '')
        print(f'  {t:7.2f}  {nombre:28s} {ocupa:5.0%}  ' + ('NO SE VE: ' + ', '.join(prob) if prob else 'bien'))
        if prob: malos.append((t, nombre, prob))
    sc.frame_set(1)
    print('REVISAR QUE SE VEA:', 'todo bien' if not malos else f'{len(malos)} paradas por corregir')
    return malos


def _tiempos_en_voz(txt, desde):
    """El segundo en que la voz dice cada palabra de txt (buscando desde `desde` − 0.5 s), o None si no la dice así."""
    import unicodedata
    n = lambda w: ''.join(ch for ch in unicodedata.normalize('NFD', w.lower()) if ch.isalnum())
    try: W = json.load(open(os.path.join(HERE, 'words.json'), encoding='utf-8'))
    except Exception: return None
    q = [n(w) for w in txt.split()]; v = [n(w[2]) for w in W]
    for i in range(len(W) - len(q) + 1):
        if W[i][0] >= desde - 0.5 and v[i:i + len(q)] == q: return [round(W[i + j][0], 3) for j in range(len(q))]
    return None


def exportar_palabras(palabras, anclas=None, archivo='palabras.json'):
    """NO SE USA: el usuario las quitó el 5-dic-2026 («horrible»). Las palabras clave grandes arriba, como Stupy Doo: palabras = [(desde, hasta, 'TEXTO', 'nombre' | 'problema' | 'dato', ancla o None)].
    'nombre' = una pieza («LA GUÍA», negro), 'problema' = lo que falla («NO ABRE», rojo), 'dato' = un número o una idea («2 MM», negro).
    Con ancla (de ancla()), una flechita baja de la palabra a la pieza. componer.py las dibuja (el inglés, de "ingles" en video.json)."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; out = []
    for a, b, txt, tipo, k in palabras:
        e = {'texto': txt, 'desde': round(a, 3), 'hasta': round(b, 3), 'tipo': tipo}
        tt = _tiempos_en_voz(txt, a)
        if tt: e['tiempos'] = tt
        if k:
            e['pos'] = {}
            for f in range(fr(a), fr(b) + 1):
                sc.frame_set(f); p = world_to_camera_view(sc, camara_en(f), anclas[k].matrix_world.translation)
                e['pos'][f] = [round(p.x, 4), round(p.y, 4)]
        out.append(e)
    json.dump(out, open(os.path.join(HERE, archivo), 'w', encoding='utf-8'), ensure_ascii=False)
    sc.frame_set(1); print('PALABRAS', len(out))


def sonidos_del_recorrido(paradas, viaje=0.8, fuush='whoosh/fs-683101-quick-woosh.ogg', llega='click/kenney-interface-tick-001.ogg', vol=(0.16, 0.12)):
    """Un «fuush» cuando la cámara sale hacia la siguiente pieza y un clic suave cuando llega (como Stupy Doo).
    Mismas paradas y mismo viaje que recorrido(). Devuelve renglones para cues.json: [segundo, archivo, volumen, qué es]."""
    P = sorted(t + 0.15 for t, *_ in paradas); out = []
    for i in range(1, len(P)):
        sale = max(P[i - 1] + 0.25, P[i] - viaje)
        out.append([round(sale, 3), fuush, vol[0], f'la cámara viaja a la parada {i + 1}'])
        out.append([round(P[i] - 0.03, 3), llega, vol[1], f'llega a la parada {i + 1}'])
    return out


def escribir_cues(*listas, archivo='cues.json'):
    """Junta listas de efectos (las fijas del video y las de sonidos_del_recorrido) en cues.json, en orden. Luego: node make-audio.js"""
    todos = sorted([[round(c[0], 3)] + list(c[1:]) for l in listas for c in l], key=lambda c: c[0])
    json.dump(todos, open(os.path.join(HERE, archivo), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('CUES', len(todos))
