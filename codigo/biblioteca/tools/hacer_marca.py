# Hace las imágenes de la marca del canal (logo + «TU CANAL») que usan calcomania_canal() y etiqueta_curva_canal() de formas.py.
#   ../.venv/Scripts/python.exe tools/hacer_marca.py     → marca/logo.png, marca/logo_nombre_h.png (renglón) y marca/logo_nombre_v.png (logo arriba)
import os
from PIL import Image, ImageDraw, ImageFont
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = os.path.join(B, 'marca'); os.makedirs(M, exist_ok=True)
LOGO = Image.open(__import__('os').path.expanduser('~/Documents/VideoHub/films/logo-canal.jpg')).convert('RGB')
FONDO = LOGO.getpixel((10, 10)); BLANCO = (245, 245, 240)
def fuente(tam):
    f = ImageFont.truetype(os.path.join(B, 'fuentes', 'Nunito.ttf'), tam)
    try: f.set_variation_by_name('ExtraBold')
    except Exception:
        try: f.set_variation_by_axes([800])
        except Exception: pass
    return f
LOGO.resize((800, 800), Image.LANCZOS).save(os.path.join(M, 'logo.png'))
# renglón: logo a la izquierda y el nombre a la derecha (3.4 : 1)
H = Image.new('RGB', (1360, 400), FONDO); H.paste(LOGO.resize((400, 400), Image.LANCZOS), (10, 0)); d = ImageDraw.Draw(H); f = fuente(150)
d.text((420, 26), 'TU', font=f, fill=BLANCO); d.text((420, 190), 'CANAL', font=f, fill=(239, 137, 13))
H.save(os.path.join(M, 'logo_nombre_h.png'))
# logo arriba y el nombre abajo (4 : 5)
V = Image.new('RGB', (800, 1000), FONDO); V.paste(LOGO.resize((760, 760), Image.LANCZOS), (20, -20)); d = ImageDraw.Draw(V); tx = 'TU CANAL'; tam = 118
while d.textlength(tx, font=fuente(tam)) > 730: tam -= 2
f = fuente(tam); w = d.textlength(tx, font=f); d.text(((800 - w) / 2, 790), tx, font=f, fill=BLANCO)
V.save(os.path.join(M, 'logo_nombre_v.png'))
print('marca lista en', M)
