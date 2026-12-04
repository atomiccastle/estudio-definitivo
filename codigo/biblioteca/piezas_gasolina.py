# BIBLIOTECA DEL CANAL · piezas reales de «La gasolina de tu carro» (método AnyMachine: cada pieza real es su propio objeto, con su nombre).
# Medidas en mm (se pasan a metros con MM). Referencias: ref/LEEME.txt (fotos reales de Wikimedia Commons).
#   import piezas_gasolina as PG      (después de nueva_escena(): al importarse crea sus materiales)
#
# EL MOTOR (un cilindro, en corte como los motores de escuela). Origen: el centro del cigüeñal. El cigüeñal corre por Y
# (hacia la cámara), el pistón sube y baja por Z, la admisión queda a la izquierda (−X) y el escape a la derecha (+X).
#   Cigüeñal: radio del codo 40 → carrera 80. Biela: 135 entre centros. Cilindro: 82 de diámetro.
#   Pistón: 32 del perno a la cabeza. Tapa del bloque en z = 208. Cámara en forma de techo de 16 de alto:
#   con eso la mezcla se aprieta unas 10 veces (como en la fuente: de 8 a 12).
#   Dos válvulas inclinadas 21° con su resorte, su botador y su árbol de levas (gira a la mitad que el cigüeñal).
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from ayudas import *
from formas import *

R_CIG, L_BIELA, R_CIL, ALTO_PISTON = 40.0, 135.0, 41.0, 32.0
Z_TAPA = R_CIG + L_BIELA + ALTO_PISTON + 1.0          # 208: donde el bloque se junta con la cabeza
TECHO = 16.0                                          # alto de la cámara de combustión
ANG_V = math.atan2(TECHO, R_CIL)                      # inclinación de las válvulas (21.3°)
ALZA = 9.0                                            # cuánto abre una válvula
Z_CABEZA = Z_TAPA + 88.0                              # cara de arriba de la cabeza
D_LEVA = 130.0                                        # del asiento de la válvula al centro de su árbol de levas

# ---------------------------------------------------------------- materiales
M_alu = mat('aluminio_fundido', (0.60, 0.61, 0.62), 0.45, metal=1.0, bump=True, bump_scale=420, bump_strength=0.06)
M_corte = mat('cara_del_corte', (0.050, 0.075, 0.165), 0.42, coat=0.3)          # la cara del corte va pintada (azul pizarra del canal; el rojo no se usa)
M_acero = mat('acero', (0.56, 0.57, 0.59), 0.24, metal=1.0)
M_acero_osc = mat('acero_oscuro', (0.13, 0.13, 0.14), 0.36, metal=1.0)
M_piston = mat('aluminio_piston', (0.78, 0.78, 0.79), 0.28, metal=1.0)
M_anillo = mat('anillo_piston', (0.06, 0.06, 0.07), 0.3, metal=1.0)
M_biela = mat('acero_forjado', (0.33, 0.34, 0.36), 0.42, metal=1.0, bump=True, bump_scale=300, bump_strength=0.05)
M_resorte = mat('resorte', (0.50, 0.52, 0.56), 0.22, metal=1.0)
M_ceramica = mat('ceramica_blanca', (0.90, 0.90, 0.87), 0.22, coat=0.7)
M_plast_negro = mat('plastico_negro', (0.018, 0.018, 0.02), 0.45)
M_plast_gris = mat('plastico_gris', (0.42, 0.43, 0.44), 0.5)
M_plast_blanco = mat('plastico_blanco', (0.82, 0.82, 0.78), 0.5)
M_hule = mat('hule', (0.012, 0.012, 0.013), 0.75)
M_laton = mat('laton', (0.80, 0.56, 0.20), 0.3, metal=1.0)
M_inox = mat('inoxidable', (0.62, 0.59, 0.55), 0.34, metal=1.0, bump=True, bump_scale=120, bump_strength=0.04)
M_tanque = mat('tanque_plastico', (0.02, 0.021, 0.024), 0.5, bump=True, bump_scale=500, bump_strength=0.05)
M_etiqueta = mat('etiqueta_hueso', (0.58, 0.53, 0.45), 0.6)
M_tapa_am = mat('tapa_amarilla', AMARILLO, 0.4)
M_blanco = mat('letra_blanca', (0.92, 0.92, 0.90), 0.5)
M_tinta = mat('tinta', TINTA, 0.5)
M_carro = mat('pintura_carro', (0.075, 0.115, 0.30), 0.3, coat=1.0)
M_llanta = mat('llanta', (0.012, 0.012, 0.013), 0.8)
M_rin = mat('rin', (0.72, 0.73, 0.75), 0.25, metal=1.0)
M_vidrio_osc = mat('vidrio_oscuro', (0.015, 0.02, 0.03), 0.06, coat=1.0)
M_faro = mat_luz('faro', (1.0, 0.95, 0.8), 1.5)
M_calavera = mat_luz('calavera', (0.9, 0.04, 0.03), 1.0)
M_madera_c = mat_madera('madera_clara', (0.55, 0.38, 0.20), (0.70, 0.52, 0.30), scale=14.0)
M_piel_bota = mat('tenis', (0.85, 0.85, 0.83), 0.6)
M_mezclilla = mat('mezclilla', (0.012, 0.03, 0.10), 0.9)
M_vidrio_perf = mat('vidrio_perfume', (0.85, 0.45, 0.55), 0.08, coat=1.0)
M_oro = mat('dorado', (0.95, 0.68, 0.25), 0.25, metal=1.0)








M_gasolina = mat_alfa('gasolina', (0.95, 0.50, 0.04), 0.62, rough=0.05, luz=0.35)
M_transp = mat_alfa('plastico_transparente', (0.85, 0.9, 0.95), 0.16, rough=0.05)
M_fantasma = mat_alfa('carro_fantasma', (0.30, 0.42, 0.75), 0.16, rough=0.55)








def eje_valvula(sg):
    """Asiento (centro) y dirección hacia afuera de una válvula. sg = −1 admisión (izquierda), +1 escape (derecha)."""
    return Vector((sg * R_CIL / 2, 0, Z_TAPA + TECHO / 2)), Vector((sg * math.sin(ANG_V), 0, math.cos(ANG_V)))


def z_perno(theta):
    """Altura del perno del pistón (mm sobre el centro del cigüeñal) con el codo a theta grados del punto más alto."""
    a = D2R(theta); return R_CIG * math.cos(a) + math.sqrt(L_BIELA ** 2 - (R_CIG * math.sin(a)) ** 2)


def ang_biela(theta):
    """Cuánto se ladea la biela (grados alrededor de Y) con el codo a theta grados."""
    return math.degrees(math.asin(R_CIG * math.sin(D2R(theta)) / L_BIELA))


def _env(d, medio):
    d = (d + 360.0) % 720.0 - 360.0
    return ALZA * math.cos(D2R(90.0 * d / medio)) ** 2 if abs(d) < medio else 0.0


def alza_admision(theta):
    """Abre un poco antes de que el pistón empiece a bajar y cierra cuando ya empezó a subir (como en un motor real)."""
    return _env(theta % 720.0 - 105.0, 125.0)


def alza_escape(theta):
    """Abre un poco antes de que el pistón termine de bajar con la mezcla quemada y cierra apenas pasa el punto más alto."""
    return _env(theta % 720.0 - 620.0, 125.0)


# ---------------------------------------------------------------- el motor
def motor(name, col):
    """Devuelve un dict con las piezas. Todas cuelgan de d['raiz'] (el centro del cigüeñal)."""
    d = {}; raiz = vacio(name, (0, 0, 0), col); d['raiz'] = raiz
    def hijo(o, p=None): o.parent = p or raiz; return o
    corta = cortador(name + '_corta', (0.9, 0.5, 0.9), (0, -0.25, 0.15), M_corte, col)        # quita la mitad de enfrente (y < 0)

    # --- bloque: el cilindro arriba y la caja del cigüeñal abajo
    blk = box(name + '_bloque', (0.132, 0.112, (Z_TAPA - 60) * MM), (0, 0, (Z_TAPA + 60) / 2 * MM), col, M_alu, bevel=0.0025)
    car = box(name + '_caja_ciguenal', (0.196, 0.112, 0.172), (0, 0, -0.011), col, M_alu, bevel=0.004)
    carter = box(name + '_carter_aceite', (0.186, 0.104, 0.034), (0, 0, -0.113), col, M_acero_osc, bevel=0.006)
    hueco_cil = cylinder(name + '_hueco_cil', R_CIL * MM, 0.19, (0, 0, (Z_TAPA - 85) * MM), (0, 0, 0), M_alu, col, verts=96, bevel=False)
    hueco_cig = cylinder(name + '_hueco_cig', 0.074, 0.098, (0, 0, 0), (D2R(90), 0, 0), M_alu, col, verts=96, bevel=False)
    hueco_car = box(name + '_hueco_carter', (0.176, 0.094, 0.05), (0, 0, -0.103), col, M_alu)
    for o in (blk, car): cut(o, hueco_cil); cut(o, hueco_cig)
    cut(car, hueco_car); cut(carter, hueco_car)
    # aletas de refuerzo del bloque (detalle real de fundición)
    costillas = [hijo(caja(f'{name}_costilla_{i}', (3, 6, Z_TAPA - 70), (sg * 66.5, 30 + 0 * i, (Z_TAPA + 66) / 2), col, M_alu, bisel=0.8)) for i, sg in enumerate((-1, 1))]
    tapa_tras = hijo(caja(name + '_tapa_trasera', (150, 4, 150), (0, 57.5, -5), col, M_acero_osc, bisel=1.5))

    # --- cabeza: cámara en forma de techo, conductos de admisión y de escape, y el pozo de la bujía
    cab = box(name + '_cabeza', (0.152, 0.112, (Z_CABEZA - Z_TAPA) * MM), (0, 0, (Z_CABEZA + Z_TAPA) / 2 * MM), col, M_alu, bevel=0.0025)
    camara = prisma_y(name + '_camara', [(-R_CIL, Z_TAPA - 1), (R_CIL, Z_TAPA - 1), (0, Z_TAPA + TECHO)], -R_CIL, R_CIL, col, M_alu)
    cut(cab, camara)
    conductos = {}
    for sg, nm in ((-1, 'admision'), (1, 'escape')):
        S, u = eje_valvula(sg)
        pts = suave([tuple(S - u * 4), tuple(S + u * 12), (sg * 47, 0, Z_TAPA + 40), (sg * 64, 0, Z_TAPA + 49), (sg * 82, 0, Z_TAPA + 52)], n=8)
        c = tubo(f'{name}_conducto_{nm}', [tuple(p) for p in pts], 12.5, col, M_alu, lados=24); cut(cab, c); conductos[nm] = c
    pozo = cylinder(name + '_pozo_bujia', 0.0115, 0.06, (0, 0, (Z_CABEZA - 26) * MM), (0, 0, 0), M_alu, col, verts=48, bevel=False)
    rosca = cylinder(name + '_rosca_bujia', 0.0071, 0.05, (0, 0, (Z_TAPA + TECHO + 15) * MM), (0, 0, 0), M_alu, col, verts=32, bevel=False)
    cut(cab, pozo); cut(cab, rosca)
    for o in (blk, car, carter, cab): cut(o, corta); hijo(o)
    d.update(bloque=blk, caja=car, carter=carter, cabeza=cab)
    d['_cortadores'] = [hueco_cil, hueco_cig, hueco_car, camara, pozo, rosca, corta] + list(conductos.values())
    for c in d['_cortadores']: c.parent = raiz

    # --- múltiple de admisión (tubo en corte) y tubo de escape hasta la salida
    def tubo_corte(nm, pts, r_ext, r_int, m):
        a = tubo(nm, [tuple(p) for p in pts], r_ext, col, m, lados=28); b = tubo(nm + '_hueco', [tuple(p) for p in suave([pts[0] + (pts[0] - pts[1]) * 0.2] + list(pts) + [pts[-1] + (pts[-1] - pts[-2]) * 0.2], n=1)], r_int, col, m, lados=24)
        cut(a, b); cut(a, corta); d['_cortadores'].append(b); b.parent = raiz; return hijo(a)
    P_adm = [Vector(p) for p in suave([(-76, 0, Z_TAPA + 52), (-100, 0, Z_TAPA + 55), (-140, 0, Z_TAPA + 66), (-185, 0, Z_TAPA + 96), (-205, 0, Z_TAPA + 150)], n=8)]
    d['multiple'] = tubo_corte(name + '_multiple_admision', P_adm, 16.5, 12.5, M_plast_negro)
    P_esc = [Vector(p) for p in suave([(76, 0, Z_TAPA + 52), (100, 0, Z_TAPA + 50), (135, 0, Z_TAPA + 30), (150, 0, Z_TAPA - 20), (150, 0, Z_TAPA - 70)], n=8)]
    d['tubo_escape'] = tubo_corte(name + '_tubo_escape', P_esc, 16.0, 12.5, M_inox)
    d['P_adm'], d['P_esc'] = P_adm, P_esc
    for sg, nm in ((-1, 'brida_admision'), (1, 'brida_escape')):
        hijo(caja(f'{name}_{nm}', (5, 46, 46), (sg * 78.5, 26, Z_TAPA + 52), col, M_acero_osc if sg > 0 else M_plast_negro, bisel=1.2))

    # --- cigüeñal: dos muñones, dos contrapesos y la muñequilla del codo (gira alrededor de Y)
    cig = vacio(name + '_ciguenal', (0, 0, 0), col); hijo(cig); d['ciguenal'] = cig
    hijo(cil(name + '_munon', 23, 44, (0, 44, 0), col, M_acero, eje='y'), cig)
    contorno = arco(0, R_CIG, 27, 180, 0, 14) + arco(0, 0, 58, -18, -162, 22)
    hijo(perfil_xz(name + '_contrapeso', [contorno], col, M_biela, 12, bisel=1.0, y=16.5), cig)
    hijo(cil(name + '_munequilla', 21, 24, (0, 0, R_CIG), col, M_acero, eje='y'), cig)
    hijo(cil(name + '_munequilla_marca', 6, 1.2, (0, -12.4, R_CIG), col, M_tapa_am, eje='y', bisel=False), cig)   # marca amarilla: se ve que gira

    # --- pistón (con sus 3 anillos y su perno) y biela
    pis = vacio(name + '_piston', (0, 0, z_perno(0) * MM), col); hijo(pis); d['piston'] = pis
    perf = [(0, 32), (40.4, 32), (40.4, 29.3), (38.6, 29.3), (38.6, 26.9), (40.4, 26.9), (40.4, 24.3), (38.6, 24.3), (38.6, 21.9), (40.4, 21.9), (40.4, 18.6), (38.6, 18.6),
            (38.6, 15.6), (40.4, 15.6), (40.4, -27), (38.5, -29), (35.5, -29), (35.5, 13), (30, 22), (0, 24)]
    cuerpo = hijo(revol(name + '_piston_cuerpo', perf, col, M_piston, solido=True, steps=96), pis); d['piston_cuerpo'] = cuerpo
    for i, z in enumerate((28.1, 23.1, 17.1)):
        hijo(toro(f'{name}_anillo_{i}', 39.5, 1.15, (0, 0, z), col, M_anillo, seg=96), pis)
    hijo(cil(name + '_perno', 9.5, 66, (0, 0, 0), col, M_acero, eje='y'), pis)
    x_c = math.sqrt(27.5 ** 2 - 11.5 ** 2)
    # (el arco de abajo va del lado derecho de la barra, por debajo, hasta su lado izquierdo)
    a_ini = math.degrees(math.atan2(x_c, 11.5)); a_fin = 180.0 - a_ini - 360.0
    fuera = arco(0, 0, 14.5, 232.5, -52.5, 20) + arco(0, -L_BIELA, 27.5, a_ini, a_fin, 30)
    bie = perfil_xz(name + '_biela', [fuera, arco(0, 0, 9.6, 0, 360, 24)[:-1], arco(0, -L_BIELA, 21.1, 0, 360, 32)[:-1]], col, M_biela, 17, bisel=1.6)
    hijo(bie, pis); d['biela'] = bie
    for sg in (-1, 1):                                                         # los dos tornillos de la tapa de la biela
        hijo(cil(f'{name}_tornillo_biela_{sg}', 3.2, 16, (sg * 24.5, 0, -L_BIELA - 3), col, M_acero_osc, eje='z'), bie)

    # --- válvulas: plato y vástago, resorte, platillo, botador y su árbol de levas
    for sg, nm in ((-1, 'admision'), (1, 'escape')):
        S, u = eje_valvula(sg)
        guia = vacio(f'{name}_guia_{nm}', S * MM, col); orienta(guia, u, (0, 1, 0)); hijo(guia)
        val = hijo(revol(f'{name}_valvula_{nm}', [(0, -1.6), (16, -1.6), (16, 0.2), (14.2, 1.6), (6, 8), (3.4, 15), (3.0, 22), (3.0, 109), (0, 109)], col, M_acero, solido=True, steps=48), guia)
        hijo(cil(f'{name}_platillo_{nm}', 12, 3, (0, 0, 107), col, M_acero_osc, eje='z'), val)
        hijo(cil(f'{name}_botador_{nm}', 13.5, 6, (0, 0, 112.6), col, M_acero, eje='z'), val)
        res = tubo(f'{name}_resorte_{nm}', helice(10.2, 19.5, 4.5, eje='z', n=18), 1.5, col, M_resorte, lados=8); hijo(res, guia); res.location = (0, 0, 86 * MM)
        hijo(cil(f'{name}_asiento_resorte_{nm}', 13, 2.5, (0, 0, 85), col, M_acero_osc, eje='z'), guia)
        C = S + u * D_LEVA
        leva = vacio(f'{name}_arbol_{nm}', C * MM, col); hijo(leva)
        hijo(cil(f'{name}_arbol_eje_{nm}', 9, 100, (0, 16, 0), col, M_acero, eje='y'), leva)
        lob = [(r * math.sin(D2R(a)), -r * math.cos(D2R(a))) for a in range(0, 360, 5) for r in [14.2 + _env(a * 2 if a <= 180 else (a - 360) * 2, 125.0)]]
        hijo(perfil_xz(f'{name}_leva_{nm}', [lob], col, M_acero, 15, bisel=0.8), leva)
        hijo(cil(f'{name}_engrane_{nm}', 24, 8, (0, 62, 0), col, M_plast_negro, eje='y', verts=40), leva)
        hijo(cil(f'{name}_leva_marca_{nm}', 2.2, 15.6, (0, 0, -17.5), col, M_tapa_am, eje='y', bisel=False), leva)
        hijo(caja(f'{name}_soporte_arbol_{nm}', (30, 14, 34), (C.x, 46, C.z - 14), col, M_alu, bisel=1.5))
        d['guia_' + nm], d['valvula_' + nm], d['resorte_' + nm], d['leva_' + nm] = guia, val, res, leva
    return d


def bujia(name, col):
    """Bujía de verdad: aislador blanco con costillas, tuerca hexagonal, rosca, electrodo del centro y el de tierra en «J».
    El origen es la punta del electrodo del centro; la bujía sube por +z."""
    piv = vacio(name, (0, 0, 0), col)
    def hijo(o): o.parent = piv; return o
    rosca = [(0, 3.0)] + [(6.9 if i % 2 else 6.3, 3.0 + i * 0.75) for i in range(26)] + [(6.9, 22.5), (9.5, 23.5), (0, 23.5)]
    hijo(revol(name + '_rosca', rosca, col, M_acero, solido=True, steps=48))
    hijo(cylinder(name + '_hexagono', 0.0108, 0.012, (0, 0, 0.0295), (0, 0, 0), M_acero, col, verts=6))
    cer = [(0, 35), (7.2, 35), (7.2, 39), (6.2, 40.5)] + [p for i in range(5) for p in ((5.9, 41.5 + i * 4.2), (6.6, 43.0 + i * 4.2), (5.9, 44.5 + i * 4.2))] + [(4.6, 64), (0, 64)]
    hijo(revol(name + '_aislador', cer, col, M_ceramica, solido=True, steps=48))
    hijo(revol(name + '_terminal', [(0, 64), (2.6, 64), (2.6, 66), (3.3, 67), (3.3, 72), (0, 72.6)], col, M_acero, solido=True, steps=32))
    hijo(revol(name + '_aislador_punta', [(0, 1.2), (2.2, 1.2), (3.6, 4.6), (0, 4.6)], col, M_ceramica, solido=True, steps=32))
    hijo(cil(name + '_electrodo_centro', 0.9, 3.4, (0, 0, 0.5), col, M_acero_osc, eje='z', bisel=False))
    hijo(tubo(name + '_electrodo_tierra', [tuple(p) for p in suave([(6.0, 0, 3.0), (6.0, 0, -0.6), (5.0, 0, -2.0), (2.5, 0, -2.2), (-0.6, 0, -2.2)], n=6)], 1.05, col, M_acero_osc, lados=8))
    return piv


def inyector(name, col):
    """Inyector de gasolina: punta con la boquilla, anillos de hule, cuerpo de acero, conector de plástico y entrada de arriba.
    El origen es la boquilla; el inyector sube por +z."""
    piv = vacio(name, (0, 0, 0), col)
    def hijo(o): o.parent = piv; return o
    hijo(revol(name + '_cuerpo', [(0, 0), (2.6, 0), (3.6, 1.2), (3.6, 8), (5.2, 9), (5.2, 13.5), (7.6, 14.5), (7.6, 36), (9.2, 37), (9.2, 52), (6.4, 53.5), (6.4, 66), (5.0, 67), (0, 67)], col, M_acero, solido=True, steps=48))
    hijo(revol(name + '_bobina', [(7.7, 20), (9.6, 20.6), (9.6, 35.4), (7.7, 36)], col, M_plast_negro, steps=48))
    for i, z in enumerate((11.2, 61.5)): hijo(toro(f'{name}_anillo_hule_{i}', 6.0 if i == 0 else 7.0, 1.7, (0, 0, z), col, M_hule, seg=40))
    hijo(caja(name + '_conector', (9, 15, 12), (0, -14.5, 45), col, M_plast_gris, bisel=1.5))
    hijo(caja(name + '_conector_boca', (10.5, 5, 13.5), (0, -23, 45), col, M_plast_negro, bisel=1.0))
    return piv


# ---------------------------------------------------------------- el tanque y su bomba
def tanque(name, col, ancho=340.0, fondo=180.0, alto=150.0):
    """Un tramo del tanque de plástico, en corte, con la gasolina y el módulo de la bomba adentro.
    Origen: el centro del fondo del tanque. Devuelve dict: raiz, gasolina (su escala z es el nivel), bomba, motorcito…"""
    d = {}; raiz = vacio(name, (0, 0, 0), col); d['raiz'] = raiz
    def hijo(o, p=None): o.parent = p or raiz; return o
    corta = cortador(name + '_corta', (0.9, 0.5, 0.6), (0, -0.25, 0.1), M_plast_gris, col)
    cas = box(name + '_casco', (ancho * MM, fondo * MM, alto * MM), (0, 0, alto / 2 * MM), col, M_tanque, bevel=0.02)
    hue = box(name + '_hueco', ((ancho - 9) * MM, (fondo - 9) * MM, (alto - 9) * MM), (0, 0, alto / 2 * MM), col, M_tanque, bevel=0.017)
    cut(cas, hue); cut(cas, corta); hijo(cas); d['casco'] = cas
    for i in range(5):                                                         # costillas del tanque (las de verdad las traen para no abombarse)
        hijo(caja(f'{name}_costilla_{i}', (10, fondo * 0.46, 3), (-ancho / 2 + 50 + i * (ancho - 100) / 4, fondo * 0.25, alto + 0.6), col, M_tanque, bisel=1.2))
    for sg in (-1, 1): hijo(caja(f'{name}_cinta_{sg}', (16, fondo * 0.5 + 4, 2), (sg * ancho * 0.36, fondo * 0.25 + 1, alto + 2.6), col, M_acero_osc, bisel=0.6))
    gas = box(name + '_gasolina', ((ancho - 12) * MM, (fondo / 2 - 6) * MM, MM), (0, 0, 0), col, M_gasolina)
    gas.data.transform(Matrix.Translation((0, 0, 0.5 * MM)))                    # su origen queda en el fondo: la escala z es el nivel en mm
    piv_g = vacio(name + '_nivel', (0, (fondo / 4 - 2.5) * MM, 5 * MM), col); hijo(piv_g); gas.parent = piv_g
    d['gasolina'] = piv_g; piv_g.scale.z = 95.0                                # nivel en mm sobre el fondo de adentro
    # marcas de nivel en la pared de atrás: E, 1/4, 1/2, 3/4, F
    alto_in = alto - 12.0
    for txt, f in (('E', 0.04), ('¼', 0.25), ('½', 0.5), ('¾', 0.75), ('F', 0.96)):
        z = 6 + alto_in * f
        hijo(caja(f'{name}_marca_{txt}', (26 if txt in 'EF¼' else 16, 1.2, 1.6), (-ancho / 2 + 34, fondo / 2 - 5.6, z), col, M_blanco, bisel=0.2))
        hijo(texto3d(f'{name}_letra_{txt}', txt, 13, (-ancho / 2 + 62, fondo / 2 - 5.8, z), col, M_blanco, rot=(D2R(90), 0, 0), extrude=0.4))
    # módulo de la bomba, como el de verdad (ref/usuario_modulo_de_combustible.jpg y ref/usuario_tanque_por_dentro.jpg):
    # tapa con la salida y el conector, dos varillas con resorte, tubería corrugada, el depósito abajo con la bomba eléctrica adentro,
    # y el sensor de nivel con su brazo y su flotador.
    bom = vacio(name + '_bomba', (0.035, 0, 0), col); hijo(bom); d['bomba'] = bom
    vaso = revol(name + '_bomba_deposito', [(0, 9), (28, 9), (30, 11), (30, 70), (31.5, 71.5), (31.5, 74)], col, M_plast_blanco, steps=64); s = vaso.modifiers.new('grosor', 'SOLIDIFY'); s.thickness = 2.4 * MM
    cut(vaso, corta); hijo(vaso, bom)
    mot = vacio(name + '_bomba_motor', (0, 0, 0), col); hijo(mot, bom); d['motorcito'] = mot
    hijo(revol(name + '_motorcito', [(0, 20), (15, 20), (16.5, 21.5), (16.5, 78), (15, 80), (0, 80)], col, M_acero, solido=True, steps=64), mot)
    hijo(revol(name + '_motorcito_tapa', [(0, 80), (14, 80), (14, 86), (6, 88), (6, 92), (0, 92)], col, M_plast_negro, solido=True, steps=48), mot)
    hijo(revol(name + '_motorcito_entrada', [(0, 13), (8, 13), (9.5, 20), (0, 20)], col, M_laton, solido=True, steps=48), mot)
    for i, sx in enumerate((-8, 8)): hijo(cil(f'{name}_motorcito_borne_{i}', 1.6, 6, (sx, 7, 89), col, M_laton, eje='z', bisel=False), mot)
    hijo(caja(name + '_filtro_malla', (58, 40, 7), (4, 0, 6.5), col, mat('malla_filtro', (0.80, 0.78, 0.66), 0.9, bump=True, bump_scale=900, bump_strength=0.5), bisel=3), bom)
    # tapa (brida) con su anillo de cierre, la salida de combustible (codo amarillo) y el conector
    hijo(revol(name + '_brida', [(0, alto - 3), (44, alto - 3), (44, alto + 2), (40, alto + 4), (24, alto + 4), (22, alto + 9), (0, alto + 9)], col, M_plast_blanco, solido=True, steps=64), bom)
    hijo(revol(name + '_anillo_cierre', [(44.5, alto - 0.5), (50, alto - 0.5), (50, alto + 2.5), (44.5, alto + 2.5)], col, M_acero_osc, solido=True, steps=64), bom)
    hijo(revol(name + '_salida_codo', [(4.6, alto + 8), (7.2, alto + 8), (7.2, alto + 11), (6.2, alto + 12), (6.2, alto + 17), (4.6, alto + 17)], col, M_tapa_am, solido=True, steps=32), bom).location = Vector((-14, 0, 0)) * MM
    hijo(revol(name + '_retorno', [(0, alto + 8), (4.2, alto + 8), (4.2, alto + 19), (3.4, alto + 21), (0, alto + 21)], col, M_plast_negro, solido=True, steps=24), bom).location = Vector((8, 12, 0)) * MM
    # dos varillas con resorte: empujan el depósito contra el fondo del tanque
    for sg in (-1, 1):
        hijo(cil(f'{name}_varilla_{sg}', 2.2, alto - 3 - 64, (sg * 23, 14, (alto - 3 + 64) / 2), col, M_acero, eje='z', bisel=False), bom)
        hijo(caja(f'{name}_oreja_{sg}', (12, 10, 8), (sg * 25, 14, 68), col, M_plast_blanco, bisel=1.5), bom)
        res = tubo(f'{name}_resorte_varilla_{sg}', helice(4.8, alto - 12 - 74, 13, eje='z', n=14), 0.95, col, M_resorte, lados=6); hijo(res, bom); res.location = Vector((sg * 23, 14, 74)) * MM
    # tubería corrugada de la bomba a la salida (por dentro corre la gasolina)
    P_tub = [tuple(p) for p in suave([(0, 0, 92), (0, 0, 104), (-7, 0, 122), (-14, 0, alto - 8), (-14, 0, alto + 6), (-14, 0, alto + 18)], n=8)]
    hijo(tubo(name + '_tubo_salida', P_tub, 3.9, col, M_plast_negro, lados=12), bom)
    for i, p in enumerate(P_tub[2:-12]):
        if i % 2 == 0: hijo(toro(f'{name}_corruga_{i}', 4.5, 1.0, p, col, M_plast_gris, seg=20), bom)
    # conector y cables (de la tapa bajan a la bomba)
    hijo(caja(name + '_conector_luz', (18, 13, 11), (18, -8, alto + 13), col, M_plast_negro, bisel=1.5), bom)
    for i, (c_, off) in enumerate((((0.55, 0.03, 0.03), -3.5), ((0.02, 0.02, 0.02), 3.5))):
        m_c = mat(f'forro_cable_{i}', c_, 0.5)
        hijo(tubo(f'{name}_cable_{i}', [tuple(p) for p in suave([(18 + off, -8, alto + 18), (20 + off, -10, alto + 38), (44 + off, 20, alto + 34), (76 + off, 60, alto + 8)], n=6)], 1.5, col, m_c, lados=8), bom)
        hijo(tubo(f'{name}_cable_bomba_{i}', [tuple(p) for p in suave([(18 + off, 4, alto - 3), (20 + off, 8, 128), (12 + off * 2, 9, 104), (off * 2.3, 7, 92)], n=6)], 1.1, col, m_c, lados=8), bom)
    # sensor de nivel: tarjeta en el costado del depósito, brazo de alambre y flotador (la boya)
    hijo(caja(name + '_sensor_nivel', (6, 16, 30), (-33.5, 10, 50), col, M_plast_negro, bisel=1.2), bom)
    flo = vacio(name + '_brazo_flotador', (-0.037, 0.010, 0.052), col); hijo(flo, bom); d['flotador'] = flo
    hijo(tubo(name + '_brazo_alambre', [(0, 0, 0), (-6, 0, 0), (-80, 0, 0), (-80, -7, 0)], 1.2, col, M_acero, lados=8), flo)
    hijo(caja(name + '_flotador', (36, 20, 15), (-90, -2, 0), col, M_plast_negro, bisel=5), flo)
    # boca de llenado en el costado del tanque
    hijo(toro(name + '_boca_llenado', 17, 4, (-ancho / 2 - 1, fondo * 0.22, alto * 0.62), col, M_tanque, rot=(0, D2R(90), 0), seg=40))
    hijo(cil(name + '_boca_fondo', 15, 3, (-ancho / 2, fondo * 0.22, alto * 0.62), col, M_plast_negro, eje='x', bisel=False))
    d['salida'] = Vector((0.035 - 0.014, 0, (alto + 18) * MM)); d['alto'] = alto; d['alto_in'] = alto_in; d['_cortadores'] = [hue, corta]
    for c in d['_cortadores']: c.parent = raiz
    return d


# ---------------------------------------------------------------- el catalizador
def catalizador(name, col, largo=150.0, r=50.0, r_tubo=16.0):
    """Lata de acero inoxidable con un cono a cada lado, en corte, con el panal de cerámica adentro. Su eje es X; el origen, su centro."""
    d = {}; raiz = vacio(name, (0, 0, 0), col); d['raiz'] = raiz
    corta = cortador(name + '_corta', (0.6, 0.3, 0.3), (0, -0.15, 0), M_inox, col)
    L2 = largo / 2
    perf = [(r_tubo, -L2 - 75), (r_tubo, -L2 - 42), (r, -L2), (r + 1.5, -L2 + 4), (r, -L2 + 8), (r, L2 - 8), (r + 1.5, L2 - 4), (r, L2), (r_tubo, L2 + 42), (r_tubo, L2 + 75)]
    lata = revol(name + '_lata', perf, col, M_inox, grosor=2.4, steps=72, eje='x'); cut(lata, corta); lata.parent = raiz
    m_pan = mat_panal(); corta_p = cortador(name + '_corta_panal', (0.6, 0.3, 0.3), (0, -0.15, 0), m_pan, col)
    pan = revol(name + '_panal', [(0, -L2 + 14), (r - 4.5, -L2 + 14), (r - 4.5, L2 - 14), (0, L2 - 14)], col, m_pan, solido=True, steps=72, eje='x'); cut(pan, corta_p); pan.parent = raiz
    malla = revol(name + '_colchon', [(r - 4.5, -L2 + 12), (r - 1.4, -L2 + 12), (r - 1.4, L2 - 12), (r - 4.5, L2 - 12)], col, mat('colchon', (0.75, 0.74, 0.70), 0.95, bump=True, bump_scale=700, bump_strength=0.5), solido=True, steps=72, eje='x')
    cut(malla, corta); malla.parent = raiz
    d.update(lata=lata, panal=pan); d['_cortadores'] = [corta, corta_p]; d['largo'] = largo + 150; corta.parent = raiz; corta_p.parent = raiz
    return d


# ---------------------------------------------------------------- el carro (a escala 1:8) y las garrafas
def carro(name, col, m_cuerpo=None, interior=True):
    """Carrito de 50 cm (escala 1:8) con el frente hacia +X. Origen: el piso, al centro. Devuelve dict: raiz, cuerpo, llantas, tanque, motor…"""
    d = {}; raiz = vacio(name, (0, 0, 0), col); d['raiz'] = raiz
    def hijo(o, p=None): o.parent = p or raiz; return o
    RLL, XE = 41.0, 152.0
    silueta = ([(-246, 34), (-251, 60), (-248, 96), (-236, 118), (-206, 146), (-176, 161), (-120, 167), (20, 166), (56, 158), (112, 121), (150, 112), (214, 103), (243, 88), (251, 62), (247, 34)]
               + [(XE + 62, 30)] + arco(XE, RLL, 56, 0, 180, 18) + [(XE - 62, 30), (-XE + 62, 30)] + arco(-XE, RLL, 56, 0, 180, 18) + [(-XE - 62, 30)])
    cuerpo = perfil_xz(name + '_carroceria', [silueta], col, m_cuerpo or M_carro, 196, bisel=8); hijo(cuerpo); d['cuerpo'] = cuerpo
    if m_cuerpo is None:
        vent = [(-196, 126), (-170, 152), (-118, 157), (-32, 157), (-32, 122)]; vent2 = [(-22, 157), (18, 156), (48, 150), (92, 122), (-22, 122)]
        for sg in (-1, 1):
            hijo(perfil_xz(f'{name}_ventana_tras_{sg}', [vent], col, M_vidrio_osc, 2.0, bisel=0.5, y=sg * 97.6))
            hijo(perfil_xz(f'{name}_ventana_del_{sg}', [vent2], col, M_vidrio_osc, 2.0, bisel=0.5, y=sg * 97.6))
            hijo(caja(f'{name}_manija_{sg}', (16, 2.2, 3.4), (-44, sg * 98.4, 110), col, M_rin, bisel=0.8))
            hijo(caja(f'{name}_faro_{sg}', (10, 34, 14), (243, sg * 62, 80), col, M_faro, bisel=3))
            hijo(caja(f'{name}_calavera_{sg}', (8, 30, 16), (-247, sg * 64, 96), col, M_calavera, bisel=3))
            hijo(caja(f'{name}_espejo_{sg}', (12, 10, 9), (86, sg * 102, 124), col, m_cuerpo or M_carro, bisel=2.5))
        hijo(caja(name + '_parrilla', (4, 120, 16), (250.5, 0, 56), col, M_plast_negro, bisel=1.5))
        hijo(caja(name + '_defensa_tras', (6, 170, 14), (-250, 0, 48), col, M_plast_negro, bisel=2.5))
        hijo(caja(name + '_parabrisas', (58, 172, 2.5), (84, 0, 140.5), col, M_vidrio_osc, bisel=0.8, rot=(0, D2R(33.5), 0)))
        hijo(caja(name + '_medallon', (40, 170, 2.5), (-221, 0, 133), col, M_vidrio_osc, bisel=0.8, rot=(0, D2R(-43), 0)))
        hijo(texto3d(name + '_marca', 'TU CANAL', 11, (-116, -98.6, 96), col, M_tinta, rot=(D2R(90), 0, 0), extrude=0.3))
        hijo(cil(name + '_tapon_gasolina', 9, 1.6, (-196, -98.4, 104), col, M_tinta, eje='y', verts=32))
    llantas = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            ll = vacio(f'{name}_llanta_{sx}_{sy}', (sx * XE * MM, sy * 86 * MM, RLL * MM), col); hijo(ll)
            hijo(revol(f'{name}_llanta_hule_{sx}_{sy}', [(26, -13), (37, -14), (41, -9), (41, 9), (37, 14), (26, 13)], col, M_llanta, solido=True, steps=64, eje='x'), ll).rotation_euler.z = D2R(90)
            hijo(cil(f'{name}_rin_{sx}_{sy}', 26.5, 21, (0, 0, 0), col, M_rin, eje='y', verts=48), ll)
            for k in range(5):
                a = D2R(72 * k); hijo(cil(f'{name}_rin_hoyo_{sx}_{sy}_{k}', 5.2, 23, (15 * math.cos(a), 0, 15 * math.sin(a)), col, M_plast_negro, eje='y', verts=20, bisel=False), ll)
            llantas.append(ll)
    d['llantas'] = llantas
    if interior:
        tq = hijo(caja(name + '_tanque', (86, 130, 34), (-150, 0, 64), col, M_tanque, bisel=8)); d['tanque'] = tq
        gas = hijo(caja(name + '_tanque_gasolina', (80, 124, 20), (-150, 0, 58), col, M_gasolina, bisel=5)); d['tanque_gas'] = gas
        bomb = hijo(cil(name + '_bomba', 9, 30, (-150, 0, 64), col, M_plast_blanco, eje='z')); d['bomba'] = bomb
        mo = hijo(caja(name + '_motor', (70, 96, 52), (186, 0, 70), col, M_alu, bisel=4)); d['motor'] = mo
        hijo(caja(name + '_motor_tapa', (56, 86, 10), (0, 0, 30), col, M_plast_negro, bisel=3), mo)   # medida desde el centro del motor (antes quedaba flotando delante del carro)
        hijo(caja(name + '_transmision', (54, 60, 40), (150, 0, 54), col, M_acero_osc, bisel=6))
        d['P_linea'] = [(-150, 0, 80), (-150, 30, 84), (-120, 52, 40), (60, 52, 36), (140, 40, 60), (170, 20, 104), (186, 10, 106)]
        d['P_escape'] = [(200, -30, 60), (190, -46, 36), (120, -46, 30), (20, -40, 30), (-120, -40, 30), (-215, -52, 30), (-262, -52, 32)]
        hijo(tubo(name + '_escape', [tuple(p) for p in suave(d['P_escape'], n=8)], 4.2, col, M_inox, lados=12))
        cat = hijo(revol(name + '_catalizador', [(4.2, -34), (4.2, -22), (12, -14), (12, 14), (4.2, 22), (4.2, 34), (0, 34), (0, -34)], col, M_inox, solido=True, steps=40, eje='x')); cat.location = Vector((128, -46, 30)) * MM; d['catalizador'] = cat
        mof = hijo(revol(name + '_mofle', [(0, -40), (17, -40), (19, -36), (19, 36), (17, 40), (0, 40)], col, M_acero_osc, solido=True, steps=40, eje='x')); mof.location = Vector((-180, -50, 31)) * MM; mof.scale = (1, 1.5, 0.8)
    return d


def garrafa(name, col, letrero='1 L'):
    """Botella de un litro con la gasolina a la vista (22 cm de alto), tapa negra y etiqueta. Origen: el centro de su base."""
    piv = vacio(name, (0, 0, 0), col)
    def hijo(o): o.parent = piv; return o
    hijo(revol(name + '_gasolina', [(0, 2), (38, 2), (41, 5), (41, 150), (36, 168), (17, 186), (14.5, 190), (14.5, 200), (0, 200)], col, M_gasolina, solido=True, steps=48))
    hijo(revol(name + '_tapa', [(0, 199), (16.5, 199), (16.5, 216), (15, 218), (0, 218)], col, M_plast_negro, solido=True, steps=32))
    hijo(revol(name + '_etiqueta', [(41.6, 58), (41.6, 128)], col, M_etiqueta, steps=48, grosor=0.6))
    hijo(texto3d(name + '_litro', letrero, 26, (0, -42.6, 106), col, M_tinta, rot=(D2R(90), 0, 0), extrude=0.3))
    from formas import etiqueta_curva_canal                                  # la marca del canal, impresa en la etiqueta
    hijo(etiqueta_curva_canal(name + '_marca', col, 42.15, 61, ang=86))
    return piv


def base_motor(name, col, alto=125.0):
    """Banco de fierro donde se atornilla el motor de muestra. Origen: el piso; el centro del cigüeñal queda a `alto` mm."""
    piv = vacio(name, (0, 0, 0), col)
    def hijo(o): o.parent = piv; return o
    hijo(caja(name + '_placa', (300, 190, 8), (0, 30, 4), col, M_acero_osc, bisel=2))
    for sx in (-1, 1):
        hijo(caja(f'{name}_poste_{sx}', (14, 60, alto - 100), (sx * 78, 30, 8 + (alto - 100) / 2), col, M_acero_osc, bisel=1.5))
        for sy in (-46, 106): hijo(cil(f'{name}_tornillo_{sx}_{sy}', 5, 4, (sx * 132, sy, 9.5), col, M_acero, eje='z', verts=6))
    return piv
