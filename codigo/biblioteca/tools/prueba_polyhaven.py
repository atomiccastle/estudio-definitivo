# Prueba de polyhaven.py: la mesa de siempre con y sin Poly Haven, una foto de cada una (con el procesador).
#   blender -b --factory-startup --python tools/prueba_polyhaven.py -- antes|con <salida.png>
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('VIDEO_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'catalogo'))
from comun_escena import *
import polyhaven as PH
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
CON, SALIDA = a[0] == 'con', os.path.abspath(a[1])
sc = nueva_escena()
SET = mesa_y_cuarto()
col = coleccion('piezas')
acero = mat('acero', (0.62, 0.62, 0.64), 0.25, metal=1.0)
plastico = mat('plastico_naranja', (0.85, 0.30, 0.02), 0.35)
esfera = bpy.data.meshes.new('bola'); import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=0.035); bm.to_mesh(esfera); bm.free()
bola = bpy.data.objects.new('bola', esfera); link(bola, col); bola.location = (0.09, 0.05, 0.035); bola.data.materials.append(acero)
for p in bola.data.polygons: p.use_smooth = True
caja = box('caja', (0.06, 0.06, 0.06), (-0.10, 0.06, 0.03), col, plastico, bevel=0.004)
if CON:
    PH.cielo_hdri('brown_photostudio_02', fuerza=0.8, solo_luz=True)
    SET['mesa'].data.materials.clear(); SET['mesa'].data.materials.append(PH.material_pbr('cherry_veneer', escala=1.5))
    objs = PH.traer_modelo('flathead_screwdriver', col)
    objs[0].location = (0.0, -0.06, 0.012); objs[0].rotation_euler = (math.radians(90), 0, math.radians(75))   # viene parado: se acuesta
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50; cam.location = (0.0, -0.60, 0.26)
cam.rotation_euler = (Vector((0, 0.02, 0.03)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
r.filepath = SALIDA; r.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print('FOTO', SALIDA)
