# «¿Qué pasa si se funde una luz de tu serie navideña?»: escena y animación. Piezas en piezas.py; lo demás, de la biblioteca del canal.
# En la mesa: la serie de 100 focos en dos tramos de 50 (A al frente, B atrás; B aparece hasta «un tramo»), acostada en zigzag, con su
# clavija de fusibles conectada a un tomacorriente de pared (atrás a la izquierda). Alrededor: el foquito solo con su clavija negra,
# otro foquito para ver el filamento de cerca, la manguera, una serie corta de LED, la etiqueta del cable y la caja de las luces con la marca.
# 29-nov-2026 (notas del Video Hub): gancho con un arbolito de focos de colores, el cable negro metido al socket, «lo fundes» de cerca,
# manguera con pistola que se dobla, el corto por dentro del cable, la marca en la clavija, el bimetal en grande y cámaras que se mueven.
#   blender -b --factory-startup --python animar.py -- borrador            → solo guarda animacion.blend
#   blender -b --factory-startup --python animar.py -- borrador 1 0        → y renderiza todos los cuadros en frames_borrador/
import bpy, math, os, sys, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, __import__('os').path.expanduser('~/Documents/VideoHub/films/_biblioteca'))
from comun_escena import *
from comun_render import argumentos, configurar_render, guardar_y_renderizar

MODO, F0, F1 = argumentos()
sc = nueva_escena()
SET = mesa_y_cuarto()
from ayudas import *
from formas import *
from animacion import *
import piezas as PP
import ejemplos_taladro as ET
from mathutils import Vector
D2R = math.radians
N_CUADROS = sc.frame_end
FIN = DUR + 1.0

# ---------------------------------------------------------------- tiempos de la voz (words.json)
VOZ = Voz()
T = VOZ.tiempos(
    foquito='tu foquito aguanta', pero0='pero tu tomacorriente', conectas='si lo conectas', fundes='lo fundes', adentro='adentro tiene',
    vidrio='en un vidrio', brilla='tanto que brilla', derrite='se derrite', n_fil='ese es el filamento', fila='entonces pones cincuenta',
    pasa='y la corriente pasa', reparten='se reparten', cada='y a cada uno', n_serie='eso es un circuito', pero_serie='pero en serie',
    rompe1='si un filamento se rompe', corta='el camino se corta', apagan='se te apagan los', manguera='como tu manguera', doblas='la doblas',
    deja='y deja de salir', abajo='entonces abajo del', capa='cubierto con una capa', mientras='mientras el filamento', rompe2='pero cuando el filamento',
    cae_v='le cae todo', capa_der='la capa se derrite', brinca='y la corriente se brinca', n_der='ese es el derivador', ahorasi='ahora si',
    siguen='siguen prendidos', guardar='al guardar tu', cae='se te cae un', hueco='queda el hueco', sinfoco='sin foco no', cortado='el camino queda cortado',
    apaga2='y se te apaga toda', deja_v='y cada foco que', brillan='brillan mas', antes='y se funden antes', demasiados='y si se funden demasiados',
    queman='hasta los derivadores', corto='si algo se pone', dispara='la corriente se dispara', clavija='para eso tu clavija', sipasa='si pasa mas',
    cortan='se funden y cortan', n_fus='ese es el fusible', parpadea='y si tu serie parpadea', adentro2='adentro una tirita', corta2='y corta la corriente',
    enfria='se enfria', vuelve='y vuelve a prender', n_int='ese es el foco intermitente', poreso='por eso cuando', tramo='solo un tramo',
    fila_serie='es una fila en serie', situ='si se te apaga un tramo', desconecta='desconectala', busca='busca el foco', cambialo='y cambialo',
    etiqueta='que dice la etiqueta', nunca='y nunca dejes', led='y si tu serie es de led', muere='cuando un led se muere', sigue='y la corriente sigue',
    asique='asi que eso', son='son filas de', cadauno='cada uno con su', fusible2='un fusible en la', punta2=('y un foco de punta roja', 150.0),
    apaga_prop='que los apaga')
T_UN = VOZ.cuando('un alambrito')                     # el arbolito se ve hasta aquí
T_CORTA_I = T['corta2'] + 0.3; T_PRENDE_I = T['vuelve'] + 0.37      # el foco intermitente abre en «corta» y cierra en «vuelve»
T_VUELVE_D = T['vuelve'] + 0.77                        # hasta aquí se ve el bimetal en grande
COL = coleccion('piezas')

# ================================================================ LUGARES (metros; la mesa en z = 0)
def pos(i):
    """Dónde va el foco i: tramo A = 0..49 (filas 0-4, al frente), tramo B = 50..99 (filas 5-9). Zigzag de 10 por fila."""
    r, j = i // 10, i % 10        # filas de adelante hacia atrás (eje Y), así la serie cabe en el cuadro vertical
    if r % 2: j = 9 - j
    return Vector((-0.27 + 0.06 * r, -0.35 + 0.08 * j, 0.0))
Z_FOCO = 0.017                                         # el fondo del socket toca el cable (z 1 mm)
H = 20; ROJA = 0; CAE = 39; FB = 59; Q = 19                     # el foco de los acercamientos, el intermitente, el que se cae y el del tramo B
MUERTOS1 = [7, 23, 33, 46]; MUERTOS2 = [Q, 12]; MUERTOS3 = [5, 27, 36, 44, 15]
PAR_P = Vector((-0.55, 0.47, 0.0))                     # el tomacorriente (cara de la placa)
CLA_ON = PAR_P + Vector((0, -0.0012, 0.090))           # la clavija de la serie metida en el contacto de abajo
SOLO_A_P = PAR_P + Vector((0.11, -0.13, 0.0)); SOLO_B_P = Vector((0.55, -0.15, 0.0))
HOSE_P = Vector((0.70, 0.20, 0.0)); LED_P = Vector((-0.80, -0.30, 0.0)); CAJA_P = Vector((0.35, -0.48, 0.0))
ETI_P = Vector((-0.40, 0.20, 0.0012))
ARBOL_P = Vector((0.62, 0.32, 0.0))                    # el arbolito del gancho (solo se ve en el gancho)
CUT_P = Vector((0.40, 0.25, 0.0)); S_CUT = 8           # el cable partido (en grande, × 8) para ver el corto por dentro
BIM_P = Vector((0.40, 0.30, 0.0)); S_BIM = 6           # el foco intermitente por dentro (en grande, × 6)
def BIM(x, z): return tuple(BIM_P + Vector((x, 0, z)) * S_BIM * MM)
def HW(z_mm=0.0, i=H): return tuple(pos(i) + Vector((0, 0, Z_FOCO + z_mm * MM)))   # un punto del foco i (mm sobre el fondo de su base)

VIS_A = [(0.0, T['foquito']), (T['fila'], FIN)]      # el tramo A se ve en el gancho y desde que se arma la fila
T_B = T['poreso']                                      # el tramo B aparece aquí

# ================================================================ LOS FOCOS (prototipos + copias que comparten malla)
PROTO = {t: PP.foco('proto_' + t, COL, t) for t in ('normal', 'roja')}
PROTO_S = PP.socket('proto_socket', COL)
for d in PROTO.values(): d['raiz'].location = (0, 0, -5)
PROTO_S.location = (0, 0, -5)

def clonar(o, viejo, nuevo, col):
    c = o.copy(); col.objects.link(c); c.name = o.name.replace(viejo, nuevo)
    for ch in o.children:
        cc = clonar(ch, viejo, nuevo, col); cc.parent = c; cc.matrix_parent_inverse = ch.matrix_parent_inverse.copy()
    return c

def foco_en(nombre, tipo, loc, rot=(0, 0, 0)):
    r = clonar(PROTO[tipo]['raiz'], 'proto_' + tipo, nombre, COL); r.location = loc; r.rotation_euler = rot
    s = clonar(PROTO_S, 'proto_socket', nombre + '_socket', COL); s.parent = r; s.location = (0, 0, 0)
    ob = {o.name[len(nombre) + 1:]: o for o in todos(r) if o.name.startswith(nombre + '_')}
    d = {'raiz': r, 'socket': s, 'fil': ob['filamento'], 'vid': ob['vidrio'], 'capa': ob['derivador_capa'], 'pelon': ob['derivador_pelon'],
         'rotos': [ob['filamento_roto_0'], ob['filamento_roto_1']]}
    if tipo == 'roja': d['tira'] = ob['tira_eje']
    return d

rr = random.Random(7)
F = []
for i in range(100):
    quieto = i in (H, ROJA, CAE, FB, Q)
    rot = (0, 0, 0) if quieto else (D2R(rr.uniform(-7, 7)), D2R(rr.uniform(-7, 7)), D2R(rr.uniform(0, 360)))
    F.append(foco_en(f'foco{i:02d}', 'roja' if i == ROJA else 'normal', tuple(pos(i) + Vector((0, 0, Z_FOCO))), rot))
for d in PROTO.values(): d['raiz'].hide_render = True; [setattr(o, 'hide_render', True) for o in todos(d['raiz'])]
for o in todos(PROTO_S): o.hide_render = True

# ---------------------------------------------------------------- el cable: de la clavija al foco 0, zigzag por el tramo A y sigue por el B
def ruta_tramo(filas, z=1.0):
    pts = []
    for r in filas:
        x = (-0.27 + 0.06 * r) * 1000; ys = (-400, 400) if r % 2 == 0 else (400, -400)
        pts += [(x, ys[0], z), (x, ys[1], z)]
    return pts
P_CLA = [tuple((CLA_ON + Vector((0, -0.026, 0))) * 1000), tuple((CLA_ON + Vector((0, -0.045, -0.05))) * 1000),
         (-520, 380, 2.0), (-470, 150, 1.0), (-430, -200, 1.0), (-360, -420, 1.0), (-290, -440, 1.0)]
RUTA_A = P_CLA + ruta_tramo(range(5))
RUTA_B = [RUTA_A[-1], (0, 430, 1.0)] + ruta_tramo(range(5, 10))
CAB_A = PP.cable_par('cable_A', RUTA_A, COL); CAB_B = PP.cable_par('cable_B', RUTA_B, COL)
ver(CAB_A, VIS_A); ver(CAB_B, [(T_B, FIN)])

# ---------------------------------------------------------------- tomacorriente, clavija de la serie, etiqueta, caja con la marca
par = ET.pared_enchufe('pared', COL); par.location = PAR_P
CL = PP.clavija_serie('clavija', COL); CL['raiz'].location = CLA_ON
eti = PP.etiqueta_serie('etiqueta', COL, '2.5 V'); eti.location = ETI_P; eti.rotation_euler.z = D2R(-12)
caj = PP.caja_luces('caja', COL); caj.location = CAJA_P; caj.rotation_euler.z = D2R(8)
ver([CL['raiz'], eti], VIS_A)

# ================================================================ ESTADO DE LA SERIE (todo se hornea cuadro por cuadro)
def en(t, a, b): return a <= t < b

def inter(A, B):
    """Cruce de dos listas de tramos [(t0, t1)]: lo que se ve en las dos."""
    out = []
    for a0, a1 in A:
        for b0, b1 in B:
            x0, x1 = max(a0, b0), min(a1, b1)
            if x1 > x0 + 1e-6: out.append((x0, x1))
    return out

def A_prendido(t):
    if t < T['foquito']: return True                                         # gancho: prendida
    if t < T['pasa'] + 0.5: return False
    if t < T['corta'] + 0.25: return True                                    # 1.ª vez: se rompe un filamento y se apaga toda
    if t < T['abajo']: return False
    if t < T['rompe2'] + 1.2: return True
    if t < T['brinca'] + 0.3: return False                                   # el filamento roto: apagada hasta que el derivador cierra
    if t < T['apaga2'] + 0.5: return True
    if t < T['deja_v']: return False
    if t < T['queman'] + 1.0: return True
    if t < T['corto']: return False
    if t < T['cortan'] + 0.45: return True                                   # el fusible se funde
    if t < T['parpadea']: return False
    if t < T_CORTA_I: return True                                             # el foco intermitente abre
    if t < T_PRENDE_I: return False
    if en(t, T['n_int'] + 0.1, T['n_int'] + 0.6) or en(t, T['n_int'] + 1.2, T['n_int'] + 1.7): return False   # parpadea dos veces
    if en(t, T['desconecta'] + 0.3, T['nunca'] + 1.3): return False         # desconectada para cambiar el foco
    if t >= T['apaga_prop'] - 0.4:                                           # el cierre: el intermitente la apaga a propósito
        k = (t - (T['apaga_prop'] - 0.4)) % 1.1
        return k > 0.55
    if en(t, T['punta2'] + 0.2, T['punta2'] + 0.75): return False
    return True

def B_prendido(t):
    if t < T_B: return False
    if t < T['tramo'] + 0.6: return True
    if t < T['nunca'] + 1.3: return False                                    # el tramo B, apagado por el alambrito que no cerró
    return A_prendido(t)

def vivo(i, t):
    """¿El filamento del foco i está entero?"""
    if i == H and (en(t, 4.5, T['foquito']) or en(t, T['rompe1'] + 0.6, T['abajo']) or en(t, T['rompe2'] + 1.2, T['corto'])): return False   # 4.5: «se funde» del gancho
    if i in MUERTOS1 and en(t, T['deja_v'] + 0.8, T['corto']): return False
    if i in MUERTOS2 and en(t, T['antes'] + 0.3, T['corto']): return False
    if i in MUERTOS3 and en(t, T['demasiados'] + 0.4, T['corto']): return False
    if i == FB and en(t, T_B, T['nunca'] + 0.3): return False
    return True

def fuera(i, t):
    """¿El foco i no está en su socket? (el que se cae, y el del tramo B mientras se cambia)"""
    if i == CAE and en(t, T['cae'] + 0.2, T['deja_v']): return True
    return False

def brillo_serie(t):
    if en(t, T['brillan'], T['corto']): return 1.0 + 0.35 * min(1.0, (t - T['brillan']) / 0.8)
    return 1.0

def luz_foco(i, t):
    on = A_prendido(t) if i < 50 else B_prendido(t)
    if not on or not vivo(i, t) or fuera(i, t): return 0.0
    if i == H and en(t, 4.3, 4.5): return 2.6                               # el gancho: el filamento brilla de más antes de fundirse
    return brillo_serie(t)

# el derivador del foco H: capa visible hasta que se derrite; luego el alambre pelón brilla un momento
def calor_H(t):
    if en(t, 4.62, T['foquito']): return 1.0                                # el gancho: el derivador se activa
    a = T['capa_der'] + 0.2
    if en(t, T['cae_v'] + 0.3, a): return 0.25 * (t - T['cae_v'] - 0.3) / max(0.1, a - T['cae_v'] - 0.3)
    if en(t, a, a + 1.0): return 1.0
    if en(t, a + 1.0, a + 2.0): return 1.0 - (t - a - 1.0)
    return 0.0
CAPA_H_FUERA = (T['capa_der'] + 0.35, T['corto'])
# el derivador del foco Q se quema (se funden demasiados)
CAPAQ_FUERA = (T['antes'] + 0.3, T['corto']); QUEMAQ = T['queman'] + 0.9

def hornear_prop(obj, prop, fn, interp_salto=True):
    """Clave en obj[prop] solo cuando el valor cambia; antes de un salto repite el valor anterior (así no se desliza)."""
    ant = None; ant_f = None
    for f in range(1, N_CUADROS + 1):
        v = round(fn((f - 1) / FPS), 4)
        if ant is None or v != ant:
            if ant is not None and ant_f is not None and ant_f < f - 1:
                obj[prop] = ant; obj.keyframe_insert(f'["{prop}"]', frame=f - 1)
            obj[prop] = v; obj.keyframe_insert(f'["{prop}"]', frame=f); ant = v; ant_f = f
        else:
            ant_f = ant_f

def tramos_de(fn):
    out = []; a = None
    for f in range(1, N_CUADROS + 2):
        v = fn((f - 1) / FPS) if f <= N_CUADROS else False
        if v and a is None: a = (f - 1) / FPS
        if not v and a is not None: out.append((a, (f - 1) / FPS)); a = None
    return out

for i, d in enumerate(F):
    hornear_prop(d['fil'], 'luz', lambda t, i=i: luz_foco(i, t))
    hornear_prop(d['vid'], 'luz', lambda t, i=i: luz_foco(i, t))
    vis = VIS_A if i < 50 else [(T_B, FIN)]
    # filamento entero / roto
    bien = tramos_de(lambda t, i=i: vivo(i, t)); mal = tramos_de(lambda t, i=i: not vivo(i, t))
    ver_solo([d['fil']], inter(vis, bien)); ver_solo(d['rotos'], inter(vis, mal))
    ver_solo([o for o in todos(d['raiz']) if o not in d['rotos'] + [d['fil']]], vis)
    d['vis'] = vis
# H: la capa del derivador se derrite
visible_ranges(F[H]['capa'], inter(VIS_A, [(0, 4.6), (T['foquito'], CAPA_H_FUERA[0]), (CAPA_H_FUERA[1], FIN)]))
chispero('chispa_gancho', F[H]['raiz'], (0, 0, 17), [(4.5, 4.62, 0.8)], COL, n=4, radio=0.8, tam=0.18, dir_=(0, 0, 1))
hornear_prop(F[H]['pelon'], 'calor', calor_H)
visible_ranges(F[Q]['capa'], inter(VIS_A, [(0, CAPAQ_FUERA[0]), (CAPAQ_FUERA[1], FIN)]))
hornear_prop(F[Q]['pelon'], 'calor', lambda t: 1.4 if en(t, QUEMAQ - 0.8, QUEMAQ) else 0.0)
visible_ranges(F[Q]['pelon'], inter(VIS_A, [(0, QUEMAQ), (T['corto'], FIN)]))
for i in MUERTOS1 + MUERTOS2 + MUERTOS3:          # los que se funden se brincan por su derivador (capa fuera)
    if i == Q: continue
    t0 = T['deja_v'] + 0.8 if i in MUERTOS1 else (T['antes'] + 0.3 if i in MUERTOS2 else T['demasiados'] + 0.4)
    visible_ranges(F[i]['capa'], inter(VIS_A, [(0, t0), (T['corto'], FIN)]))
# el tramo A aparece foco por foco (de la clavija hacia el final)
for i in range(50):
    ta = T['fila'] + 0.06 * i
    escala(F[i]['raiz'], 0, 1.0, 'CONSTANT'); escala(F[i]['raiz'], ta - 0.01, 0.001, 'CONSTANT'); escala(F[i]['raiz'], ta + 0.25, 1.0)
for i in range(50, 100):
    ta = T_B + 0.02 * (i - 50)
    escala(F[i]['raiz'], 0, 0.001, 'CONSTANT'); escala(F[i]['raiz'], ta, 0.001); escala(F[i]['raiz'], ta + 0.2, 1.0)

# el que se cae: sale de su socket y rueda en la mesa; vuelve a su lugar en «y cada foco»
dC = F[CAE]; rC = dC['raiz']; sC = dC['socket']
sC.parent = None; sC.location = rC.location; sC.rotation_euler = rC.rotation_euler      # el socket se queda donde está
L0 = rC.location.copy()
mueve(rC, T['cae'], L0); mueve(rC, T['cae'] + 0.35, L0 + Vector((0, 0, 0.024)))
mueve(rC, T['cae'] + 0.75, L0 + Vector((0.025, -0.03, 0.0035 - Z_FOCO)), 'LINEAR'); mueve(rC, T['hueco'] + 0.6, L0 + Vector((0.035, -0.036, 0.0035 - Z_FOCO)))
mueve(rC, T['deja_v'] - 0.01, L0 + Vector((0.035, -0.036, 0.0035 - Z_FOCO)), 'CONSTANT'); mueve(rC, T['deja_v'], L0, 'CONSTANT')
gira(rC, T['cae'] + 0.35, 0, 0); gira(rC, T['cae'] + 0.75, -90, 0); gira(rC, T['hueco'] + 0.6, -90, 0)
gira(rC, T['deja_v'] - 0.01, -90, 0, 'CONSTANT'); gira(rC, T['deja_v'], 0, 0, 'CONSTANT')
gira(rC, T['cae'] + 0.75, 0, 2); gira(rC, T['hueco'] + 0.6, 35, 2); gira(rC, T['deja_v'], 0, 2, 'CONSTANT')

# el del tramo B: el dedo lo saca y luego mete uno nuevo (el mismo, ya con su filamento entero)
dB = F[FB]; rB = dB['raiz']; sB = dB['socket']; sB.parent = None; sB.location = rB.location
LB = rB.location.copy(); t_saca = T['busca'] + 0.6; t_mete = T['nunca'] + 0.1
mueve(rB, t_saca, LB); mueve(rB, t_saca + 0.6, LB + Vector((0, 0, 0.030))); mueve(rB, T['etiqueta'] - 0.3, LB + Vector((0, 0, 0.034)))
mueve(rB, t_mete, LB + Vector((0, 0, 0.034))); mueve(rB, t_mete + 0.7, LB)
DEDO = dedo('dedo', COL); orienta(DEDO, (0, 0.35, 1), (0, -1, 0))
tip = LB + Vector((0.0, -0.002, 0.034))
mueve(DEDO, t_saca - 0.8, tip + Vector((0, -0.06, 0.08))); mueve(DEDO, t_saca, tip + Vector((0, 0, -0.003)))
mueve(DEDO, t_saca + 0.6, tip + Vector((0, 0, 0.027))); mueve(DEDO, T['etiqueta'] - 0.3, tip + Vector((0, 0, 0.031)))
mueve(DEDO, t_mete, tip + Vector((0, 0, 0.031))); mueve(DEDO, t_mete + 0.7, tip + Vector((0, 0, -0.003))); mueve(DEDO, t_mete + 1.3, tip + Vector((0, -0.06, 0.08)))
ver([DEDO], [(t_saca - 0.9, t_mete + 1.4)])

# la tirita del foco intermitente: se aparta del alambre al calentarse y regresa al enfriarse (28° = cerrada, 17° = abierta)
TIRA = F[ROJA]['tira']
def ang_tira(t):
    a, b = T_CORTA_I, T_PRENDE_I
    if en(t, T['adentro2'] + 1.0, a): return 28 - 11 * (t - T['adentro2'] - 1.0) / max(0.1, a - T['adentro2'] - 1.0)
    if en(t, a, T['enfria']): return 17
    if en(t, T['enfria'], b): return 17 + 11 * (t - T['enfria']) / max(0.1, b - T['enfria'])
    return 28 if A_prendido(t) or t < T['parpadea'] else 17
ant = None
for f in range(1, N_CUADROS + 1):
    v = round(ang_tira((f - 1) / FPS), 2)
    if v != ant: TIRA.rotation_euler.y = D2R(v); TIRA.keyframe_insert('rotation_euler', index=1, frame=f); ant = v

# la clavija: se jala para desconectar y se vuelve a meter; la puertita se corre para ver los fusibles; un fusible se funde
cr = CL['raiz']
mueve(cr, T['desconecta'], CLA_ON); mueve(cr, T['desconecta'] + 0.5, CLA_ON + Vector((0, -0.016, 0)))
mueve(cr, T['nunca'] + 0.9, CLA_ON + Vector((0, -0.016, 0))); mueve(cr, T['nunca'] + 1.3, CLA_ON)
pu = CL['puerta']; y0 = pu.location.y
for t, y in ((T['clavija'] + 0.5, y0), (T['clavija'] + 1.3, y0 + 0.009), (T['parpadea'] - 0.2, y0 + 0.009), (T['parpadea'], y0),
             (T['fusible2'] - 0.4, y0), (T['fusible2'] + 0.4, y0 + 0.009), (FIN - 1, y0 + 0.009)):
    pu.location.y = y; pu.keyframe_insert('location', index=1, frame=fr(t))
g0, hilo0, rotos0 = CL['fusibles'][0]
t_fus = T['cortan'] + 0.45
visible_ranges(hilo0, inter(VIS_A, [(0, t_fus), (T['parpadea'], FIN)])); ver_solo(rotos0, inter(VIS_A, [(t_fus, T['parpadea'])]))
chispero('chispa_fusible', CL['raiz'], (-2.6, -12, 4.4), [(t_fus - 0.1, t_fus + 0.25, 1.0)], COL, n=4, radio=1.2, tam=0.25, dir_=(0, 0, 1))

# ---------------------------------------------------------------- luces que alumbran la mesa cuando la serie está prendida
def luz_fila(nombre, filas, fn_on):
    for r in filas:
        x = -0.27 + 0.06 * r
        bpy.ops.object.light_add(type='POINT', location=(x, 0.0, 0.05)); L_ = bpy.context.object; L_.name = f'{nombre}_{r}'; link(L_, COL)
        L_.data.color = (1.0, 0.72, 0.42); L_.data.shadow_soft_size = 0.25; L_.visible_camera = False
        ant = None
        for f in range(1, N_CUADROS + 1):
            t = (f - 1) / FPS; v = round(1.6 * brillo_serie(t) if fn_on(t) else 0.0, 3)
            if v != ant:
                L_.data.energy = v; L_.data.keyframe_insert('energy', frame=f); ant = v
luz_fila('luz_A', range(5), lambda t: A_prendido(t) and (t < T['foquito'] or t >= T['fila']))
luz_fila('luz_B', range(5, 10), B_prendido)

# ---------------------------------------------------------------- la corriente que se ve correr
M_COR = mat_luz('puntos_corriente', AMARILLO, 6.0)
RUTA_A_DENSA = suave(RUTA_A, 6)
flujo('corriente_A', [tuple(Vector(p) + Vector((0, 0, 3.5))) for p in RUTA_A_DENSA], [(T['pasa'] + 0.3, T['corta'] + 0.25), (T['asique'], T['cadauno'])],
      70, 1.6, M_COR, 6.5, COL, disperso=0.4)
# por dentro del foco H: sube por un alambre, cruza el filamento y baja por el otro; luego, por el derivador
hx = pos(H) * 1000 + Vector((0, 0, Z_FOCO * 1000))
def p_H(x, z): return tuple(hx + Vector((x, -0.35, z)))      # 0.35 mm delante de los alambres, para que no se escondan
CAM_FIL = [p_H(-0.8, 2), p_H(-0.8, 16.9)] + [p_H(-0.75 + 1.5 * k / 12, 17.0 + 0.16 * math.sin(k * 2.4)) for k in range(13)] + [p_H(0.8, 16.9), p_H(0.8, 2)]
CAM_DER = [p_H(-0.8, 2), p_H(-0.8, 13.2)] + [p_H(-0.85 + 1.7 * k / 12, 13.2 + 0.24 * math.sin(k * 3.1)) for k in range(13)] + [p_H(0.8, 13.2), p_H(0.8, 2)]
# (nota del 29-nov: «casi no se ve la corriente cuando pasa»): bolitas más grandes, más brillantes y más despacio
M_COR_FOCO = mat_luz('puntos_corriente_foco', AMARILLO, 7.0)   # más fuerte se ve blanco
flujo('corriente_fil', CAM_FIL, [(T['mientras'], T['rompe2'] + 1.2)], 16, 0.2, M_COR_FOCO, 1.8, COL, disperso=0.0)
flujo('corriente_der', CAM_DER, [(4.75, T['foquito']), (T['brinca'] + 0.3, T['n_der'] + 1.3)], 14, 0.17, M_COR_FOCO, 1.4, COL, disperso=0.0)

# ================================================================ EL FOQUITO SOLO (clavija negra al tomacorriente) Y EL DE LA LUPA
SOLO_A = PP.foco('solo_A', COL, 'normal'); SA = SOLO_A['raiz']; SA.location = tuple(SOLO_A_P + Vector((0, 0, Z_FOCO)))
PP.socket('solo_A_socket', COL).parent = SA
CLAN_ON = PAR_P + Vector((0, -0.0012, 0.134))
cla_n = ET.clavija('clavija_negra', COL, cable_a=((0, -30, 0), (0, -42, 0)))     # el cable va aparte (entra al socket)
cla_n.location = CLAN_ON + Vector((0, -0.014, 0)); mueve(cla_n, T['conectas'] + 0.3, CLAN_ON + Vector((0, -0.014, 0))); mueve(cla_n, T['conectas'] + 0.9, CLAN_ON)
# el cable negro: sale de la clavija, baja por la pared y entra por un lado al socket del foquito (con su refuerzo verde).
# Cuando la clavija se mete 14 mm, la punta de la clavija se mueve con ella y la del socket no (llave de forma «afuera» → «adentro»)
cn = CLAN_ON * 1000; sa_ = SOLO_A_P * 1000
CAB_N = [(cn.x, cn.y - 40, cn.z), (cn.x, cn.y - 68, cn.z - 16), (cn.x + 2, cn.y - 84, cn.z - 54), (cn.x + 10, cn.y - 91, cn.z - 104), (cn.x + 22, cn.y - 97, 6.0),
         (sa_.x - 65, sa_.y + 22, 3.6), (sa_.x - 38, sa_.y + 10, 3.6), (sa_.x - 18, sa_.y + 3, 3.6), (sa_.x - 7, sa_.y + 0.5, 3.8), (sa_.x, sa_.y, 4.5)]
PESO = [1, 0.9, 0.7, 0.45, 0.25, 0.12, 0.05, 0, 0, 0]
CAB_N_AFUERA = [(x, y - 14 * w, z) for (x, y, z), w in zip(CAB_N, PESO)]
cab_n = tubo('cable_negro', suave(CAB_N_AFUERA, 10), 3.4, COL, ET.M_cable_negro, lados=10)
k_cn = PP._con_llave(cab_n, tubo('cable_negro_tmp', suave(CAB_N, 10), 3.4, COL, ET.M_cable_negro, lados=10), 'adentro')
for t, v in ((T['conectas'] + 0.3, 0.0), (T['conectas'] + 0.9, 1.0)): k_cn.value = v; k_cn.keyframe_insert('value', frame=fr(t))
ref_n = vacio('cable_negro_refuerzo', tuple((sa_ + Vector((-6.2, 0.4, 4.2))) * MM), COL); orienta(ref_n, (1, 0.15, 0), (0, 0, 1))
cil('cable_negro_refuerzo_m', 4.1, 5.0, (0, 0, 0), COL, PP.materiales()['verde'], eje='z', verts=24).parent = ref_n
# «si lo conectas directo»: la corriente corre por el cable; «lo fundes»: el filamento se pone blanco, truena y se rompe
t_trueno = T['fundes'] + 0.27
def luz_sa(t):
    if t < T['conectas'] + 0.9: return 0.0
    if t < T['fundes']: return 4.0
    if t < t_trueno: return 4.0 + 12.0 * (t - T['fundes']) / max(0.05, t_trueno - T['fundes'])
    if t < t_trueno + 0.1: return 30.0
    return 0.0
hornear_prop(SOLO_A['filamento'], 'luz', luz_sa)
hornear_prop(SOLO_A['vidrio'], 'luz', lambda t: min(6.0, luz_sa(t) / 3.0))
G_SA = [(T['foquito'] - 0.3, T['adentro'])]
ver([SA, cla_n, cab_n, ref_n], G_SA)
visible_ranges(SOLO_A['filamento'], inter(G_SA, [(0, t_trueno + 0.1)])); ver_solo(SOLO_A['rotos'], inter(G_SA, [(t_trueno + 0.1, FIN)]))
chispero('chispa_solo', SA, (0, 0, 17), [(t_trueno, t_trueno + 0.3, 0.9)], COL, n=5, radio=0.9, tam=0.2, dir_=(0, 0, 1))
flujo('corriente_negra', [tuple(Vector(p) + Vector((0, 0, 4.6))) for p in suave(CAB_N, 6)], [(T['conectas'] + 0.9, t_trueno + 0.05)], 26, 1.3, M_COR, 0.5, COL, disperso=0.5)

SOLO_B = PP.foco('solo_B', COL, 'normal'); SB = SOLO_B['raiz']; SB.location = tuple(SOLO_B_P + Vector((0, 0, Z_FOCO)))
PP.socket('solo_B_socket', COL).parent = SB
t_der = T['derrite'] + 0.5
def luz_sb(t):
    if t < T['adentro'] + 0.6: return 0.0
    if t < T['brilla']: return min(1.0, (t - T['adentro'] - 0.6) / 1.5)
    if t < T['derrite'] - 0.4: return 1.0
    if t < t_der: return 1.0 + 9.0 * (t - T['derrite'] + 0.4) / max(0.1, t_der - T['derrite'] + 0.4)
    return 0.0
hornear_prop(SOLO_B['filamento'], 'luz', luz_sb); hornear_prop(SOLO_B['vidrio'], 'luz', luz_sb)
G_SB = [(T['adentro'] - 0.3, T['fila'] + 0.3)]
ver([SB], G_SB)
visible_ranges(SOLO_B['filamento'], inter(G_SB, [(0, t_der)])); ver_solo(SOLO_B['rotos'], inter(G_SB, [(t_der, FIN)]))

# ================================================================ LA MANGUERA
MG = PP.manguera_pistola('manguera', COL); MG['raiz'].location = HOSE_P
ver([MG['raiz']], [(T['manguera'] - 0.3, T['abajo'] + 0.3)])
t_dob = T['doblas'] + 0.5                                                   # «la doblas en un solo punto»: el doblez se cierra aquí
k_mg = MG['tubo'].data.shape_keys.key_blocks['doblada']
for t, v in ((T['doblas'] - 0.05, 0.0), (t_dob, 1.0)): k_mg.value = v; k_mg.keyframe_insert('value', frame=fr(t))
for t, a in ((T['manguera'] - 0.1, 0.0), (T['manguera'] + 0.15, 12.0)):    # se aprieta el gatillo y sale el agua
    MG['gatillo'].rotation_euler.y = D2R(a); MG['gatillo'].keyframe_insert('rotation_euler', index=1, frame=fr(t))
M_AGUA = mat_alfa('agua_gotas', (0.55, 0.75, 1.0), 0.75, rough=0.05)
b0 = HOSE_P * 1000 + Vector(MG['boca'])
for s_, (fi, dz) in enumerate(((-7, 0.0), (-3.5, 0.03), (0, -0.02), (3.5, 0.02), (7, 0.0))):
    c_, si_ = math.cos(D2R(fi)), math.sin(D2R(fi)); kz = (12.5 + (0.12 + dz) * 285) / 285 ** 2
    chorro = [tuple(b0 + Vector((u * c_, u * si_, max(1.0, (0.12 + dz) * u - kz * u * u)))) for u in range(0, 300, 12)]
    flujo(f'agua_{s_}', chorro, [(T['manguera'] + 0.15, t_dob + 0.1)], 30, 2.0, M_AGUA, 0.42, COL, disperso=3.0, semilla=s_ + 3)

# ================================================================ LA SERIE DE LED (5 focos)
PROTO_L = PP.foco('proto_led', COL, 'led'); PROTO_L['raiz'].location = (0, 0, -5)
for o in todos(PROTO_L['raiz']): o.hide_render = True
LEDS = []
for k in range(5):
    r = clonar(PROTO_L['raiz'], 'proto_led', f'led{k}', COL); r.location = tuple(LED_P + Vector((0.05 * k, 0, Z_FOCO)))
    s = clonar(PROTO_S, 'proto_socket', f'led{k}_socket', COL); s.parent = r; s.location = (0, 0, 0)
    chip = [o for o in todos(r) if o.name.endswith('_chip')][0]; vid = [o for o in todos(r) if o.name.endswith('_vidrio')][0]
    LEDS.append((r, chip, vid))
cab_led = PP.cable_par('cable_led', [tuple(LED_P * 1000 + Vector((x, 0, 1))) for x in (-60, 0, 100, 200, 260)], COL)
t_led_muere = T['muere'] + 1.0
for k, (r, chip, vid) in enumerate(LEDS):
    fn = (lambda t: 0.0 if t >= t_led_muere else 1.0) if k == 2 else (lambda t: 1.0)
    hornear_prop(chip, 'luz', fn); hornear_prop(vid, 'luz', lambda t, fn=fn: 0.35 * fn(t))
    ver([r], [(T['led'] - 0.3, T['asique'] + 0.3)])
ver(cab_led, [(T['led'] - 0.3, T['asique'] + 0.3)])
flujo('corriente_led', [tuple(LED_P * 1000 + Vector((x, 0, 4.0))) for x in range(-60, 261, 10)], [(T['muere'], T['asique'])], 24, 1.2, M_COR, 2.2, COL, disperso=0.2)

# ================================================================ EL CORTO, POR DENTRO DEL CABLE (en grande)
CC = PP.cable_corte('corte', COL); CC['raiz'].location = CUT_P; CC['raiz'].scale = (S_CUT, S_CUT, S_CUT)
G_CC = [(T['corto'] - 0.05, T['clavija'] + 0.05)]
ver([CC['raiz']], G_CC)
t_cc = VOZ.cuando('corto', T['corto']) + 0.05                              # en «corto» los dos cobres se tocan
for c in CC['cobres']:
    k_ = c.data.shape_keys.key_blocks['corto']
    for t, v in ((t_cc - 0.45, 0.0), (t_cc, 1.0)): k_.value = v; k_.keyframe_insert('value', frame=fr(t))
    hornear_prop(c, 'calor', lambda t: 0.0 if t < t_cc else min(0.85, 0.3 + 0.55 * (t - t_cc) / 1.2))
ver_solo(CC['sano'], inter(G_CC, [(0, t_cc - 0.3)])); ver_solo([CC['quemado']], inter(G_CC, [(t_cc - 0.3, FIN)]))
hornear_prop(CC['quemado'], 'calor', lambda t: 0.0 if t < t_cc - 0.3 else min(0.5, 0.5 * (t - t_cc + 0.3) / 0.5))
chispero('chispa_corto', CC['raiz'], CC['punto'], [(t_cc - 0.02, t_cc + 0.5, 1.2), (t_cc + 0.9, t_cc + 1.4, 0.7)], COL, n=7, radio=0.6, tam=0.09, dir_=(0, 0, 1))
def _y_corto(x, s): return s * (0.95 - 0.66 * math.exp(-(x / 2.4) ** 2))
flujo('corriente_cc_a', [(x, -0.95, 1.33) for x in range(-40, 41, 2)], [(T['corto'] - 0.05, t_cc)], 10, 0.13, M_COR, 1.6, COL, padre=CC['raiz'], disperso=0.03)
flujo('corriente_cc_b', [(x, 0.95, 1.33) for x in range(40, -41, -2)], [(T['corto'] - 0.05, t_cc)], 10, 0.13, M_COR, 1.6, COL, padre=CC['raiz'], disperso=0.03)
flujo('corriente_cc_corto', [(x, _y_corto(x, -1), 1.33) for x in range(-40, 1)] + [(-x, _y_corto(x, 1), 1.33) for x in range(0, 41)],
      [(t_cc + 0.15, T['clavija'] + 0.05)], 36, 0.14, M_COR, 0.45, COL, padre=CC['raiz'], disperso=0.03)

# ================================================================ EL FOCO INTERMITENTE POR DENTRO (en grande)
BD = PP.bimetal_detalle('bimetal', COL); BD['raiz'].location = BIM_P; BD['raiz'].scale = (S_BIM, S_BIM, S_BIM)
G_BD = [(T['adentro2'] - 0.05, T_VUELVE_D + 0.05)]
ver([BD['raiz']], G_BD)
# se dobla en «se dobla al calentarse», se separa del botón en «corta» (−0.244 rad), se abre; se endereza y toca en «vuelve»
for t, a in ((VOZ.cuando('se dobla', T['adentro2']), 0.0), (T_CORTA_I, -0.25), (T_CORTA_I + 0.4, -0.60), (T['enfria'] + 0.15, -0.60),
             (T_PRENDE_I, -0.244), (T_PRENDE_I + 0.35, 0.0)):
    for c in BD['capas']: c.modifiers['dobla'].angle = a; c.keyframe_insert('modifiers["dobla"].angle', frame=fr(t))
def calor_tira(t):
    a0 = T['adentro2'] + 0.6
    if t < a0: return 0.0
    if t < T_CORTA_I: return 0.55 * (t - a0) / (T_CORTA_I - a0)
    if t < T['enfria']: return 0.55
    if t < T_PRENDE_I: return 0.55 - 0.45 * (t - T['enfria']) / (T_PRENDE_I - T['enfria'])
    return 0.1
for c in BD['capas']: hornear_prop(c, 'calor', calor_tira)
hornear_prop(BD['filamento'], 'luz', lambda t: 1.0 if A_prendido(t) else 0.0)
hornear_prop(BD['vidrio'], 'luz', lambda t: 1.0 if A_prendido(t) else 0.0)
flujo('corriente_bim', BD['ruta'], [(T['adentro2'], T_CORTA_I), (T_PRENDE_I, T_VUELVE_D + 0.05)], 14, 0.07, M_COR, 1.2, COL, padre=BD['raiz'], disperso=0.0)
chispero('chispa_bim', BD['raiz'], (-0.07, -0.1, 16.22), [(T_CORTA_I - 0.02, T_CORTA_I + 0.12, 0.5)], COL, n=3, radio=0.15, tam=0.03, dir_=(0, -1, 0))

# ================================================================ EL ARBOLITO DEL GANCHO (con el cuarto en penumbra)
AR = PP.arbol_navidad('arbol', COL); AR['raiz'].location = ARBOL_P
ver([AR['raiz']], [(0.0, T_UN)])
for k, mt in enumerate(AR['mats']):                                        # titilan un poco, cada color a su tiempo
    s_ = mt.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f in range(1, fr(T_UN) + 3, 2):
        t = (f - 1) / FPS; s_.default_value = 1.0 * (0.72 + 0.28 * math.sin(2 * math.pi * (t / 1.2 + k / 5))); s_.keyframe_insert('default_value', frame=f)
for L_, k in AR['luces']:
    for f in range(1, fr(T_UN) + 3, 2):
        t = (f - 1) / FPS; L_.data.energy = 0.07 * (0.72 + 0.28 * math.sin(2 * math.pi * (t / 1.2 + k / 5))); L_.data.keyframe_insert('energy', frame=f)
def penumbra(dato, path, bajo, normal):
    setattr(dato, path, bajo); dato.keyframe_insert(path, frame=1); dato.keyframe_insert(path, frame=fr(T_UN) - 1)
    setattr(dato, path, normal); dato.keyframe_insert(path, frame=fr(T_UN))
penumbra(SET['ventana'].data, 'energy', 30.0, 80.0); penumbra(SET['relleno'].data, 'energy', 11.0, 32.0)
penumbra(SET['mundo'].node_tree.nodes['Background'].inputs['Strength'], 'default_value', 0.15, 0.6)
for mt in bpy.data.materials:
    if mt.name.startswith('pared_fondo'):
        for n_ in mt.node_tree.nodes:
            if n_.type == 'EMISSION': penumbra(n_.inputs['Strength'], 'default_value', 0.3, 1.0)

# ================================================================ CÁMARAS (el cuadro es 9:16; ancho = lo que se ve de lado a lado, en metros)
def Pp(i, z=12.0): return HW(z, i)
CEN = (-0.15, 0.0, 0.02); CEN2 = (0.0, 0.0, 0.02)
SHOTS = [
    orbita(0.0, T_UN, (ARBOL_P.x, ARBOL_P.y, 0.30), 0.50, (ARBOL_P.x, ARBOL_P.y, 0.34), 0.38, az=(-112, -94), el=(8, 12)),
    plano(T_UN, 3.7, Pp(H, 12), 0.07, HW(13.2), 0.02, az=(-100, -92), el=(10, 6)),
    plano(3.7, T['foquito'], HW(15.0), 0.024, HW(14.2), 0.018, az=(-86, -80), el=(6, 6)),
    plano(T['foquito'], T['pero0'], tuple(SOLO_A_P + Vector((0, 0, 0.03))), 0.10, None, 0.085, az=(-80, -84), el=(16, 12)),
    plano(T['pero0'], T['conectas'], tuple(PAR_P + Vector((0, -0.01, 0.12))), 0.17, None, 0.13, az=(-96, -92), el=(4, 4)),
    plano(T['conectas'], T['fundes'], (-0.50, 0.405, 0.075), 0.21, (-0.49, 0.40, 0.07), 0.17, az=(-60, -70), el=(14, 12)),
    plano(T['fundes'], T['adentro'], tuple(SOLO_A_P + Vector((0, 0, Z_FOCO + 0.017))), 0.032, None, 0.026, az=(-94, -86), el=(8, 6)),
    plano(T['adentro'], T['brilla'] - 1.0, tuple(SOLO_B_P + Vector((0, 0, Z_FOCO + 0.013))), 0.034, tuple(SOLO_B_P + Vector((0, 0, Z_FOCO + 0.0165))), 0.016, az=(-95, -88), el=(8, 4)),
    plano(T['brilla'] - 1.0, T['n_fil'], tuple(SOLO_B_P + Vector((0, 0, Z_FOCO + 0.017))), 0.013, None, 0.011, az=(-86, -80), el=(4, 4)),
    plano(T['n_fil'], T['fila'], tuple(SOLO_B_P + Vector((0, 0, Z_FOCO + 0.016))), 0.016, None, 0.020, az=(-80, -84), el=(5, 6)),
    orbita(T['fila'], T['reparten'], (-0.22, -0.08, 0.02), 0.60, (-0.13, 0.02, 0.02), 0.44, az=(-128, -72), el=(62, 38), lente=40),
    plano(T['reparten'], T['n_serie'], (-0.27, -0.30, 0.02), 0.20, (-0.27, 0.20, 0.02), 0.22, az=(-45, -55), el=(18, 16)),
    plano(T['n_serie'], T['pero_serie'], CEN, 0.56, None, 0.50, az=(-90, -90), el=(65, 62), lente=40),
    plano(T['pero_serie'], T['rompe1'], (-0.27, -0.25, 0.01), 0.30, (-0.21, 0.15, 0.01), 0.28, az=(-60, -70), el=(30, 26)),
    plano(T['rompe1'], T['corta'], HW(16.0), 0.03, None, 0.024, az=(-90, -86), el=(6, 6)),
    orbita(T['corta'], T['manguera'], (-0.15, 0.0, 0.02), 0.58, (-0.15, -0.04, 0.02), 0.42, az=(-62, -108), el=(56, 36), lente=40),
    orbita(T['manguera'], T['abajo'], tuple(HOSE_P + Vector((0.03, -0.10, 0.01))), 0.36, tuple(HOSE_P + Vector((-0.02, -0.15, 0.01))), 0.30, az=(-70, -100), el=(48, 40)),
    plano(T['abajo'], T['capa'], HW(12.0), 0.04, HW(13.2), 0.016, az=(-90, -86), el=(8, 4)),
    plano(T['capa'], T['mientras'], HW(13.2), 0.012, None, 0.010, az=(-82, -76), el=(4, 4)),
    plano(T['mientras'], T['rompe2'], HW(15.0), 0.018, None, 0.014, az=(-96, -92), el=(6, 6)),   # de cerca: que se vea la corriente
    plano(T['rompe2'], T['capa_der'], HW(15.5), 0.026, None, 0.020, az=(-90, -86), el=(6, 5)),
    plano(T['capa_der'], T['n_der'], HW(13.2), 0.012, HW(13.4), 0.009, az=(-86, -92), el=(4, 4)),
    plano(T['n_der'], T['ahorasi'], HW(13.0), 0.03, None, 0.026, az=(-92, -90), el=(8, 8)),
    plano(T['ahorasi'], T['guardar'], (pos(H).x, -0.22, 0.02), 0.34, None, 0.28, az=(-98, -92), el=(28, 24)),
    plano(T['guardar'], T['sinfoco'], Pp(CAE, 5), 0.20, tuple(pos(CAE) + Vector((0.02, -0.02, 0.012))), 0.14, az=(-96, -90), el=(24, 20)),
    plano(T['sinfoco'], T['cortado'], Pp(CAE, 4), 0.06, None, 0.05, az=(-90, -86), el=(35, 35)),
    orbita(T['cortado'], T['deja_v'], (-0.15, 0.0, 0.02), 0.60, (-0.14, -0.05, 0.02), 0.44, az=(-115, -70), el=(60, 38), lente=40),
    orbita(T['deja_v'], T['brillan'], (-0.18, -0.22, 0.02), 0.34, (-0.12, 0.12, 0.02), 0.42, az=(-80, -100), el=(28, 44), lente=40),
    plano(T['brillan'], T['demasiados'], (-0.21, -0.30, 0.03), 0.30, (-0.10, 0.0, 0.03), 0.30, az=(-70, -80), el=(20, 18)),
    plano(T['demasiados'], T['corto'], HW(13.4, Q), 0.022, None, 0.018, az=(-90, -86), el=(6, 6)),
    orbita(T['corto'], T['dispara'], tuple(CUT_P + Vector((0, 0, 0.008))), 0.16, tuple(CUT_P + Vector((0, 0, 0.008))), 0.10, az=(-122, -100), el=(52, 38)),
    plano(T['dispara'], T['clavija'], tuple(CUT_P + Vector((0, 0, 0.008))), 0.10, tuple(CUT_P + Vector((0.012, 0, 0.008))), 0.085, az=(-96, -86), el=(32, 26)),
    plano(T['clavija'], T['sipasa'], tuple(CLA_ON + Vector((0, -0.012, 0.004))), 0.065, None, 0.05, az=(-120, -110), el=(48, 46)),
    plano(T['sipasa'], T['n_fus'], tuple(CLA_ON + Vector((-0.0026, -0.012, 0.0034))), 0.030, None, 0.026, az=(-112, -106), el=(52, 50)),
    plano(T['n_fus'], T['parpadea'], tuple(CLA_ON + Vector((0, -0.012, 0.004))), 0.06, None, 0.055, az=(-110, -116), el=(46, 44)),
    plano(T['parpadea'], T['adentro2'], Pp(ROJA, 14), 0.08, None, 0.05, az=(-96, -90), el=(14, 10)),
    orbita(T['adentro2'], T['corta2'], BIM(-0.2, 15.0), 0.050, BIM(-0.3, 15.3), 0.030, az=(-66, -92), el=(10, 4)),
    plano(T['corta2'], T_VUELVE_D, BIM(-0.25, 15.6), 0.028, BIM(-0.15, 15.4), 0.036, az=(-98, -86), el=(4, 8)),
    plano(T_VUELVE_D, T['n_int'], (pos(ROJA).x, -0.20, 0.02), 0.26, None, 0.22, az=(-60, -66), el=(20, 18)),
    plano(T['n_int'], T['poreso'], Pp(ROJA, 14), 0.05, None, 0.045, az=(-92, -96), el=(12, 12)),
    orbita(T['poreso'], T['fila_serie'], (0.0, -0.02, 0.01), 0.56, (0.0, 0.02, 0.01), 0.48, az=(-98, -84), el=(30, 22), lente=35),
    plano(T['fila_serie'], T['situ'], HW(14.0, FB), 0.022, None, 0.018, az=(-90, -86), el=(6, 6)),
    plano(T['situ'], T['desconecta'], CEN2, 0.62, None, 0.56, az=(-90, -92), el=(55, 52), lente=40),
    plano(T['desconecta'], T['busca'], tuple(CLA_ON + Vector((0, -0.02, -0.005))), 0.15, None, 0.12, az=(-110, -104), el=(14, 12)),
    plano(T['busca'], T['etiqueta'] - 0.3, Pp(FB, 20), 0.13, None, 0.11, az=(-84, -90), el=(24, 22)),
    plano(T['etiqueta'] - 0.3, T['nunca'], tuple(ETI_P), 0.065, None, 0.055, az=(-90, -88), el=(60, 58)),
    plano(T['nunca'], T['led'], Pp(FB, 14), 0.11, None, 0.09, az=(-90, -94), el=(22, 20)),
    plano(T['led'], T['muere'], tuple(LED_P + Vector((0.10, 0, Z_FOCO + 0.014))), 0.035, None, 0.03, az=(-90, -86), el=(8, 6)),
    orbita(T['muere'], T['asique'], tuple(LED_P + Vector((0.05, 0, Z_FOCO + 0.01))), 0.28, tuple(LED_P + Vector((0.15, 0, Z_FOCO + 0.01))), 0.20, az=(-92, -60), el=(26, 16)),
    plano(T['asique'], T['son'], (pos(H).x, -0.30, 0.03), 0.30, CEN2, 0.66, az=(-92, -90), el=(20, 52), lente=40),
    plano(T['son'], T['fusible2'], HW(13.4), 0.02, HW(14.5), 0.03, az=(-88, -92), el=(6, 8)),
    plano(T['fusible2'], T['punta2'], tuple(CLA_ON + Vector((0, -0.012, 0.004))), 0.07, None, 0.06, az=(-112, -118), el=(46, 44)),
    plano(T['punta2'], DUR, Pp(ROJA, 14), 0.08, (0.0, -0.05, 0.02), 0.78, az=(-92, -90), el=(14, 50), lente=40),
]
revisar_planos(SHOTS); planos(SHOTS)
json.dump(dict(T, t_trueno=t_trueno, t_der=t_der, t_fus=t_fus, t_saca=t_saca, t_mete=t_mete, t_dob=t_dob, t_led=t_led_muere, quemaq=QUEMAQ,
               t_un=T_UN, t_cc=t_cc, t_corta_i=T_CORTA_I, t_prende_i=T_PRENDE_I, t_gancho_funde=4.5,
               planos=[s_[0] for s_ in SHOTS]), open(os.path.join(HERE, 'tiempos.json'), 'w', encoding='utf-8'), indent=0)

# ================================================================ ETIQUETAS (componer.py las dibuja, con el inglés debajo)
A_ = {'fil_b': ancla('fil_b', SB, (0.6, 0, 17.0)), 'vidrio_b': ancla('vidrio_b', SB, (2.8, 0, 14.0)),
      'capa_h': ancla('capa_h', F[H]['raiz'], (0.4, 0, 13.4)), 'der_h': ancla('der_h', F[H]['raiz'], (0.3, 0, 13.2)),
      'fus': ancla('fus', CL['raiz'], (-2.6, -10, 4.6)), 'roja': ancla('roja', F[ROJA]['raiz'], (1.6, 0, 21.5)),
      'tira': ancla('tira', BD['tira'], (0.0, -0.3, 1.6)), 'corto': ancla('corto', CC['raiz'], (0.0, -0.2, 1.35))}
exportar_etiquetas([
    ('VIDRIO SIN AIRE', T['vidrio'] + 0.1, T['brilla'] - 1.1, 'vidrio_b'),
    ('FILAMENTO', T['n_fil'] + 0.1, T['fila'] - 0.1, 'fil_b'),
    ('CAPA AISLANTE', T['capa'] + 0.2, T['mientras'] - 0.1, 'capa_h'),
    ('DERIVADOR', T['n_der'] + 0.1, T['ahorasi'] - 0.1, 'der_h'),
    ('FUSIBLE', T['n_fus'] + 0.1, T['parpadea'] - 0.1, 'fus'),
    ('BIMETAL', T['adentro2'] + 0.8, T['enfria'] - 0.2, 'tira'),
    ('CORTO', t_cc + 0.15, T['clavija'] - 0.1, 'corto'),
    ('FOCO INTERMITENTE', T['n_int'] + 0.1, T['poreso'] - 0.1, 'roja'),
], A_)

configurar_render(MODO, vidrio=True)
guardar_y_renderizar('animacion.blend', F0, F1)
