# Une los cuadros de Blender con las etiquetas con flecha (etiquetas.json) y el audio (audio/mix.wav) → MP4.
# La duración, los fps y el nombre del MP4 final salen de video.json.
#   .venv/Scripts/python.exe componer.py borrador   → render/borrador.mp4 (cuadros de frames_borrador/)
#   .venv/Scripts/python.exe componer.py final      → render/<salida de video.json> (cuadros de frames_final/)
# Si falta un cuadro, repite el anterior (sirve para ver un borrador a medias). Sin audio/mix.wav, sale en silencio.
import sys, os, subprocess, json, math
from PIL import Image, ImageDraw, ImageFont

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
LETREROS = VIDEO.get('letreros', [])                 # [[desde, hasta, "TEXTO"], …] grandes, abajo y sin flecha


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


def etiquetas(im, t, f):
    W, H = im.size
    for e in ETIQ:
        a, b = e['desde'], e['hasta']
        if not (a - 0.05 <= t <= b): continue
        pos = e['pos'].get(str(f))
        if not pos: continue
        k = ease((t - a) / 0.25); fade = 1 - ease((t - (b - 0.2)) / 0.2); al = int(255 * k * fade)
        if al < 3: continue
        ax, ay = pos[0] * W, (1 - pos[1]) * H
        txt = e['texto']; size = int(W * (0.075 if len(txt) <= 8 else 0.062))
        f_ = font(size)
        layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        tw = d.textlength(txt, font=f_)
        # el texto va arriba y hacia el lado con más espacio; la flecha baja hasta la pieza
        side = -1 if ax > W * 0.5 else 1
        cx = min(max(ax + side * W * 0.16, tw / 2 + W * 0.05), W - tw / 2 - W * 0.05)
        cy = min(max(ay - H * 0.16, H * 0.1), H * 0.9)
        tx, ty = cx - tw / 2, cy - size * 0.6
        start = (cx, cy + size * 0.55)
        end = (start[0] + (ax - start[0]) * (0.92 * k), start[1] + (ay - start[1]) * (0.92 * k))
        sw = max(3, size // 9)
        flecha(d, start, end, sw + 6, (*INK, al)); flecha(d, start, end, sw, (255, 255, 255, al))
        d.text((tx, ty), txt, font=f_, fill=(255, 255, 255, al), stroke_width=max(2, size // 9), stroke_fill=(*INK, al))
        im.alpha_composite(layer)
    return im


def letreros(im, t):
    W, H = im.size
    for a, b, txt in LETREROS:
        if not (a - 0.05 <= t <= b): continue
        k = ease((t - a) / 0.22); alpha = k * (1 - ease((t - (b - 0.2)) / 0.2))
        if alpha <= 0.01: continue
        size = int(W * (0.105 if len(txt) <= 10 else 0.085) * (0.85 + 0.15 * k))
        layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        f = font(size); w = d.textlength(txt, font=f)
        d.text(((W - w) / 2, H * 0.74), txt, font=f, fill=(255, 255, 255, int(255 * alpha)),
               stroke_width=max(2, size // 9), stroke_fill=(*INK, int(255 * alpha)))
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
        im = letreros(etiquetas(im, t, i), t).convert('RGB').crop((0, 0, W2, H2))
        ff.stdin.write(im.tobytes())
        if i % 600 == 0: print(f'{i}/{N}', flush=True)
    ff.stdin.close(); ff.wait()
    if faltan: print(f'AVISO: faltaron {faltan} cuadros (se repitió el anterior)')
    print('LISTO', out)


if __name__ == '__main__':
    main()
