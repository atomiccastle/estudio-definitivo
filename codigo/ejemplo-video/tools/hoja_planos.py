# Junta los cuadros de revisar/planos/ en hojas de 20 (revisar/hoja_planos_<n>.jpg) para revisarlos de un vistazo.
#   ../.venv/Scripts/python.exe tools/hoja_planos.py [carpeta] [prefijo]
import glob, os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
carpeta = sys.argv[1] if len(sys.argv) > 1 else 'planos'; pref = sys.argv[2] if len(sys.argv) > 2 else 'hoja_planos'
fs = sorted(glob.glob(os.path.join(HERE, 'revisar', carpeta, '*.png'))); w, h = 216, 384; cols = 10
for k in range(0, len(fs), 20):
    g = fs[k:k + 20]; H = Image.new('RGB', (cols * w, 2 * (h + 16)), (15, 15, 15)); d = ImageDraw.Draw(H)
    for i, f in enumerate(g):
        im = Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS); x, y = (i % cols) * w, (i // cols) * (h + 16)
        H.paste(im, (x, y + 16)); d.text((x + 3, y + 2), os.path.basename(f)[2:-4], fill=(255, 255, 0))
    H.save(os.path.join(HERE, 'revisar', f'{pref}_{k // 20}.jpg'), quality=85)
print(len(fs), 'cuadros')
