# Calcar una foto de referencia (2-dic-2026): la cámara como la de la foto, una luz pareja para comparar y la foto del modelo
# del mismo tamaño que la referencia. El método completo está en CALCAR_REFERENCIA.md.
#   import calcar as CA                       (después de nueva_escena(); el objeto ya armado)
#   CA.camara_ref(objeto, dist_mm=420, azimut=35, elevacion=20, lente_mm=50)
#   CA.luz_pareja()
#   CA.foto_ref('ref/cafetera/frente.jpg', 'revisar/cafetera_v1.png', cpu=True)
# Luego, fuera de Blender:  ../.venv/Scripts/python.exe tools/comparar_ref.py <foto> <render> revisar/cafetera_vs_ref.jpg
import bpy, math, os
from mathutils import Vector


def _centro(objetivo):
    """El punto al que mira la cámara: un objeto (el centro de su caja, con todo lo que cuelga de él) o un punto en metros."""
    if isinstance(objetivo, (tuple, list, Vector)):
        return Vector(objetivo)
    objs = [objetivo] + [o for o in objetivo.children_recursive]
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    if not pts:
        return objetivo.matrix_world.translation.copy()
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return (lo + hi) / 2


def camara_ref(objetivo, dist_mm, azimut=30.0, elevacion=15.0, lente_mm=50.0, nombre='CAM_ref'):
    """Cámara que mira al objetivo desde dist_mm, girada azimut grados (0 = de frente, desde -Y; 90 = desde la derecha, +X)
    y elevacion grados hacia arriba. lente_mm con sensor de 36 mm (como una foto de cámara normal). Queda como cámara de la escena.
    Se ajusta a ojo contra la foto: primero el ángulo (azimut, elevación), luego el tamaño (dist_mm) y al último el lente
    (fotos de tienda: 50 a 85 mm; de celular de cerca: 24 a 28 mm, con las orillas más deformadas)."""
    c = _centro(objetivo)
    az, el, d = math.radians(azimut), math.radians(elevacion), dist_mm * 0.001
    pos = c + Vector((d * math.cos(el) * math.sin(az), -d * math.cos(el) * math.cos(az), d * math.sin(el)))
    cam = bpy.data.objects.get(nombre)
    if cam is None:
        cam = bpy.data.objects.new(nombre, bpy.data.cameras.new(nombre))
        bpy.context.scene.collection.objects.link(cam)
    cam.location = pos
    cam.rotation_euler = (c - pos).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lente_mm; cam.data.sensor_width = 36.0; cam.data.sensor_fit = 'AUTO'
    cam.data.clip_start = 0.005; cam.data.clip_end = 100.0
    bpy.context.scene.camera = cam
    return cam


def luz_pareja(fuerza_mundo=0.6, fuerza_luz=60.0):
    """Luz de comparar: un cielo gris parejo y una luz suave arriba a la izquierda. Sin sombras duras ni color, para que las
    diferencias de forma y de color se vean (no es la luz del video: esa sigue siendo la de mesa_y_cuarto())."""
    w = bpy.context.scene.world or bpy.data.worlds.new('mundo_ref')
    bpy.context.scene.world = w; w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), None) or w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = (0.5, 0.5, 0.5, 1); bg.inputs[1].default_value = fuerza_mundo
    out = next((n for n in w.node_tree.nodes if n.type == 'OUTPUT_WORLD'), None) or w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    ld = bpy.data.lights.get('LUZ_ref') or bpy.data.lights.new('LUZ_ref', 'AREA')
    ld.energy = fuerza_luz; ld.size = 1.2; ld.color = (1, 1, 1)
    lz = bpy.data.objects.get('LUZ_ref') or bpy.data.objects.new('LUZ_ref', ld)
    if lz.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(lz)
    lz.location = (-0.8, -0.9, 1.4); lz.rotation_euler = (math.radians(45), 0, math.radians(-40))
    return lz


def foto_ref(foto, salida, lado_mayor=1080, cpu=False, muestras=16, fondo_transparente=False):
    """Renderiza un cuadro con la cámara de la escena, del mismo tamaño (proporción) que la foto de referencia.
    cpu=True mientras haya un render en la tarjeta de video (nunca dos renders en la GPU). Cycles: EEVEE no sirve en esta compu."""
    sc = bpy.context.scene
    img = bpy.data.images.load(os.path.abspath(foto), check_existing=True)
    ancho, alto = img.size; bpy.data.images.remove(img)
    k = lado_mayor / max(ancho, alto)
    sc.render.resolution_x, sc.render.resolution_y = max(2, round(ancho * k)), max(2, round(alto * k))
    sc.render.resolution_percentage = 100
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    if cpu:
        c.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = max(1, (os.cpu_count() or 2) // 2)
    else:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'HIP'; prefs.use_hiprt = False; prefs.get_devices()
        for d in prefs.devices: d.use = d.type == 'HIP'
        c.device = 'GPU'
    c.samples = muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Base Contrast'
    except Exception: pass
    sc.render.film_transparent = fondo_transparente
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if fondo_transparente else 'RGB'
    os.makedirs(os.path.dirname(os.path.abspath(salida)) or '.', exist_ok=True)
    sc.render.filepath = os.path.abspath(salida)
    bpy.ops.render.render(write_still=True)
    return salida
