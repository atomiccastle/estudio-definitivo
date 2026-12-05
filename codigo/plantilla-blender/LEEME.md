# Plantilla de video en Blender

Sacada de `agujero-bocina/`. Trae lo que se repite en todos los videos; en cada video nuevo solo se escribe la escena.

**Desde el 25-nov-2026 lo común vive en la biblioteca del canal** (`films/_biblioteca/`: ver su `LEEME.md` y su `CATALOGO.md` de piezas ya hechas). `animar.py` la pone primero en el camino, así que las copias de `comun_escena.py` y `comun_render.py` que quedan en esta carpeta ya no se usan: mandan las de la biblioteca. Un ejemplo que usa piezas de la biblioteca: `_biblioteca/ejemplo/animar.py`.

## Arrancar un video nuevo

En PowerShell, desde `$HOME\Documents\VideoHub\films`:

```powershell
Copy-Item -Recurse _plantilla-blender mi-video
```

Luego, dentro de `mi-video/`:

1. **`video.json`**: título, nombre del MP4 final (`salida`), `duracion` en segundos, las `escenas` (salen en la vista previa) y la voz, la música y el fondo. En `ingles` va el nombre en inglés de cada letrero.
2. **`animar.py`**: es **el único archivo de Python que se edita**. Ahí van las piezas, cuándo entra cada una (tiempos de `words.json`), los planos de cámara (`SHOTS`) y las etiquetas con flecha (`ETIQ`). Trae de ejemplo un cubo que cae en la mesa con peso. El movimiento sigue las reglas de «Movimiento» en `_biblioteca/LEEME.md`.
3. **`cues.json`**: los efectos de sonido, `[segundo, "archivo", volumen, "qué es"]`.
4. La voz de Montero va en `assets/vo/voz.wav` (o lo que diga `voz` en `video.json`), y su texto en `words.json`:
   `..\.venv\Scripts\python.exe tools\transcribe.py assets\vo\voz.wav words.json "nombres de las piezas"`

No se editan (son iguales en todos los videos): `comun_escena.py`, `comun_render.py`, `componer.py`, `make-audio.js`, `film.js`, `index.html`. Si se mejoran, se mejoran aquí en la plantilla.

## Qué trae cada archivo común

- **`comun_escena.py`**: escena en metros (`MM = 0.001`), `fr(t)`, materiales (`mat`, `nodes_mat`, `mat_madera`, `mat_vidrio`), piezas (`lathe`, `box`, `cylinder`, `cut` + `aplicar_cortes`), `mesa_y_cuarto()` (mesa de nogal, paredes de fondo que solo ve la cámara, luz de ventana y de relleno que no salen en cámara), animación (`key`, `entra`, `osc`, `visible_ranges`, `grupo`), planos `planos(SHOTS)` (una cámara por tramo, con marcadores) y `exportar_etiquetas` → `etiquetas.json`.
- **`comun_render.py`**: Cycles en la GPU (HIP), 8 muestras adaptativas (umbral 0.08), OIDN, rebotes cortos (máx. 3; difusos y brillos 1; `vidrio=True` los sube para vidrio o agua), datos persistentes, AgX, 1440x2560 en final y 37 % en borrador, PNG sin sobrescribir (se puede repartir y reanudar).

## Comandos

Desde la carpeta del video. Blender:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python animar.py -- borrador 1 0
```

- `-- borrador` solo guarda `animacion.blend` (para abrirlo y revisar la línea de tiempo).
- `-- borrador 1 0` renderiza todo el borrador en `frames_borrador/` (`0` = hasta el final; `-- borrador 31 60` solo esos cuadros).
- `-- final 1 0` es el render final (1440x2560, unos 6 s por cuadro: avisar cuánto tarda antes).

Audio y MP4:

```powershell
node make-audio.js
```

```powershell
..\.venv\Scripts\python.exe componer.py borrador
```

`componer.py final` arma `render/<salida>` con `frames_final/`.

Vista previa (reproduce `render/borrador.mp4` con el audio y las escenas de `video.json`):

```powershell
node "$HOME/.claude/skills/estudio-definitivo/codigo/vista-previa/server.js" "$HOME/Documents/VideoHub/films/mi-video"
```

Queda en http://127.0.0.1:8780 (con `--port 8781` si está ocupado).
