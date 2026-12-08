# Une los cuadros de Blender con las etiquetas con flecha (etiquetas.json) y el audio (audio/mix.wav) → MP4.
# La duración, los fps y el nombre del MP4 final salen de video.json.
#   .venv/Scripts/python.exe componer.py borrador   → render/borrador.mp4 (cuadros de frames_borrador/)
#   .venv/Scripts/python.exe componer.py final      → render/<salida de video.json> (cuadros de frames_final/)
# Si falta un cuadro, repite el anterior (sirve para ver un borrador a medias). Sin audio/mix.wav, sale en silencio.
import sys, os, subprocess, json, math
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
# sin color de cine (pedido del usuario el 22-nov-2026: luces suaves, colores y detalles a la vista)

HERE = os.path.dirname(os.path.abspath(__file__))
MODO = sys.argv[1] if len(sys.argv) > 1 else 'borrador'
VIDEO = json.load(open(os.path.join(HERE, 'video.json'), encoding='utf-8'))
FPS, DUR = int(VIDEO.get('fps', 30)), float(VIDEO['duracion'])
N = int(round(DUR * FPS))
FRAMES = os.path.join(HERE, 'frames_' + MODO)
FONT = os.path.join(HERE, 'assets', 'fonts', 'Nunito.ttf')
INK = (13, 17, 29)                                   # tinta del canal #0D111D
ETIQ_FILE = os.path.join(HERE, 'etiquetas.json')
ETIQ = json.load(open(ETIQ_FILE, encoding='utf-8')) if os.path.exists(ETIQ_FILE) else []
# Zona segura: lo más estricto de TikTok, Reels y Shorts (igual que ZONAS_REDES del Video Hub): x de 6 a 80 %, y de 12 a 75 %.
# Nota del 29-nov-2026: los letreros llegaban al 87 % del ancho y tapaban los botones de la derecha.
SEGURA = (0.06, 0.12, 0.80, 0.75)
LETREROS = VIDEO.get('letreros', [])                 # [[desde, hasta, "TEXTO"], …] grandes, abajo y sin flecha
# nombre en inglés debajo de cada letrero (término técnico real, no traducción literal): video.json → "ingles": {"FUSIBLE": "FUSE"}
INGLES = VIDEO.get('ingles', {})
# palabras clave grandes arriba, como Stupy Doo (5-dic-2026): las escribe exportar_palabras() de movimiento.py
PAL_FILE = os.path.join(HERE, 'palabras.json')
PALABRAS = json.load(open(PAL_FILE, encoding='utf-8')) if os.path.exists(PAL_FILE) else []
ROJO = (226, 52, 30)                                 # lo que falla, como él


def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


_fonts = {}
def font(size):
    if size not in _fonts:
        f = ImageFont.truetype(FONT, size)
        try: f.set_variation_by_axes([1000])         # Nunito Black
        except Exception: pass
        _fonts[size] = f
    return _fonts[size]


def flecha(d, p0, p1, w, col):
    d.line([p0, p1], fill=col, width=w)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); L = w * 3.2
    a1 = (p1[0] - L * math.cos(ang - 0.45), p1[1] - L * math.sin(ang - 0.45))
    a2 = (p1[0] - L * math.cos(ang + 0.45), p1[1] - L * math.sin(ang + 0.45))
    d.polygon([p1, a1, a2], fill=col)


def golpe(x):
    """El letrero entra de golpe: llega a 112 % y regresa a su tamaño (x en segundos)."""
    if x <= 0: return 0.0
    return 1 - math.exp(-x * 13) * math.cos(x * 17)


def _que_quepa(v, espacio, W):
    """El letrero v cabe en `espacio` px de ancho: si no cabe, va en dos renglones (cortado donde queden más parejos); si aún no cabe,
    más chico (nunca menos de 4 % del ancho). Nota del 7-dic-2026: «las letras se salen de la pantalla» (un letrero largo, solo, no se ajustaba)."""
    k = max(1.0, 1 / max(0.05, v['pop']))   # se decide con el letrero a su tamaño completo: si no, cambiaría de renglones mientras entra
    v['lineas'] = [v['txt']]
    if v['tw'] * k > espacio and ' ' in v['txt']:
        ps = v['txt'].split(); cortes = [(' '.join(ps[:n]), ' '.join(ps[n:])) for n in range(1, len(ps))]
        v['lineas'] = list(min(cortes, key=lambda c: max(v['f_'].getlength(c[0]), v['f_'].getlength(c[1]))))
    ancho = lambda: max(max(v['f_'].getlength(l) for l in v['lineas']), v['f_en'].getlength(v['en']) if v['en'] else 0)
    while ancho() * k > espacio and v['size'] * k > W * 0.04:
        v['size'] = int(v['size'] * 0.94); v['size_en'] = max(8, int(v['size'] * 0.62)); v['f_'], v['f_en'] = font(v['size']), font(v['size_en'])
    v['tw'] = ancho(); v['h'] = v['size'] * 1.05 * len(v['lineas']) + (v['size_en'] * 1.15 if v['en'] else 0)


def etiquetas(im, t, f):
    """Etiquetas con flecha. Si dos o más salen a la vez y sus piezas están cerca (5-dic-2026: las tres llaves se enciman),
    van en una columna del mismo lado, cada una a la altura de su pieza y separadas entre sí: las flechas no se cruzan."""
    W, H = im.size
    vis = []
    for e in ETIQ:
        a, b = e['desde'], e['hasta']
        if not (a - 0.05 <= t <= b): continue
        pos = e['pos'].get(str(f))
        if not pos: continue
        k = ease((t - a) / 0.10); pop = 0.35 + 0.65 * golpe(t - a); k2 = min(1.0, golpe((t - a - 0.08) * 0.8)); fade = 1 - ease((t - (b - 0.2)) / 0.2); al = int(255 * k * fade)
        if al < 3: continue
        # letra chica (6.4 % del ancho, 5.2 % si es largo) y, debajo, el inglés: que no tape la pieza
        txt = e['texto']; size = max(8, int(W * (0.064 if len(txt) <= 10 else 0.052) * pop))
        en = INGLES.get(txt, ''); size_en = max(8, int(size * 0.62))   # el inglés más grande y grueso (review de vidIQ)
        if 'lado' not in e:   # se escoge una vez, con toda la vida del letrero: si no, brinca de lado cuando la cámara gira
            xs = [p[0] for p in e['pos'].values() if p]; e['lado'] = -1 if sum(xs) / len(xs) > 0.5 else 1
        f_, f_en = font(size), font(size_en)
        tw = max(f_.getlength(txt), f_en.getlength(en) if en else 0)
        vis.append(dict(e=e, txt=txt, en=en, size=size, size_en=size_en, f_=f_, f_en=f_en, tw=tw, al=al, k2=k2, pop=pop,
                        ax=pos[0] * W, ay=(1 - pos[1]) * H, h=size * 1.05 + (size_en * 1.15 if en else 0)))
    if not vis: return im
    x_lo, x_hi, y_lo, y_hi = W * SEGURA[0], W * SEGURA[2], H * (SEGURA[1] + 0.05), H * (SEGURA[3] - 0.06)
    grupo = len(vis) >= 2 and max(math.hypot(p['ax'] - q['ax'], p['ay'] - q['ay']) for p in vis for q in vis) < H * 0.35
    if grupo:                           # columna al lado con más espacio, fuera de las piezas: la orilla de las letras no pasa de la flecha
        a_lo, a_hi = min(v['ax'] for v in vis), max(v['ax'] for v in vis)
        side = -1 if a_lo - x_lo >= x_hi - a_hi else 1
        espacio = (a_lo - W * 0.035 - x_lo) if side < 0 else (x_hi - a_hi - W * 0.035)
        for v in vis: _que_quepa(v, espacio, W)   # si no cabe, en dos renglones; si aún no cabe, más chica
        borde = (a_lo - W * 0.035) if side < 0 else (a_hi + W * 0.035)
        vis.sort(key=lambda v: v['ay']); gap = H * 0.015
        cys = [vis[0]['ay']]
        for p, q in zip(vis, vis[1:]): cys.append(max(q['ay'], cys[-1] + (p['h'] + q['h']) / 2 + gap))
        dy = sum(v['ay'] for v in vis) / len(vis) - sum(cys) / len(cys); cys = [c + dy for c in cys]          # la columna centrada en las piezas
        dy = max(0, y_lo + vis[0]['h'] / 2 - cys[0]) - max(0, cys[-1] + vis[-1]['h'] / 2 - y_hi); cys = [c + dy for c in cys]
        for v, cy in zip(vis, cys):
            v['cx'] = max(x_lo + v['tw'] / 2, min(x_hi - v['tw'] / 2, borde + side * v['tw'] / 2))
            v['cy'] = cy - v['h'] / 2 + v['size'] * 0.6
            v['start'] = (v['cx'] - side * (v['tw'] / 2 + W * 0.012), v['cy'] + v['size'] * 0.05 * (len(v['lineas']) - 1) * 10)
    else:
        for v in vis:
            side = v['e']['lado']
            _que_quepa(v, x_hi - x_lo, W)   # un letrero solo tampoco se sale de la zona segura
            v['cx'] = min(max(v['ax'] + side * W * 0.16, v['tw'] / 2 + x_lo), x_hi - v['tw'] / 2)
            v['cy'] = min(max(v['ay'] - H * 0.16, y_lo), y_hi)
            v['start'] = (v['cx'], v['cy'] + v['size'] * 0.55 + v['size'] * 1.05 * (len(v['lineas']) - 1) + (v['size_en'] * 1.15 if v['en'] else 0))
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for v in vis:                       # primero todas las flechas, encima todos los textos: ninguna flecha tapa una letra
        al, start = v['al'], v['start']; sw = max(3, v['size'] // 9)
        end = (start[0] + (v['ax'] - start[0]) * (0.92 * v['k2']), start[1] + (v['ay'] - start[1]) * (0.92 * v['k2']))
        flecha(d, start, end, sw + 6, (*INK, al)); flecha(d, start, end, sw, (255, 255, 255, al))
    for v in vis:
        al, cx, cy, size, size_en = v['al'], v['cx'], v['cy'], v['size'], v['size_en']
        lineas = v.get('lineas') or [v['txt']]
        for n, l in enumerate(lineas):
            d.text((cx - v['f_'].getlength(l) / 2, cy - size * 0.6 + n * size * 1.05), l, font=v['f_'], fill=(255, 255, 255, al), stroke_width=max(2, size // 9), stroke_fill=(*INK, al))
        if v['en']:
            d.text((cx - v['f_en'].getlength(v['en']) / 2, cy + size * 0.5 + (len(lineas) - 1) * size * 1.05), v['en'], font=v['f_en'], fill=(255, 255, 255, al),
                   stroke_width=max(2, size_en // 7), stroke_fill=(*INK, al))
    im.alpha_composite(layer)
    return im


def palabras(im, t, f):
    """La frase clave arriba, palabra por palabra al ritmo de la voz: tinta (o roja si es un problema) con borde blanco,
    cada palabra entra de golpe. Con ancla, una flechita baja a la pieza."""
    W, H = im.size
    for e in PALABRAS:
        a, b = e['desde'], e['hasta']
        if not (a - 0.05 <= t <= b): continue
        fade = 1 - ease((t - (b - 0.15)) / 0.15)
        if fade <= 0.01: continue
        pals = e['texto'].split(); tt = e.get('tiempos') or [a + 0.12 * i for i in range(len(pals))]
        col = ROJO if e.get('tipo') == 'problema' else INK
        layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        x0, x1 = W * SEGURA[0], W * SEGURA[2]; size = int(W * 0.088)
        while size > 10 and d.textlength(e['texto'], font=font(size)) > (x1 - x0): size -= 2
        fnt = font(size); esp = d.textlength(' ', font=fnt); total = d.textlength(e['texto'], font=fnt)
        x = (x0 + x1) / 2 - total / 2; y = H * (SEGURA[1] + 0.025)
        for p, tp in zip(pals, tt):
            w = d.textlength(p, font=fnt)
            if t >= tp - 0.02:
                k = golpe(t - tp + 0.02); al = int(255 * min(1.0, (t - tp + 0.02) / 0.06) * fade)
                fs = font(max(10, int(size * (0.55 + 0.45 * k)))); ws = d.textlength(p, font=fs)
                d.text((x + (w - ws) / 2, y + (size - fs.size) * 0.6), p, font=fs, fill=(*col, al), stroke_width=max(3, size // 8), stroke_fill=(255, 255, 255, al))
            x += w + esp
        en = INGLES.get(e['texto'].upper(), '')
        if en and t >= tt[-1]:
            fe = font(int(size * 0.6)); we = d.textlength(en, font=fe); al = int(255 * fade)
            d.text(((x0 + x1) / 2 - we / 2, y + size * 1.2), en, font=fe, fill=(*col, al), stroke_width=max(2, size // 12), stroke_fill=(255, 255, 255, al))
        pos = (e.get('pos') or {}).get(str(f))
        if pos and t >= tt[-1]:
            ax, ay = pos[0] * W, (1 - pos[1]) * H; start = ((x0 + x1) / 2, y + size * (1.95 if en else 1.35))
            k2 = min(1.0, golpe((t - tt[-1]) * 0.8)); end = (start[0] + (ax - start[0]) * 0.9 * k2, start[1] + (ay - start[1]) * 0.9 * k2)
            sw = max(3, size // 10); al = int(255 * fade)
            flecha(d, start, end, sw + 6, (255, 255, 255, al)); flecha(d, start, end, sw, (*col, al))
        im.alpha_composite(layer)
    return im


def letreros(im, t):
    W, H = im.size
    for a, b, txt in LETREROS:
        if not (a - 0.05 <= t <= b): continue
        k = ease((t - a) / 0.22); alpha = k * (1 - ease((t - (b - 0.2)) / 0.2))
        if alpha <= 0.01: continue
        layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        en = INGLES.get(txt)
        # zona segura (la del hub): 6 % libre a la izquierda, 20 % a la derecha (botones), 25 % abajo (texto de la app); centrado en ella
        x0, x1, y_max = W * SEGURA[0], W * SEGURA[2], H * SEGURA[3]
        size = int(W * (0.105 if len(txt) <= 10 else 0.085) * (0.85 + 0.15 * k))
        while size > 8:   # si no cabe a lo ancho, se achica
            fe = font(int(size * 0.6))
            if max(d.textlength(txt, font=font(size)), d.textlength(en, font=fe) if en else 0) <= x1 - x0: break
            size -= 1
        f = font(size); w = d.textlength(txt, font=f); cx = (x0 + x1) / 2
        y = min(H * 0.66, y_max - size * (1.15 + (0.75 if en else 0)))   # todo el bloque termina arriba de la zona de abajo
        d.text((cx - w / 2, y), txt, font=f, fill=(255, 255, 255, int(255 * alpha)),
               stroke_width=max(2, size // 9), stroke_fill=(*INK, int(255 * alpha)))
        if en:   # el inglés debajo, más chico (regla del canal: letreros en español con el inglés abajo)
            fe = font(int(size * 0.6)); we = d.textlength(en, font=fe)
            d.text((cx - we / 2, y + size * 1.15), en, font=fe, fill=(255, 255, 255, int(255 * alpha)),
                   stroke_width=max(2, size // 12), stroke_fill=(*INK, int(255 * alpha)))
        im.alpha_composite(layer)
    return im


def main():
    first = os.path.join(FRAMES, 'f_0001.png')
    if not os.path.exists(first) or os.path.getsize(first) == 0:
        raise SystemExit(f'No hay cuadros en {FRAMES} (falta f_0001.png). Renderiza primero con animar.py.')
    W, H = Image.open(first).size
    W2, H2 = W - W % 2, H - H % 2
    os.makedirs(os.path.join(HERE, 'render'), exist_ok=True)
    out = os.path.join(HERE, 'render', 'borrador.mp4' if MODO == 'borrador' else VIDEO.get('salida', 'final.mp4'))
    mix = os.path.join(HERE, 'audio', 'mix.wav')
    audio_in = ['-i', mix] if os.path.exists(mix) else ['-f', 'lavfi', '-t', str(DUR), '-i', 'anullsrc=r=48000:cl=stereo']
    if not os.path.exists(mix): print('AVISO: no hay audio/mix.wav, el MP4 sale en silencio')
    crf = '20' if MODO == 'borrador' else '15'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W2}x{H2}', '-r', str(FPS), '-i', '-',
           *audio_in, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', crf, '-pix_fmt', 'yuv420p',
           '-g', '15' if MODO == 'borrador' else '60', '-c:a', 'aac', '-b:a', '192k', '-t', f'{N / FPS:.3f}', '-movflags', '+faststart', out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last, faltan = None, 0
    for i in range(1, N + 1):
        p = os.path.join(FRAMES, f'f_{i:04d}.png')
        if os.path.exists(p) and os.path.getsize(p) > 0:
            last = Image.open(p).convert('RGBA')
        else: faltan += 1
        im = (last or Image.new('RGBA', (W, H), (0, 0, 0, 255))).copy()
        t = (i - 1) / FPS
        im = palabras(letreros(etiquetas(im, t, i), t), t, i).convert('RGB').crop((0, 0, W2, H2))
        ff.stdin.write(im.tobytes())
        if i % 600 == 0: print(f'{i}/{N}', flush=True)
    ff.stdin.close(); ff.wait()
    if faltan: print(f'AVISO: faltaron {faltan} cuadros (se repitió el anterior)')
    print('LISTO', out)


if __name__ == '__main__':
    main()
