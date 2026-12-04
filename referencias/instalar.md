# Instalar

## La skill
Con Git:

```powershell
git clone https://github.com/atomiccastle/estudio-definitivo.git "$HOME/.claude/skills/estudio-definitivo"
```

Sin Git: en GitHub, **Code → Download ZIP**, y la carpeta descomprimida se deja en `.claude/skills/estudio-definitivo` de tu carpeta personal.

Abre una conversación nueva de Claude Code y escribe `/estudio-definitivo`, o pide un video. Para escoger temas, escribir guiones y textos no hace falta nada más.

## Para hacer los videos
Pregunta al usuario antes de instalar.

1. **Programas:** Blender 5.3, Node, ffmpeg y Python 3.12.
2. **Carpeta de videos:** `~/Documents/VideoHub/films/`. Ahí se copian `codigo/biblioteca/` como `_biblioteca/` y `codigo/plantilla-blender/` como `_plantilla-blender/`. Los scripts buscan las cosas en esa ruta.
3. **Python de los videos:** un entorno en `films/.venv` con `faster-whisper` y `pillow`.
4. **Vista previa:** `codigo/vista-previa/` en la carpeta de tu proyecto. Se abre con `node server.js "<carpeta del video>"`.
5. **Efectos de sonido:** `npx skills add Barty-Bart/motion-graphics` y escoge `sound-effects`.
6. **Tu logo:** guárdalo como `films/logo-canal.jpg`, cambia «TU CANAL» en `tools/hacer_marca.py`, `piezas_gasolina.py` y `piezas_taladro.py` de la biblioteca, y corre `hacer_marca.py`. Sin eso, `calcomania_canal()` no encuentra sus imágenes.
7. **Tu música y tu voz** en `assets/` de cada video.
8. **Tus claves** en `films/.env` (`YOUTUBE_API_KEY`, `ELEVENLABS_API_KEY`; los de medir tus videos están en `referencias/investigar-y-medir.md`). Nunca las subas a internet.

La skill `motion-video-director` no viene aquí porque no trae una licencia que permita compartirla. Sin ella, usa `referencias/reglas-de-video.md`.

**Tu tarjeta de video:** `comun_render.py` está puesto para AMD (HIP). Con NVIDIA, cámbialo a OptiX. Mide unos cuadros antes de decir cuánto tarda un video.

`codigo/ejemplo-video/` es el código de un video publicado, para leerlo y aprender. No trae la voz, la música ni la escena guardada.
