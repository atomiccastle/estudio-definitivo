# Busca parpadeos en los cuadros ya renderizados de un video, antes de armar el borrador (nació con «El candado de maleta», 7-dic-2026:
# 36 cuadros «prestados» salieron como parpadeos y el usuario dejó 7 notas). Un parpadeo es un cuadro (o dos) que no se parece a los de
# junto mientras los de junto sí se parecen entre sí. También dice cuántos cortes hay (cambios grandes de un cuadro al siguiente) y
# dónde: con la cámara como Stupy, debe haber un corte por cada cambio de lugar y ninguno más.
#   ..\.venv\Scripts\python.exe ..\_biblioteca\tools\buscar_parpadeos.py frames_borrador [fps]
# Sale con código 1 si encontró algún parpadeo: el borrador no se arma así. Con --siempre0 sale con 0 (el Video Hub lo usa para su revisión).
import os, sys
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
from PIL import Image
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]; SIEMPRE0 = '--siempre0' in sys.argv
d = ARGS[0]; FPS = float(ARGS[1]) if len(ARGS) > 1 else 30.0
fs = sorted(f for f in os.listdir(d) if f.lower().endswith(('.png', '.jpg')))
if len(fs) < 3: raise SystemExit('No hay cuadros en ' + d)
ims = [np.asarray(Image.open(os.path.join(d, f)).convert('L').resize((64, 112)), dtype=np.float32) for f in fs]
dif = lambda a, b: float(np.abs(a - b).mean())
sueltos = []
for i in range(1, len(ims) - 1):                                     # un cuadro suelto
    a, b, c = dif(ims[i - 1], ims[i]), dif(ims[i], ims[i + 1]), dif(ims[i - 1], ims[i + 1])
    if min(a, b) > 12 and c < 0.5 * min(a, b): sueltos.append((i, fs[i]))
for i in range(1, len(ims) - 2):                                     # dos cuadros sueltos seguidos
    a, b, c = dif(ims[i - 1], ims[i]), dif(ims[i + 1], ims[i + 2]), dif(ims[i - 1], ims[i + 2])
    if min(a, b) > 12 and c < 0.5 * min(a, b) and not any(j in (i, i + 1) for j, _ in sueltos): sueltos.append((i, fs[i] + '+' + fs[i + 1]))
cortes = [i for i in range(1, len(ims)) if dif(ims[i - 1], ims[i]) > 25]
print(f'CUADROS {len(fs)} · PARPADEOS {len(sueltos)} · CORTES {len(cortes)}')
for i, nombre in sueltos: print(f'  PARPADEO en {i / FPS:7.2f} s · {nombre}')
for i in cortes: print(f'  corte en {i / FPS:7.2f} s · {fs[i]}')
sys.exit(1 if sueltos and not SIEMPRE0 else 0)
