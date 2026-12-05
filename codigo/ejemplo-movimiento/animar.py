# Prueba de movimiento: «Adentro tiene un hilito de tungsteno…» (9.9 s). El foquito se arma con peso y la cámara nunca frena en los cortes.
#   blender -b --factory-startup --python animar.py -- borrador 1 0      ·  SOLO="1,20,45" → solo esos cuadros en revisar/
import bpy, math, os, sys, random
A = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [A, __import__('os').path.expanduser('~/Documents/VideoHub/films/_biblioteca')]; sys.path.append(os.path.join(A, '..', 'ejemplo-video'))
from comun_escena import *
from comun_render import argumentos, configurar_render, guardar_y_renderizar, render_cuadros
MODO, F0, F1 = argumentos()
sc = nueva_escena(); SET = mesa_y_cuarto()
from ayudas import *
from formas import *
from animacion import *
from movimiento import *
import piezas as PP
D2R = math.radians; FIN = DUR + 1; COL = coleccion('piezas')

# ---------------------------------------------------------------- tiempos (la voz, desde el segundo 14.22)
T_BASE, T_FIL, T_VID, T_AIRE, T_COR, T_BRILLA, T_VOLT, T_ROMPE, T_ESE, T_NOMBRE = 0.20, 1.50, 2.46, 2.66, 3.16, 5.22, 5.64, 7.62, 8.30, 9.02
Z0 = 0.017; P = Vector((0, 0, Z0))                       # el fondo de la base del foco
def H(z, x=0.0, y=0.0): return (x * MM, y * MM, Z0 + z * MM)

# ================================================================ PIEZAS
d = PP.foco('foco', COL, 'normal'); raiz = d['raiz']; raiz.location = (0, 0, 0)
ob = {o.name.replace('foco_', ''): o for o in todos(raiz) if o.name.startswith('foco_')}
soc = PP.socket('socket', COL)
piv = vacio('pivote', (0, 0, 0.001), COL)                 # todo se mece desde donde toca la mesa
alza = vacio('alza', (0, 0, Z0 - 0.001), COL); alza.parent = piv
raiz.parent = alza; soc.parent = alza
cab = PP.cable_par('cable', [(-260, 60, 1), (-120, 16, 1), (-30, 0, 1), (0, 0, 1.4), (30, 0, 1), (120, -10, 1), (260, 40, 1)], COL)
# otros foquitos de la misma serie, atrás (dan profundidad cuando la cámara gira)
def clon(o, n):
    c = o.copy(); c.name = n + '_' + o.name; COL.objects.link(c)
    for h in o.children: hh = clon(h, n); hh.parent = c; hh.matrix_parent_inverse = h.matrix_parent_inverse.copy()
    return c
for k, (x, y, g) in enumerate(((-150, 24, 5), (140, -2, -6), (70, 110, 4), (-40, 125, -5), (170, 130, 7))):
    e = vacio(f'otro{k}', (x * MM, y * MM, Z0), COL); e.rotation_euler = (D2R(g), D2R(-g), D2R(40 * k))
    for o in (raiz, soc): c = clon(o, f'otro{k}'); c.parent = e
    for o in todos(e):
        if 'roto' in o.name: o.hide_render = True
        if 'luz' in o.keys(): o['luz'] = 0.0
PP.cable_par('cable2', [(-260, 150, 1), (-40, 125, 1), (70, 110, 1), (170, 130, 1), (300, 120, 1)], COL)

# ---------------------------------------------------------------- 1) la base cae y se mete al socket; todo se mece con cada choque
M_ = [ob['base'], ob['perla'], ob['alambre_0'], ob['alambre_1'], ob['derivador_capa'], ob['derivador_pelon']]
mont = vacio('montura', (0, 0, 0), COL); mont.parent = raiz
for o in M_: o.parent = mont
hornea(mont, 'location', 2, lambda t: caida(t, T_BASE, 34 * MM, 0.30, 0.035))
hornea(mont, 'rotation_euler', 2, lambda t: D2R(-70) * (1 - suave01((t + 0.1) / 0.3)))
hornea(piv, 'rotation_euler', 1, lambda t: D2R(2.6) * amortigua(t, T_BASE, 4.2, 0.15) + D2R(0.5) * amortigua(t, T_FIL, 4.5, 0.12) - D2R(2.0) * amortigua(t, T_VID, 4.2, 0.15))
hornea(piv, 'rotation_euler', 0, lambda t: D2R(1.2) * amortigua(t, T_BASE, 3.6, 0.16) + D2R(1.3) * amortigua(t, T_VID, 3.8, 0.15))

# ---------------------------------------------------------------- 2) el filamento llega girando, se detiene un instante y encaja en los alambres
fil = ob['filamento']; pf = vacio('fil_eje', (0, 0, 17 * MM), COL); pf.parent = raiz
fil.parent = pf; fil.location = (0, 0, -17 * MM)
T_F0 = 0.62
def vuelo(t):                                             # 1 lejos → 0 encima de los alambres
    x = suave01((t - T_F0) / (1.24 - T_F0)); return (1 - x) ** 1.3
def encaje(t):                                            # flota 2 mm arriba, toma impulso (sube un poco) y baja de golpe
    if t < 1.24: return 2.0
    if t < 1.40: return 2.0 + 0.5 * math.sin(math.pi / 2 * (t - 1.24) / 0.16)
    if t < T_FIL: return 2.5 * (1 - ((t - 1.40) / (T_FIL - 1.40)) ** 2)
    return 0.16 * abs(amortigua(t, T_FIL, 4.0, 0.07))
hornea(pf, 'location', 0, lambda t: (7.5 * vuelo(t) * math.cos(3.2 * vuelo(t))) * MM)
hornea(pf, 'location', 1, lambda t: (-6.0 * vuelo(t) * math.sin(2.0 + 2.2 * vuelo(t))) * MM)
hornea(pf, 'location', 2, lambda t: (17 + encaje(t) + 4.5 * vuelo(t)) * MM)
hornea(pf, 'rotation_euler', 2, lambda t: D2R(400) * vuelo(t) + D2R(14) * amortigua(t, 1.16, 3.5, 0.10))
hornea(pf, 'rotation_euler', 1, lambda t: D2R(80) * vuelo(t) + D2R(5) * amortigua(t, T_FIL, 5, 0.08))

# ---------------------------------------------------------------- 3) el vidrio cae encima con peso y el aire sale por la punta
vid = ob['vidrio']
hornea(vid, 'location', 2, lambda t: caida(t, T_VID, 46 * MM, 0.42, 0.030))
hornea(vid, 'rotation_euler', 2, lambda t: D2R(120) * (1 - suave01((t - T_VID + 0.42) / 0.42)))
visible_ranges(vid, [(T_VID - 0.42, FIN)])
M_AIRE = mat_luz('aire', (0.45, 0.72, 1.0), 1.8); rr = random.Random(4)
for i in range(34):
    o = esfera(f'aire_{i}', 0.15, (0, 0, 0), COL, M_AIRE, seg=8); o.parent = raiz; o.visible_shadow = False
    a, r, z = rr.uniform(0, 6.28), 2.1 * math.sqrt(rr.random()), rr.uniform(11.5, 21.0); ts = T_AIRE + 0.40 * (21 - z) / 10 + rr.uniform(0, 0.06); du = 0.20
    def pos(t, a=a, r=r, z=z, ts=ts, du=du):
        x = max(0.0, (t - ts) / du); e = min(1.0, x) ** 2
        zz = z + (24.3 - z) * e + (max(0, x - 1) * 9); rad = r * (1 - min(1, x) ** 1.4) * min(1.0, max(0.0, (24.2 - zz) / 2.6))
        an = a + 0.6 * t + 4 * e; return (rad * math.cos(an) * MM, rad * math.sin(an) * MM, (zz + 0.12 * math.sin(5 * t + a)) * MM)
    for k in range(3): hornea(o, 'location', k, lambda t, k=k, pos=pos: pos(t)[k], T_VID, 3.6)
    visible_ranges(o, [(T_VID + 0.02, ts + du + 0.30)])

# ---------------------------------------------------------------- 4) la corriente sube, el filamento se prende, se dobla y se rompe
M_COR = mat_luz('puntos_corriente_foco', AMARILLO, 7.0)
SUBE = [(-0.8, -0.35, 8.8), (-0.8, -0.35, 16.9)]; CRUZA = [(-0.75 + 1.5 * k / 12, -0.35, 17.0 + 0.16 * math.sin(k * 2.4)) for k in range(13)]
RUTA = SUBE + CRUZA + [(0.8, -0.35, 16.9), (0.8, -0.35, 8.8)]
C1 = flujo('corriente', RUTA, [(T_COR + 0.02, T_VOLT)], 12, 0.2, M_COR, 1.9, COL, padre=raiz, disperso=0.0)
C2 = flujo('corriente_rapida', RUTA, [(T_VOLT, T_ROMPE)], 18, 0.2, M_COR, 0.95, COL, padre=raiz, disperso=0.0)
for o in C1 + C2: visible_ranges(o, [(T_COR, T_ROMPE)])              # se rompe el camino: la corriente se corta en ese cuadro
def luz(t):
    if t < 4.15: return 0.0
    if t < T_BRILLA - 0.12: return 0.10 * suave01((t - 4.15) / 0.9)                          # rojo: «calienta»
    if t < T_VOLT: return 0.10 + 0.90 * resorte(t, T_BRILLA - 0.12, 0.30, 0.35)              # «brilla»: se pasa y se asienta
    if t < T_ROMPE: return 1.0 + 9.0 * ((t - T_VOLT) / (T_ROMPE - T_VOLT)) ** 2.2
    if t < T_ROMPE + 0.07: return 24.0
    return 0.0
def hornea_prop(o, fn):
    ant = None
    for f in range(1, fr(DUR) + 1):
        v = round(fn((f - 1) / FPS), 4)
        if v != ant:
            if ant is not None: o['luz'] = ant; o.keyframe_insert('["luz"]', frame=f - 1)
            o['luz'] = v; o.keyframe_insert('["luz"]', frame=f); ant = v
    for fc in fcurves_of(o):
        if 'luz' in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
hornea_prop(fil, luz); hornea_prop(vid, lambda t: min(1.7, luz(t)) if t < T_ROMPE else min(4.0, luz(t)))
# se ablanda: se cuelga de en medio antes de romperse
fil.shape_key_add(name='Basis'); sk = fil.shape_key_add(name='cuelga')
for v in sk.data: x = v.co.x / (0.75 * MM); v.co.z -= 0.55 * MM * max(0.0, 1 - x * x)
for f in range(1, fr(T_ROMPE) + 2):
    t = (f - 1) / FPS; sk.value = suave01((t - 6.5) / (T_ROMPE - 6.5)) ** 2; sk.keyframe_insert('value', frame=f)
hornea(fil, 'location', 1, lambda t: 0.10 * MM * suave01((t - T_VOLT) / 1.8) * math.sin(2 * math.pi * 4.5 * t) if T_VOLT < t < T_ROMPE else 0.0)
visible_ranges(fil, [(T_F0, T_ROMPE + 0.07)])
# las dos mitades caen y se columpian
for k, s in enumerate((-1, 1)):
    ob[f'filamento_roto_{k}'].hide_render = True
    eje = vacio(f'mitad_{k}', (s * 0.75 * MM, 0, 17 * MM), COL); eje.parent = raiz
    pts = [(-s * 0.02, 0, 0)] + [(0.12 * math.cos(j * 1.25) - s * 0.02, 0.12 * math.sin(j * 1.25), -0.12 - 0.034 * j) for j in range(21 if s < 0 else 15)]
    m_ = tubo(f'mitad_{k}_m', pts, 0.045, COL, fil.data.materials[0], lados=6); m_.parent = eje
    hornea(eje, 'rotation_euler', 1, lambda t, s=s: (D2R(s * 84) * math.exp(-max(0, t - T_ROMPE) / 0.30) * math.cos(2 * math.pi * 2.6 * max(0, t - T_ROMPE))) + D2R(s * 9))
    m_['luz'] = 0.0; hornea_prop(m_, lambda t: 0.0 if t < T_ROMPE else 0.9 * math.exp(-(t - T_ROMPE) / 0.45))
    visible_ranges(m_, [(T_ROMPE + 0.07, FIN)])
# gotitas de tungsteno: caen y rebotan en la perla de vidrio
for k in range(5):
    g = esfera(f'gota_{k}', rr.uniform(0.06, 0.11), (0, 0, 0), COL, fil.data.materials[0], seg=10); g.parent = raiz
    vx, vy, t0 = rr.uniform(-2.4, 2.4), rr.uniform(-2.0, 1.0), T_ROMPE + 0.03
    def alt(t, vz=rr.uniform(3, 9)):
        x = t - t0; z = 16.8 + vz * x - 95 * x * x
        if z > 11.3: return z
        x2 = x - (vz + math.sqrt(vz * vz + 4 * 95 * 5.5)) / 190; return max(11.3, 11.3 + 9 * x2 - 95 * x2 * x2)
    hornea(g, 'location', 0, lambda t: vx * min(t - t0, 0.5) * MM, t0, FIN - 1); hornea(g, 'location', 1, lambda t: vy * min(t - t0, 0.5) * MM, t0, FIN - 1)
    hornea(g, 'location', 2, lambda t: alt(t) * MM, t0, FIN - 1)
    g['luz'] = 0.0; hornea_prop(g, lambda t: 0.0 if t < t0 else 1.6 * math.exp(-(t - t0) / 0.35)); visible_ranges(g, [(t0, FIN)])
chispero('chispa', raiz, (0, 0, 17), [(T_ROMPE, T_ROMPE + 0.28, 0.9)], COL, n=5, radio=0.9, tam=0.2, dir_=(0, 0, 1))
# la luz del foco alumbra la mesa
def sin_bola(o): o.visible_camera = o.visible_transmission = o.visible_glossy = False   # que no se vea la bolita de luz por el vidrio
bpy.ops.object.light_add(type='POINT', location=H(17)); L = bpy.context.object; link(L, COL); L.data.color = (1.0, 0.72, 0.42); L.data.shadow_soft_size = 0.004; sin_bola(L); sin_bola(bpy.data.objects['chispa_luz'])
for f in range(1, fr(DUR) + 1): L.data.energy = 0.035 * min(8.0, luz((f - 1) / FPS)); L.data.keyframe_insert('energy', frame=f)

# ================================================================ CÁMARAS: siempre giran hacia el mismo lado y llegan al corte en movimiento
S = [
    plano_vivo([(0.0, H(13), 0.066, -128, 24), (0.22, H(6), 0.050, -118, 18), (0.80, H(12), 0.036, -106, 11)], golpes=[(T_BASE, 0.030)]),
    plano_vivo([(0.80, H(18.5, 1.5), 0.026, -118, 14), (1.30, H(17.6), 0.015, -104, 8), (2.06, H(16.6), 0.0085, -90, 4)], golpes=[(T_FIL, 0.025)]),
    plano_vivo([(2.06, H(26), 0.042, -116, 2), (2.46, H(14), 0.032, -108, 8), (2.75, H(16), 0.026, -102, 8), (3.16, H(19), 0.022, -92, 6)], golpes=[(T_VID, 0.030)]),
    plano_vivo([(3.16, H(8.5), 0.017, -116, 12), (3.80, H(12.6), 0.0125, -106, 7), (4.35, H(16.6), 0.0100, -98, 3), (5.10, H(17), 0.0125, -90, 4), (5.64, H(17), 0.0165, -80, 6)]),
    plano_vivo([(5.64, H(17), 0.0150, -112, 10), (6.70, H(16.9), 0.0110, -100, 6), (7.60, H(16.7), 0.0068, -90, 3), (7.80, H(16.2), 0.0088, -87, 3), (8.30, H(15.4), 0.0110, -80, 4)], golpes=[(T_ROMPE, 0.035)]),
    plano_vivo([(8.30, H(16.5), 0.0100, -108, 4), (8.75, H(15.8), 0.0200, -99, 7), (9.90, H(15.0), 0.0250, -84, 9)]),
]
planos(S)
exportar_etiquetas([('VIDRIO SIN AIRE', T_AIRE - 0.14, 3.14, 'vid'), ('FILAMENTO', T_NOMBRE, 9.9, 'fil')],
                   {'vid': ancla('vid', raiz, (2.4, 0, 18.5)), 'fil': ancla('fil', raiz, (-0.75, 0, 16.6))})
configurar_render(MODO, vidrio=True, pct_borrador=int(os.environ.get('PCT', 50)))
sc.cycles.samples = 16; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5      # el barrido es parte del movimiento: también en el borrador
if os.environ.get('SOLO'):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'animacion.blend'))
    render_cuadros([int(x) for x in os.environ['SOLO'].split(',')], os.path.join(HERE, os.environ.get('REV', 'revisar')))
else: guardar_y_renderizar('animacion.blend', F0, F1)
