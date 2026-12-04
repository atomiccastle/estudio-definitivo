# BIBLIOTECA DEL CANAL · piezas reales de «Las chispas de tu taladro» (motor universal y taladro).
#   import piezas_taladro as PT      (después de nueva_escena(): al importarse crea sus materiales)
# Piezas del motor universal de un taladro de cable, una por una (método AnyMachine: cada pieza real es su objeto).
# Referencias en ref/LEEME.txt. Todo en mm; el eje del motor es X y pasa por el origen del vacío que devuelve cada función.
#
# LISTA DE PIEZAS (de adentro hacia afuera, como van en el taladro)
#   eje            acero, Ø8, x de -66 a 80. Gira sobre X.
#   bobina         una sola bobina rectangular de alambre de cobre esmaltado (36 × 34), centrada en x = 6. Gira con el eje.
#   conmutador 2   anillo de cobre partido en 2 mitades sobre un buje aislante, x de -46 a -28. Gira con el eje.
#   armadura       paquete de láminas de acero Ø40 × 36 con 12 ranuras, el cobre en las ranuras y un moño en cada extremo.
#   conmutador 24  24 barras de cobre con su gancho, separadas por aislante oscuro. Gira con el eje.
#   escobillas     2 bloques de carbón (6.5 × 14 × 8) en su tubo de latón, con resorte y trencilla de cobre, a 180° (±Y).
#   estator        paquete de láminas con 2 polos (arriba y abajo) y 2 bobinas de campo de cobre. No se mueve.
#   soportes       2 postes con su buje, uno a cada lado.
#   taladro        carcasa de plástico en dos mitades (la de arriba se quita), rejillas sobre las escobillas, caja de
#                  engranes de aluminio, mandril con broca, mango con gatillo y cable. Acostado sobre la mesa.
# En qué se aparta de un taladro real: la armadura va un poco más gruesa (Ø40 en vez de ~35) para que se lea en pantalla,
# y los polos del estator van arriba y abajo para que la cámara vea la armadura por el frente.
import bpy, math
from mathutils import Vector
from ayudas import *

H = 49.0                                 # altura del eje sobre la mesa (mm): el radio de la carcasa del taladro
XC = 6.0                                 # centro (en x) de la bobina, de la armadura y del estator
XB = -38.5                               # donde rozan las escobillas

# ---------------------------------------------------------------- materiales
M_cobre = mat('cobre', (0.78, 0.33, 0.14), 0.30, metal=1.0, coat=0.3)
M_barra = mat('cobre_barra', (0.86, 0.42, 0.20), 0.22, metal=1.0, bump=True, bump_scale=1800, bump_strength=0.04)
M_acero = mat('acero', (0.56, 0.57, 0.60), 0.30, metal=1.0)
M_eje = mat('eje_pulido', (0.72, 0.73, 0.76), 0.12, metal=1.0)
M_laton = mat('laton', (0.80, 0.56, 0.18), 0.28, metal=1.0)
M_carbon = mat('carbon', (0.035, 0.035, 0.04), 0.55, bump=True, bump_scale=2600, bump_strength=0.25)
M_negro = mat('plastico_negro', (0.02, 0.022, 0.028), 0.45, bump=True, bump_scale=900, bump_strength=0.05)
M_aislante = mat('aislante', (0.10, 0.045, 0.02), 0.6)
M_hule = mat('hule', TINTA, 0.7, bump=True, bump_scale=400, bump_strength=0.2)
M_amarillo = mat('plastico_amarillo', (0.80, 0.33, 0.002), 0.45, coat=0.15, bump=True, bump_scale=700, bump_strength=0.04)
M_alu = mat('aluminio', (0.80, 0.81, 0.83), 0.33, metal=1.0, bump=True, bump_scale=600, bump_strength=0.06)
M_rojo = mat('rojo', (0.75, 0.035, 0.03), 0.4, coat=0.4)
M_azul = mat('azul', (0.03, 0.12, 0.75), 0.4, coat=0.4)
M_blanco = mat('blanco', (0.9, 0.9, 0.88), 0.5)
M_tinta = mat('tinta', TINTA, 0.6)
M_madera = mat_madera('madera_clara', (0.52, 0.36, 0.20), (0.66, 0.48, 0.28), scale=30.0)
M_cable_rojo = mat('cable_rojo', (0.6, 0.03, 0.03), 0.5)
M_cable_negro = mat('cable_negro', (0.015, 0.015, 0.018), 0.5)
M_letra = mat_luz('letra_blanca', (1.0, 1.0, 1.0), 1.4)


def mat_laminas(name='laminas', eje='Z', paso=0.0009):
    """Paquete de láminas de acero: rayitas finas a lo largo del eje (cada lámina es una raya)."""
    m, nt, b = nodes_mat(name)
    b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.42
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 2 * math.pi / paso
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.15; ramp.color_ramp.elements[0].color = (0.10, 0.10, 0.11, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.46, 0.47, 0.50, 1)
    mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -1; mp.inputs['From Max'].default_value = 1
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; bp.inputs['Distance'].default_value = 0.0003
    nt.links.new(sep.outputs[eje], mul.inputs[0]); nt.links.new(mul.outputs[0], sn.inputs[0]); nt.links.new(sn.outputs[0], mp.inputs['Value'])
    nt.links.new(mp.outputs[0], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(mp.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
M_lam = mat_laminas()


def mat_devanado(name='devanado'):
    """Cobre esmaltado enrollado: hilos paralelos muy juntos."""
    m, nt, b = nodes_mat(name)
    b.inputs['Base Color'].default_value = (0.72, 0.27, 0.10, 1); b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.30; b.inputs['Coat Weight'].default_value = 0.5
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 260
    wv.inputs['Distortion'].default_value = 1.2; wv.inputs['Detail'].default_value = 2
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.0005
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
M_devanado = mat_devanado()


# ---------------------------------------------------------------- pila, imán, soportes, eje
def pila(name, col):
    """Pila AA (Ø14.5 × 50.5), acostada sobre X: el polo + mira a +X. Con los colores del canal."""
    e = vacio(name, (0, 0, 0), col)
    partes = [revol(name + '_cuerpo', [(0, 1.0), (7.25, 1.0), (7.25, 38.0), (7.25, 48.2), (0, 48.2)], col, M_amarillo, eje='x', steps=48),
              revol(name + '_banda', [(7.32, 37.0), (7.32, 48.4), (6.6, 49.0), (0, 49.0)], col, M_tinta, eje='x', steps=48),
              revol(name + '_menos', [(0, 0.0), (6.4, 0.0), (6.9, 0.5), (6.9, 1.2)], col, M_acero, eje='x', steps=48),
              revol(name + '_mas', [(0, 50.5), (2.6, 50.5), (2.75, 50.2), (2.75, 49.0), (6.0, 49.0)], col, M_acero, eje='x', steps=32)]
    mas = texto3d(name + '_signo', '+', 8, (40, -7.5, 0), col, M_letra, rot=(D2R(90), 0, 0))
    for o in partes + [mas]:
        o.location.x -= 25.25 * MM; pegar(o, e)
    return e


def iman(name, col):
    """Imán de barra de escuela: la mitad de arriba roja (N) y la de abajo azul (S). 44 × 28 × 12, centrado en su origen."""
    e = vacio(name, (0, 0, 0), col)
    n = caja(name + '_N', (44, 28, 6), (0, 0, 3), col, M_rojo, bisel=0.8)
    s = caja(name + '_S', (44, 28, 6), (0, 0, -3), col, M_azul, bisel=0.8)
    ln = texto3d(name + '_letraN', 'N', 5.2, (0, -14.15, 3), col, M_letra, rot=(D2R(90), 0, 0))
    ls = texto3d(name + '_letraS', 'S', 5.2, (0, -14.15, -3), col, M_letra, rot=(D2R(90), 0, 0))
    for o in (n, s, ln, ls): pegar(o, e)
    return e


def soporte(name, col, alto=H):
    """Poste con buje para el eje (el buje queda en el origen; la base, alto mm más abajo)."""
    e = vacio(name, (0, 0, 0), col)
    partes = [caja(name + '_base', (14, 26, 3), (0, 0, -alto + 1.5), col, M_laton, bisel=0.5),
              caja(name + '_poste', (4, 12, alto - 3 - 8.5), (0, 0, (-alto + 3 - 8.5) / 2), col, M_laton, bisel=0.4),
              toro(name + '_buje', 6.9, 2.6, (0, 0, 0), col, M_laton, rot=(0, D2R(90), 0)),
              cil(name + '_tornillo1', 1.8, 1.4, (0, 9, -alto + 3.5), col, M_acero, eje='z', verts=6),
              cil(name + '_tornillo2', 1.8, 1.4, (0, -9, -alto + 3.5), col, M_acero, eje='z', verts=6)]
    for o in partes: pegar(o, e)
    return e


def eje(name, col):
    return cil(name, 4.0, 146, (7, 0, 0), col, M_eje, eje='x', verts=40)


# ---------------------------------------------------------------- la bobina de una sola pieza
def _lazo(hx, hy, rc, n=5):
    """Rectángulo redondeado (mitades hx, hy; radio rc) en el plano XY: lista de (x, y)."""
    out = []
    for cx, cy, a0 in ((hx - rc, hy - rc, 0), (-hx + rc, hy - rc, 90), (-hx + rc, -hy + rc, 180), (hx - rc, -hy + rc, 270)):
        for k in range(n + 1):
            a = D2R(a0 + 90 * k / n); out.append((cx + rc * math.cos(a), cy + rc * math.sin(a)))
    return out


def bobina(name, col, m, vueltas=14, hx=16.0, hy=17.0, r=0.55, capas=3):
    """Bobina rectangular de alambre (plano XY local, normal Z; los lados largos van paralelos al eje X).
    Un solo tubo de punta a punta: un modificador Build la «enrolla»."""
    pts = []
    for i in range(vueltas):
        dz = ((i % capas) - (capas - 1) / 2) * 2.05 * r; d = (i // capas) * 2.05 * r
        for x, y in _lazo(hx - d, hy - d, 3.5): pts.append((x, y, dz))
    pts = [(-hx - 14, hy - 2, 0), (-hx - 4, hy - 1, 0)] + pts + [(-hx - 4, -hy + 1, 0), (-hx - 14, -hy + 2, 0)]
    o = tubo(name, pts, r, col, m, lados=8)
    o.location.x = XC * MM
    return o


# ---------------------------------------------------------------- conmutador (2 mitades o 24 barras)
def conmutador(name, col, n=24, x0=-46.0, x1=-28.0, r0=9.5, r1=12.0, hueco=2.4, gancho=True):
    """n barras de cobre alrededor de un buje aislante. La barra k queda centrada a k·(360/n)° contando desde abajo (-Z)
    hacia +Y; con n = 2 los huecos quedan en ±Y, justo donde rozan las escobillas."""
    e = vacio(name, (0, 0, 0), col)
    ang = 360.0 / n - hueco
    if gancho: prof = [(r0, x0), (r1, x0), (r1, x1 - 3), (r1 + 2.2, x1 - 3), (r1 + 2.2, x1), (r0, x1)]
    else: prof = [(r0, x0), (r1, x0), (r1, x1), (r0, x1)]
    b0 = revol(name + '_barra00', prof, col, M_barra, angulo=D2R(ang), solido=True, steps=max(24, n * 8), eje='x')
    b0.rotation_euler.x = D2R(-ang / 2); pegar(b0, e); barras = [b0]
    for k in range(1, n):
        b = bpy.data.objects.new(f'{name}_barra{k:02d}', b0.data); col.objects.link(b)
        b.rotation_euler.x = D2R(k * 360.0 / n - ang / 2); b.parent = e; barras.append(b)
    buje = cil(name + '_buje', r1 - 0.45, x1 - x0 + 1.5, ((x0 + x1) / 2, 0, 0), col, M_aislante, eje='x', bisel=False)
    pegar(buje, e)
    return e, barras


# ---------------------------------------------------------------- armadura
def _perfil_armadura(R=20.0, ranuras=12):
    pts = []
    for k in range(ranuras):
        th = 2 * math.pi * k / ranuras; c, s = math.cos(th), math.sin(th)
        a0 = th - math.pi / ranuras + 0.072; a1 = th - 0.072          # arco de la corona antes de la ranura
        for i in range(4):
            a = a0 + (a1 - a0) * i / 3; pts.append((R * math.cos(a), R * math.sin(a)))
        for rad, w in ((R - 0.1, -1.3), (R - 1.6, -1.3), (17.0, -3.3), (10.6, -2.3), (10.6, 2.3), (17.0, 3.3), (R - 1.6, 1.3), (R - 0.1, 1.3)):
            pts.append((rad * c - w * s, rad * s + w * c))
        a0 = th + 0.072; a1 = th + math.pi / ranuras - 0.072
        for i in range(1, 4):
            a = a0 + (a1 - a0) * i / 3; pts.append((R * math.cos(a), R * math.sin(a)))
    return pts


def armadura(name, col, R=20.0, L=36.0, ranuras=12):
    """Paquete de láminas con ranuras, el cobre dentro de cada ranura y el moño de cobre en cada extremo. Sin eje ni conmutador."""
    e = vacio(name, (0, 0, 0), col)
    hoyo = [(3.9 * math.cos(2 * math.pi * i / 20), 3.9 * math.sin(2 * math.pi * i / 20)) for i in range(20)]
    nuc = curva2d(name + '_laminas', [_perfil_armadura(R, ranuras), hoyo], col, M_lam, alto=L / 2, bisel=0.08, eje='x')
    nuc.location.x = XC * MM; pegar(nuc, e)
    for k in range(ranuras):
        a = 2 * math.pi * k / ranuras
        b = caja(f'{name}_cobre{k:02d}', (L + 5, 4.6, 6.6), (XC, 13.9 * math.cos(a), 13.9 * math.sin(a)), col, M_devanado, bisel=0.9)
        b.rotation_euler.x = a + math.pi / 2; pegar(b, e)
    for sg, nm in ((1, 'frente'), (-1, 'atras')):
        x = L / 2
        prof = [(8.6, x), (9.2, x + 6.0), (11.5, x + 8.6), (15.0, x + 8.2), (17.6, x + 5.0), (18.4, x), (17.5, x - 0.5), (9.0, x - 0.5)]
        mo = revol(f'{name}_mono_{nm}', prof, col, M_devanado, solido=True, eje='x', steps=72)
        mo.scale.x = sg; mo.location.x = XC * MM; pegar(mo, e)
        tp = cil(f'{name}_tapa_{nm}', R - 0.6, 0.8, (XC + sg * (L / 2 + 0.2), 0, 0), col, M_aislante, eje='x', bisel=False); pegar(tp, e)
    return e


def puntas_al_conmutador(name, col, n=24, x_arm=XC - 18 - 6.5, x_gancho=-29.5, r_arm=15.0, r_gancho=13.6):
    """Los alambres que bajan del moño de la armadura al gancho de cada barra del conmutador."""
    e = vacio(name, (0, 0, 0), col)
    for k in range(n):
        a = D2R(k * 360.0 / n); a2 = a + D2R(22)
        def p(rad, ang, x): return (x, rad * math.sin(ang), -rad * math.cos(ang))
        pts = suave([p(r_arm, a2, x_arm + 2), p(r_arm + 0.6, a + D2R(12), x_arm - 1.5), p(r_gancho + 0.8, a + D2R(3), x_gancho + 1.6), p(r_gancho, a, x_gancho)], n=5)
        t = tubo(f'{name}_{k:02d}', [tuple(v) for v in pts], 0.42, col, M_cobre, lados=6); t.parent = e
    return e


# ---------------------------------------------------------------- escobillas
def escobilla_alambre(name, col, lado=-1):
    """La primera «escobilla»: un alambre de cobre con resorte que roza el conmutador. lado = -1 (frente, -Y) o +1 (atrás)."""
    e = vacio(name, (0, 0, 0), col)
    y = lado
    pts = suave([(XB, y * 27, -H + 3), (XB, y * 27, -22), (XB, y * 25, -8), (XB, y * 19, 1.5), (XB, y * 12.3, 0.4)], n=8)
    a = tubo(name + '_alambre', [tuple(v) for v in pts], 0.6, col, M_cobre, lados=8)
    b = caja(name + '_base', (10, 10, 3), (XB, y * 27, -H + 1.5), col, M_laton, bisel=0.5)
    t = cil(name + '_tuerca', 2.6, 2.2, (XB, y * 27, -H + 4.0), col, M_acero, eje='z', verts=6)
    for o in (a, b, t): pegar(o, e)
    return e


def escobilla(name, col, lado=-1, poste=True):
    """Escobilla de verdad: bloque de carbón en su tubo de latón, resorte, tapa y trencilla de cobre, sobre un poste.
    Devuelve (vacío, carbón, resorte). El carbón se gasta por la cara que roza: se anima con desgaste()."""
    e = vacio(name, (0, 0, 0), col)
    carb = bpy.data.meshes.new(name + '_carbon')
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(6.5 * MM, 14 * MM, 8 * MM), verts=bm.verts); bmesh.ops.translate(bm, vec=(0, 7 * MM, 0), verts=bm.verts)
    bm.to_mesh(carb); bm.free()
    c = bpy.data.objects.new(name + '_carbon', carb); col.objects.link(c); c.data.materials.append(M_carbon)
    bv = c.modifiers.new('bisel', 'BEVEL'); bv.width = 0.35 * MM; bv.segments = 2
    c.location = (0, 0.1 * MM, 0)
    tubo_l = [caja(name + '_tubo_b', (7.9, 19, 0.6), (0, 12.5, -4.5), col, M_laton, bisel=0.15),
              caja(name + '_tubo_c', (0.6, 19, 9.6), (-3.65 if lado < 0 else 3.65, 12.5, 0), col, M_laton, bisel=0.15),   # el lado que da a la cámara queda abierto: se ven el carbón y el resorte
              caja(name + '_tapa', (9.5, 2.2, 11), (0, 24.0, 0), col, M_laton, bisel=0.5),
              caja(name + '_zapata', (4, 6, 0.6), (0, 27.5, 5.2), col, M_laton, bisel=0.15)]
    if poste:
        tubo_l += [caja(name + '_poste', (9, 9, H - 4.8 - 3), (0, 15, (-H + 3 - 4.8) / 2), col, M_negro, bisel=0.8),
                   caja(name + '_pie', (16, 14, 3), (0, 15, -H + 1.5), col, M_negro, bisel=0.8)]
    res = tubo(name + '_resorte', helice(2.7, 8.6, 5, eje='y', n=12, p0=(0, -8.6, 0)), 0.42, col, M_acero, lados=6)
    res.location = (0, 22.9 * MM, 0)
    tr = tubo(name + '_trencilla', [tuple(v) for v in suave([(0, 9, 4.0), (0, 12, 8.5), (0, 20, 9.5), (0, 27, 5.8)], n=6)], 0.7, col, M_cobre, lados=6)
    tr.parent = e
    for o in [c, res] + tubo_l: o.parent = e
    e.location = (XB * MM, lado * 12.05 * MM, 0)
    if lado < 0: e.rotation_euler.z = math.pi
    return e, c, res


def desgaste(carbon, resorte, claves):
    """claves = [(t, largo del carbón de 0 a 1)]: el carbón se acorta y el resorte se estira para seguir apretándolo."""
    for t, s in claves:
        escala(carbon, t, (1, s, 1)); escala(resorte, t, (1, (22.9 - 14 * s - 0.1) / 8.6, 1))


# ---------------------------------------------------------------- estator con sus dos bobinas de campo
def estator(name, col, m_campo):
    """Paquete de láminas con los polos arriba y abajo, y una bobina de campo en cada polo. Devuelve (vacío, [bobinas])."""
    e = vacio(name, (0, 0, 0), col)
    R = 21.3
    def arco(a0, a1, sg, n=10):          # cara del polo: arco a R, ángulos medidos desde el eje Z·sg hacia +Y
        return [(R * math.sin(D2R(a0 + (a1 - a0) * i / n)), sg * R * math.cos(D2R(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    hoyo = (arco(-40, 40, 1) + [(17.2, 18.6), (10, 22.6), (10, 32), (25, 32), (25, -32), (10, -32), (10, -22.6), (17.2, -18.6)] +
            arco(40, -40, -1) + [(-17.2, -18.6), (-10, -22.6), (-10, -32), (-25, -32), (-25, 32), (-10, 32), (-10, 22.6), (-17.2, 18.6)])
    fuera = [(33, 30), (23, 40), (-23, 40), (-33, 30), (-33, -30), (-23, -40), (23, -40), (33, -30)]
    lam = curva2d(name + '_laminas', [fuera, hoyo], col, M_lam, alto=17, bisel=0.15, eje='x')
    lam.location.x = XC * MM; pegar(lam, e)
    bobs = []
    for sg, nm in ((1, 'arriba'), (-1, 'abajo')):
        pts = [(x + XC, y, sg * 27.2) for x, y in _lazo(17 + 4.2, 10 + 4.2, 5.5, n=6)]
        b = tubo(f'{name}_campo_{nm}', pts, 3.7, col, m_campo, cerrado=True, lados=16); b.parent = e; bobs.append(b)
        for k, (x, y) in enumerate(((XC + 21.2, 0), (XC - 21.2, 0))):       # cinta que amarra la bobina
            c = toro(f'{name}_cinta_{nm}{k}', 3.75, 0.5, (x, y, sg * 27.2), col, M_blanco, rot=(D2R(90), 0, 0), seg=24); c.scale.z = 3.0; c.parent = e
    for k, y in enumerate((-22, 22)):                                        # dos cunas de plástico que lo cargan
        cu = caja(f'{name}_cuna{k}', (30, 9, H - 40), (XC, y, -40 - (H - 40) / 2), col, M_negro, bisel=0.8); cu.parent = e
    return e, bobs


# ---------------------------------------------------------------- mandril con broca
def mat_broca():
    m, nt, b = nodes_mat('broca')
    b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.25
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, D2R(58), 0)
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 55; wv.inputs['Distortion'].default_value = 0
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.055, 1); ramp.color_ramp.elements[1].color = (0.62, 0.60, 0.50, 1)
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 0.001
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], wv.inputs['Vector'])
    nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
M_broca = mat_broca()
M_mandril = mat('mandril', (0.16, 0.16, 0.17), 0.38, metal=1.0, bump=True, bump_scale=300, bump_strength=0.25)


def mandril(name, col, broca=75.0):
    """Mandril con su broca; entra por x = 0 y la punta de la broca queda en x = 56 + broca. Gira sobre X."""
    e = vacio(name, (0, 0, 0), col)
    partes = [revol(name + '_cuello', [(0, 0), (9, 0), (9, 5), (13, 6), (13, 9)], col, M_acero, eje='x', steps=48),
              revol(name + '_camisa', [(13, 9), (19.5, 10), (20.5, 12), (20.5, 36), (19, 38), (15, 44), (10, 52), (7.2, 54), (0, 54)], col, M_mandril, eje='x', steps=64),
              revol(name + '_anillo', [(20.9, 13), (21.2, 14), (21.2, 17), (20.9, 18)], col, M_acero, eje='x', steps=64),
              revol(name + '_broca', [(0, 50), (3.4, 50), (3.4, 52 + broca), (0, 56 + broca)], col, M_broca, eje='x', steps=24)]
    for k in range(3):
        q = caja(f'{name}_mordaza{k}', (9, 2.4, 3.2), (53, 0, 5.0), col, M_acero, bisel=0.3)
        pv = vacio(f'{name}_mord_piv{k}', (0, 0, 0), col); pegar(q, pv); pv.rotation_euler.x = D2R(120 * k); pv.parent = e
    for o in partes: pegar(o, e)
    return e


# ---------------------------------------------------------------- el taladro (acostado: el mango hacia +Y, la tapa hacia arriba)
def taladro(name, col, rejillas=True, cable=True, bateria=False, cuerpo=None):
    """Taladro alrededor del motor (eje X en el origen). Devuelve un dict: raiz, tapa (la mitad de arriba, que se quita),
    mandril (gira), gatillo. rejillas: las ranuras sobre las escobillas, por donde se ven las chispas."""
    cuerpo = cuerpo or M_amarillo
    raiz = vacio(name, (0, 0, 0), col); tapa = vacio(name + '_tapa', (0, 0, 0), col); tapa.parent = raiz
    R = H
    atras = [(0.5, -80), (30, -79), (42, -74), (R, -64), (R, -50.5)]
    frente = [(R, -25.5), (R, 36), (46, 42), (39, 46)]
    todo = atras + frente
    def media(nm, prof, arriba, grosor=2.4, m=None):
        o = revol(nm, prof, col, m or cuerpo, angulo=math.pi, eje='x', steps=96, grosor=grosor)
        o.rotation_euler.x = D2R(90 if arriba else -90); return o
    abajo = media(name + '_abajo', todo, False); abajo.parent = raiz
    if rejillas:
        for nm, prof in (('_arr_atras', atras), ('_arr_frente', frente)):
            o = media(name + nm, prof, True); o.parent = tapa
        for k in range(5):                                                   # 5 costillas con 6 ranuras
            x = -47.6 + 4.6 * k
            o = revol(f'{name}_costilla{k}', [(R - 1.3, x), (R + 1.1, x), (R + 1.1, x + 2.0), (R - 1.3, x + 2.0)], col, cuerpo, angulo=math.pi, solido=True, eje='x', steps=96)
            o.rotation_euler.x = D2R(90); o.parent = tapa
        for k, a in enumerate((8, 50, 90, 130, 172)):                        # nervios que cargan las costillas
            o = revol(f'{name}_nervio{k}', [(R - 1.6, -50.6), (R + 0.6, -50.6), (R + 0.6, -25.4), (R - 1.6, -25.4)], col, cuerpo, angulo=D2R(3.4), solido=True, eje='x', steps=64)
            o.rotation_euler.x = D2R(90 + a - 1.7); o.parent = tapa
    else:
        o = media(name + '_arriba', todo, True); o.parent = tapa
    eng = revol(name + '_engranes', [(39.5, 45), (39.5, 50), (37, 53), (30, 60), (25, 70), (23, 86), (20, 88), (0, 88)], col, M_alu, eje='x', steps=72)
    eng.parent = raiz
    man = mandril(name + '_mandril', col); man.location.x = 88 * MM; man.parent = raiz
    # mango (hacia +Y), gatillo y hule
    mango = caja(name + '_mango', (40, 126, 46), (-10, 104, 0), col, cuerpo, bisel=9); mango.parent = raiz
    for sg in (1, -1):
        h = caja(f'{name}_hule{sg}', (30, 86, 3), (-12, 108, sg * 22.6), col, M_hule, bisel=1.2); h.parent = raiz
    cul = caja(name + '_culata', (46, 20, 50), (-10, 166, 0), col, M_hule, bisel=7); cul.parent = raiz
    gat = caja(name + '_gatillo', (12, 24, 22), (14, 66, 0), col, M_hule, bisel=4); gat.parent = raiz
    tapaesc = {}
    for sg in (1, -1):                                                       # tapas de las escobillas (se desenroscan)
        pv = vacio(f'{name}_tapaesc_piv{sg}', Vector((XB, sg * (R + 0.4), 0)) * MM, col); pv.parent = raiz
        t = cil(f'{name}_tapaesc{sg}', 7.5, 4.0, (0, 0, 0), col, M_negro, eje='y', verts=32); t.parent = pv
        r = caja(f'{name}_ranura{sg}', (10, 0.8, 1.6), (0, sg * 1.9, 0), col, M_laton, bisel=0.1); r.parent = pv
        tapaesc[sg] = pv
    letrero = texto3d(name + '_marca', 'TU CANAL', 7.5, (-12, 108, 24.4), col, M_amarillo, rot=(0, 0, D2R(90)), extrude=0.25); letrero.parent = raiz
    if cable:
        pts = suave(cable if isinstance(cable, (list, tuple)) else [(-10, 176, 0), (-10, 200, -8), (-4, 235, -H + 12), (20, 290, -H + 4.5), (90, 370, -H + 4.5), (220, 430, -H + 4.5), (420, 460, -H + 4.5)], n=10)
        c = tubo(name + '_cable', [tuple(v) for v in pts], 3.6, col, M_cable_negro, lados=12); c.parent = raiz
        b = revol(name + '_boquilla', [(8, 0), (7, 8), (5.2, 22), (4.4, 26)], col, M_hule, eje='x', steps=32); b.rotation_euler.z = D2R(90)
        b.location = (-10 * MM, 174 * MM, 0); b.parent = raiz
    if bateria:
        bt = caja(name + '_bateria', (62, 46, 78), (-10, 196, 0), col, M_hule, bisel=6); bt.parent = raiz
        fr_ = caja(name + '_bateria_franja', (63, 12, 79), (-10, 204, 0), col, M_amarillo, bisel=3); fr_.parent = raiz
    return dict(raiz=raiz, tapa=tapa, mandril=man, gatillo=gat, tapaesc=tapaesc)
