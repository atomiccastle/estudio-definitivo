# Cuadros para las miniaturas de «La serie de luces de Navidad» (30-nov-2026), sobre una COPIA de la escena del render final.
# animacion_final.blend, frames_final/ y render/ no se tocan: los usa el render final (tarjeta de video). Aquí todo va con el procesador.
#   blender -b --factory-startup --python miniatura_escena.py -- ver      → copia la escena (si falta) y dice qué hay en el cuadro del foco
#   blender -b --factory-startup --python miniatura_escena.py -- render   → revisar/mini/f_NNNN.png a 1440x2560 (A con el foco partido)
import bpy, os, sys, shutil, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, os.path.join(HERE, '..', '_biblioteca'))
MINI = P('revisar', 'mini'); COPIA = os.path.join(MINI, 'escena_mini.blend')
os.makedirs(MINI, exist_ok=True)
if not os.path.exists(COPIA): shutil.copy2(P('animacion_final.blend'), COPIA)
bpy.ops.wm.open_mainfile(filepath=COPIA, load_ui=False)
# la copia vive en revisar/mini: las rutas «//…» (letra, texturas) se apuntan a la carpeta del video
for col in (bpy.data.fonts, bpy.data.images, bpy.data.sounds, bpy.data.libraries):
    for d in col:
        fp = getattr(d, 'filepath', '')
        if fp.startswith('//'): d.filepath = os.path.normpath(os.path.join(HERE, fp[2:]))
from comun_render import configurar_render, usar_cpu, render_cuadros

MODO = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'ver'
F_A = 2000            # 66.7 s: el foco con el filamento ya roto y el derivador de cobre a la vista
F_B, F_C = 40, 3240   # el arbolito prendido; la clavija con la puertita abierta y sus 2 fusibles
sc = bpy.context.scene

def visibles(f):
    sc.frame_set(f)
    cam = sc.camera; cp = cam.matrix_world.translation
    print('CAMARA', cam.name, tuple(round(v, 4) for v in cp), 'lente', round(cam.data.lens, 1),
          'dof', cam.data.dof.use_dof, cam.data.dof.focus_object and cam.data.dof.focus_object.name, round(cam.data.dof.focus_distance, 4))
    print('MIRA A', tuple(round(v, 3) for v in (cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)))))
    dg = bpy.context.evaluated_depsgraph_get()
    for o in sc.objects:
        if o.type not in ('MESH', 'CURVE'): continue
        oe = o.evaluated_get(dg)
        if o.hide_render or not oe.visible_get(): continue
        p = o.matrix_world.translation; d = (p - cp).length; v = (p - cp).normalized() if d > 0 else Vector((0, 0, -1))
        ang = math.degrees(v.angle(cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))))
        if d < 1.0 and ang < 6: print(f'  {o.name:34s} {d:.4f}  loc {tuple(round(v, 4) for v in p)}  dims {tuple(round(v * 1000, 1) for v in o.dimensions)} mm  padre {o.parent and o.parent.name}')

def cerca(f, radio=0.06):
    sc.frame_set(f)
    m = sc.camera.data.dof.focus_object; c = m.matrix_world.translation if m else Vector()
    print('MIRA', m and m.name, tuple(round(v, 4) for v in c))
    for o in sc.objects:
        d = (o.matrix_world.translation - c).length
        if d < radio: print(f'  {o.name:34s} {o.type:6s} {d:.4f} oculto_render={o.hide_render} vis={o.visible_get()} dims {tuple(round(v * 1000, 1) for v in o.dimensions)} mm padre {o.parent and o.parent.name}')

if MODO == 'ver':
    visibles(F_A); cerca(F_A)
    raise SystemExit

def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])

def foco_partido(f):
    """A: el foco 20 partido a la mitad (se quita la mitad que mira a la cámara del video) y una cámara propia a 3/4."""
    sc.frame_set(f)
    for m in sc.timeline_markers: m.camera = None          # que los marcadores no cambien de cámara
    raiz = bpy.data.objects['foco20']; vid = bpy.data.objects['foco20_vidrio']
    lo, hi = bbox(vid); _, hi_s = bbox(bpy.data.objects['foco20_socket_cuerpo'])
    eje = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))
    hacia = (bpy.data.objects['cam_21'].matrix_world.translation - eje); hacia.z = 0; hacia.normalize()
    # caja de corte: su cara de atrás pasa por el eje del foco
    bpy.ops.mesh.primitive_cube_add(size=0.1)
    caja = bpy.context.object; caja.name = 'mini_corte'
    caja.location = eje + hacia * 0.05 + Vector((0, 0, lo.z + 0.01))
    caja.rotation_euler = (0, 0, math.atan2(hacia.y, hacia.x))
    caja.hide_render = True; caja.display_type = 'WIRE'
    for o in raiz.children_recursive:
        if o.type != 'MESH' or o.hide_render: continue
        if any(k in o.name for k in ('vidrio', 'socket', 'base', 'perla')):
            b = o.modifiers.new('corte_mini', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = caja; b.solver = 'EXACT'
            print('PARTIDO', o.name)
    # cámara propia: 32° a un lado de la del video y un poco arriba, mirando al vidrio y la boca del socket
    z_der = bpy.data.objects['ancla_der_h'].matrix_world.translation.z
    centro = Vector((eje.x, eje.y, z_der + 0.001))
    gira = math.radians(40); dx, dy = hacia.x, hacia.y
    lado = Vector((dx * math.cos(gira) - dy * math.sin(gira), dx * math.sin(gira) + dy * math.cos(gira), 0))
    cd = bpy.data.cameras.new('cam_mini'); cam = bpy.data.objects.new('cam_mini', cd); sc.collection.objects.link(cam)
    cam.location = centro + lado * 0.032 + Vector((0, 0, 0.007))
    cam.rotation_euler = (centro - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cd.lens = 50; cd.sensor_fit = 'AUTO'; cd.clip_start = 0.001
    cd.dof.use_dof = True; cd.dof.focus_object = bpy.data.objects['ancla_der_h']; cd.dof.aperture_fstop = 11
    sc.camera = cam; bpy.context.view_layer.update()
    # dónde cae el derivador en el cuadro (para la flecha de miniaturas.py)
    from bpy_extras.object_utils import world_to_camera_view
    for n in ('ancla_der_h', 'foco20_derivador_pelon'):
        p = world_to_camera_view(sc, cam, bpy.data.objects[n].matrix_world.translation)
        print('PANTALLA', n, round(p.x * 1440), round((1 - p.y) * 2560))

if MODO == 'prueba':
    configurar_render('final', vidrio=True, carpeta=MINI); usar_cpu()
    sc.render.resolution_percentage = 30; sc.render.use_motion_blur = False
    foco_partido(F_A); render_cuadros([F_A], MINI, 'prueba_a_')
elif MODO in ('render', 'a'):
    configurar_render('final', vidrio=True, carpeta=MINI); usar_cpu()
    if MODO == 'render': render_cuadros([F_B, F_C], MINI)   # B y C: cuadros del video tal cual, con su cámara
    # A es una foto fija: con 8 muestras el fondo borroso sale con manchas del limpiador
    sc.cycles.samples = 128; sc.cycles.adaptive_threshold = 0.02
    foco_partido(F_A); render_cuadros([F_A], MINI, 'a_')
