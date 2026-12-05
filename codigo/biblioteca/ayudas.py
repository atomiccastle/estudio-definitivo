# BIBLIOTECA DEL CANAL · ayudas de geometría y animación (nacieron en hoyito-lata y chispas-taladro).
#   from ayudas import *
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
from comun_escena import *

D2R = math.radians
AMARILLO = (1.0, 0.578, 0.010)          # #FFC81A, el sello del canal
NARANJA = (0.855, 0.254, 0.0044)        # #EE8A0E, el naranja del logo: la pieza que nombra la voz se enciende así
TINTA = (0.012, 0.014, 0.02)            # #0D111D


# ---------------------------------------------------------------- materiales
def mat_luz(name, color, fuerza=4.0):
    m, nt, b = nodes_mat(name)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Emission Color'].default_value = (*color, 1)
    b.inputs['Emission Strength'].default_value = fuerza
    return m


def _fcurves_id(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    try: return list(act.fcurves)
    except AttributeError:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: out += list(cb.fcurves)
        return out


def clave_nodo(nt, socket, t, v, interp='LINEAR'):
    """Clave en un valor de un nodo (socket.default_value) en el segundo t."""
    socket.default_value = v; socket.keyframe_insert('default_value', frame=max(1, fr(t)))
    for fc in _fcurves_id(nt):
        for kp in fc.keyframe_points:
            if abs(kp.co[0] - max(1, fr(t))) < 0.5: kp.interpolation = interp


def brillo(m, t0, t1, fuerza=5.0, sube=0.25):
    """La emisión del material se prende entre t0 y t1 (para resaltar una pieza)."""
    s = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for t, v in ((0, 0.0), (t0, 0.0), (t0 + sube, fuerza), (t1 - sube, fuerza), (t1, 0.0)):
        s.default_value = v; s.keyframe_insert('default_value', frame=max(1, fr(t)))


def mat_corriente(name, color=(0.82, 0.36, 0.14), rough=0.32, paso=0.014, fuerza=9.0, hilos=0.0, luz=AMARILLO):
    """Cobre por el que se VE correr la corriente: pulsos amarillos que avanzan por el alambre (UV u = metros a lo largo).
    Devuelve el material; se anima con corre(m, [(t0, t1, velocidad_m_s)]). hilos > 0: relieve de alambres paralelos."""
    m, nt, b = nodes_mat(name)
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = 0.4
    uv = nt.nodes.new('ShaderNodeUVMap'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(uv.outputs['UV'], sep.inputs[0])
    fase = nt.nodes.new('ShaderNodeValue'); fase.name = 'fase'; fase.outputs[0].default_value = 0.0
    on = nt.nodes.new('ShaderNodeValue'); on.name = 'on'; on.outputs[0].default_value = 0.0
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 1.0 / paso
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
    fra = nt.nodes.new('ShaderNodeMath'); fra.operation = 'FRACT'
    pi_ = nt.nodes.new('ShaderNodeMath'); pi_.operation = 'MULTIPLY'; pi_.inputs[1].default_value = math.pi
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 5.0
    k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'
    k2 = nt.nodes.new('ShaderNodeMath'); k2.operation = 'MULTIPLY'; k2.inputs[1].default_value = fuerza
    nt.links.new(sep.outputs['X'], mul.inputs[0]); nt.links.new(mul.outputs[0], sub.inputs[0]); nt.links.new(fase.outputs[0], sub.inputs[1])
    nt.links.new(sub.outputs[0], fra.inputs[0]); nt.links.new(fra.outputs[0], pi_.inputs[0]); nt.links.new(pi_.outputs[0], sn.inputs[0])
    nt.links.new(sn.outputs[0], pw.inputs[0]); nt.links.new(pw.outputs[0], k.inputs[0]); nt.links.new(on.outputs[0], k.inputs[1])
    nt.links.new(k.outputs[0], k2.inputs[0]); nt.links.new(k2.outputs[0], b.inputs['Emission Strength'])
    b.inputs['Emission Color'].default_value = (*luz, 1)
    if hilos:
        m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = hilos
        s2 = nt.nodes.new('ShaderNodeMath'); s2.operation = 'SINE'
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.0004
        nt.links.new(sep.outputs['Y'], m2.inputs[0]); nt.links.new(m2.outputs[0], s2.inputs[0])
        nt.links.new(s2.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def corre(m, tramos):
    """tramos = [(t0, t1, velocidad en pasos por segundo)]: la corriente se ve entre t0 y t1 (negativa = al revés)."""
    nt = m.node_tree; f = nt.nodes['fase'].outputs[0]; o = nt.nodes['on'].outputs[0]
    clave_nodo(nt, o, 0, 0.0, 'CONSTANT'); p = 0.0
    for t0, t1, vel in tramos:
        clave_nodo(nt, f, t0, p, 'LINEAR'); p += vel * (t1 - t0); clave_nodo(nt, f, t1, p, 'LINEAR')
        clave_nodo(nt, o, t0, 1.0, 'CONSTANT'); clave_nodo(nt, o, t1, 0.0, 'CONSTANT')


# ---------------------------------------------------------------- geometría
def actualizar(): bpy.context.view_layer.update()


def pegar(hijo, padre):
    """Hace a hijo parte de padre sin moverlo de donde está."""
    actualizar(); hijo.parent = padre; hijo.matrix_parent_inverse = padre.matrix_world.inverted()


def vacio(name, loc=(0, 0, 0), col=None):
    e = bpy.data.objects.new(name, None); (col or bpy.context.scene.collection).objects.link(e)
    e.location = loc; e.empty_display_size = 0.01; return e


def revol(name, pts, col, m, angulo=2 * math.pi, grosor=0.0, solido=False, steps=96, eje='z'):
    """Pieza de revolución (pts = [(radio, altura)] en mm). eje='x': la altura corre por +X (para el motor).
    solido=True: el perfil es una cara cerrada y sale un volumen con sus tapas."""
    bm = bmesh.new()
    vs = [bm.verts.new((r * MM, 0, z * MM)) for r, z in pts]
    geom = [bm.faces.new(vs)] if solido else vs + [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    full = abs(angulo - 2 * math.pi) < 1e-6
    n = steps if full else max(3, int(steps * angulo / (2 * math.pi)))
    bmesh.ops.spin(bm, geom=geom, cent=(0, 0, 0), axis=(0, 0, 1), angle=angulo, steps=n, use_merge=full)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if eje == 'x': bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.data.materials.append(m)
    try: o.modifiers.new('suave', 'SMOOTH_BY_ANGLE')
    except Exception: pass
    if grosor:
        s = o.modifiers.new('grosor', 'SOLIDIFY'); s.thickness = grosor * MM; s.offset = 0
    return o


def tubo(name, pts, r, col, m, cerrado=False, lados=10, tapas=True, u0=0.0):
    """Tubo de radio r (mm) que sigue pts (mm). La malla lleva UV: u = metros a lo largo, v = alrededor (0–2π).
    Las caras van en orden, así un modificador Build lo «dibuja» de un extremo al otro."""
    P = [Vector(p) * MM for p in pts]; n = len(P); r *= MM
    tang = []
    for i in range(n):
        a = P[i - 1] if (i > 0 or cerrado) else P[i]; b = P[(i + 1) % n] if (i < n - 1 or cerrado) else P[i]
        t = (b - a); tang.append(t.normalized() if t.length > 1e-12 else Vector((1, 0, 0)))
    nor = tang[0].orthogonal().normalized(); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    anillos, us = [], []; u = u0
    for i in range(n):
        if i > 0:
            u += (P[i] - P[i - 1]).length
            q = tang[i - 1].rotation_difference(tang[i]); nor = (q @ nor)
            nor = (nor - tang[i] * nor.dot(tang[i])).normalized()
        bi = tang[i].cross(nor)
        anillos.append([bm.verts.new(P[i] + (nor * math.cos(2 * math.pi * k / lados) + bi * math.sin(2 * math.pi * k / lados)) * r) for k in range(lados)])
        us.append(u)
    def cara(i, j, ui, uj):
        for k in range(lados):
            k2 = (k + 1) % lados
            f = bm.faces.new((anillos[i][k], anillos[i][k2], anillos[j][k2], anillos[j][k]))
            vv = (2 * math.pi * k / lados, 2 * math.pi * (k + 1) / lados)
            for lp, (uu, v) in zip(f.loops, ((ui, vv[0]), (ui, vv[1]), (uj, vv[1]), (uj, vv[0]))): lp[uvl].uv = (uu, v)
            f.smooth = True
    for i in range(n - 1): cara(i, i + 1, us[i], us[i + 1])
    if cerrado: cara(n - 1, 0, us[-1], us[-1] + (P[0] - P[-1]).length)
    elif tapas:
        bm.faces.new(anillos[0][::-1]); bm.faces.new(anillos[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.data.materials.append(m)
    return o


def suave(pts, n=8, cerrado=False):
    """Pasa una curva suave (Catmull-Rom) por pts (mm) y devuelve más puntos."""
    P = [Vector(p) for p in pts]; out = []
    m = len(P)
    for i in range(m if cerrado else m - 1):
        p0 = P[(i - 1) % m] if (cerrado or i > 0) else P[0]; p1 = P[i]; p2 = P[(i + 1) % m]
        p3 = P[(i + 2) % m] if (cerrado or i + 2 < m) else P[-1]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not cerrado: out.append(P[-1])
    return out


def curva2d(name, lazos, col, m, alto=0.15, bisel=0.04, eje='z'):
    """Pieza plana recortada (lazos = contornos en mm; los de adentro quedan como hoyos), con grosor 2 × alto (mm).
    eje='x': el grosor corre por X (el contorno queda en el plano YZ: x_local→Y, y_local→Z)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = alto * MM; cu.bevel_depth = bisel * MM; cu.bevel_resolution = 2
    for lazo in lazos:
        sp = cu.splines.new('POLY'); sp.points.add(len(lazo) - 1)
        for i, (x, y) in enumerate(lazo): sp.points[i].co = (x * MM, y * MM, 0, 1)
        sp.use_cyclic_u = True
    o = bpy.data.objects.new(name, cu); col.objects.link(o); o.data.materials.append(m)
    if eje == 'x': o.rotation_euler = (D2R(90), 0, D2R(90))
    return o


def caja(name, tam, cen, col, m, bisel=0.4, rot=None):
    """Caja de tam (mm) centrada en cen (mm), con bisel (mm)."""
    o = box(name, tuple(v * MM for v in tam), tuple(v * MM for v in cen), col, m, bevel=bisel * MM)
    if rot: o.rotation_euler = rot
    return o


def cil(name, r, largo, cen, col, m, eje='x', verts=48, bisel=True):
    """Cilindro de radio r y largo (mm) centrado en cen (mm), con su eje en 'x', 'y' o 'z'."""
    rot = {'x': (0, D2R(90), 0), 'y': (D2R(90), 0, 0), 'z': (0, 0, 0)}[eje]
    return cylinder(name, r * MM, largo * MM, tuple(v * MM for v in cen), rot, m, col, verts=verts, bevel=bisel)


def toro(name, R, r, cen, col, m, rot=(0, 0, 0), seg=64):
    bpy.ops.mesh.primitive_torus_add(major_radius=R * MM, minor_radius=r * MM, location=tuple(v * MM for v in cen), rotation=rot,
                                     major_segments=seg, minor_segments=12)
    o = bpy.context.object; o.name = name; link(o, col); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o


def esfera(name, r, cen, col, m, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r * MM, location=tuple(v * MM for v in cen), segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.name = name; link(o, col); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o


def helice(r, largo, vueltas, eje='y', n=14, p0=(0, 0, 0)):
    """Puntos (mm) de un resorte de radio r y largo, que empieza en p0 y avanza por +eje."""
    out = []
    for i in range(int(vueltas * n) + 1):
        a = 2 * math.pi * i / n; d = largo * i / (vueltas * n)
        c, s = r * math.cos(a), r * math.sin(a)
        v = {'x': (d, c, s), 'y': (c, d, s), 'z': (c, s, d)}[eje]
        out.append((p0[0] + v[0], p0[1] + v[1], p0[2] + v[2]))
    return out


# ---------------------------------------------------------------- visibilidad y claves
def todos(o):
    out = [o]
    for c in o.children: out += todos(c)
    return out


def ver(objs, tramos):
    """Visibles (con todo lo que llevan pegado) solo en esos tramos de segundos."""
    for o in objs:
        for x in todos(o): visible_ranges(x, tramos)


def ver_solo(objs, tramos):
    for o in objs: visible_ranges(o, tramos)


def _interp(obj, path, t, interp):
    for fc in fcurves_of(obj):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - fr(t)) < 0.5: kp.interpolation = interp


def gira(obj, t, ang_grados, index, interp='BEZIER'):
    key(obj, 'rotation_euler', t, D2R(ang_grados), index=index, interp=interp)


def mueve(obj, t, loc, interp='BEZIER'):
    obj.location = loc; obj.keyframe_insert('location', frame=fr(t)); _interp(obj, 'location', t, interp)


def escala(obj, t, s, interp='BEZIER'):
    obj.scale = s if hasattr(s, '__len__') else (s, s, s); obj.keyframe_insert('scale', frame=fr(t))
    _interp(obj, 'scale', t, interp)


def aparece(obj, t, dur=0.3):
    """Crece de la nada con un rebotito."""
    escala(obj, t, 0.001); escala(obj, t + dur * 0.7, 1.12); escala(obj, t + dur, 1.0)


def orienta(obj, z_dir, y_hint):
    """Gira obj para que su eje z local apunte a z_dir y su eje y quede lo más cerca posible de y_hint."""
    z = Vector(z_dir).normalized(); y = Vector(y_hint); y = (y - z * y.dot(z)).normalized(); x = y.cross(z)
    obj.rotation_euler = Matrix((x, y, z)).transposed().to_euler()


def giro_continuo(obj, index, claves):
    """claves = [(t, grados)] con interpolación lineal (para ejes que giran a velocidad pareja)."""
    for t, g in claves: gira(obj, t, g, index, 'LINEAR')


# ---------------------------------------------------------------- texto, flechas, dedo
FUENTE = None
def _fuente():
    global FUENTE
    if FUENTE is None:
        p = os.path.join(HERE, 'assets', 'fonts', 'Nunito.ttf')
        FUENTE = bpy.data.fonts.load(p if os.path.exists(p) else os.path.join(BIBLIOTECA, 'fuentes', 'Nunito.ttf'))
    return FUENTE


def texto3d(name, txt, size, loc, col, m, rot=(0, 0, 0), extrude=0.0, align='CENTER'):
    """Texto en 3D. size y loc en mm."""
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = txt; cu.font = _fuente(); cu.size = size * MM; cu.extrude = extrude * MM
    cu.align_x = align; cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu); col.objects.link(o); o.location = Vector(loc) * MM; o.rotation_euler = rot; o.data.materials.append(m)
    return o


def flecha3d(name, base, dirv, largo, col, m, grueso=0.8):
    """Flecha de fuerza: nace en base (mm) y apunta hacia dirv. largo y grueso en mm. Devuelve el vacío de la base."""
    e = vacio(name, (0, 0, 0), col)
    sh = cylinder(name + '_palo', grueso * MM, largo * 0.66 * MM, (0, 0, largo * 0.33 * MM), (0, 0, 0), m, col, verts=16, bevel=False)
    bpy.ops.mesh.primitive_cone_add(radius1=grueso * 2.6 * MM, depth=largo * 0.36 * MM, location=(0, 0, largo * 0.82 * MM), vertices=24)
    tip = bpy.context.object; tip.name = name + '_punta'; link(tip, col); tip.data.materials.append(m)
    for o in (sh, tip): pegar(o, e)
    e.location = Vector(base) * MM
    e.rotation_euler = Vector((0, 0, 1)).rotation_difference(Vector(dirv).normalized()).to_euler()
    return e


def flecha_curva(name, R, a0, a1, cen, col, m, grueso=0.9, eje='x'):
    """Flecha en arco (para «gira hacia allá») de radio R (mm), de a0 a a1 grados alrededor del eje, centrada en cen (mm)."""
    pts = []
    n = max(8, int(abs(a1 - a0) / 6))
    for i in range(n + 1):
        a = D2R(a0 + (a1 - a0) * i / n); c, s = R * math.cos(a), R * math.sin(a)
        pts.append({'x': (0, c, s), 'y': (c, 0, s), 'z': (c, s, 0)}[eje])
    e = vacio(name, (0, 0, 0), col)
    arco = tubo(name + '_arco', pts, grueso, col, m, lados=10)
    d = Vector(pts[-1]) - Vector(pts[-2])
    bpy.ops.mesh.primitive_cone_add(radius1=grueso * 2.8 * MM, depth=grueso * 7 * MM, location=Vector(pts[-1]) * MM, vertices=20)
    tip = bpy.context.object; tip.name = name + '_punta'; link(tip, col); tip.data.materials.append(m)
    tip.rotation_euler = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    for o in (arco, tip): pegar(o, e)
    e.location = Vector(cen) * MM
    return e


_M_PIEL = None
def dedo(name, col):
    """Dedo de verdad (piel y uña). El vacío está en la punta; el dedo sube por +z local y la uña mira a +y local."""
    global _M_PIEL
    if _M_PIEL is None:
        mp = mat('piel', (0.56, 0.32, 0.22), 0.42); b = mp.node_tree.nodes['Principled BSDF']
        b.inputs['Subsurface Weight'].default_value = 0.5; b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
        b.inputs['Subsurface Scale'].default_value = 0.003
        _M_PIEL = (mp, mat('una', (0.78, 0.55, 0.48), 0.2, coat=0.8))
    piv = vacio(name, (0, 0, 0), col)
    prof = [(0.0, 0.0), (3.2, 0.5), (5.6, 2.0), (7.2, 4.6), (8.0, 8.5), (8.3, 20), (8.6, 40), (8.9, 75), (8.9, 130)]
    piel = revol(name + '_piel', prof, col, _M_PIEL[0], steps=48); piel.scale.y = 0.85
    una = esfera(name + '_una', 1.0, (0, 6.55, 11.0), col, _M_PIEL[1], seg=16)
    una.scale = (5.4, 1.0, 7.5); una.rotation_euler.x = D2R(-8)
    for o in (piel, una): pegar(o, piv)
    return piv


def luz_tramos(name, tipo, loc, apunta, tamano, tramos, energia, col, color=(1, 1, 1)):
    """Luz que solo se prende en sus tramos (las estaciones lejos del centro traen su propia luz). loc y apunta en metros."""
    bpy.ops.object.light_add(type=tipo, location=loc); L_ = bpy.context.object; L_.name = name; link(L_, col)
    L_.visible_camera = False; L_.data.color = color
    if tipo == 'AREA': L_.data.size = tamano
    elif tipo == 'POINT': L_.data.shadow_soft_size = tamano
    if apunta is not None: L_.rotation_euler = Vector((0, 0, 1)).rotation_difference(-(Vector(apunta) - Vector(loc))).to_euler()
    keys = [(0, 0)]
    for a, b in tramos: keys += [(a - 0.04, 0), (a, energia), (b, energia), (b + 0.04, 0)]
    for tk, e in sorted(keys):
        L_.data.energy = e; L_.data.keyframe_insert('energy', frame=max(1, fr(tk)))
    return L_


# ---------------------------------------------------------------- chispas
_M_CHISPA = None
def chispero(name, padre, cen, tramos, col, n=5, radio=3.0, tam=0.55, semilla=1, luz=0.6, dir_=(0, -1, 0), cada=1):
    """Chispitas azules que saltan en cen (mm, local a padre) durante los tramos [(t0, t1, fuerza 0–1.5)].
    Son n rayitas que cambian de lugar cada cuadro, y una luz chiquita que parpadea con ellas. cada=2: un cuadro sí y uno no."""
    global _M_CHISPA
    if _M_CHISPA is None:
        _M_CHISPA = mat_luz('chispa', (0.12, 0.36, 1.0), 45.0)
        _M_CHISPA.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0, 0, 0, 1)
    rr = random.Random(semilla)
    e = vacio(name, Vector(cen) * MM, col)
    if padre is not None: e.parent = padre
    d = Vector(dir_).normalized()
    objs = []
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=MM)
        o = bpy.context.object; o.name = f'{name}_{i}'; link(o, col); o.data.materials.append(_M_CHISPA)
        o.parent = e; o.scale = (0, 0, 0); o.visible_shadow = False
        o.keyframe_insert('scale', frame=1); o.keyframe_insert('location', frame=1); o.keyframe_insert('rotation_euler', frame=1)
        objs.append(o)
    bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); L_ = bpy.context.object; L_.name = name + '_luz'; link(L_, col)
    L_.parent = e; L_.data.color = (0.22, 0.48, 1.0); L_.data.shadow_soft_size = 0.002; L_.data.energy = 0
    L_.data.keyframe_insert('energy', frame=1)
    for t0, t1, f in tramos:
        for fi in range(fr(t0), fr(t1) + 1):
            prende = (fi % cada == 0)
            tot = 0.0
            for o in objs:
                s = 0.0
                if prende and rr.random() < 0.55 * min(1.0, f):
                    s = tam * rr.uniform(0.5, 1.5) * (0.6 + 0.5 * f)
                    off = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))) * radio * (0.4 + 0.6 * f)
                    o.location = (off + d * rr.uniform(0, radio * f)) * MM
                    o.rotation_euler = (rr.uniform(0, 6.28), rr.uniform(0, 6.28), rr.uniform(0, 6.28))
                    o.keyframe_insert('location', frame=fi); o.keyframe_insert('rotation_euler', frame=fi)
                o.scale = (s * rr.uniform(1.5, 4.0), s * 0.45, s * 0.45) if s else (0, 0, 0)
                o.keyframe_insert('scale', frame=fi); tot += s
            L_.data.energy = 0.07 * luz * tot; L_.data.keyframe_insert('energy', frame=fi)   # poquita: si no, quema todo de blanco
        for o in objs:
            o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=fr(t1) + 1)
        L_.data.energy = 0; L_.data.keyframe_insert('energy', frame=fr(t1) + 1)
    for o in objs:
        for fc in fcurves_of(o):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    for fc in _fcurves_id(L_.data):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    return e
