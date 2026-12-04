# Voz y sonido

## La voz
- Pregunta al usuario cuál es la voz del canal. Si es clonada, que sea la suya o una con permiso.
- En ElevenLabs: similitud de 75 a 80 % y **una sola toma** (`generations_count: 1`). Si sale mal, se avisa antes de gastar en otra.
- Se limpia con ffmpeg (queda en unos -16 LUFS). Esta cadena se hizo para una voz clonada que sonaba opaca; ajústala a la tuya:

```
highpass=f=80:poles=2,highpass=f=70:poles=2,equalizer=f=280:t=q:w=1.0:g=-3,equalizer=f=4100:t=q:w=2:g=-2,equalizer=f=2700:t=q:w=1.2:g=2,highshelf=f=8000:g=3,afftdn=nr=8:nf=-45:tn=1,deesser=i=0.4:m=0.5:f=0.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=2,volume=4.0dB,alimiter=limit=0.82:attack=2:release=50:level=false
```

- Si lee lento, se acelera a **180 palabras por minuto** sin cambiar el tono (`atempo`, máximo 12 %). Guarda también la natural.
- Duración en segundos = palabras ÷ 180 × 60.
- Los tiempos de cada palabra van en `words.json` (`tools/transcribe.py`) y mandan sobre la animación.

## Efectos y música
- Los efectos van en `cues.json`: `[segundo, "archivo", volumen, "qué es"]`, exactos al cuadro en que pasa cada cosa. La mezcla la hace `make-audio.js`.
- Un efecto **nunca entra de golpe encima de una palabra**: suena a audio cortado. Va después de la palabra y con entrada suave.
- Un golpecito o barrido cuando aparece cada letrero.
- La música empieza con golpe, baja o se calla antes del giro y regresa con fuerza. Nada plano ni silencio al final.
- Guarda la licencia de cada sonido y de la música.
