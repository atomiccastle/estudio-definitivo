# Renderiza un video plano por plano, cargando en cada plano SOLO lo que se ve en él (3-dic-2026, «El antibiótico y tu gripa»).
# Con mundos en varias estaciones, cada cuadro baja de 4–6 s a 0.7–3 s y la imagen es la misma. Se puede reanudar: no repite cuadros hechos.
#   blender -b --factory-startup --python tools/render_planos.py -- <animacion.blend> <carpeta> [pct=37] [cada=1] [rangos=1-120,300-420] [nombre=f_] [final=1]
#   El render final (botón del Video Hub) es: animacion_final.blend, carpeta frames_final, pct=100 final=1
#   Para comparar: todo=1 no saca nada; cpu=4 usa 4 hilos del procesador (la tarjeta sigue con otro render); solo=1 nada más cuenta
# Qué se queda en un plano: lo que esté prendido (hide_render) en algún cuadro del plano y que además esté a menos de 25 m de la cámara
# o salga dentro de su cuadro (un fondo lejano). Los soles y lo que otros objetos copian (instancias) se quedan siempre.
import bpy, os, sys, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as en_cuadro
a = sys.argv[sys.argv.index('--') + 1:]
blend, salida = os.path.abspath(a[0]), os.path.abspath(a[1])
op = dict(x.split('=', 1) for x in a[2:])
pct, cada, nombre = int(op.get('pct', 37)), int(op.get('cada', 1)), op.get('nombre', 'f_')
rangos = [tuple(int(v) for v in r.split('-')) for r in op['rangos'].split(',')] if op.get('rangos') else None
CERCA = float(op.get('cerca', 25))
os.makedirs(salida, exist_ok=True)


def abre():
    bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
    sc = bpy.context.scene
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'HIP'; prefs.get_devices()
    if hasattr(prefs, 'use_hiprt'): prefs.use_hiprt = False   # medido el 3-dic-2026: sin HIP-RT la 780M tarda menos (borrador 2.0 → 0.9 s por cuadro; final 10.9 → 8.5) y la imagen es la misma
    for d in prefs.devices: d.use = d.type == 'HIP'
    if not any(d.use for d in prefs.devices): print('AVISO: no encontré la GPU HIP', flush=True)
    sc.cycles.device = 'GPU'
    if op.get('cpu'): sc.cycles.device = 'CPU'; sc.cycles.denoising_use_gpu = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(op['cpu'])
    sc.render.resolution_percentage = pct
    sc.render.use_motion_blur = op.get('final') == '1' or bool(sc.get('barrido'))
    sc.render.use_overwrite = False; sc.render.use_placeholder = False
    return sc


def copiados():
    """Los objetos que otros copian (colecciones instanciadas, partículas, nodos de geometría): si se sacan, desaparecen sus copias."""
    cols, objs = set(), set()
    def junta(v):
        if isinstance(v, bpy.types.Collection): cols.add(v)
        elif isinstance(v, bpy.types.Object): objs.add(v.name)
    for o in bpy.data.objects:
        junta(o.instance_collection)
        if o.instance_type in ('VERTS', 'FACES'): objs.update(h.name for h in o.children_recursive)
        for m in o.modifiers:
            if m.type == 'NODES':
                for k in m.keys(): junta(m[k])
    for p in bpy.data.particles: junta(p.instance_collection); junta(p.instance_object)
    for g in bpy.data.node_groups:
        for n in g.nodes:
            for e in n.inputs: junta(getattr(e, 'default_value', None))
    for c in cols: objs.update(o.name for o in c.all_objects)
    return objs


def sale(sc, cam, bb):
    """¿La caja cae dentro del cuadro de la cámara, con un margen de 30 %?"""
    v = [en_cuadro(sc, cam, p) for p in bb]
    if max(p.z for p in v) <= 0 or min(p.z for p in v) > cam.data.clip_end: return False
    if min(p.z for p in v) <= 0: return True             # cruza el plano de la cámara: no se puede medir, se queda
    return all(max(p[i] for p in v) > -0.3 and min(p[i] for p in v) < 1.3 for i in (0, 1))


def deja_solo(sc, f0, f1, cam):
    """Saca de la escena lo que no sale entre f0 y f1 con esa cámara."""
    objs = [o for o in sc.objects if o.type not in ('CAMERA', 'EMPTY')]
    if op.get('todo') == '1': return len(objs), 0
    ve = {o.name: [False, o.type == 'LIGHT' and o.data.type == 'SUN'] for o in objs}   # [prendido, cerca o en cuadro]
    for n in copiados():
        if n in ve: ve[n] = [True, True]
    pasos = sorted(set(list(range(f0 - 1, f1 + 2, 1))))
    lejos = set(pasos[::max(1, len(pasos) // 5)] + [f0, f1])
    for f in pasos:
        sc.frame_set(f); c = cam.matrix_world.translation
        for o in objs:
            e = ve[o.name]
            if not o.hide_render: e[0] = True
            if not e[1] and f in lejos:
                bb = [o.matrix_world @ Vector(v) for v in o.bound_box] if o.type != 'LIGHT' else [o.matrix_world.translation]
                d = [max(min(p[i] for p in bb) - c[i], 0, c[i] - max(p[i] for p in bb)) for i in range(3)]
                if Vector(d).length < CERCA or (o.type != 'LIGHT' and sale(sc, cam, bb)): e[1] = True
    fuera = 0
    for o in objs:
        if not all(ve[o.name]):
            for col in list(o.users_collection): col.objects.unlink(o)
            fuera += 1
    return len(objs) - fuera, fuera


sc = abre()
marcas = sorted([(m.frame, m.camera.name) for m in sc.timeline_markers if m.camera]) or [(1, sc.camera.name)]
marcas[0] = (min(1, marcas[0][0]), marcas[0][1])         # lo de antes del primer marcador también se renderiza
fin = sc.frame_end
PL = [(max(1, f), (marcas[i + 1][0] - 1 if i + 1 < len(marcas) else fin), c) for i, (f, c) in enumerate(marcas)]
PL = [(x, min(y, fin), c) for x, y, c in PL if x <= fin]
hace = lambda f: (f - 1) % cada == 0 and (not rangos or any(r0 <= f <= r1 for r0, r1 in rangos))
falta = lambda f: not (os.path.exists(os.path.join(salida, '%s%04d.png' % (nombre, f))) and os.path.getsize(os.path.join(salida, '%s%04d.png' % (nombre, f))) > 0)
total = sum(1 for x, y, _ in PL for f in range(x, y + 1) if hace(f) and falta(f)); hechos = 0; t0 = time.time()
print('PLANOS', len(PL), 'CUADROS', total, flush=True)
abierto = True
for k, (x, y, cam) in enumerate(PL):
    cuadros = [f for f in range(x, y + 1) if hace(f) and falta(f)]
    if not cuadros: continue
    if not abierto: sc = abre()
    abierto = False
    cobj = bpy.data.objects[cam]; quedan, fuera = deja_solo(sc, x, y, cobj); sc.camera = cobj
    if op.get('solo') == '1':
        print('PLANO', k + 1, '%d-%d' % (x, y), 'quedan', quedan, 'fuera', fuera, flush=True); continue
    for f in cuadros:                                    # los vacíos que deja un render cortado: Blender se los saltaría
        p = os.path.join(salida, '%s%04d.png' % (nombre, f))
        if os.path.exists(p): os.remove(p)
    t1 = time.time()
    if cada == 1 and cuadros == list(range(cuadros[0], cuadros[-1] + 1)):
        sc.frame_start, sc.frame_end = cuadros[0], cuadros[-1]; sc.render.filepath = os.path.join(salida, nombre)
        bpy.ops.render.render(animation=True)
    else:
        for f in cuadros:
            sc.frame_set(f); sc.render.filepath = os.path.join(salida, '%s%04d.png' % (nombre, f)); bpy.ops.render.render(write_still=True)
    hechos += len(cuadros); s = time.time() - t1
    print('PLANO', k + 1, 'de', len(PL), '%d-%d' % (x, y), 'objetos', quedan, 'fuera', fuera, '%.2f s/cuadro' % (s / len(cuadros)),
          'van', hechos, 'de', total, 'faltan %.0f min' % ((time.time() - t0) / hechos * (total - hechos) / 60), flush=True)
print('RENDER LISTO', hechos, '%.0f min' % ((time.time() - t0) / 60), flush=True)
