"""Junta los cuadros de cada escena (e_NN.png) en una sola hoja para el Video Hub, como la tira del borrador (2-dic-2026).

  ../.venv/Scripts/python.exe tools/hoja_escenas.py <carpeta con e_NN.png> <salida.jpg> [columnas] [ancho de cada cuadro]

Cada cuadro va en su lugar por número de escena (la 1 arriba a la izquierda), de 9:16. Imprime en una línea el JSON
{"columnas", "filas", "ancho", "alto", "total"} que el hub usa para recortar cada cuadro. Una escena sin cuadro queda gris.
"""
import json, os, re, sys
from PIL import Image

carpeta, salida = sys.argv[1], sys.argv[2]
COL = int(sys.argv[3]) if len(sys.argv) > 3 else 6
W = int(sys.argv[4]) if len(sys.argv) > 4 else 180
H = round(W * 16 / 9)
cuadros = {int(m.group(1)): os.path.join(carpeta, f) for f in os.listdir(carpeta) if (m := re.fullmatch(r'e_(\d+)\.png', f))}
if not cuadros: sys.exit('No hay cuadros e_NN.png en ' + carpeta)
total = max(cuadros); filas = (total + COL - 1) // COL
hoja = Image.new('RGB', (COL * W, filas * H), (60, 62, 66))
for n, f in cuadros.items():
    img = Image.open(f).convert('RGB')
    k = max(W / img.width, H / img.height)          # llena el cuadro sin deformar (recorta lo que sobre)
    img = img.resize((max(W, round(img.width * k)), max(H, round(img.height * k))), Image.LANCZOS)
    x0, y0 = (img.width - W) // 2, (img.height - H) // 2
    i = n - 1; hoja.paste(img.crop((x0, y0, x0 + W, y0 + H)), ((i % COL) * W, (i // COL) * H))
os.makedirs(os.path.dirname(os.path.abspath(salida)) or '.', exist_ok=True)
hoja.save(salida, quality=86)
print(json.dumps({'columnas': COL, 'filas': filas, 'ancho': W, 'alto': H, 'total': total}))
