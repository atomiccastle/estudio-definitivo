# Cuadros de prueba sueltos (no toca frames_borrador/):
#   blender -b animacion.blend --python tools/pruebas.py -- 1.5 9 17 ...   (segundos)
# Salen en revisar/pruebas/t_<segundos>.png al tamaño del borrador.
import bpy, os, sys
sc = bpy.context.scene
FPS = sc.render.fps
HERE = os.path.dirname(bpy.data.filepath)
out = os.path.join(HERE, 'revisar', 'pruebas'); os.makedirs(out, exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
sc.render.use_overwrite = True; sc.render.use_placeholder = False
for s in args:
    t = float(s); f = int(round(t * FPS)) + 1
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f't_{t:06.2f}.png')
    bpy.ops.render.render(write_still=True)
    print('PRUEBA', t, f, flush=True)
print('PRUEBAS LISTAS')
