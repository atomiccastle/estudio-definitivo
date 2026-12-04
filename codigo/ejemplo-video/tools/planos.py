# Un cuadro de cada plano (a la mitad, o n repartidos) → revisar/planos/p_<n>_<seg>.png
#   blender -b animacion.blend --python tools/planos.py -- [pct] [desde_plano] [hasta_plano] [cuantos por plano] [cpu]
# «cpu»: renderiza con el procesador (cuando la tarjeta está ocupada con otro render).
import bpy, os, sys
sc = bpy.context.scene; FPS = sc.render.fps
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
pct = int(a[0]) if a else 25; p0 = int(a[1]) if len(a) > 1 else 0; p1 = int(a[2]) if len(a) > 2 else 999; n = int(a[3]) if len(a) > 3 else 1
if 'cpu' in a: sc.cycles.device = 'CPU'
HERE = os.path.dirname(bpy.data.filepath); out = os.path.join(HERE, 'revisar', os.environ.get('PLANOS_DIR', 'planos')); os.makedirs(out, exist_ok=True)
sc.render.resolution_percentage = pct; sc.render.use_overwrite = True; sc.render.use_placeholder = False
ms = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
for i, m in enumerate(ms):
    if not (p0 <= i <= p1): continue
    f1 = ms[i + 1].frame if i + 1 < len(ms) else sc.frame_end
    for j in range(n):
        f = int(m.frame + (f1 - m.frame) * (j + 1) / (n + 1)); sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f'p_{i:02d}_{(f - 1) / FPS:06.2f}.png')
        bpy.ops.render.render(write_still=True); print('PLANO', i, f, flush=True)
print('PLANOS LISTOS')
