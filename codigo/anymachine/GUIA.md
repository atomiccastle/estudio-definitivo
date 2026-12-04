---
name: anymachine
description: Build 3D objects and machines in Blender with Python, part by part, from references, using the AnyMachine method (github.com/apekshik/anymachine). Use it for any object a video needs (a device, a tool, a machine, a part that opens or moves), especially when it has many parts or has to be built up on screen. Works together with motion-video-director, which still handles the plan, voice and mix.
---

# AnyMachine: objetos 3D pieza por pieza

El repositorio completo está copiado en `$HOME/Documents/VideoHub/films/tools/anymachine/` (licencia MIT, commit 81ec090 del 23-nov-2026). Antes de construir un objeto, lee el método:

- Objeto que no se mueve (aunque tenga muchas piezas): `PIPELINE.md`, parte 2, y `hardsurface/NOTES.md`.
- Máquina con piezas que se mueven (bisagras, palancas, patas): `PIPELINE.md`, parte 1, y `stilt/NOTES.md`. Para objetos de casa con bisagras o deslizadores, mira `laptop/NOTES.md`.

Esta skill **no reemplaza** a `motion-video-director`: cárgala junto con ella. Las reglas del proyecto (CLAUDE.md y la memoria) mandan sobre lo que diga el repositorio.

## Cómo se adapta a los videos del canal

El repositorio hace piezas para videojuegos: pocos triángulos y el detalle horneado en texturas. Nuestros videos se renderizan de cerca en Cycles, así que:

- **Detalle real, no horneado.** Tornillos, remaches, soldaduras y biseles se modelan como geometría de verdad. No hace falta la malla baja, el horneado (`bake`) ni el GLB, salvo que se pida.
- **Metros**, origen al centro de la base, Z hacia arriba, como en las escenas del canal. Las medidas se escriben en mm × 0.001.
- **Cada pieza real es su propio objeto**, con su nombre en español. Así se puede armar el aparato poco a poco en pantalla, abrirlo o partirlo, y ponerle flecha y letrero a cada pieza.
- **Se ve como el de verdad.** Medidas y piezas, de fuentes verificadas y en su orden real. Colores con `estilo/Paleta del canal.md` solo donde el objeto real lo permita (el logo y la etiqueta del canal).
- **Blender 5.3:** `"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -t 4 --python <script> -- <args>`. Mientras haya un render en la GPU, solo arma geometría y saca cuadros de prueba con el procesador; nunca dos renders a la vez.
- **Los `.blend` del repositorio** se abren siempre con `--factory-startup` o `--disable-autoexec`, para que no corran scripts guardados dentro.

## Referencias sin pagar (esto manda sobre lo que dice el repositorio)

El repositorio genera hojas de referencia con un servicio de paga (fal, `FAL_KEY`). **Aquí no se paga por imágenes**: no uses fal, ni la generación de imágenes de ElevenLabs o vidIQ, salvo que el usuario lo pida para un caso concreto. Las referencias salen, en este orden, de:

1. **Fotos y planos reales, buscados en internet** con el navegador (Playwright o el navegador de la app): la página del fabricante, tiendas, catálogos de repuestos, desarmados (iFixit), videos de «cómo funciona» y patentes (Google Patents trae dibujos técnicos con las piezas numeradas). Así salen fieles al objeto real, que es lo que pide el canal.
   - Se guardan en `films/<video>/ref/<objeto>/`, con la página de donde salió cada una. Se usan **solo como referencia** para modelar; nunca aparecen en el video.
   - Junta al menos: el objeto completo desde varios lados, un acercamiento de cada mecanismo y las medidas (ficha técnica o patente).
2. **Renders hechos por nosotros**: un primer modelo simple en Blender, renderizado desde los mismos ángulos que las fotos, para comparar las proporciones.

El usuario escogió solo estas dos fuentes (23-nov-2026). No uses fotos de bancos libres (Pexels, Pixabay, Unsplash) ni generación de imágenes en la computadora (ComfyUI), salvo que él lo pida.

Si una pieza no se entiende con ninguna referencia, busca otra antes de inventarla.

## Pasos

1. **Referencias** (sección anterior). Revisa cada una antes de usarla. Con las fotos, escribe su **ficha** (`ref/<objeto>/FICHA.md`): piezas grandes, proporciones, cámara de la foto, colores sacados de la foto, materiales y lo que no puede faltar. El machote y todo el método de calcar están en `_biblioteca/CALCAR_REFERENCIA.md` (desde el 2-dic-2026).
2. **Lista de piezas** en el encabezado del script, antes de modelar:
   - qué es cada pieza, sus medidas y de qué material es;
   - cuál se mueve y sobre qué eje;
   - en qué se aparta de la referencia, y por qué.
3. **Un script por objeto:** `films/<video>/objetos/<objeto>.py`, que guarda `<objeto>.blend`. La escena del video lo trae con `bpy.data.libraries.load(..., link=False)`. También se puede importar la función que lo construye, si el objeto tiene que animarse por dentro.
4. **Kit de piezas** (`hardsurface/dugout_blender/props_hand/_common/hs.py`, clase `Build`). Úsalo o copia sus ideas:
   - formas: `box` (con `skip` para no hacer caras ocultas), `cyl`, `lathe` (perfil girado), `torus`, `ring_plate` (aro o brida), `strip`, `prism`;
   - detalle: `bolt`, `rivet`, `weld`, `decal`;
   - `finish` y `stats`, que dan los triángulos y el error contra el tamaño pedido;
   - `wear`, un shader de desgaste con bordes pelados, mugre y óxido. Para el canal, desgaste leve.
   - Tubos, bridas y volantes están en `kit/pipework/_pw.py`; paneles y rejillas, en `kit/equipment/_eq.py`.
   - Ejemplo completo: `kit/equipment/xmas_tree/build.py`. Se probó en Blender 5.3 con `-- --nobake --noreview` y armó 5,894 triángulos.
   - No edites los archivos del repositorio: copia lo que necesites a la carpeta del video.
5. **Calcar y comparar** (`_biblioteca/CALCAR_REFERENCIA.md`):
   - primero la cámara como la de la foto (`calcar.camara_ref`), con luz pareja (`calcar.luz_pareja`) y la foto del modelo del mismo tamaño que la referencia (`calcar.foto_ref`, con `cpu=True` si hay un render en la tarjeta);
   - la forma en tres niveles: silueta, profundidad (ranuras, escalones, biseles) y detalle;
   - después de cada nivel, la hoja `tools/comparar_ref.py <foto> <render> revisar/<objeto>_vs_ref.jpg` (foto, modelo, encimadas y las orillas de la foto en naranja sobre el modelo, con sus colores);
   - hasta 5 diferencias por pasada, de la más importante a la menos (cámara, silueta, plano, materiales, luz, lo que no puede faltar, detalle), y la calificación de cada categoría en `revisar/<objeto>_vs_ref.md`.
6. **Segunda pasada, siempre** (tres como máximo). La primera sale más simple que la referencia: faltan piezas y todo queda demasiado parejo. Agrega lo que falte. Si después de la tercera algo sigue lejos, enséñale la hoja al usuario.
7. **Si se mueve:**
   - cada articulación es un mecanismo de verdad: perno, bisagra, riel;
   - las piezas no se atraviesan nunca. Revísalo recorriendo todo el movimiento (en `stilt/render_stilt.py` está la revisión `check`);
   - las vibraciones van con `osc()` a 4.5 Hz como máximo.
8. **Mostrarlo:** cuadros de prueba con `tools/pruebas.py` y el borrador en la vista previa, como en cualquier video del canal.

## Lo que el repositorio admite que le falta

Sus modelos salen más simples y planos que las referencias: menos tubos, piezas más cuadradas, remaches escasos y un desgaste demasiado parejo. Las medidas salen de las fuentes reales, no de las imágenes.
