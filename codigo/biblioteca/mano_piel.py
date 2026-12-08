# Mano derecha de una sola piel: esferas a lo largo de los huesos según la pose, unidas y suavizadas, con sus uñas.
# Nació en «¿Cómo queda recta una esquina sin escuadra?» (5-dic-2026); los agarres medidos (abre, muneca_dobla, pinza) vienen de «El candado de
# maleta» (7-dic-2026). En la biblioteca desde el 7-dic-2026. Para que la mano no atraviese lo que sostiene, úsala con manos.py.
# Ejes: los dedos van hacia +Z, la palma mira a −Y (el dorso a +Y) y el pulgar sale hacia +X. Origen: la muñeca. Medidas en mm (mano de 185 × 84).
import bpy, math, bmesh
from mathutils import Vector, Matrix, Quaternion
from comun_escena import *
from ayudas import *
from formas import *
D2R = math.radians
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

# índice, medio, anular, meñique: nudillo, falanges, radio en la base
DEDOS = [((27, 3, 90), (44, 26, 23), 11.0), ((9, 5, 95), (48, 29, 24), 11.3), ((-9, 4, 91), (45, 28, 24), 10.7), ((-26, 1, 82), (35, 21, 21), 9.5)]
# por pose: apertura de los dedos hacia los lados y doblez de cada coyuntura (grados), y a dónde va el pulgar
POSES = {
    'abierta': dict(lado=(9, 2, -5, -13), dobla=((12, 14, 8), (9, 13, 8), (12, 15, 9), (16, 17, 10)), pulgar=None),
    'empuja': dict(lado=(4, 1, -2, -6), dobla=((8, 12, 6), (6, 12, 6), (8, 13, 7), (12, 14, 8)), pulgar=None),
    'pinza': dict(lado=(2, 1, -3, -8), dobla=((48, 42, 18), (58, 52, 26), (66, 58, 30), (70, 60, 30)), pulgar=0),
    'agarra': dict(lado=(3, 1, -2, -5), dobla=((58, 36, 12), (60, 38, 14), (63, 40, 16), (66, 42, 18)), pulgar=0),
    'puno': dict(lado=(2, 1, -1, -3), dobla=((68, 78, 34), (70, 80, 36), (72, 82, 38), (74, 84, 40)), pulgar=1),
    # Agarres medidos (7-dic-2026, «El candado de maleta»: la pinza de siempre junta las dos yemas y atravesaba lo que sostenía).
    # Se piden con abre = los mm que deben quedar libres entre el índice y el pulgar (el grueso de lo que se pellizca).
    #   pinza_puno: yema contra yema, con los otros tres dedos recogidos en la palma (no estorban ni tocan la mesa).
    #   llave:      como se agarra una llave: la yema del pulgar contra el costado del índice, que va doblado en gancho.
    'pinza_puno': dict(lado=(2, 1, -1, -3), dobla=((52, 44, 18), (72, 82, 38), (74, 84, 40), (76, 86, 42)), pulgar=0, tipo='yema'),
    #   pinza_alta: la misma, con el índice menos doblado: para cosas de 14 mm o más (con menos, el pulgar no alcanza).
    'pinza_alta': dict(lado=(2, 1, -1, -3), dobla=((46, 38, 14), (72, 82, 38), (74, 84, 40), (76, 86, 42)), pulgar=0, tipo='yema'),
    'llave': dict(lado=(2, 1, -1, -3), dobla=((75, 85, 30), (78, 86, 36), (80, 88, 38), (82, 90, 40)), pulgar=0, tipo='lado'),
    #   placa:      como se carga algo plano (una laptop, un plato): los cuatro dedos derechos por abajo y el pulgar encima.
    #               (el anular y el meñique nacen más abajo en la palma: se doblan menos para no pasarse del plano del índice)
    'placa': dict(lado=(4, 1, -2, -6), dobla=((25, 0, 0), (25, 0, 0), (22, 0, 0), (13, 0, 0)), pulgar=0, tipo='placa'),
}
AGARRE = Vector((0, -27, 78))     # mm: por aquí pasa el mango que aprieta el puño (a lo largo de X)
R_PULGAR = 8.6                    # mm: radio de la punta del pulgar


def _mezcla(nt, modo, fac, a, b):
    """Nodo Mix de color (Blender 4/5): devuelve su salida de color."""
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = modo
    ent = [s for s in m.inputs if s.type == 'RGBA']; sal = next(s for s in m.outputs if s.type == 'RGBA')
    for s, v in ((m.inputs['Factor'], fac), (ent[0], a), (ent[1], b)):
        if isinstance(v, (int, float)): s.default_value = v
        elif isinstance(v, tuple): s.default_value = (*v, 1) if len(v) == 3 else v
        else: nt.links.new(v, s)
    return sal


def _mat_piel():
    """Piel que no se vea de hule (7-dic-2026): manchas suaves, los pliegues y el espacio entre los dedos más oscuros y rojizos
    (oclusión de la misma malla), nudillos y yemas más rosados (lo saliente), brillo que cambia por zonas, poros y arrugas finas,
    y luz que entra en la piel (sin brillo de tela: la blanquea). Uñas con laca natural y el borde libre más claro."""
    if 'piel_mano' in bpy.data.materials: return bpy.data.materials['piel_mano'], bpy.data.materials['una_mano']
    m = mat('piel_mano', (0.46, 0.25, 0.165), 0.5); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Subsurface Weight'].default_value = 0.55; b.inputs['Subsurface Radius'].default_value = (1.0, 0.38, 0.22)
    b.inputs['Subsurface Scale'].default_value = 0.0016
    try: b.subsurface_method = 'RANDOM_WALK_SKIN'
    except Exception: pass
    b.inputs['Specular IOR Level'].default_value = 0.45
    tc = nt.nodes.new('ShaderNodeTexCoord')
    def ruido(escala, detalle=3.0, rug=0.5):
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = detalle
        n.inputs['Roughness'].default_value = rug; nt.links.new(tc.outputs['Object'], n.inputs['Vector']); return n
    def rampa(entrada, p0, c0, p1, c1):
        r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = p0, (*c0, 1) if len(c0) == 3 else c0, p1, (*c1, 1) if len(c1) == 3 else c1
        nt.links.new(entrada, r.inputs['Fac']); return r.outputs['Color']
    # color: manchas grandes y chicas (poco contraste: la piel real casi no cambia de tono)
    base = rampa(ruido(18, 4).outputs['Fac'], 0.35, (0.41, 0.18, 0.11), 0.68, (0.52, 0.27, 0.17))
    base = _mezcla(nt, 'MULTIPLY', 0.25, base, rampa(ruido(140, 2).outputs['Fac'], 0.4, (0.93, 0.88, 0.86), 0.65, (1, 1, 1)))
    # lo saliente (nudillos, yemas, la orilla de la palma) más rosado
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sal = nt.nodes.new('ShaderNodeMapRange'); sal.inputs['From Min'].default_value = 0.5; sal.inputs['From Max'].default_value = 0.535
    nt.links.new(geo.outputs['Pointiness'], sal.inputs['Value'])
    rosa = _mezcla(nt, 'MULTIPLY', 1.0, base, (1.0, 0.74, 0.72))
    color = _mezcla(nt, 'MIX', sal.outputs['Result'], base, rosa)
    # los pliegues y entre los dedos: más oscuro y rojizo (solo cuenta la misma mano, no la mesa)
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.only_local = True; ao.samples = 8; ao.inputs['Distance'].default_value = 0.009
    hondo = nt.nodes.new('ShaderNodeMath'); hondo.operation = 'SUBTRACT'; hondo.inputs[0].default_value = 1.0
    nt.links.new(ao.outputs['AO'], hondo.inputs[1])
    color = _mezcla(nt, 'MULTIPLY', hondo.outputs['Value'], color, (0.50, 0.28, 0.25))
    nt.links.new(color, b.inputs['Base Color'])
    # brillo: más grasa en unas zonas que en otras
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.40; rr.inputs['To Max'].default_value = 0.60
    nt.links.new(ruido(55, 3).outputs['Fac'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    # relieve: poros (0.4 mm) y arrugas finas (unos 3 mm)
    po = nt.nodes.new('ShaderNodeTexVoronoi'); po.inputs['Scale'].default_value = 2500; nt.links.new(tc.outputs['Object'], po.inputs['Vector'])
    b1 = nt.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = 0.10; b1.inputs['Distance'].default_value = 0.0003
    nt.links.new(po.outputs['Distance'], b1.inputs['Height'])
    b2 = nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = 0.07; b2.inputs['Distance'].default_value = 0.0005
    nt.links.new(ruido(330, 8, 0.65).outputs['Fac'], b2.inputs['Height']); nt.links.new(b1.outputs['Normal'], b2.inputs['Normal'])
    nt.links.new(b2.outputs['Normal'], b.inputs['Normal'])
    # uñas: rosadas con brillo de laca natural; el borde libre (hacia la punta del dedo, +Y de la uña) más claro
    u = mat('una_mano', (0.60, 0.37, 0.31), 0.32, coat=0.2); nu = u.node_tree; bu_ = nu.nodes['Principled BSDF']
    bu_.inputs['Coat Roughness'].default_value = 0.25; bu_.inputs['Subsurface Weight'].default_value = 0.3
    bu_.inputs['Subsurface Radius'].default_value = (1.0, 0.5, 0.35); bu_.inputs['Subsurface Scale'].default_value = 0.001
    tu = nu.nodes.new('ShaderNodeTexCoord'); se = nu.nodes.new('ShaderNodeSeparateXYZ'); nu.links.new(tu.outputs['Generated'], se.inputs['Vector'])
    ru = nu.nodes.new('ShaderNodeValToRGB'); e = ru.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.90, (0.60, 0.37, 0.31, 1), 0.97, (0.76, 0.62, 0.54, 1)
    nu.links.new(se.outputs['Y'], ru.inputs['Fac']); nu.links.new(ru.outputs['Color'], bu_.inputs['Base Color'])
    return m, u


def _linea(esf, a, b, ra, rb, paso=2.2):
    n = max(2, int((b - a).length / paso))
    for i in range(n + 1):
        k = i / n; esf.append((a.lerp(b, k), ra + (rb - ra) * k))


def mano(name, col, pose='abierta', m_manga=None, largo_brazo=520, abre=None, muneca_dobla=0.0):
    """Devuelve dict: raiz. Deja vacíos <name>_dedo0..3 (índice a meñique) y <name>_pulgar en las yemas.
    abre (mm): con una pose de agarre medido ('pinza_puno', 'llave'), cuánto queda libre entre el índice y el pulgar; pinza(d) dice dónde.
    muneca_dobla (grados): dobla la muñeca; + hacia la palma, − hacia el dorso (el antebrazo sube cuando los dedos bajan a la mesa)."""
    P_ = POSES[pose]; piel, una_m = _mat_piel()
    medido = abre is not None and P_.get('tipo')
    raiz = vacio(name, (0, 0, 0), col); esf = []; unas = []; puntas = {}
    muneca = [Vector((14, 0, 2)), Vector((5, 1, 2)), Vector((-5, 1, 2)), Vector((-14, 0, 2))]
    for k, (nud, fal, r) in enumerate(DEDOS):
        nud = Vector(nud); _linea(esf, muneca[k], nud, 15.5, r + 2.6, 3)            # metacarpiano: la palma
        _linea(esf, muneca[k] + Vector((0, -5, 14)), nud + Vector((0, -5, -10)), 12, r + 1.5, 3)   # carne de la palma
        eje_x = Quaternion(Y, D2R(P_['lado'][k])) @ X; d = Quaternion(Y, D2R(P_['lado'][k])) @ Z
        p = nud; radios = (r, r * 0.95, r * 0.87, r * 0.74); art = [p]; dor = []
        for j in range(3):
            d = Quaternion(eje_x, D2R(P_['dobla'][k][j])) @ d                         # doblar hacia la palma (−Y)
            dorso = (-d.cross(eje_x)).normalized()
            if medido: dorso = -dorso                                                 # −(d × x) es el lado de la yema: el dorso es el otro, con cualquier doblez
            elif dorso.dot(Y) < 0 and sum(P_['dobla'][k][:j + 1]) < 90: dorso = -dorso
            q = p + d * fal[j] * (0.86 if j == 2 else 1)
            mitad = p.lerp(q, 0.5) - dorso * 0.9                                       # la yema es más carnosa por la palma
            _linea(esf, p, mitad, radios[j], (radios[j] + radios[j + 1]) / 2 * 0.985); _linea(esf, mitad, q, (radios[j] + radios[j + 1]) / 2 * 0.985, radios[j + 1])
            if j < 2: esf.append((q + dorso * 1.0, radios[j + 1] * 1.04))                # el nudillo se nota por arriba
            p = q; art.append(p); dor.append(dorso)
        unas.append((p - d * 3.0 + dorso * radios[3] * 0.74, d, dorso, r * 0.50)); puntas['dedo%d' % k] = p + d * radios[3] * 0.7 - dorso * radios[3] * 0.6
        if k == 0 and medido:                                                         # contra qué aprieta el pulgar, y hacia dónde
            if P_['tipo'] == 'yema': toca, hacia_p, r_toca = p - d * 2.0, -dorso, radios[3]          # la yema del índice
            elif P_['tipo'] == 'placa': toca, hacia_p, r_toca = art[0].lerp(art[1], 0.6), -dor[0], (radios[0] + radios[1]) / 2   # la palma de su primera falange
            else: toca, hacia_p, r_toca = art[1].lerp(art[2], 0.35), eje_x.copy(), radios[1]          # el costado de su falange de en medio
    for k in range(3):
        n0, n1 = Vector(DEDOS[k][0]), Vector(DEDOS[k + 1][0])
        for u in (0.33, 0.67):
            a, c = muneca[k].lerp(muneca[k + 1], u), n0.lerp(n1, u) + Vector((0, -0.5, -7))
            _linea(esf, a, c, 15.3, 11.6, 3); _linea(esf, a + Vector((0, -5, 14)), c + Vector((0, -5, -6)), 12, 10.5, 3)
    # pulgar: de la base (junto a la muñeca) a la yema; en pinza, agarra y puño busca la yema del índice o del medio
    b0, f1, f2 = Vector((22, -7, 16)), 33.0, 27.0
    if P_['pulgar'] is None:
        d0 = Vector((0.70, -0.22, 0.72)).normalized() if pose == 'abierta' else Vector((0.52, -0.2, 0.83)).normalized()
        mc = b0 + d0 * 44; d1 = (d0 + Vector((-0.12, -0.06, 0.45))).normalized(); ip = mc + d1 * f1
        d2 = (d1 + Vector((-0.12, -0.05, 0.22))).normalized(); tip = ip + d2 * f2 * 0.86
    else:
        if medido: meta = toca + hacia_p * (r_toca + abre + R_PULGAR)                   # la punta del pulgar queda a `abre` mm del índice
        else: meta = puntas['dedo%d' % P_['pulgar']] + (b0 - puntas['dedo%d' % P_['pulgar']]).normalized() * 7.5
        dm = (meta - b0); mc = b0 + (dm.normalized() + Vector((0.34, -0.10, -0.02))).normalized() * 44
        if medido:                                                                    # si el pulgar no alcanza, su base se abre menos hacia afuera
            for s in (0.75, 0.5, 0.25, 0.0):
                if (meta - mc).length <= f1 + f2 * 0.86 - 0.5: break
                mc = b0 + (dm.normalized() + Vector((0.34, -0.10, -0.02)) * s).normalized() * 44
        v = meta - mc; L = min(v.length, f1 + f2 * 0.86 - 0.5); a2, c2 = f1, f2 * 0.86
        u = v.normalized(); polo = (Vector((0.8, -0.6, 0.1))); polo = (polo - u * polo.dot(u)).normalized()
        ca = (a2 * a2 + L * L - c2 * c2) / (2 * a2 * L); ca = max(-1, min(1, ca)); sa = math.sqrt(1 - ca * ca)
        ip = mc + (u * ca + polo * sa) * a2; tip = mc + u * L; d2 = (tip - ip).normalized()
    _linea(esf, b0, mc, 16.5, 13.0); _linea(esf, mc, ip, 12.0, 11.0); _linea(esf, ip, ip.lerp(tip, 0.55), 11.0, 11.2); _linea(esf, ip.lerp(tip, 0.55), tip, 11.2, 8.6)
    for k in (0.25, 0.5, 0.75):   # la piel entre el pulgar y el índice
        a = b0.lerp(mc, 0.35 + 0.5 * k); c = muneca[0].lerp(Vector(DEDOS[0][0]), 0.35 + 0.35 * k); _linea(esf, a, c, 10.5, 10.5, 4)
    _linea(esf, Vector((-16, -2, 6)), Vector((-23, -5, 34)), 11, 13.5, 2); _linea(esf, Vector((-23, -5, 34)), Vector((-27, -4, 66)), 13.5, 11, 2)              # carne del lado del meñique
    hacia = (toca - tip) if medido else (puntas['dedo%d' % (P_['pulgar'] or 0)] - tip) if P_['pulgar'] is not None else Vector((-0.75, -0.45, 0))
    hacia = (hacia - d2 * hacia.dot(d2)).normalized(); dorso_p = -hacia
    unas.append((tip - d2 * 3.5 + dorso_p * 8.6 * 0.80, d2, dorso_p, 7.0)); puntas['pulgar'] = tip + d2 * 4 + hacia * 5
    if medido: raiz['pinza_i'] = list(toca); raiz['pinza_t'] = list(tip)              # mm: de aquí mide pinza() el hueco en la malla
    # muñeca y antebrazo: óvalos que se ensanchan hacia el codo. Con muneca_dobla, el antebrazo se dobla en los primeros 25 mm
    w = D2R(muneca_dobla); c_ = Vector((0, 0, 6)); codo = Matrix.Identity(4)
    raiz['brazo'] = [0.0, -math.sin(w), -math.cos(w)]                                  # hacia dónde se va el antebrazo (de la muñeca al codo)
    for i in range(34):
        s = max(0.0, i * 3 - 6); u = i / 33; a = w * min(1.0, s / 25.0)
        if i: c_ = c_ + Vector((0, -math.sin(a), -math.cos(a))) * 3
        esf.append((c_.copy(), (27.5 + 5.5 * u, 18.5 + 5.5 * u, 20), Matrix.Rotation(-a, 4, 'X')))
        if abs(s - 27) < 1e-6: codo = Matrix.Translation(c_ * MM) @ Matrix.Rotation(-w, 4, 'X') @ Matrix.Translation((0, 0, 27 * MM))   # lleva la manga recta a su lugar
    bm = bmesh.new()
    for c, r, *giro in esf:
        e = r if isinstance(r, tuple) else (r, r, r)
        bmesh.ops.create_icosphere(bm, subdivisions=2 if e[0] < 18 else 4, radius=MM, matrix=Matrix.Translation(c * MM) @ (giro[0] if giro else Matrix.Identity(4)) @ Matrix.Diagonal((*e, 1)))
    me = bpy.data.meshes.new(name + '_piel'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name + '_piel', me); col.objects.link(o)
    rm = o.modifiers.new('remallar', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 1.25 * MM
    sm = o.modifiers.new('suave', 'SMOOTH'); sm.iterations = 12; sm.factor = 0.6
    dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    o.modifiers.clear(); o.data = me2; bpy.data.meshes.remove(me)
    for p_ in me2.polygons: p_.use_smooth = True
    me2.materials.append(piel); pegar(o, raiz)
    for i, (c, d, n, w) in enumerate(unas):
        u = esfera(name + '_una%d' % i, 1.0, (0, 0, 0), col, una_m, seg=20)
        x = d.cross(n).normalized(); u.matrix_world = Matrix.Translation(c * MM) @ Matrix((x, d, n)).transposed().to_4x4() @ Matrix.Diagonal((w, w * 1.25, 1.7, 1))
        u.parent = raiz; u.matrix_parent_inverse = Matrix.Identity(4)
    for k, p_ in puntas.items(): e = vacio(name + '_' + k, tuple(p_ * MM), col); e.parent = raiz
    # manga de camisa con su puño; el brazo sigue hasta salir del cuadro (nada cortado en el aire)
    tela = m_manga or bpy.data.materials.get('tela_camisa') or mat('tela_camisa', (0.05, 0.11, 0.2), 0.85, sheen=0.5)
    L = largo_brazo
    mg = revol(name + '_manga', [(34, -52), (35, -56), (35.5, -108), (34, -112), (37, -118)] + [(37 + i * 0.9 + 1.3 * math.sin(i * 2.1), -118 - (L - 118) * i / 22) for i in range(1, 23)],
               col, tela, grosor=1.6, steps=64); mg.scale.y = 0.82
    if muneca_dobla: mg.matrix_world = codo @ Matrix.Diagonal((1, 0.82, 1, 1))
    tx = bpy.data.textures.new(name + '_arrugas', 'CLOUDS'); tx.noise_scale = 0.05
    ds = mg.modifiers.new('arrugas', 'DISPLACE'); ds.texture = tx; ds.strength = 0.006; ds.mid_level = 0.5; ds.texture_coords = 'OBJECT'
    pegar(mg, raiz)
    return {'raiz': raiz}


def pinza(d):
    """Dónde pellizca una mano de agarre medido, medido en su malla ya suavizada (todo en el sistema de la mano, en metros):
    centro del hueco entre el índice y el pulgar, eje (del índice hacia el pulgar) y hueco libre. Negativo: los dedos se enciman."""
    from mathutils.bvhtree import BVHTree
    raiz = d['raiz']; piel = next(o for o in raiz.children if o.name.endswith('_piel'))
    i, t = Vector(raiz['pinza_i']) * MM, Vector(raiz['pinza_t']) * MM; e = (t - i).normalized()
    arbol = BVHTree.FromPolygons([v.co.copy() for v in piel.data.vertices], [tuple(p.vertices) for p in piel.data.polygons])
    a = arbol.ray_cast(i, e)[0]; b = arbol.ray_cast(t, -e)[0]                         # donde acaba el índice y donde empieza el pulgar
    if a is None or b is None: return {'centro': (i + t) / 2, 'eje': e, 'hueco': -1.0}
    return {'centro': (a + b) / 2, 'eje': e, 'hueco': (b - a).dot(e)}


def copia(d, name, col):
    """Otra mano igual (comparte la malla): para repetir una pose sin volver a remallar."""
    viejo = d['raiz']; nuevo = {}
    for o in [viejo] + list(viejo.children_recursive):
        c = o.copy(); c.name = o.name.replace(viejo.name, name, 1); col.objects.link(c); nuevo[o] = c
        c.animation_data_clear()                       # la copia no comparte claves con la original
    for o, c in nuevo.items():
        if o.parent in nuevo: c.parent = nuevo[o.parent]
    return {'raiz': nuevo[viejo]}


def agarra_mango(d, punto, eje, brazo):
    """Pone el puño en un mango: `punto` (m, en el mundo o en el papá de la mano) es donde aprieta, `eje` la dirección del mango
    y `brazo` hacia dónde se va el antebrazo (se ajusta para quedar perpendicular al mango)."""
    x = Vector(eje).normalized(); b = Vector(brazo); z = -(b - x * b.dot(x)).normalized(); y = z.cross(x)
    R = Matrix((x, y, z)).transposed()
    d['raiz'].rotation_euler = R.to_euler(); d['raiz'].location = Vector(punto) - R @ (AGARRE * MM)
    return d['raiz']
