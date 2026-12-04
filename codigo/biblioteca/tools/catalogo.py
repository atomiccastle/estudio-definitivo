# Arma cada pieza de registro.py en una escena limpia, la mide y le saca su foto (catalogo/<clave>.jpg).
# Guarda catalogo/datos.json; después tools/hoja_catalogo.py escribe CATALOGO.md y la hoja de fotos.
#   blender -b --factory-startup --python tools/catalogo.py -- [probar] [cpu] [clave ...]
#     probar = solo armar y medir (sin fotos) · cpu = fotos con el procesador (si la tarjeta está ocupada con un render)
#     clave ... = solo esas piezas (las demás conservan su dato y su foto)
import bpy, sys, os, json, math, importlib, inspect, traceback
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B)
CAT = os.path.join(B, 'catalogo'); os.makedirs(CAT, exist_ok=True)
os.environ['VIDEO_DIR'] = CAT                         # aquí no hay video.json: 10 s de prueba a 30 cuadros
from mathutils import Vector
from comun_escena import *
sc = nueva_escena()
from ayudas import *
import registro

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PROBAR, CPU = 'probar' in a, 'cpu' in a
SOLO = [x for x in a if x not in ('probar', 'cpu')]

# ---------------------------------------------------------------- estudio: la mesa y la luz de los videos
SET = mesa_y_cuarto()
mira = bpy.data.objects.new('mira', None); sc.collection.objects.link(mira)
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 60; cd.clip_start = 0.005
tt = cam.constraints.new('TRACK_TO'); tt.target = mira; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
sc.render.engine = 'CYCLES'; c = sc.cycles
if not CPU:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'HIP'; pr.use_hiprt = False; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'HIP'
c.device = 'CPU' if CPU else 'GPU'; c.samples = 24; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.transparent_max_bounces = 8
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Base Contrast'
except Exception: pass
sc.render.resolution_x = sc.render.resolution_y = 480; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90

viejo = {}
pj = os.path.join(CAT, 'datos.json')
if os.path.exists(pj): viejo = {d['clave']: d for d in json.load(open(pj, encoding='utf-8'))}
datos = []
for ent in registro.PIEZAS:
    clave, modulo, llamada, video, nota = ent[:5]; cuadro = ent[5] if len(ent) > 5 else 1
    if SOLO and clave not in SOLO:
        if clave in viejo: datos.append(viejo[clave])
        continue
    d = {'clave': clave, 'modulo': modulo, 'llamada': llamada, 'video': video, 'nota': nota, 'ok': False}
    antes = set(bpy.data.objects); col = coleccion('p_' + clave)
    try:
        mod = importlib.import_module(modulo); fn = getattr(mod, llamada.split('(')[0])
        d['firma'] = llamada.split('(')[0] + str(inspect.signature(fn)); d['doc'] = ' '.join((fn.__doc__ or '').split())
        res = eval(llamada, vars(mod), {'n': clave, 'col': col})
        if isinstance(res, dict):
            d['devuelve'] = 'dict: ' + ', '.join(k for k in res if not k.startswith('_'))
            if res.get('_cortadores'): aplicar_cortes(borrar=res['_cortadores'])
        elif isinstance(res, (tuple, list)): d['devuelve'] = 'tupla de ' + str(len(res)) if isinstance(res, tuple) else 'lista de ' + str(len(res)) + ' objetos'
        else: d['devuelve'] = 'el objeto' if getattr(res, 'type', '') != 'EMPTY' else 'el vacío del que cuelga todo'
        nuevos = [o for o in bpy.data.objects if o not in antes]
        sc.frame_set(cuadro); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3); n = 0
        for o in nuevos:
            if o.type not in ('MESH', 'CURVE', 'FONT') or o.hide_render: continue
            oe = o.evaluated_get(dg); n += 1
            for v in oe.bound_box:
                w = oe.matrix_world @ Vector(v)
                for i in range(3): lo[i] = min(lo[i], w[i]); hi[i] = max(hi[i], w[i])
        d['objetos'] = n; d['tam_mm'] = [round((hi[i] - lo[i]) * 1000) for i in range(3)]; d['ok'] = True
        print('PIEZA', clave, d['tam_mm'], n, flush=True)
        if not PROBAR:
            for o in nuevos:                                   # que se apoye en la mesa
                if o.parent is None: o.location.z -= lo.z
            cen = (lo + hi) / 2 - Vector((0, 0, lo.z)); r = max((hi - lo).length / 2, 0.01)
            mira.location = cen; dist = r / math.sin(math.atan(18 / cd.lens)) * 1.08
            az, el = math.radians(-62), math.radians(20)
            cam.location = cen + dist * Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
            cd.dof.use_dof = False
            sc.render.filepath = os.path.join(CAT, clave + '.jpg'); bpy.ops.render.render(write_still=True)
    except Exception as e:
        d['error'] = repr(e); print('FALLA', clave, repr(e)); traceback.print_exc()
    for o in [o for o in bpy.data.objects if o not in antes]: bpy.data.objects.remove(o, do_unlink=True)
    datos.append(d)
json.dump(datos, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('CATALOGO', sum(1 for d in datos if d['ok']), 'de', len(datos), 'piezas bien;', 'fallaron:', [d['clave'] for d in datos if not d['ok']])
