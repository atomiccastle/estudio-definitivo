# BIBLIOTECA DEL CANAL · lo que se repite en cada escena de Blender (sacado de agujero-bocina/bocina.py y animar.py):
# escena en metros, materiales, piezas de revolución, la mesa con su cuarto y luces, claves de animación,
# los planos de cámara (SHOTS) y las etiquetas con flecha (etiquetas.json para componer.py).
#   from comun_escena import *
# Las medidas de las piezas se escriben en mm y se multiplican por MM (1 unidad de Blender = 1 m).
import bpy, bmesh, math, os, sys, json
from mathutils import Vector

BIBLIOTECA = os.path.dirname(os.path.abspath(__file__))


def _carpeta_del_video():
    """La carpeta del video que se está armando (no la de la biblioteca): la del script que se le pasó a Blender
    con --python; si no hay, la del .blend abierto. Se puede forzar con la variable de entorno VIDEO_DIR."""
    if os.environ.get('VIDEO_DIR'): return os.path.abspath(os.environ['VIDEO_DIR'])
    for k in ('--python', '-P'):
        if k in sys.argv: return os.path.dirname(os.path.abspath(sys.argv[sys.argv.index(k) + 1]))
    if bpy.data.filepath: return os.path.dirname(bpy.data.filepath)
    return os.getcwd()


HERE = _carpeta_del_video()
MM = 0.001

# ---------------------------------------------------------------- video.json: duración, fps, escenas
_vj = os.path.join(HERE, 'video.json')
VIDEO = json.load(open(_vj, encoding='utf-8')) if os.path.exists(_vj) else {'fps': 30, 'duracion': 10.0}   # sin video.json: 10 s de prueba
FPS = int(VIDEO.get('fps', 30))
DUR = float(VIDEO['duracion'])


def fr(t):
    """Segundo → cuadro de Blender (el cuadro 1 es el segundo 0)."""
    return int(round(t * FPS)) + 1


def nueva_escena():
    """Escena vacía, a FPS y con la duración de video.json."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, int(round(DUR * FPS))
    sc.render.resolution_x, sc.render.resolution_y = 1440, 2560   # 9:16 desde el principio: las flechas, las palabras y revisar_que_se_vea miden en este cuadro
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1.0
    return sc


# ---------------------------------------------------------------- materiales
def nodes_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    return m, nt, b


def mat(name, color, rough, metal=0.0, coat=0.0, bump=None, bump_scale=200.0, bump_strength=0.15, sheen=0.0):
    """Material de foto: color (r, g, b) lineal, rugosidad, metal, laca, relieve con ruido y brillo de tela."""
    m, nt, b = nodes_mat(name)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if bump:
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = bump_scale; tex.inputs['Detail'].default_value = 8
        bm_ = nt.nodes.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = bump_strength
        nt.links.new(tex.outputs['Fac'], bm_.inputs['Height']); nt.links.new(bm_.outputs['Normal'], b.inputs['Normal'])
    return m


def mat_vidrio(name='vidrio', color=(0.75, 0.9, 0.8), rough=0.02, ior=1.5):
    """Vidrio (usa configurar_render(..., vidrio=True) para que no salga oscuro)."""
    m, nt, b = nodes_mat(name)
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['Roughness'].default_value = rough
    b.inputs['IOR'].default_value = ior; b.inputs['Base Color'].default_value = (*color, 1)
    return m


def mat_madera(name, c1, c2, scale=8.0):
    m, nt, b = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); wave = nt.nodes.new('ShaderNodeTexWave'); wave.wave_type = 'RINGS'
    wave.inputs['Scale'].default_value = scale; wave.inputs['Distortion'].default_value = 6.0; wave.inputs['Detail'].default_value = 4
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*c1, 1); ramp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs['Object'], wave.inputs['Vector']); nt.links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.45
    return m


def mat_fondo(abajo=(0.30, 0.285, 0.26), arriba=(0.62, 0.59, 0.54)):
    """Pared barata: brilla con degradado solo para la cámara; no cuenta como luz."""
    m = bpy.data.materials.new('pared_fondo'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*abajo, 1)
    ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (*arriba, 1)
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 3.0
    mix = nt.nodes.new('ShaderNodeMath'); mix.operation = 'MULTIPLY_ADD'; mix.inputs[1].default_value = 0.06
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.6
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mul.inputs[0])
    nt.links.new(noise.outputs['Fac'], mix.inputs[0]); nt.links.new(mul.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    sin_luz(m)
    return m


def sin_luz(m):
    """Un material que brilla (fondo, aire) se ve en cámara pero no se usa como luz: menos ruido."""
    try: m.cycles.emission_sampling = 'NONE'
    except Exception as e: print('sin emission_sampling', e)


# ---------------------------------------------------------------- geometría
def coleccion(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c


def link(obj, col):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    col.objects.link(obj); return obj


def lathe(name, pts, col, mat_, closed=False, steps=128, solid=0.0, smooth=True):
    """Superficie de revolución alrededor de Z. pts = [(radio, altura)] en mm. solid = grosor en mm."""
    bm = bmesh.new()
    vs = [bm.verts.new((r * MM, 0, z * MM)) for r, z in pts]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    if closed: es.append(bm.edges.new((vs[-1], vs[0])))
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=steps, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.data.materials.append(mat_)
    if smooth:
        try: o.modifiers.new('suave', 'SMOOTH_BY_ANGLE')
        except Exception: pass
    if solid:
        s = o.modifiers.new('grosor', 'SOLIDIFY'); s.thickness = solid * MM; s.offset = 0
    return o


def box(name, size, loc, col, mat_, bevel=0.0):
    """Caja de size = (x, y, z) en metros, centrada en loc. bevel = bisel en metros."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    link(o, col); o.data.materials.append(mat_)
    if bevel:
        bv = o.modifiers.new('bisel', 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
    return o


def cylinder(name, r, depth, loc, rot, mat_, col, verts=64, bevel=True):
    """Cilindro de radio r y largo depth (metros), eje Z girado por rot."""
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name
    link(o, col); o.data.materials.append(mat_)
    for p in o.data.polygons: p.use_smooth = True
    if bevel:
        bv = o.modifiers.new('bisel', 'BEVEL'); bv.width = min(r, depth) * 0.15; bv.segments = 3
    return o


def cut(obj, cutter):
    """Corte booleano (para ver la pieza por dentro). El material de la cara cortada sale del cortador."""
    b = obj.modifiers.new('corte', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = cutter; b.solver = 'EXACT'
    try: b.material_mode = 'TRANSFER'
    except Exception: pass
    return b


def cortador(name, size, loc, mat_, col):
    """Caja invisible que corta: se pasa a cut(). Su material pinta la cara del corte."""
    o = box(name, size, loc, col, mat_); o.hide_render = True; o.display_type = 'WIRE'; return o


def aplicar_cortes(borrar=()):
    """Aplica los booleanos y limpia la malla (caras repetidas o volteadas), y borra los cortadores.
    Así el render es más rápido y no salen manchas en el corte."""
    n = 0
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or not any(md.type == 'BOOLEAN' for md in o.modifiers): continue
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7)
        seen, dup = set(), []
        for f in bm.faces:
            k = tuple(sorted(v.index for v in f.verts))
            if k in seen: dup.append(f)
            else: seen.add(k)
        if dup: bmesh.ops.delete(bm, geom=dup, context='FACES')
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        o.data = me; o.modifiers.clear(); n += 1
    for o in borrar: bpy.data.objects.remove(o, do_unlink=True)
    print('CORTES APLICADOS', n)


# ---------------------------------------------------------------- set: mesa de madera, cuarto y luz de ventana
def mesa_y_cuarto():
    """Mesa de madera (la cara de arriba en z = 0), paredes de fondo (solo para la cámara), luz de ventana
    y de relleno (no se ven en cámara) y el cuarto como cielo. Devuelve un dict con todo."""
    col = coleccion('set')
    mesa = box('mesa', (2.0, 1.2, 0.03), (0, 0.15, -0.015), col,
               mat_madera('mesa_madera', (0.30, 0.17, 0.08), (0.45, 0.27, 0.13), scale=6.0), bevel=0.003)
    for v in mesa.data.vertices:   # la mesa sigue 2.4 m hacia la cámara (sin mover su origen): así nunca se ve su orilla de enfrente
        if v.co.y < 0: v.co.y -= 2.4
    mf = mat_fondo()
    paredes = [box('pared', (3.0, 0.02, 2.0), (0, 0.55, 0.9), col, mf),
               box('pared_lado', (0.02, 3.0, 2.0), (-0.95, -0.9, 0.9), col, mf),
               box('pared_otro_lado', (0.02, 3.0, 2.0), (1.4, -0.9, 0.9), col, mf)]
    for o in paredes:   # baratas: no entran en los cálculos de luz
        o.visible_diffuse = False; o.visible_glossy = False; o.visible_shadow = False; o.visible_transmission = False
    bpy.ops.object.light_add(type='AREA', location=(-0.9, -0.6, 0.9))
    ventana = bpy.context.object; ventana.name = 'ventana'; link(ventana, col)
    ventana.data.shape = 'RECTANGLE'; ventana.data.size = 2.2; ventana.data.size_y = 2.6   # luz suave (22-nov-2026): grande = sombras suaves
    ventana.data.energy = 80; ventana.data.color = (1.0, 0.95, 0.89)
    ventana.rotation_euler = (math.radians(55), 0, math.radians(-55))
    bpy.ops.object.light_add(type='AREA', location=(0.8, -0.5, 0.5))
    relleno = bpy.context.object; relleno.name = 'luz_relleno'; link(relleno, col)
    relleno.data.size = 2.0; relleno.data.energy = 32; relleno.data.color = (0.93, 0.95, 1.0)   # relleno fuerte: sombras sin negro
    relleno.rotation_euler = (math.radians(70), 0, math.radians(60))
    for L in (ventana, relleno): L.visible_camera = False   # de espaldas salen como un rectángulo negro
    w = bpy.data.worlds.new('cuarto'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.22, 0.21, 0.20, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
    bpy.context.scene.world = w
    return {'col': col, 'mesa': mesa, 'paredes': paredes, 'ventana': ventana, 'relleno': relleno, 'mundo': w}


# ---------------------------------------------------------------- claves de animación (tiempos en segundos)
def fcurves_of(obj):
    ad = obj.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    try: return list(act.fcurves)
    except AttributeError:   # Blender 5: acciones por capas
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: out += list(cb.fcurves)
        return out


def key(obj, path, t, value, index=-1, interp='BEZIER'):
    """Pone obj.<path> (o su componente index) = value en el segundo t y deja una clave."""
    if index >= 0: getattr(obj, path)[index] = value
    else: setattr(obj, path, value)
    obj.keyframe_insert(data_path=path, index=index, frame=fr(t))
    for fc in fcurves_of(obj):
        if fc.data_path == path and (index < 0 or fc.array_index == index):
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - fr(t)) < 0.5: kp.interpolation = interp


def clear_path(obj, path):
    ad = obj.animation_data
    if not ad or not ad.action: return
    act = ad.action
    try:
        for fc in [fc for fc in act.fcurves if fc.data_path == path]: act.fcurves.remove(fc)
    except AttributeError:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in [fc for fc in cb.fcurves if fc.data_path == path]: cb.fcurves.remove(fc)


def visible_ranges(obj, ranges):
    """Visible en el render solo en los tramos [(t0, t1), ...]."""
    clear_path(obj, 'hide_render')
    obj.hide_render = True; obj.keyframe_insert('hide_render', frame=1)
    for a, b in ranges:
        obj.hide_render = False; obj.keyframe_insert('hide_render', frame=max(1, fr(a)))
        obj.hide_render = True; obj.keyframe_insert('hide_render', frame=fr(b))
    for fc in fcurves_of(obj):
        if fc.data_path == 'hide_render':
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    obj.hide_viewport = False


def entra(obj, t, desde_mm, dur=0.9, eje=2):
    """La pieza llega a su lugar por su eje local (0 x, 1 y, 2 z) desde desde_mm de distancia, entre t y t + dur."""
    v0 = obj.location[eje]
    obj.location[eje] = v0 + desde_mm * MM; obj.keyframe_insert('location', index=eje, frame=fr(t))
    obj.location[eje] = v0; obj.keyframe_insert('location', index=eje, frame=fr(t + dur))


def osc(obj, path, index, t0, t1, amp, hz):
    """Vibra (seno de amplitud amp y hz vueltas por segundo) entre t0 y t1, sumado a lo que ya tenga."""
    if not any(fc.data_path == path and fc.array_index == index for fc in fcurves_of(obj)):
        obj.keyframe_insert(data_path=path, index=index, frame=1)
    fc = [fc for fc in fcurves_of(obj) if fc.data_path == path and fc.array_index == index][0]
    hz = min(hz, 4.5)   # 23-nov (3.ª ronda): más rápido que esto, a 30 cuadros por segundo, se ve como parpadeo
    m = fc.modifiers.new('FNGENERATOR'); m.function_type = 'SIN'; m.amplitude = amp
    m.phase_multiplier = 2 * math.pi * hz / FPS; m.use_additive = True
    m.use_restricted_range = True; m.frame_start = fr(t0); m.frame_end = fr(t1)
    m.blend_in = 6; m.blend_out = 6


def grupo(name, parent, parts):
    """Empty hijo de parent que agrupa piezas (para moverlas juntas, p. ej. lo que vibra)."""
    e = bpy.data.objects.new(name, None); parent.users_collection[0].objects.link(e); e.parent = parent
    for p in parts: p.parent = e
    return e


# ---------------------------------------------------------------- planos de cámara
# SHOTS = [
#   (t0, t1, (cámara_a, mira_a), (cámara_b, mira_b), lente_mm, f),          # va de a (en t0) a b (en t1)
#   (t0, t1, [(t, cámara, mira), (t, cámara, mira), ...], lente_mm, f),    # o con varias paradas
# ]   posiciones en metros; mira = el punto enfocado. Cada plano es una cámara y un marcador en t0.
def planos(shots):
    sc = bpy.context.scene
    col = coleccion('camaras')
    for i, (t0, t1, *rest) in enumerate(shots):
        if isinstance(rest[0], list): keys, lens, fstop = rest[0], rest[1], rest[2]
        else: (ca, ma), (cb, mb), lens, fstop = rest; keys = [(t0, ca, ma), (t1, cb, mb)]
        m = bpy.data.objects.new(f'mira_{i:02d}', None); col.objects.link(m)
        cd = bpy.data.cameras.new(f'cam_{i:02d}'); cam = bpy.data.objects.new(f'cam_{i:02d}', cd); col.objects.link(cam)
        cd.lens = lens; cd.sensor_fit = 'VERTICAL'; cd.clip_start = 0.005
        cd.dof.use_dof = True; cd.dof.focus_object = m; cd.dof.aperture_fstop = fstop
        tt = cam.constraints.new('TRACK_TO'); tt.target = m; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
        for t, c, mm in keys:
            cam.location = c; cam.keyframe_insert('location', frame=fr(t))
            m.location = mm; m.keyframe_insert('location', frame=fr(t))
        mk = sc.timeline_markers.new(f'plano_{i:02d}', frame=fr(t0)); mk.camera = cam
    sc.camera = bpy.data.objects['cam_00']
    return col


def camara_en(f):
    cams = sorted([m for m in bpy.context.scene.timeline_markers if m.camera], key=lambda m: m.frame)
    c = cams[0].camera
    for m in cams:
        if m.frame <= f: c = m.camera
    return c


# ---------------------------------------------------------------- etiquetas con flecha (las dibuja componer.py)
def ancla(name, parent, local_mm):
    """Punto al que apunta la flecha de una etiqueta, pegado a parent (se mueve con él). local_mm en mm."""
    e = bpy.data.objects.new('ancla_' + name, None); bpy.context.scene.collection.objects.link(e)
    if parent is not None: e.parent = parent
    e.location = Vector(local_mm) * MM; return e


def exportar_etiquetas(etiq, anclas, archivo='etiquetas.json'):
    """etiq = [(texto, desde_s, hasta_s, nombre_ancla)], anclas = {nombre: objeto}.
    Guarda dónde cae cada ancla en la pantalla, cuadro por cuadro."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    export = []
    for txt, a, b, k in etiq:
        pos = {}
        for f in range(fr(a), fr(b) + 1):
            sc.frame_set(f)
            p = world_to_camera_view(sc, camara_en(f), anclas[k].matrix_world.translation)
            pos[f] = [round(p.x, 4), round(p.y, 4)]
        export.append({'texto': txt, 'desde': a, 'hasta': b, 'pos': pos})
    json.dump(export, open(os.path.join(HERE, archivo), 'w', encoding='utf-8'), ensure_ascii=False)
    sc.frame_set(1)
    print('ETIQUETAS', len(export))
