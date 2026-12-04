# Miniaturas de «La serie de luces de Navidad» (30-nov-2026), con el machote de camion-basura/miniaturas.py: título grande blanco con
# borde de tinta en dos líneas (la segunda en el naranja del logo #EE8A0E), 4 palabras o menos, la pieza al centro y una flecha naranja.
# La favorita del canal es la A: el foco partido con la flecha al derivador.
# Corre en Blender (el Python de los videos, films/.venv, está roto y Blender no trae Pillow): el texto y la flecha se renderizan
# como capa transparente (Cycles en el procesador, vista Standard para que los colores salgan exactos) y se pegan con numpy.
#   blender -b --factory-startup --python miniaturas.py   → miniaturas/*.jpg (1440x2560), sobre los cuadros de revisar/mini/
import bpy, os, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(HERE, *a)
W, H = 1440, 2560
FONT = P('assets', 'fonts', 'Nunito.ttf')
INK, WHITE, NAR = (13, 17, 29), (255, 255, 255), (238, 138, 14)

def lin(c): return tuple(((v / 255 + 0.055) / 1.055) ** 2.4 if v / 255 > 0.04045 else v / 255 / 12.92 for v in c) + (1.0,)

# ---------------------------------------------------------------- escena vacía para dibujar la capa (1 unidad = 1000 px)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 16; sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = H / 1000
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (W / 2000, -H / 2000, 10)
FUENTE = bpy.data.fonts.load(FONT)
MATS = {}
def mat(col):
    if col not in MATS:
        m = bpy.data.materials.new(f'm{col}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = lin(col)
        o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); MATS[col] = m
    return MATS[col]

def X(x): return x / 1000
def Y(y): return -y / 1000

def capa_texto(s, cx, cy, px, col, z):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.font = FUENTE; cu.size = px / 1000
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 24
    ob = bpy.data.objects.new('t', cu); ob.location = (X(cx), Y(cy), z); ob.data.materials.append(mat(col))
    sc.collection.objects.link(ob); return ob

def engordar(s, cx, cy, px, col, z, r, anillos):
    """Copias de la letra corridas en círculos de radio r: engorda la letra con esquinas redondas
    (el offset de las curvas de Blender deja picos en las puntas de la A, la N o la Y)."""
    obs = [capa_texto(s, cx, cy, px, col, z)]
    for k, n in anillos:
        for i in range(n):
            a = 2 * math.pi * i / n
            obs.append(capa_texto(s, cx + math.cos(a) * r * k, cy + math.sin(a) * r * k, px, col, z))
    return obs

def texto(s, cy, px, col=WHITE):
    """Como el machote: se achica hasta caber en el 92 % del ancho. La letra es variable (Nunito) y Blender la abre delgada
    (sin el eje de grosor que usa explica2d): se engorda con copias; el borde de tinta son más copias detrás."""
    while True:
        rw = px * 0.035; rb = rw + max(4, px / 7)
        prueba = capa_texto(s, W / 2, cy, px, INK, 0.0); bpy.context.view_layer.update()
        ancho = prueba.dimensions.x * 1000 + 2 * rb; bpy.data.objects.remove(prueba)
        if ancho <= W * 0.92: break
        px *= 0.96
    engordar(s, W / 2, cy, px, col, 0.2, rw, ((0.5, 8), (1.0, 16)))
    engordar(s, W / 2, cy, px, INK, 0.1, rb, ((0.35, 12), (0.7, 28), (1.0, 64)))

def tubo(pts, ancho, col, z):
    cu = bpy.data.curves.new('f', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = ancho / 2000; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts): p.co = (X(x), Y(y), z, 1)
    ob = bpy.data.objects.new('f', cu); ob.data.materials.append(mat(col)); sc.collection.objects.link(ob)
    for x, y in (pts[0], pts[-1]):   # puntas redondas
        bpy.ops.mesh.primitive_circle_add(vertices=48, radius=ancho / 2000, fill_type='NGON', location=(X(x), Y(y), z + 0.001))
        bpy.context.object.data.materials.append(mat(col))

def flecha(p0, p1, curva, ancho=34):
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2; nx, ny = -(y1 - y0), x1 - x0; L = math.hypot(nx, ny)
    cx, cy = mx + nx / L * curva, my + ny / L * curva
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1) for t in [i / 60 for i in range(61)]]
    ax, ay = pts[-1]; bx, by = pts[-6]; a = math.atan2(ay - by, ax - bx); k = ancho * 3.0
    punta = [(ax + math.cos(a + s) * -k, ay + math.sin(a + s) * -k) for s in (0.55, -0.55)]
    for col, w, z in ((INK, ancho + 22, 0.1), (NAR, ancho, 0.2)):
        tubo(pts, w, col, z)
        for q in punta: tubo([q, (ax, ay)], w, col, z)

def limpiar():
    for o in list(sc.objects):
        if o.type != 'CAMERA': bpy.data.objects.remove(o)

def pixeles(ruta):
    im = bpy.data.images.load(ruta); im.colorspace_settings.name = 'sRGB'
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4); bpy.data.images.remove(im); return np.flipud(a)   # fila 0 = arriba

def guardar(base, oscuro, salida, bajar=0):
    """Cuadro (más oscuro arriba para que el título se lea) + la capa del título y la flecha → JPG.
    bajar: corre la foto hacia abajo esos px (arriba se repite la pared) para que la pieza no quede bajo el título."""
    tmp = P('revisar', 'mini', '_capa.png'); sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    fondo = pixeles(P('revisar', 'mini', base))[..., :3] * oscuro
    if bajar: fondo = np.concatenate([np.repeat(fondo[:1], bajar, 0), fondo[:H - bajar]], 0)
    y = np.linspace(0, 1, H)[:, None]                                  # 0 arriba, 1 abajo
    fondo = fondo * (1 - 0.38 * np.clip((0.30 - y) / 0.30, 0, 1) ** 1.5)[..., None]   # sombra suave detrás del título
    capa = pixeles(tmp); al = capa[..., 3:4]
    out = np.flipud(np.clip(fondo * (1 - al) + capa[..., :3] * al, 0, 1))
    im = bpy.data.images.new('salida', W, H, alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(np.concatenate([out, np.ones((H, W, 1))], 2), np.float32).ravel())
    im.filepath_raw = salida; im.file_format = 'JPEG'
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    im.save_render(salida, scene=sc)
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'   # el JPG lo deja en RGB
    bpy.data.images.remove(im); os.remove(tmp); limpiar(); print('MINIATURA', salida, flush=True)

os.makedirs(P('miniaturas'), exist_ok=True)
TXT = {
    'es': dict(a=('EL ALAMBRITO', 'ESCONDIDO'), b=('¿SE APAGAN', 'TODOS?'), c=('TU CLAVIJA', 'ESCONDE ESTO'), suf=''),
    'en': dict(a=('THE HIDDEN', 'WIRE'), b=('DO THEY ALL', 'GO OUT?'), c=('YOUR PLUG', 'HIDES THIS'), suf=' (ingles)'),
}
import sys
SOLO = (sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'ABC').upper()   # p. ej. «-- BC» para hacer solo esas
for lang, T in TXT.items():
    if 'A' in SOLO:
        # A (por dentro): el foco partido a la mitad (corte propio, miniatura_escena.py); flecha al derivador de cobre
        texto(T['a'][0], 250, 160); texto(T['a'][1], 450, 190, NAR)
        flecha((1220, 820), (800, 1355), -170)
        guardar('a_2000.png', 0.97, P('miniaturas', f"miniatura A - el alambrito{T['suf']}.jpg"))
    if 'B' in SOLO:
        # B: el arbolito con su serie prendida (cuadro 40 del video); flecha a un foquito
        # la foto baja 300 px para que la estrella quede debajo del título
        texto(T['b'][0], 210, 180); texto(T['b'][1], 405, 200, NAR)
        flecha((1290, 1060), (1060, 1550), 140)
        guardar('f_0040.png', 0.95, P('miniaturas', f"miniatura B - el arbolito{T['suf']}.jpg"), bajar=300)
    if 'C' in SOLO:
        # C: la clavija con la puertita abierta (cuadro 3240 del video); flecha a los 2 fusibles
        texto(T['c'][0], 250, 180); texto(T['c'][1], 460, 190, NAR)
        flecha((1300, 900), (870, 1290), -150)
        guardar('f_3240.png', 0.95, P('miniaturas', f"miniatura C - la clavija{T['suf']}.jpg"))
print('listo')
