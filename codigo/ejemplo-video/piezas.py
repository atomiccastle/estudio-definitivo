# «¿Qué pasa si se funde una luz de tu serie navideña?»: las piezas, en mm (× MM), escena en metros, Z hacia arriba.
#
# LISTA DE PIEZAS (referencias en ref/: patentes US 5,453,664 fig. 2-4 y US 4,725,760 fig. 3; foto ref/fotos/ChristmasLightTypes.jpg con moneda de 24 mm)
#  Foquito miniatura incandescente (origen: el fondo de su base de plástico, eje Z hacia la punta):
#   - base (lamp holder, patente 126): plástico blanco translúcido, Ø 6.6 × 9.3 mm, con ceja de Ø 7.8 arriba. No se mueve.
#   - vidrio (bulb envelope, 124): vidrio claro, Ø 5.5, 24 mm de punta a base, con su piquito de sellado. Sin aire adentro.
#   - perla: el vidrio macizo que sostiene los dos alambres (el «bead»), Ø 2.8 × 1.5.
#   - alambres (lead wires, 128 y 130): níquel plateado, Ø 0.25, a ±0.8 mm del eje; salen por abajo y se doblan hacia arriba
#     por fuera de la base (así hacen contacto en el socket, fig. 4 de la patente).
#   - filamento (130): hilito de tungsteno en resorte, entre las puntas de los dos alambres, a 17 mm. Es lo que brilla.
#   - derivador (shunt, 140): alambrito enrollado sobre los dos alambres, ABAJO del filamento (a 13.2 mm), con su capa aislante
#     (gris mate). Cuando se activa, la capa se derrite y queda el alambre pelón (cobrizo).
#  Socket (lamp socket, 116): plástico verde, Ø 8.8 × 23 mm, la base del foco entra 7 mm; por abajo salen los dos cables verdes.
#  Foco intermitente: igual, con la punta del vidrio pintada de rojo y una tirita de dos metales (bimetal, patente US 4,725,760 fig. 3)
#   pegada a un alambre, que toca al otro en frío y se aparta al calentarse (Wikipedia, Twinkle bulb).
#  Foco LED: mismo vidrio y base, con un chip LED sobre un alambre y un hilito de oro al otro; sin filamento ni derivador.
#  Clavija de la serie: cuerpo verde de 16 × 26 × 11 mm, dos patas planas, y una puertita arriba que se corre y deja ver
#   dos fusibles de vidrio (Ø 2.6 × 9 mm con casquillos). Medidas aproximadas de una clavija de serie (no hay ficha publicada).
#  En qué se aparta de la referencia: el filamento tiene 14 vueltas (en la foto se ven ~10-20); el derivador se dibuja un poco más
#   grueso (0.09 mm) para que se vea en cámara.
#  Piezas nuevas por las notas del Video Hub (29-nov-2026):
#   - Arbolito de Navidad de mesa (artificial: ramas de alambre con agujas de PVC, como un cepillo) con una serie de focos de colores.
#   - Manguera con boquilla de pistola (cañón, cabeza con perilla, mango de hule y gatillo; la manguera entra por abajo del mango).
#   - Corte del cable de la serie: dos alambres de 7 hilos de cobre con su forro verde (Ø 1.9 mm); en el corto, el forro se derrite
#     y los cobres se tocan por dentro del cable (la nota: «los cortos suceden dentro del cable, no afuera»).
#   - El foco intermitente por dentro, en grande: tirita de dos metales (dos capas) pegada a un alambre, que toca el poste del filamento
#     en frío y se dobla al calentarse (US 4,725,760 fig. 3: el bimetal va en serie con el filamento).
#   - La clavija de la serie lleva la marca del canal en la puertita.
import bpy, bmesh, math, random
from mathutils import Vector
from comun_escena import *
from ayudas import *
from formas import *

D2R = math.radians

# ---------------------------------------------------------------- materiales
def _mat_attr(name, color, fuerza, rough=0.4, metal=0.0, attr='luz'):
    """Material cuya luz depende de la propiedad «luz» de cada objeto (0 = apagado, 1 = prendido normal, >1 = más brillante).
    Así los 50 foquitos comparten la malla y el material, y cada uno se prende o se apaga solo."""
    m, nt, b = nodes_mat(name)
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Emission Color'].default_value = (*color, 1)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = attr
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = fuerza
    nt.links.new(at.outputs['Fac'], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs['Emission Strength'])
    return m


def _mat_vidrio_foco(name='vidrio_foco', tinte=(0.97, 0.97, 0.95)):
    """Vidrio claro que, prendido, se llena de un brillo cálido (la luz del filamento rebotando adentro)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); add = nt.nodes.new('ShaderNodeAddShader')
    gl = nt.nodes.new('ShaderNodeBsdfPrincipled'); gl.inputs['Transmission Weight'].default_value = 1.0
    gl.inputs['Roughness'].default_value = 0.02; gl.inputs['IOR'].default_value = 1.5; gl.inputs['Base Color'].default_value = (*tinte, 1)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.62, 0.28, 1)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'luz'
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 0.3
    mu2 = nt.nodes.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs['Facing'], inv.inputs[1]); nt.links.new(inv.outputs[0], mu2.inputs[0])
    nt.links.new(at.outputs['Fac'], mu.inputs[0]); nt.links.new(mu.outputs[0], mu2.inputs[1])
    nt.links.new(mu2.outputs[0], em.inputs['Strength'])
    nt.links.new(gl.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], out.inputs['Surface'])
    sin_luz(m)
    return m


M = {}
def materiales():
    if M and all(v.name in bpy.data.materials for v in M.values()): return M
    M['base'] = mat('base_foco', (0.86, 0.85, 0.80), 0.35)
    bb = M['base'].node_tree.nodes['Principled BSDF']; bb.inputs['Subsurface Weight'].default_value = 0.6
    bb.inputs['Subsurface Scale'].default_value = 0.002; bb.inputs['Transmission Weight'].default_value = 0.25
    M['vidrio'] = _mat_vidrio_foco()
    M['perla'] = mat_vidrio('perla_vidrio', (0.85, 0.9, 0.88), rough=0.25)
    M['niquel'] = mat('niquel', (0.62, 0.60, 0.56), 0.28, metal=1.0)
    M['filamento'] = _mat_attr('tungsteno', (1.0, 0.55, 0.18), 260.0, rough=0.3, metal=0.6)
    M['capa'] = mat('capa_derivador', (0.20, 0.20, 0.21), 0.75)                    # la capa aislante (mate)
    M['pelon'] = _mat_attr('derivador_pelon', (0.80, 0.42, 0.20), 30.0, rough=0.25, metal=1.0, attr='calor')   # cobrizo; brilla al activarse
    M['verde'] = mat('plastico_verde', (0.015, 0.08, 0.03), 0.45)
    M['cable'] = mat('cable_verde', (0.02, 0.11, 0.035), 0.5, bump=True, bump_scale=900, bump_strength=0.05)
    M['rojo'] = mat('pintura_roja', (0.55, 0.02, 0.015), 0.3, coat=0.5)
    M['bimetal'] = mat('bimetal', (0.70, 0.55, 0.40), 0.3, metal=1.0)
    M['led'] = _mat_attr('chip_led', (1.0, 0.86, 0.55), 120.0, rough=0.3)
    M['oro'] = mat('oro', (1.0, 0.72, 0.30), 0.2, metal=1.0)
    M['laton'] = mat('laton', (0.85, 0.62, 0.30), 0.25, metal=1.0)
    M['vidrio_fus'] = mat_vidrio('vidrio_fusible', (0.95, 0.95, 0.95))
    M['acero'] = mat('acero_brillante', (0.75, 0.75, 0.74), 0.18, metal=1.0)
    M['carton'] = mat('carton', (0.55, 0.40, 0.25), 0.8, bump=True, bump_scale=300, bump_strength=0.08)
    M['papel'] = mat('papel_etiqueta', (0.92, 0.91, 0.86), 0.6)
    M['tinta'] = mat('tinta_negra', (0.02, 0.02, 0.025), 0.5)
    M['agua'] = mat_alfa('agua', (0.45, 0.65, 0.95), 0.55, rough=0.05)
    M['manguera'] = mat('manguera', (0.05, 0.30, 0.10), 0.35, coat=0.3)
    return M


# ---------------------------------------------------------------- el foquito
def foco(name, col, tipo='normal'):
    """Un foquito miniatura (tipo 'normal', 'roja' = intermitente de punta roja, 'led'). Origen: el fondo de su base, eje +Z a la punta.
    Devuelve dict: raiz, vidrio, filamento, derivador_capa, derivador_pelon, alambres, base, (tira, punta_roja | chip)."""
    m = materiales(); raiz = vacio(name, (0, 0, 0), col); d = {'raiz': raiz, 'tipo': tipo}
    base = revol(name + '_base', [(0, 0), (3.0, 0), (3.2, 0.6), (3.3, 7.6), (3.9, 7.9), (3.9, 9.0), (2.9, 9.3), (0, 9.3)], col, m['base'], solido=True, steps=64)
    vid = revol(name + '_vidrio', [(2.2, 8.6), (2.75, 9.2), (2.8, 12), (2.78, 17), (2.6, 19.5), (2.1, 21.3), (1.3, 22.6), (0.6, 23.3), (0.35, 23.9), (0.0, 24.1)],
                col, m['vidrio'], grosor=0.3, steps=64)
    perla = cil(name + '_perla', 1.4, 1.5, (0, 0, 10.3), col, m['perla'], eje='z', verts=24)
    al = []
    for k, s in enumerate((-1, 1)):
        x = 0.8 * s
        pts = [(x, 0, 16.9), (x, 0, 9.0), (x, 0, 0.2), (x * 1.6, 0, -0.5), (3.45 * s, 0, -0.55), (3.55 * s, 0, 0.6), (3.55 * s, 0, 6.6)]
        al.append(tubo(f'{name}_alambre_{k}', suave(pts, 4), 0.125, col, m['niquel'], lados=8))
    d['alambres'] = al
    piezas = [base, vid, perla] + al
    if tipo in ('normal', 'roja'):
        fil = tubo(name + '_filamento', helice(0.16, 1.5, 14, eje='x', n=10, p0=(-0.75, 0, 17.0)), 0.035, col, m['filamento'], lados=6)
        fil['luz'] = 1.0; d['filamento'] = fil; piezas.append(fil)
        # el filamento roto: dos mitades que cuelgan de cada alambre (escondidas hasta que el foco se funde)
        rotos = []
        for k, (pts) in enumerate(([(-0.75, 0, 17.0), (-0.45, 0, 17.0), (-0.25, 0, 16.7), (-0.18, 0, 16.2)],
                                   [(0.75, 0, 17.0), (0.45, 0, 17.0), (0.3, 0, 16.75), (0.24, 0, 16.3)])):
            r = tubo(f'{name}_filamento_roto_{k}', suave(pts, 6), 0.05, col, m['niquel'], lados=6); r.hide_render = True
            rotos.append(r); piezas.append(r)
        d['rotos'] = rotos
        # el derivador: alambrito enrollado sobre los dos alambres, abajo del filamento
        pts = helice(0.24, 1.7, 6, eje='x', n=10, p0=(-0.85, 0, 13.2))
        capa = tubo(name + '_derivador_capa', pts, 0.06, col, m['capa'], lados=6)
        pel = tubo(name + '_derivador_pelon', pts, 0.045, col, m['pelon'], lados=6); pel['calor'] = 0.0
        d['derivador_capa'], d['derivador_pelon'] = capa, pel; piezas += [capa, pel]
    if tipo == 'roja':
        pr = revol(name + '_punta_roja', [(2.66, 19.0), (2.5, 20.0), (2.0, 21.6), (1.25, 22.8), (0.62, 23.45), (0.4, 24.0), (0.0, 24.25)], col, m['rojo'], grosor=0.12, steps=64)
        # la tirita de dos metales: nace del alambre izquierdo (z 14) y sube hasta tocar el alambre derecho junto al filamento
        piv = vacio(name + '_tira_eje', (-0.8 * MM, 0, 14.0 * MM), col)
        tira = caja(name + '_tira', (0.1, 0.38, 3.4), (0, 0, 0), col, m['bimetal'], bisel=0.02)
        tira.location = (0.0, 0, 1.7 * MM); tira.parent = piv
        piv.rotation_euler.y = D2R(28)     # inclinada: su punta toca el alambre derecho
        d['tira'] = piv; d['punta_roja'] = pr; piezas += [pr, piv]
    if tipo == 'led':
        chip = caja(name + '_chip', (0.55, 0.55, 0.22), (-0.8, 0, 16.0), col, m['led'], bisel=0.03); chip['luz'] = 1.0
        copa = cil(name + '_copa', 0.45, 0.6, (-0.8, 0, 15.6), col, m['niquel'], eje='z', verts=16)
        hilo = tubo(name + '_hilo_oro', suave([(-0.8, 0, 16.12), (-0.2, 0, 17.0), (0.6, 0, 16.9), (0.8, 0, 16.4)], 6), 0.02, col, m['oro'], lados=5)
        d['chip'] = chip; piezas += [chip, copa, hilo]
    d['vidrio'], d['base'] = vid, base
    for p in piezas: p.parent = raiz
    return d


def socket(name, col):
    """El socket verde donde entra el foco. Mismo origen que el foco ya metido (la base entra hasta z 7.3). Por abajo salen 2 cables."""
    m = materiales(); raiz = vacio(name, (0, 0, 0), col)
    s = revol(name + '_cuerpo', [(1.4, -16), (3.4, -15.7), (4.15, -14.5), (4.3, -12), (4.4, 5.8), (4.25, 7.0), (3.95, 7.4), (3.5, 7.4), (3.45, 0.4), (1.4, 0.4)],
              col, m['verde'], solido=True, steps=48)
    for k in range(6):   # costillas que se ven en los sockets reales
        a = D2R(k * 60); r = caja(f'{name}_costilla_{k}', (0.5, 0.9, 13), (4.45 * math.cos(a), 4.45 * math.sin(a), -4.5), col, m['verde'], bisel=0.2)
        r.rotation_euler.z = a; r.parent = raiz
    s.parent = raiz
    return raiz


def cable_par(name, pts_mm, col, r=0.95, torsion=26.0):
    """El cable de la serie: dos alambres verdes trenzados que siguen pts_mm (mm). torsion: mm por media vuelta."""
    m = materiales(); P = suave(pts_mm, 6); out = []
    largo = [0.0]
    for a, b in zip(P, P[1:]): largo.append(largo[-1] + (Vector(b) - Vector(a)).length)
    # puntos densos para la trenza
    dens = []
    tot = largo[-1]; n = max(8, int(tot / 4.0)); j = 0
    for i in range(n + 1):
        L = tot * i / n
        while j < len(largo) - 2 and largo[j + 1] < L: j += 1
        f = (L - largo[j]) / max(1e-9, largo[j + 1] - largo[j]); dens.append((Vector(P[j]).lerp(Vector(P[j + 1]), f), L))
    for k in range(2):
        pts = []
        for i, (p, L) in enumerate(dens):
            q = dens[min(i + 1, len(dens) - 1)][0] - dens[max(i - 1, 0)][0]
            t = q.normalized() if q.length > 1e-9 else Vector((1, 0, 0))
            n1 = t.cross(Vector((0, 0, 1))); n1 = n1.normalized() if n1.length > 1e-6 else Vector((1, 0, 0)); n2 = t.cross(n1)
            a = math.pi * L / torsion + k * math.pi
            pts.append(tuple(p + (n1 * math.cos(a) + n2 * math.sin(a)) * r * 0.95))
        out.append(tubo(f'{name}_{k}', pts, r, col, m['cable'], lados=8))
    return out


def clavija_serie(name, col):
    """La clavija de la serie: cuerpo verde, 2 patas hacia +Y, puertita arriba (se corre hacia +Y) y 2 fusibles adentro.
    Origen: el centro de la cara de las patas. Devuelve dict: raiz, puerta, fusibles [ (vidrio, hilo, hilo_roto) ]."""
    m = materiales(); raiz = vacio(name, (0, 0, 0), col)
    # el cuerpo: un fondo y cuatro paredes alrededor del hueco de los fusibles (x ±5.5, y −18.5 a −5.5), sin booleanos
    cuerpo = caja(name + '_cuerpo', (21, 26, 7.0), (0, -13, -2.0), col, m['verde'], bisel=1.4)
    paredes = [caja(name + '_pared_izq', (5.0, 26, 4.6), (-8.0, -13, 3.2), col, m['verde'], bisel=1.2),
               caja(name + '_pared_der', (5.0, 26, 4.6), (8.0, -13, 3.2), col, m['verde'], bisel=1.2),
               caja(name + '_pared_frente', (11.2, 5.5, 4.6), (0, -2.75, 3.2), col, m['verde'], bisel=1.0),
               caja(name + '_pared_atras', (11.2, 7.5, 4.6), (0, -22.25, 3.2), col, m['verde'], bisel=1.0)]
    hueco = caja(name + '_hueco', (11, 13, 0.4), (0, -12, 1.55), col, mat('hueco_oscuro', (0.03, 0.06, 0.035), 0.6), bisel=0.1)
    for o in paredes: o.parent = raiz
    for k, x in enumerate((-6.35, 6.35)):
        p = caja(f'{name}_pata_{k}', (0.8, 16, 6.3), (x, 8, 0), col, m['laton'], bisel=0.15); p.parent = raiz
    puerta = caja(name + '_puerta', (12, 14, 1.0), (0, -12, 5.9), col, m['verde'], bisel=0.25)
    # la marca del canal en la puertita (logo arriba, nombre abajo), acostada y con la parte de arriba hacia las patas (+Y)
    marca = calcomania_canal(name + '_marca', col, 9.4, 'v'); marca.parent = puerta
    marca.location = (0, 0, 0.53 * MM); marca.rotation_euler.x = D2R(-90)
    fus = []
    for k, x in enumerate((-2.6, 2.6)):
        g = cil(f'{name}_fusible_{k}', 1.25, 8.0, (x, -12, 3.4), col, m['vidrio_fus'], eje='y', verts=20)
        caps = [cil(f'{name}_casquillo_{k}_{j}', 1.35, 1.6, (x, -12 + s * 4.2, 3.4), col, m['acero'], eje='y', verts=20) for j, s in enumerate((-1, 1))]
        hilo = tubo(f'{name}_hilo_{k}', [(x, -16, 3.4), (x, -8, 3.4)], 0.07, col, m['niquel'], lados=5)
        rotos = [tubo(f'{name}_hilo_roto_{k}_{j}', pts, 0.07, col, m['niquel'], lados=5)
                 for j, pts in enumerate(([(x, -16, 3.4), (x, -13.3, 3.2), (x + 0.2, -12.8, 2.9)], [(x, -8, 3.4), (x, -10.8, 3.5), (x - 0.2, -11.3, 3.8)]))]
        for o in [g, hilo] + caps + rotos: o.parent = raiz
        fus.append((g, hilo, rotos))
    for o in (cuerpo, hueco, puerta): o.parent = raiz
    return {'raiz': raiz, 'puerta': puerta, 'fusibles': fus}


def etiqueta_serie(name, col, txt='2.5 V'):
    """La etiqueta blanca que cuelga del cable, con el voltaje del foco impreso. Origen: su centro; acostada (cara a +Z)."""
    m = materiales(); raiz = vacio(name, (0, 0, 0), col)
    p = caja(name + '_papel', (30, 18, 0.3), (0, 0, 0), col, m['papel'], bisel=0.1); p.parent = raiz
    t = texto3d(name + '_txt', txt, 7.0, (0, -1.5, 0.2), col, m['tinta'], extrude=0.05); t.parent = raiz
    t2 = texto3d(name + '_txt2', 'FOCO / BULB', 3.0, (0, 5.0, 0.2), col, m['tinta'], extrude=0.05); t2.parent = raiz
    return raiz


def caja_luces(name, col):
    """La caja de cartón de la serie, con la marca del canal al frente (cara −Y). Origen: el centro del fondo."""
    m = materiales(); raiz = vacio(name, (0, 0, 0), col)
    c = caja(name + '_carton', (190, 110, 70), (0, 0, 35), col, m['carton'], bisel=1.5); c.parent = raiz
    k = calcomania_canal(name + '_marca', col, 120, 'h'); k.location = (0, -55.3 * MM, 40 * MM); k.parent = raiz
    t = texto3d(name + '_txt', '50 LUCES', 12, (0, -55.3, 14), col, m['tinta'], rot=(D2R(90), 0, 0), extrude=0.1); t.parent = raiz
    return raiz


# ---------------------------------------------------------------- ayudas para las piezas nuevas
def _unir(objs, name, col):
    """Junta varias mallas (hechas en el mismo marco) en un solo objeto, con el material de la primera."""
    bm = bmesh.new()
    for o in objs: bm.from_mesh(o.data)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(objs[0].data.materials[0])
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o


def _con_llave(obj, otro, llave):
    """Le pone a obj una llave de forma con la forma de `otro` (misma cantidad de vértices) y borra `otro`."""
    obj.shape_key_add(name='Basis'); k = obj.shape_key_add(name=llave); k.value = 0.0     # en Blender 5.3 nacen en 1.0
    for i, v in enumerate(otro.data.vertices): k.data[i].co = v.co
    bpy.data.objects.remove(otro, do_unlink=True); return k


def _mat_calor(name, color, metal=1.0, rough=0.3, fuerza=10.0, brillo=(1.0, 0.30, 0.05), cerca=None, brasas=False):
    """Metal que se pone al rojo: su brillo (naranja) sale de la propiedad «calor» del objeto (0 = frío).
    cerca = r (m): solo brilla cerca de x = 0 del objeto (campana de ancho r). brasas: el brillo sale a manchas (ruido)."""
    m, nt, b = nodes_mat(name)
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    b.inputs['Emission Color'].default_value = (*brillo, 1)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'calor'
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = fuerza
    nt.links.new(at.outputs['Fac'], mu.inputs[0]); sale = mu
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if cerca:
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
        dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = cerca; nt.links.new(sep.outputs['X'], dv.inputs[0])
        sq = nt.nodes.new('ShaderNodeMath'); sq.operation = 'MULTIPLY'; nt.links.new(dv.outputs[0], sq.inputs[0]); nt.links.new(dv.outputs[0], sq.inputs[1])
        ng = nt.nodes.new('ShaderNodeMath'); ng.operation = 'MULTIPLY'; ng.inputs[1].default_value = -1.0; nt.links.new(sq.outputs[0], ng.inputs[0])
        ex = nt.nodes.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; nt.links.new(ng.outputs[0], ex.inputs[0])
        m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; nt.links.new(sale.outputs[0], m2.inputs[0]); nt.links.new(ex.outputs[0], m2.inputs[1]); sale = m2
    if brasas:
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1400.0; nz.inputs['Detail'].default_value = 4.0
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 6.0; nt.links.new(nz.outputs['Fac'], pw.inputs[0])
        k6 = nt.nodes.new('ShaderNodeMath'); k6.operation = 'MULTIPLY'; k6.inputs[1].default_value = 40.0; nt.links.new(pw.outputs[0], k6.inputs[0])
        m3 = nt.nodes.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; nt.links.new(sale.outputs[0], m3.inputs[0]); nt.links.new(k6.outputs[0], m3.inputs[1]); sale = m3
    nt.links.new(sale.outputs[0], b.inputs['Emission Strength'])
    return m


def _lamina(name, x0, x1, ancho, largo, n, col, m):
    """Tira (caja) de x0 a x1 de grueso, ±ancho/2 en Y y de 0 a largo en Z, partida en n tramos (para que se pueda doblar)."""
    bm = bmesh.new(); capas = []
    for i in range(n + 1):
        z = largo * i / n
        capas.append([bm.verts.new((x * MM, y * MM, z * MM)) for x, y in ((x0, -ancho / 2), (x1, -ancho / 2), (x1, ancho / 2), (x0, ancho / 2))])
    for i in range(n):
        a, b = capas[i], capas[i + 1]
        for k in range(4): bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(capas[0][::-1]); bm.faces.new(capas[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o


def _media_cana(name, x0, x1, cy, cz, r_in, r_out, a0, a1, col, m, n=24):
    """Forro recortado: tubo grueso a lo largo de X (de x0 a x1, centro (cy, cz)) solo entre los ángulos a0 y a1
    (medidos desde +Y hacia +Z). Con sus caras de corte, para que se vea el grueso del plástico."""
    bm = bmesh.new(); ang = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    def anillo(x): return [[bm.verts.new((x * MM, (cy + r * math.cos(a)) * MM, (cz + r * math.sin(a)) * MM)) for a in ang] for r in (r_out, r_in)]
    A, B = anillo(x0), anillo(x1)
    for i in range(n):
        bm.faces.new((A[0][i], A[0][i + 1], B[0][i + 1], B[0][i])); bm.faces.new((A[1][i + 1], A[1][i], B[1][i], B[1][i + 1]))
        bm.faces.new((A[0][i + 1], A[0][i], A[1][i], A[1][i + 1])); bm.faces.new((B[0][i], B[0][i + 1], B[1][i + 1], B[1][i]))
    for j in (0, n): bm.faces.new((A[0][j], B[0][j], B[1][j], A[1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    try: o.modifiers.new('suave', 'SMOOTH_BY_ANGLE')
    except Exception: pass
    return o


# ---------------------------------------------------------------- el arbolito de Navidad (el gancho)
COLORES_ARBOL = [(1.0, 0.05, 0.03), (0.05, 0.85, 0.12), (0.06, 0.22, 1.0), (1.0, 0.50, 0.03), (0.72, 0.08, 0.95)]   # rojo, verde, azul, ámbar, morado


def _mat_agujas(name):
    """Las agujas de PVC del arbolito (pelo de partículas): dos verdes de pino al azar, un poco brillosas."""
    m, nt, b = nodes_mat(name)
    hi = nt.nodes.new('ShaderNodeHairInfo'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.008, 0.040, 0.014, 1); ramp.color_ramp.elements[1].color = (0.030, 0.115, 0.040, 1)
    nt.links.new(hi.outputs['Random'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.42
    return m


def arbol_navidad(name, col, alto=560.0, n_focos=72, semilla=3):
    """Arbolito de Navidad de mesa (artificial: ramas de alambre con agujas de PVC alrededor, como un cepillo) en su maceta de madera,
    con una serie de focos de colores en espiral y una estrella amarilla arriba. Origen: el centro del fondo de la maceta (mm).
    Devuelve dict: raiz, mats (un material de luz por color), luces [(luz, k_color)], estrella, luz_estrella."""
    rr = random.Random(semilla); m = materiales(); raiz = vacio(name, (0, 0, 0), col)
    nogal = mat('arbol_maceta', (0.22, 0.10, 0.045), 0.42, coat=0.25)
    cafe = mat('arbol_tronco', (0.10, 0.06, 0.03), 0.75)
    alambre = mat('arbol_alambre', (0.02, 0.06, 0.025), 0.5)
    partes = [revol(name + '_maceta', [(0, 0), (56, 0), (62, 4), (70, 76), (75, 79), (75, 88), (69, 88), (66, 84), (0, 84)], col, nogal, solido=True, steps=64),
              cil(name + '_tierra', 66, 3, (0, 0, 83), col, cafe, eje='z', verts=48),
              cil(name + '_tronco', 7, alto - 175, (0, 0, 85 + (alto - 175) / 2), col, cafe, eje='z', verts=16)]
    z0, z1 = 130.0, alto - 60.0
    def radio(z): f = min(1.0, max(0.0, (z - z0) / (z1 - z0))); return 200.0 * (1 - f) ** 1.08 + 14.0
    ramas = []
    for k in range(13):
        z = z0 + (z1 - z0) * k / 12; R = radio(z); n = max(5, int(R / 12) + 4); off = rr.uniform(0, 6.283)
        for i in range(n):
            a = off + 2 * math.pi * i / n + rr.uniform(-0.18, 0.18); Rr = R * rr.uniform(0.86, 1.06); ca, sa = math.cos(a), math.sin(a)
            pts = [(6 * ca, 6 * sa, z), (0.4 * Rr * ca, 0.4 * Rr * sa, z - 0.06 * Rr), (0.75 * Rr * ca, 0.75 * Rr * sa, z - 0.08 * Rr), (Rr * ca, Rr * sa, z - 0.05 * Rr)]
            ramas.append(tubo(f'{name}_rama_{k}_{i}', suave(pts, 4), 1.5, col, alambre, lados=6))
    ramas.append(tubo(name + '_punta', [(0, 0, z1 - 30), (0, 0, z1 + 15), (0, 0, alto)], 1.8, col, alambre, lados=6))
    ram = _unir(ramas, name + '_ramas', col); partes.append(ram)
    # las agujas: pelo que sale derecho de cada rama (en hair, hair_length = 4 × normal_factor; no tocar normal_factor)
    ag = _mat_agujas(name + '_agujas'); ram.data.materials.append(ag)
    ram.modifiers.new('agujas', 'PARTICLE_SYSTEM'); ps = ram.particle_systems[0].settings
    ps.type = 'HAIR'; ps.count = 60000; ps.hair_length = 26 * MM; ps.emit_from = 'FACE'; ps.use_even_distribution = True
    ps.factor_random = 0.0016; ps.render_step = 1; ps.display_step = 1
    ps.root_radius = 1.0; ps.tip_radius = 0.35; ps.radius_scale = 0.75 * MM; ps.material_slot = ag.name
    # la serie de focos de colores, en espiral de abajo hacia arriba (5 vueltas)
    mats = [mat_luz(f'{name}_luz_{k}', c, 1.0) for k, c in enumerate(COLORES_ARBOL)]
    def en_espiral(s, adentro=0.0):
        z = z0 + 8 + (z1 - z0 - 16) * s; a = 2 * math.pi * 5.0 * s + 0.4
        R = radio(z) * 0.9 + 12 - adentro; return Vector((R * math.cos(a), R * math.sin(a), z)), a
    ruta = [tuple(en_espiral(j / 400, 3.0)[0]) for j in range(401)]
    partes.append(tubo(name + '_cable', ruta, 0.8, col, alambre, lados=6))
    luces = []
    for j in range(n_focos):
        p, a = en_espiral((j + 0.5) / n_focos); k = j % 5
        piv = vacio(f'{name}_foco_{j}', tuple(p * MM), col); piv.parent = raiz
        orienta(piv, (math.cos(a), math.sin(a), 0.55 + rr.uniform(-0.2, 0.3)), (0, 0, 1))
        so = cil(f'{name}_foco_{j}_socket', 2.4, 6, (0, 0, -1), col, m['verde'], eje='z', verts=12); so.parent = piv
        bu = revol(f'{name}_foco_{j}_vidrio', [(0, 0), (2.4, 0.4), (3.0, 2.5), (2.9, 6.5), (2.0, 9.5), (0.9, 11.2), (0, 11.8)], col, mats[k], solido=True, steps=24)
        bu.location = (0, 0, 2 * MM); bu.parent = piv; bu.visible_shadow = False      # si no, tapa su propia luz
        bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); L = bpy.context.object; L.name = f'{name}_foco_{j}_luz'; link(L, col)
        L.data.color = COLORES_ARBOL[k]; L.data.energy = 0.07; L.data.shadow_soft_size = 3 * MM; L.visible_camera = False
        L.parent = piv; L.location = (0, 0, 7 * MM); luces.append((L, k))
    # la estrella (amarillo del canal) con su lucecita
    puntas = [((34 if i % 2 == 0 else 14) * math.sin(math.pi * i / 5), (34 if i % 2 == 0 else 14) * math.cos(math.pi * i / 5)) for i in range(10)]
    est = prisma_y(name + '_estrella', puntas, -4, 4, col, mat_luz(name + '_estrella_luz', AMARILLO, 1.2)); est.location = (0, 0, (alto + 24) * MM); est.visible_shadow = False
    bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); Le = bpy.context.object; Le.name = name + '_estrella_lampara'; link(Le, col)
    Le.data.color = AMARILLO; Le.data.energy = 0.4; Le.data.shadow_soft_size = 0.01; Le.visible_camera = False; Le.location = (0, -12 * MM, (alto + 24) * MM)
    for o in partes + [est, Le]: o.parent = raiz
    return {'raiz': raiz, 'mats': mats, 'luces': luces, 'estrella': est, 'luz_estrella': Le}


# ---------------------------------------------------------------- la manguera con boquilla de pistola
def manguera_pistola(name, col):
    """Manguera de jardín (Ø 16 mm) con boquilla de pistola, acostada de lado en la mesa: el cañón apunta a +X (el agua sale hacia +X),
    el mango queda hacia −Y (la cámara) y la manguera entra por abajo del mango y sigue hacia −Y.
    Origen: la mesa, debajo de la salida del agua. La boca queda a z = 12.5 mm.
    Devuelve dict: raiz, gatillo (vacío que gira sobre su Y local: + = apretado), tubo (llave de forma «doblada»), boca (mm)."""
    m = materiales(); raiz = vacio(name, (0, 0, 0), col)
    cuerpo = mat('pistola_cuerpo', (0.042, 0.058, 0.138), 0.3, metal=0.7, coat=0.3)         # azul pizarra #3A4568, metálico
    hule = mat('pistola_hule', (0.018, 0.020, 0.026), 0.62)
    gat_m = mat('pistola_gatillo', AMARILLO, 0.35, coat=0.3)
    # la pistola, parada (cañón a +X, mango hacia −Z, origen en la boca); al final se acuesta sobre la mesa
    pis = vacio(name + '_pistola', (0, 0, 12.5 * MM), col); pis.parent = raiz; pis.rotation_euler = (D2R(-90), 0, 0)
    pz = [revol(name + '_cabeza', [(0, 0), (3.0, 0), (3.6, -0.8), (11.0, -1.2), (12.0, -2.6), (12.0, -15.0), (10.5, -16.5), (0, -16.5)], col, hule, solido=True, steps=48, eje='x'),
          cil(name + '_boca', 2.2, 0.6, (0.1, 0, 0), col, m['tinta'], eje='x', verts=20),
          cil(name + '_canon', 8.0, 58, (-45.5, 0, 0), col, cuerpo, eje='x', verts=32),
          revol(name + '_cola', [(0, -74), (8.3, -74), (7.6, -79), (5.0, -83), (0, -84.5)], col, cuerpo, solido=True, steps=32, eje='x'),
          perfil_xz(name + '_mango', [[(-60, -5), (-82, -5), (-101, -58), (-108, -90), (-86, -97), (-80, -64), (-64, -12)]], col, hule, 22, bisel=3.0)]
    for k in range(20):    # la perilla de la cabeza, estriada
        a = 2 * math.pi * k / 20
        r_ = caja(f'{name}_estria_{k}', (11, 1.4, 1.0), (-8.6, 12.1 * math.cos(a), 12.1 * math.sin(a)), col, hule, bisel=0.3); r_.rotation_euler.x = a - math.pi / 2; pz.append(r_)
    gat = vacio(name + '_gatillo', (-34 * MM, 0, -9 * MM), col)
    g = perfil_xz(name + '_gatillo_m', [[(4, 0), (-4, 0), (-24, -52), (-28, -74), (-20, -76), (-14, -54), (0, -6)]], col, gat_m, 14, bisel=2.5); g.parent = gat
    con = vacio(name + '_conexion', (-99 * MM, 0, -104 * MM), col); orienta(con, (-0.35, 0, -0.94), (0, 1, 0))
    for o_ in (cil(name + '_cople', 11.0, 16, (0, 0, 0), col, m['laton'], eje='z', verts=32),
               cil(name + '_cople_anillo', 12.0, 3, (0, 0, -6.5), col, m['laton'], eje='z', verts=32)): o_.parent = con
    for o_ in pz + [gat, con]: o_.parent = pis
    # la manguera (en el marco de la mesa): recta, y doblada en un solo punto (mismos puntos → llave de forma)
    recta = [(-102, -112, 11), (-112, -140, 8), (-121, -180, 8), (-124, -225, 8), (-122, -270, 8), (-115, -315, 8), (-100, -360, 8),
             (-80, -405, 8), (-62, -450, 8), (-50, -500, 8), (-42, -560, 8), (-36, -640, 8), (-30, -740, 8), (-20, -900, 8)]
    doblada = [(-102, -112, 11), (-112, -140, 8), (-121, -180, 8), (-124, -225, 8), (-121, -262, 9), (-110, -286, 14), (-101, -266, 10),
               (-104, -232, 8), (-95, -202, 8), (-70, -205, 8), (-48, -280, 8), (-38, -420, 8), (-30, -600, 8), (-20, -900, 8)]
    mg = mat('manguera_hule', (0.05, 0.30, 0.10), 0.35, coat=0.3, bump=True, bump_scale=160, bump_strength=0.06)
    tb = tubo(name + '_tubo', suave(recta, 8), 8.0, col, mg, lados=16); tb.parent = raiz
    _con_llave(tb, tubo(name + '_tmp', suave(doblada, 8), 8.0, col, mg, lados=16), 'doblada')
    return {'raiz': raiz, 'gatillo': gat, 'tubo': tb, 'boca': (0.0, 0.0, 12.5)}


# ---------------------------------------------------------------- el cable por dentro (el corto)
def cable_corte(name, col):
    """El cable de la serie partido para ver por dentro: dos alambres de 7 hilos de cobre (Ø 0.6) con su forro verde (Ø 1.9),
    acostados a lo largo de X y pegados (y = ±0.95). Entre x = −11 y 11 el forro de arriba está recortado y se ve el cobre.
    En el centro, una ventanita de forro que se derrite (se esconde) y en su lugar queda el forro quemado; los cobres se doblan
    hasta tocarse (llave de forma «corto»). Medidas reales en mm: se escala al usarla. Origen: el punto del corto, sobre la mesa.
    Devuelve dict: raiz, cobres [2], sano [forro del centro que se derrite], quemado, punto (mm local del contacto)."""
    m = materiales(); raiz = vacio(name, (0, 0, 0), col)
    cobre = _mat_calor(name + '_cobre', (0.95, 0.52, 0.32), metal=1.0, rough=0.28, fuerza=6.0, cerca=2.2 * MM)
    forro = mat(name + '_forro', (0.02, 0.11, 0.035), 0.45, bump=True, bump_scale=900, bump_strength=0.04)
    quem = _mat_calor(name + '_quemado', (0.035, 0.022, 0.014), metal=0.0, rough=0.85, fuerza=2.0, brillo=(1.0, 0.25, 0.04), brasas=True)
    rz, R_IN, R_OUT = 0.95, 0.40, 0.95
    partes, cobres, sano = [], [], []
    for lado, cy in ((0, -0.95), (1, 0.95)):
        for x0, x1 in ((-40, -11), (11, 40)):
            partes.append(tubo(f'{name}_forro_{lado}_{x0}', [(x0, cy, rz), (x1, cy, rz)], R_OUT, col, forro, lados=24))
        for x0, x1, lista in ((-11, -3.5, partes), (-3.5, 3.5, sano), (3.5, 11, partes)):
            lista.append(_media_cana(f'{name}_cana_{lado}_{x0}', x0, x1, cy, rz, R_IN, R_OUT, math.pi, 2 * math.pi, col, forro))
        # el cobre: 7 hilos torcidos (uno al centro y 6 alrededor), juntos en una malla
        hilos = []
        for h in range(7):
            pts = []
            for i in range(161):
                x = -40 + 80 * i / 160; a = 2 * math.pi * x / 6.0 + h * math.pi / 3
                rr_ = 0.0 if h == 6 else 0.2
                pts.append((x, cy + rr_ * math.cos(a), rz + rr_ * math.sin(a)))
            hilos.append(tubo(f'{name}_hilo_{lado}_{h}', pts, 0.1, col, cobre, lados=6))
        c = _unir(hilos, f'{name}_cobre_{lado}', col); c['calor'] = 0.0
        # el corto: el cobre se dobla hacia el otro hasta tocarlo (y = 0 en x = 0)
        k = c.shape_key_add(name='Basis'); k = c.shape_key_add(name='corto'); k.value = 0.0; s = 1 if cy < 0 else -1
        for i, v in enumerate(c.data.vertices):
            d = 0.66 * math.exp(-(v.co.x / MM / 2.4) ** 2)
            k.data[i].co = v.co + Vector((0, s * d * MM, -0.05 * d * MM))
        cobres.append(c)
    q = esfera(name + '_quemado', 1.0, (0, 0, 0.42), col, quem, seg=20); q.scale = (4.2, 2.4, 0.55); q['calor'] = 0.0
    sb = q.modifiers.new('fino', 'SUBSURF'); sb.levels = 1; sb.render_levels = 2
    tx = bpy.data.textures.new(name + '_grumos', 'CLOUDS'); tx.noise_scale = 0.0005
    dm = q.modifiers.new('grumos', 'DISPLACE'); dm.texture = tx; dm.strength = 0.35 * MM; dm.mid_level = 0.5
    for o in partes + sano + cobres + [q]: o.parent = raiz
    return {'raiz': raiz, 'cobres': cobres, 'sano': sano, 'quemado': q, 'punto': (0.0, 0.0, rz)}


# ---------------------------------------------------------------- el foco intermitente por dentro, en grande
def bimetal_detalle(name, col):
    """El foco de punta roja por dentro: base, perla, los dos alambres, el poste que sostiene una punta del filamento y la tirita
    de dos metales (capa de latón y capa de acero) pegada al alambre izquierdo. En frío la punta de la tirita toca el botón del poste
    y la corriente pasa: alambre izq. → tirita → poste → filamento → alambre der. Al calentarse se dobla hacia −X y se abre.
    Solo la mitad de atrás del vidrio (para ver adentro). Medidas reales en mm, se escala al usarla. Origen: el fondo de la base.
    Devuelve dict: raiz, tira (vacío en la base de la tirita), capas [2] (con modificador «dobla»), filamento, vidrio, ruta (mm)."""
    m = materiales(); raiz = vacio(name, (0, 0, 0), col)
    partes = [revol(name + '_base', [(0, 0), (3.0, 0), (3.2, 0.6), (3.3, 7.6), (3.9, 7.9), (3.9, 9.0), (2.9, 9.3), (0, 9.3)], col, m['base'], solido=True, steps=64),
              cil(name + '_perla', 1.4, 1.5, (0, 0, 10.3), col, m['perla'], eje='z', verts=32)]
    vid = revol(name + '_vidrio', [(2.2, 8.6), (2.75, 9.2), (2.8, 12), (2.78, 17), (2.6, 19.5), (2.1, 21.3), (1.3, 22.6), (0.6, 23.3), (0.35, 23.9), (0.0, 24.1)],
                col, m['vidrio'], angulo=math.pi, grosor=0.3, steps=64)
    vid['luz'] = 0.0; partes.append(vid)
    partes.append(revol(name + '_punta_roja', [(2.66, 19.0), (2.5, 20.0), (2.0, 21.6), (1.25, 22.8), (0.62, 23.45), (0.4, 24.0), (0.0, 24.25)], col, m['rojo'],
                        angulo=math.pi, grosor=0.12, steps=64))
    partes += [tubo(name + '_alambre_izq', [(-0.8, 0, 0.2), (-0.8, 0, 9.0), (-0.8, 0, 13.4)], 0.125, col, m['niquel'], lados=12),
               tubo(name + '_alambre_der', [(0.8, 0, 0.2), (0.8, 0, 9.0), (0.8, 0, 17.0)], 0.125, col, m['niquel'], lados=12),
               tubo(name + '_poste', [(0.05, 0, 10.6), (0.05, 0, 17.0)], 0.11, col, m['niquel'], lados=12),
               esfera(name + '_boton', 0.20, (-0.07, 0, 16.22), col, m['acero'], seg=16)]
    fil = tubo(name + '_filamento', helice(0.16, 0.75, 8, eje='x', n=10, p0=(0.05, 0, 17.0)), 0.035, col, m['filamento'], lados=6)
    fil['luz'] = 0.0; partes.append(fil)
    # la tirita: nace en el alambre izquierdo (z 13.3) y sube casi derecha hasta el botón del poste; capa de latón (−X) y de acero (+X)
    tira = vacio(name + '_tira', (-0.51 * MM, 0, 13.3 * MM), col); tira.rotation_euler.y = D2R(8.6)
    capas = []
    for k, (x0, x1, color) in enumerate(((-0.16, 0.0, (0.95, 0.68, 0.26)), (0.0, 0.16, (0.40, 0.43, 0.48)))):   # latón dorado / acero gris
        c = _lamina(f'{name}_capa_{k}', x0, x1, 0.5, 2.95, 24, col, _mat_calor(f'{name}_capa_{k}_m', color, metal=1.0, rough=0.25, fuerza=4.0))
        c['calor'] = 0.0; c.parent = tira
        dm = c.modifiers.new('dobla', 'SIMPLE_DEFORM'); dm.deform_method = 'BEND'; dm.deform_axis = 'Y'; dm.angle = 0.0
        capas.append(c)
    for o in partes + [tira]: o.parent = raiz
    # por dónde corre la corriente (un poco al frente de los alambres, para que se vea)
    ruta = [(-0.8, -0.35, 11.2), (-0.8, -0.35, 13.2), (-0.51, -0.35, 13.4), (-0.1, -0.35, 16.1), (0.05, -0.35, 16.3), (0.05, -0.35, 17.0),
            (0.45, -0.35, 17.0), (0.8, -0.35, 17.0), (0.8, -0.35, 11.2)]
    return {'raiz': raiz, 'tira': tira, 'capas': capas, 'filamento': fil, 'vidrio': vid, 'ruta': ruta}
