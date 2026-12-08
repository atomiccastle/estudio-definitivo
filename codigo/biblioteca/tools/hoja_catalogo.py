# Escribe CATALOGO.md y las hojas de fotos (catalogo/hoja_<n>.jpg) con lo que dejó tools/catalogo.py en catalogo/datos.json.
#   ../.venv/Scripts/python.exe tools/hoja_catalogo.py
import json, os, sys, datetime
from PIL import Image, ImageDraw, ImageFont
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B)
import registro
CAT = os.path.join(B, 'catalogo'); D = json.load(open(os.path.join(CAT, 'datos.json'), encoding='utf-8'))
NOMBRE = {'piezas_gasolina': 'Motor de gasolina y el camino de la gasolina', 'ejemplos_gasolina': 'Ejemplos de casa (gasolina)',
          'piezas_taladro': 'Motor eléctrico y taladro', 'ejemplos_taladro': 'Ejemplos de casa (taladro)',
          'ayudas': 'Manos, flechas y chispas', 'mano_piel': 'Manos de piel', 'manos': 'Manos que agarran sin atravesar nada',
          'formas': 'Números, marcas y cosas que fluyen'}
ALIAS = {'piezas_gasolina': 'PG', 'ejemplos_gasolina': 'EG', 'piezas_taladro': 'PT', 'ejemplos_taladro': 'ET', 'ayudas': '', 'mano_piel': 'MP', 'manos': 'MN', 'formas': ''}

# ---------------------------------------------------------------- hojas de fotos
try: F = ImageFont.truetype(os.path.join(B, 'fuentes', 'Nunito.ttf'), 17)
except Exception: F = ImageFont.load_default()
con_foto = [d for d in D if os.path.exists(os.path.join(CAT, d['clave'] + '.jpg'))]
W, cols, por = 240, 6, 24
for k in range(0, len(con_foto), por):
    g = con_foto[k:k + por]; filas = (len(g) + cols - 1) // cols
    H = Image.new('RGB', (cols * W, filas * (W + 26)), (18, 18, 20)); dr = ImageDraw.Draw(H)
    for i, d in enumerate(g):
        im = Image.open(os.path.join(CAT, d['clave'] + '.jpg')).convert('RGB').resize((W, W), Image.LANCZOS)
        x, y = (i % cols) * W, (i // cols) * (W + 26); H.paste(im, (x, y)); dr.text((x + 6, y + W + 2), d['clave'], fill=(255, 200, 26), font=F)
    H.save(os.path.join(CAT, f'hoja_{k // por}.jpg'), quality=88)

# ---------------------------------------------------------------- CATALOGO.md
L = ['# Catálogo de la biblioteca del canal', '',
     f'Hecho por `tools/hoja_catalogo.py` el {datetime.date.today().isoformat()}. No se edita a mano: la lista vive en `registro.py`.',
     f'{sum(1 for d in D if d["ok"])} piezas listas para traer. Hojas de fotos: `catalogo/hoja_0.jpg`, `catalogo/hoja_1.jpg`. Cómo se usa: `LEEME.md`.', '']
for mod in NOMBRE:
    g = [d for d in D if d['modulo'] == mod]
    if not g: continue
    al = ALIAS[mod]
    L += [f'## {NOMBRE[mod]}', '', f'Módulo `{mod}.py`' + (f' (se trae con `import {mod} as {al}`)' if al else ' (se trae con `from ' + mod + ' import *`)') + '.', '',
          '| Foto | Pieza | Se arma con | Tamaño en mm (x · y · z) | Devuelve | Notas |', '|---|---|---|---|---|---|']
    for d in g:
        foto = f'<img src="catalogo/{d["clave"]}.jpg" width="110">' if os.path.exists(os.path.join(CAT, d['clave'] + '.jpg')) else ''
        if not d['ok']:
            L.append(f'| {foto} | **{d["clave"]}** | `{d["llamada"]}` | | | NO ARMA: {d.get("error", "")} |'); continue
        ll = (al + '.' if al else '') + d['llamada'].replace('|', '\\|')
        notas = ' '.join(x for x in (d.get('doc', ''), d.get('nota', '')) if x).replace('|', '\\|')
        L.append(f'| {foto} | **{d["clave"]}**<br>de «{d["video"]}» | `{ll}` | {" · ".join(str(v) for v in d["tam_mm"])}<br>{d["objetos"]} objetos | {d.get("devuelve", "")} | {notas} |')
    L.append('')
L += ['## Ayudas (no son piezas)', '', '| Módulo | Qué trae |', '|---|---|'] + [f'| `{m}.py` | {q} |' for m, q in registro.AYUDAS] + ['']
L += ['## Piezas de videos viejos que falta pasar', '', 'Siguen dentro del archivo de su video. Se pasan a la biblioteca cuando un video nuevo las necesite.', '',
      '| Pieza | Dónde está | Funciones |', '|---|---|---|'] + [f'| {a} | `{b}` | {c} |' for a, b, c in registro.PENDIENTES] + ['']
open(os.path.join(B, 'CATALOGO.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
print('CATALOGO.md con', len(D), 'piezas;', len(con_foto), 'con foto')
