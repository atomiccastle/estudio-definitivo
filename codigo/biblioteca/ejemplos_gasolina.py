# BIBLIOTECA DEL CANAL · ejemplos de casa de «La gasolina de tu carro» (cada uno es su propia escena en 3D) y el efecto de «cosas que fluyen».
#   import ejemplos_gasolina as EG
import bpy, math, random
from mathutils import Vector, Matrix
from ayudas import *
from piezas_gasolina import *

M_aire = mat_alfa('aire', (0.25, 0.55, 1.0), 0.55, rough=0.3, luz=1.2)
M_gota = mat_alfa('gota_gasolina', (1.0, 0.55, 0.05), 0.9, rough=0.1, luz=1.6)
M_humo = mat_alfa('gas_quemado', (0.07, 0.065, 0.06), 0.85, rough=0.9)
M_limpio = mat_alfa('gas_limpio', (0.75, 0.82, 0.88), 0.5, rough=0.6, luz=0.5)
M_calor = mat_alfa('calor', (1.0, 0.24, 0.0), 0.85, rough=0.5, luz=3.2)
M_agua = mat_alfa('agua', (0.30, 0.62, 1.0), 0.75, rough=0.05, luz=0.8)
M_verde = mat_luz('palomita_verde', (0.10, 0.75, 0.25), 1.6)
M_display = mat('display', (0.01, 0.012, 0.015), 0.15, coat=1.0)
M_numero = mat_luz('numero_display', AMARILLO, 3.0)
M_hueso = mat('hueso', (0.58, 0.53, 0.45), 0.5)
M_laton_b = mat('laton_balanza', (0.80, 0.56, 0.20), 0.3, metal=1.0)




def balanza(name, col):
    """Balanza de dos platos. Origen: el centro de su base. Devuelve dict: raiz, brazo (se ladea sobre Y), plato_izq, plato_der."""
    d = {}; raiz = vacio(name, (0, 0, 0), col); d['raiz'] = raiz
    def hijo(o, p=None): o.parent = p or raiz; return o
    hijo(caja(name + '_base', (150, 80, 14), (0, 0, 7), col, M_madera_c, bisel=3))
    hijo(cil(name + '_poste', 5, 150, (0, 0, 89), col, M_laton_b, eje='z'))
    hijo(esfera(name + '_remate', 7, (0, 0, 170), col, M_laton_b))
    brazo = vacio(name + '_brazo', (0, 0, 0.160), col); hijo(brazo); d['brazo'] = brazo
    hijo(caja(name + '_barra', (210, 7, 7), (0, -7, 0), col, M_laton_b, bisel=1.5), brazo)
    hijo(cil(name + '_perno', 3.2, 16, (0, -6, 0), col, M_acero_osc, eje='y'), brazo)
    for sg, nm in ((-1, 'izq'), (1, 'der')):
        pl = vacio(f'{name}_plato_{nm}', (sg * 0.100, -0.007, 0), col); hijo(pl, brazo); d['plato_' + nm] = pl
        hijo(cil(f'{name}_colgador_{nm}', 1.2, 78, (0, 0, -39), col, M_acero, eje='z', bisel=False), pl)
        hijo(revol(f'{name}_platillo_{nm}', [(0, -80), (34, -80), (38, -75), (40, -73)], col, M_laton_b, grosor=1.2, steps=48), pl)
    return d


def atomizador(name, col):
    """Frasco de perfume con atomizador. Origen: el centro de su base; rocía hacia +X. Devuelve dict: raiz, cabeza (se aprieta), boquilla."""
    d = {}; raiz = vacio(name, (0, 0, 0), col); d['raiz'] = raiz
    def hijo(o, p=None): o.parent = p or raiz; return o
    hijo(caja(name + '_frasco', (52, 30, 70), (0, 0, 35), col, M_vidrio_perf, bisel=7))
    hijo(caja(name + '_liquido', (44, 22, 44), (0, 0, 28), col, mat_alfa('perfume', (0.95, 0.5, 0.2), 0.7, luz=0.4), bisel=5))
    hijo(cil(name + '_collar', 9.5, 12, (0, 0, 76), col, M_oro, eje='z'))
    cab = vacio(name + '_cabeza', (0, 0, 0), col); hijo(cab); d['cabeza'] = cab
    hijo(cil(name + '_vastago', 3, 12, (0, 0, 86), col, M_oro, eje='z', bisel=False), cab)
    hijo(cil(name + '_boton', 8.5, 13, (0, 0, 97), col, M_oro, eje='z'), cab)
    hijo(cil(name + '_boquilla', 1.3, 2.2, (8.6, 0, 97), col, M_tinta, eje='x', bisel=False), cab)
    d['boquilla'] = Vector((9.5, 0, 97))
    return d


def jeringa(name, col):
    """Jeringa de 20 ml acostada sobre +X (la punta en el origen, viendo a −X). Devuelve dict: raiz, embolo (se jala hacia +X), liquido (escala x)."""
    d = {}; raiz = vacio(name, (0, 0, 0), col); d['raiz'] = raiz
    def hijo(o, p=None): o.parent = p or raiz; return o
    hijo(revol(name + '_barril', [(2.0, 0), (2.4, 12), (10.5, 16), (10.5, 96), (16, 96), (16, 98.5), (10.5, 98.5)], col, mat_alfa('jeringa_plastico', (0.80, 0.88, 0.95), 0.34, rough=0.08), steps=48, eje='x', grosor=0.9))
    for i in range(5): hijo(revol(f'{name}_marca_{i}', [(10.9, 26 + i * 14), (10.9, 26.8 + i * 14)], col, M_tinta, steps=32, eje='x', angulo=math.pi * 0.55, grosor=0.2))
    emb = vacio(name + '_embolo', (0.018, 0, 0), col); hijo(emb); d['embolo'] = emb
    hijo(revol(name + '_sello', [(0, 0), (8.6, 0), (9.9, 1.5), (9.9, 3.5), (8.8, 4.5), (9.9, 5.5), (9.9, 7.5), (0, 7.5)], col, M_hule, solido=True, steps=40, eje='x'), emb)
    hijo(caja(name + '_vastago_a', (96, 9, 1.6), (55.5, 0, 0), col, M_plast_blanco, bisel=0.5), emb)
    hijo(caja(name + '_vastago_b', (96, 1.6, 9), (55.5, 0, 0), col, M_plast_blanco, bisel=0.5), emb)
    hijo(revol(name + '_plato', [(0, 103), (13, 103), (13, 105.5), (0, 105.5)], col, M_plast_blanco, solido=True, steps=40, eje='x'), emb)
    liq = vacio(name + '_liquido', (0.016, 0, 0), col); hijo(liq); d['liquido'] = liq
    c = cil(name + '_liquido_c', 9.6, 1.0, (0.5, 0, 0), col, M_gasolina, eje='x', bisel=False); hijo(c, liq)
    liq.scale.x = 2.0
    return d


def pedalier(name, col, esc=0.42):
    """Pedales de bici (a escala): plato, dos bielas y dos pedales. El eje va por Y. Devuelve dict: raiz, giro (gira sobre Y), pedales [2], largo."""
    d = {}; raiz = vacio(name, (0, 0, 0), col); d['raiz'] = raiz; L = 170 * esc; d['largo'] = L
    def hijo(o, p=None): o.parent = p or raiz; return o
    g = vacio(name + '_giro', (0, 0, 0), col); hijo(g); d['giro'] = g
    hijo(cil(name + '_eje', 9 * esc, 150 * esc, (0, 0, 0), col, M_acero, eje='y'), g)
    hijo(toro(name + '_plato', 92 * esc, 6 * esc, (0, 30 * esc, 0), col, M_rin, rot=(D2R(90), 0, 0), seg=48), g)
    hijo(cil(name + '_plato_centro', 34 * esc, 8 * esc, (0, 30 * esc, 0), col, M_rin, eje='y'), g)
    for k in range(5):
        a = 72 * k; hijo(caja(f'{name}_rayo_{k}', (90 * esc, 4 * esc, 12 * esc), (45 * esc * math.cos(D2R(a)), 30 * esc, 45 * esc * math.sin(D2R(a))), col, M_rin, bisel=0.5, rot=(0, -D2R(a), 0)), g)
    peds = []
    for sg in (1, -1):
        hijo(caja(f'{name}_biela_{sg}', (22 * esc, 14 * esc, L + 22 * esc), (0, sg * 62 * esc, sg * L / 2), col, M_tapa_am, bisel=1.2), g)
        p = vacio(f'{name}_pedal_{sg}', (0, sg * 105 * esc * MM, sg * L * MM), col); hijo(p, g); peds.append(p)
        hijo(caja(f'{name}_pedal_c_{sg}', (95 * esc, 70 * esc, 18 * esc), (0, 0, 0), col, M_plast_negro, bisel=1.5), p)
    d['pedales'] = peds
    # el cuadro: un tubo que baja al eje, para que no flote
    hijo(tubo(name + '_cuadro', [(-0.0, 0, 0), (-150 * esc, 0, 300 * esc)], 14 * esc, col, M_carro, lados=16))
    hijo(tubo(name + '_cuadro2', [(0, 0, 0), (260 * esc, 0, 30 * esc)], 11 * esc, col, M_carro, lados=16))
    hijo(caja(name + '_soporte', (60 * esc, 220 * esc, 8), (0, 0, -(L + 60 * esc)), col, M_acero_osc, bisel=2))
    hijo(cil(name + '_poste', 8 * esc, L + 60 * esc, (0, 0, -(L + 60 * esc) / 2), col, M_acero_osc, eje='z', bisel=False))
    return d


def bascula(name, col):
    """Báscula de cocina con pantalla. Origen: el centro de su base; el plato queda a 30 mm. Devuelve dict: raiz, pantalla (punto para los números)."""
    d = {}; raiz = vacio(name, (0, 0, 0), col); d['raiz'] = raiz
    def hijo(o, p=None): o.parent = p or raiz; return o
    hijo(caja(name + '_cuerpo', (170, 200, 22), (0, 0, 11), col, M_hueso, bisel=6))
    hijo(revol(name + '_plato', [(0, 24), (78, 24), (80, 26), (80, 29), (0, 30)], col, M_inox, solido=True, steps=64)).location = Vector((0, 22, 0)) * MM
    hijo(caja(name + '_pantalla', (84, 30, 2), (0, -78, 22.6), col, M_display, bisel=0.8))
    d['pantalla'] = Vector((0, -78, 24.2))
    return d




