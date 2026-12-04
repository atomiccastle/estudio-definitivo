# Un cuadro de cada escena del video (2-dic-2026, Video Hub «Cuadros de cada escena»): a la mitad de cada escena de escenas.json,
# con la cámara del plano que toca en ese cuadro, a pct % de 1440x2560 → <salida>/e_NN.png
#   blender -b animacion.blend --python tools/cuadros_escenas.py -- <escenas.json> <carpeta de salida> [pct] [cpu]
# Cycles (EEVEE no sirve en esta compu). cpu: en el procesador, si la tarjeta de video está ocupada con otro render.
import bpy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
a = sys.argv[sys.argv.index('--') + 1:]
escenas = json.load(open(a[0], encoding='utf-8'))['escenas']
salida = os.path.abspath(a[1]); pct = int(a[2]) if len(a) > 2 else 30; cpu = len(a) > 3 and a[3] == 'cpu'
os.makedirs(salida, exist_ok=True)
sc = bpy.context.scene
FPS = sc.render.fps / (sc.render.fps_base or 1)
sc.render.engine = 'CYCLES'
c = sc.cycles
if cpu:
    c.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = max(1, (os.cpu_count() or 2) // 2)
else:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'HIP'; prefs.use_hiprt = False; prefs.get_devices()
    for d in prefs.devices: d.use = d.type == 'HIP'
    c.device = 'GPU'
c.samples = 8; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.08
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
sc.render.resolution_x, sc.render.resolution_y = 1440, 2560
sc.render.resolution_percentage = pct
sc.render.use_motion_blur = False
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.use_overwrite = True; sc.render.use_placeholder = False
marcas = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
for e in escenas:
    f = max(sc.frame_start, min(sc.frame_end, round((e['t0'] + e['t1']) / 2 * FPS) + 1))
    sc.frame_set(f)
    cam = None
    for m in marcas:
        if m.frame <= f: cam = m.camera
    if cam is not None: sc.camera = cam
    sc.render.filepath = os.path.join(salida, 'e_%02d.png' % e['n'])
    bpy.ops.render.render(write_still=True)
    print('ESCENA', e['n'], len(escenas), f, flush=True)
print('CUADROS LISTOS', len(escenas))
