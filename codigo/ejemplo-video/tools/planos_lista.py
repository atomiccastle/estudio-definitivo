# Dos (o n) cuadros de ciertos planos → revisar/<carpeta>/p_<n>_<seg>.png (para revisar solo los planos que cambiaron).
#   blender -b animacion.blend --python tools/planos_lista.py -- <pct> <planos separados por comas> [cuantos por plano] [carpeta]
import bpy, os, sys
sc = bpy.context.scene; FPS = sc.render.fps
a = sys.argv[sys.argv.index('--') + 1:]
pct = int(a[0]); lista = [int(x) for x in a[1].split(',')]; n = int(a[2]) if len(a) > 2 else 2
HERE = os.path.dirname(bpy.data.filepath); out = os.path.join(HERE, 'revisar', a[3] if len(a) > 3 else 'planos2'); os.makedirs(out, exist_ok=True)
sc.render.resolution_percentage = pct; sc.render.use_overwrite = True; sc.render.use_placeholder = False
ms = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
for i in lista:
    m = ms[i]; f1 = ms[i + 1].frame if i + 1 < len(ms) else sc.frame_end
    for j in range(n):
        f = int(m.frame + (f1 - m.frame) * (j + 0.5) / n); sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f'p_{i:02d}_{(f - 1) / FPS:06.2f}.png')
        bpy.ops.render.render(write_still=True); print('PLANO', i, f, flush=True)
print('PLANOS LISTOS')
