# Pone los tiempos que oyó Whisper (assets/vo/words_whisper.json) a las palabras del guion (guion-elevenlabs.txt) → words.json.
# Aguanta que Whisper parta o junte palabras («corta hilos», «al paca»): reparte el tiempo del tramo entre las palabras del guion.
# Deja en revisar/dif_voz.txt lo que Whisper oyó distinto, para oírlo en la vista previa.
#   ../.venv/Scripts/python.exe tools/alinear.py
import json, re, io, os, difflib, unicodedata
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def n(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum())
g = io.open(os.path.join(HERE, 'guion-elevenlabs.txt'), encoding='utf-8').read().split()
w = json.load(io.open(os.path.join(HERE, 'assets', 'vo', 'words_whisper.json'), encoding='utf-8'))
gn, wn = [n(x) for x in g], [n(x[2]) for x in w]
out = [None] * len(g); dif = []
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, gn, wn, autojunk=False).get_opcodes():
    if tag == 'equal':
        for k in range(i2 - i1): out[i1 + k] = [w[j1 + k][0], w[j1 + k][1], g[i1 + k]]
        continue
    if i2 == i1: continue                                   # Whisper oyó algo de más: se ignora
    t0 = w[j1][0] if j2 > j1 else (w[j1 - 1][1] if j1 > 0 else 0.0)
    t1 = w[j2 - 1][1] if j2 > j1 else (w[j1][0] if j1 < len(w) else t0 + 0.3)
    largo = [max(1, len(gn[i])) for i in range(i1, i2)]; tot = sum(largo); acc = 0
    for k, i in enumerate(range(i1, i2)):
        a = t0 + (t1 - t0) * acc / tot; acc += largo[k]; b = t0 + (t1 - t0) * acc / tot
        out[i] = [round(a, 3), round(b, 3), g[i]]
    dif.append((round(t0, 1), ' '.join(g[i1:i2]), '→ oyó:', ' '.join(x[2] for x in w[j1:j2])))
assert all(out), 'quedaron palabras sin tiempo'
for a, b in zip(out, out[1:]): assert b[0] >= a[0] - 1e-6, ('tiempos al revés', a, b)
json.dump(out, io.open(os.path.join(HERE, 'words.json'), 'w', encoding='utf-8'), ensure_ascii=False)
os.makedirs(os.path.join(HERE, 'revisar'), exist_ok=True)
io.open(os.path.join(HERE, 'revisar', 'dif_voz.txt'), 'w', encoding='utf-8').write('\n'.join(' '.join(map(str, d)) for d in dif) + '\n')
print(len(g), 'palabras del guion;', len(w), 'de Whisper;', len(dif), 'diferencias; la voz termina en', out[-1][1])
for i in range(1, len(out)):
    if out[i][0] - out[i - 1][1] > 0.7: print('pausa', round(out[i - 1][1], 2), round(out[i][0], 2), out[i - 1][2], '|', out[i][2])
