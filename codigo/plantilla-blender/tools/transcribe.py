# Saca words.json de la voz con faster-whisper (modelo small), palabra por palabra: [[inicio, fin, "palabra"], …]
#   ../.venv/Scripts/python.exe tools/transcribe.py assets/vo/voz.wav words.json "palabras raras del guion, separadas por comas"
import sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
pista = sys.argv[3] if len(sys.argv) > 3 else None   # ayuda a escribir bien los nombres de las piezas
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(audio, language="es", word_timestamps=True, beam_size=5, initial_prompt=pista)
w = [[round(x.start, 3), round(x.end, 3), x.word.strip()] for s in segs for x in s.words]
json.dump(w, open(out, "w", encoding="utf-8"), ensure_ascii=False)
print(len(w), "palabras;", " ".join(x[2] for x in w))
