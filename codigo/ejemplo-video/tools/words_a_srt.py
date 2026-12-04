# Subtítulos .srt (para activar en YouTube/Facebook, NO quemados en el video) a partir de words.json.
#   python tools/words_a_srt.py <words.json> <salida.srt>
# Corta cada subtítulo en una pausa de la voz, al final de una frase, o al pasar de ~42 letras / 3.4 s.
import json, re, sys

MAX_CHARS, MAX_DUR, PAUSA = 42, 3.4, 0.35


def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


# palabras con las que un subtítulo no debe terminar (se pasan al siguiente)
CORTAS = set('no y e o u de del la el los las lo le les un una unos unas tu tus su sus mi que con en a al para por se es si ni ya muy más'.split())


def limpio(w):
    return re.sub(r'[^\wáéíóúñü]', '', w.lower())


def corte(cur):
    """Dónde partir un subtítulo que ya no cabe: después de la última coma, o antes de una palabra corta."""
    for k in range(len(cur) - 1, 0, -1):
        if cur[k - 1][2].endswith((',', ';', ':')):
            return k
    for k in range(len(cur), 0, -1):
        if limpio(cur[k - 1][2]) not in CORTAS:
            return k
    return len(cur)


words = json.load(open(sys.argv[1], encoding='utf-8'))
cues, cur = [], []
for i, (a, b, w) in enumerate(words):
    if cur and a - cur[-1][1] > PAUSA:
        cues.append(cur); cur = []
    if cur:
        texto = ' '.join(x[2] for x in cur + [[a, b, w]])
        if len(texto) > MAX_CHARS or b - cur[0][0] > MAX_DUR:
            k = corte(cur)
            cues.append(cur[:k]); cur = cur[k:]
    cur.append([a, b, w])
    if re.search(r'[.?!…,]$', w) and len(' '.join(x[2] for x in cur)) >= 14 or re.search(r'[.?!…]$', w):
        cues.append(cur); cur = []
if cur:
    cues.append(cur)

out = []
for n, c in enumerate(cues, 1):
    ini, fin = c[0][0], c[-1][1]
    if n < len(cues):
        fin = min(fin + 0.25, cues[n][0][0])          # que no se quite de golpe, sin tapar el siguiente
    out.append(f'{n}\n{ts(ini)} --> {ts(fin)}\n' + ' '.join(x[2] for x in c) + '\n')
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out))
print(len(cues), 'subtítulos ->', sys.argv[2])
