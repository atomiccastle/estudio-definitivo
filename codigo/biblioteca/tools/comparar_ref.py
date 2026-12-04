"""Compara la foto de referencia con el render del modelo (2-dic-2026, CALCAR_REFERENCIA.md).

  ../.venv/Scripts/python.exe tools/comparar_ref.py <foto> <render> <salida.jpg> [--recorte x0,y0,x1,y1] [--colores 6]

Arma una hoja con cuatro cuadros del mismo alto: la foto, el modelo, las dos encimadas a la mitad y las orillas de la foto
(en naranja) sobre el modelo, para ver si la silueta y las piezas caen en su lugar. Abajo de la foto y del modelo, sus colores
principales con su código (#rrggbb), para la paleta de la ficha y para ver si el modelo salió más claro, oscuro o parejo.
--recorte: el pedazo de la foto que importa, en píxeles de la foto (por ejemplo, solo el objeto, sin la tienda alrededor).
Imprime los colores de las dos y la diferencia de brillo promedio.
"""
import argparse, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

NARANJA = (238, 138, 14)
FUENTE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fuentes', 'Nunito.ttf')


def letra(tam):
    try: return ImageFont.truetype(FUENTE, tam)
    except Exception: return ImageFont.load_default()


def colores(img, n):
    """Los n colores del objeto que más ocupan: sin el del fondo (el que domina la orilla de la imagen) y juntando los que
    casi son iguales. [(hex, fracción del objeto)]."""
    chica = img.convert('RGB').resize((160, max(1, round(160 * img.height / img.width))))
    w, h = chica.size; px = chica.load()
    orilla = [px[x, y] for x in range(w) for y in (0, h - 1)] + [px[x, y] for y in range(h) for x in (0, w - 1)]
    fondo = tuple(sorted(c[k] for c in orilla)[len(orilla) // 2] for k in range(3))
    dist = lambda a, b: sum((a[k] - b[k]) ** 2 for k in range(3)) ** 0.5
    q = chica.quantize(colors=n * 3, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()
    grupos = []   # [color, cuenta]
    for c, i in sorted(q.getcolors(), reverse=True):
        rgb = tuple(pal[i * 3:i * 3 + 3])
        if dist(rgb, fondo) < 30: continue
        g = next((g for g in grupos if dist(g[0], rgb) < 22), None)
        if g: g[1] += c
        else: grupos.append([rgb, c])
    if not grupos: return []
    grupos.sort(key=lambda g: -g[1]); total = sum(g[1] for g in grupos)
    return [('#%02X%02X%02X' % g[0], g[1] / total) for g in grupos[:n]]


def a_alto(img, alto):
    return img.resize((max(1, round(img.width * alto / img.height)), alto), Image.LANCZOS)


def tira_colores(lista, ancho, f):
    t = Image.new('RGB', (ancho, 70), (20, 21, 23)); d = ImageDraw.Draw(t)
    if not lista: d.text((4, 20), 'Sin colores fuera del fondo', fill=(200, 200, 205), font=f); return t
    w = ancho / len(lista)
    for k, (hx, frac) in enumerate(lista):
        x0, x1 = round(k * w) + 3, round((k + 1) * w) - 3
        d.rectangle([x0, 4, x1, 34], fill=hx)
        d.text((x0, 37), hx, fill=(220, 220, 225), font=f); d.text((x0, 53), str(round(frac * 100)) + ' %', fill=(150, 152, 158), font=f)
    return t


def orillas_de(img):
    """Las orillas más marcadas de la foto (el 6 % de los píxeles con más cambio de brillo), gruesas para que se vean encima
    del modelo y sin el marco de la imagen. El ruido y los degradados suaves no cuentan."""
    import numpy as np
    g = np.asarray(img.convert('L').filter(ImageFilter.GaussianBlur(1.6)), dtype=np.float32)
    gy, gx = np.gradient(g); mag = np.hypot(gx, gy)
    mag[:4, :] = mag[-4:, :] = 0; mag[:, :4] = mag[:, -4:] = 0
    umbral = max(4.0, float(np.percentile(mag, 94)))
    return Image.fromarray(((mag > umbral) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('foto'); ap.add_argument('render'); ap.add_argument('salida')
    ap.add_argument('--recorte', default=None); ap.add_argument('--colores', type=int, default=6); ap.add_argument('--alto', type=int, default=720)
    a = ap.parse_args()
    ref = ImageOps.exif_transpose(Image.open(a.foto)).convert('RGB')
    if a.recorte:
        x0, y0, x1, y1 = [int(v) for v in a.recorte.split(',')]; ref = ref.crop((x0, y0, x1, y1))
    mod = Image.open(a.render)
    if mod.mode == 'RGBA':   # fondo transparente: sobre gris, como la luz pareja
        fondo = Image.new('RGB', mod.size, (128, 128, 128)); fondo.paste(mod, mask=mod.split()[3]); mod = fondo
    mod = mod.convert('RGB')
    if abs(ref.width / ref.height - mod.width / mod.height) > 0.02:
        print('OJO: la foto y el render no tienen la misma proporción (%.3f contra %.3f): el render se estira para encimarlo. Usa foto_ref() con esta misma foto.' % (ref.width / ref.height, mod.width / mod.height))
    H = a.alto
    r, m = a_alto(ref, H), a_alto(mod, H).resize((a_alto(ref, H).width, H), Image.LANCZOS)
    encimadas = Image.blend(r, m, 0.5)
    sobre = m.copy(); capa = Image.new('RGB', m.size, NARANJA); sobre.paste(capa, mask=orillas_de(r))
    f, ft = letra(14), letra(24)
    cr, cm = colores(ref, a.colores), colores(mod, a.colores)
    W = r.width; hoja = Image.new('RGB', (W * 4 + 50, H + 46 + 70), (15, 16, 18)); d = ImageDraw.Draw(hoja)
    for k, (img, titulo) in enumerate([(r, 'Referencia'), (m, 'Tu modelo'), (encimadas, 'Encimadas'), (sobre, 'Orillas de la foto')]):
        x = 10 + k * (W + 10); hoja.paste(img, (x, 40)); d.text((x, 8), titulo, fill=(237, 237, 237), font=ft)
    hoja.paste(tira_colores(cr, W, f), (10, H + 44)); hoja.paste(tira_colores(cm, W, f), (20 + W, H + 44))
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)) or '.', exist_ok=True)
    hoja.save(a.salida, quality=90)
    br, bm = ImageStat.Stat(r.convert('L')).mean[0], ImageStat.Stat(m.convert('L')).mean[0]
    print('Colores de la foto:  ' + '  '.join(h for h, _ in cr))
    print('Colores del modelo:  ' + '  '.join(h for h, _ in cm))
    print('Brillo promedio: foto %.0f, modelo %.0f (%s)' % (br, bm, 'parecido' if abs(br - bm) < 12 else 'el modelo está más claro' if bm > br else 'el modelo está más oscuro'))
    print('Hoja: ' + a.salida)


if __name__ == '__main__':
    sys.exit(main())
