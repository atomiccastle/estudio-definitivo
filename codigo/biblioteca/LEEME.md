# Biblioteca de piezas del canal

Empezada el 25-nov-2026. Aquí viven las piezas 3D y las ayudas que ya se hicieron en los videos de Blender,
para traerlas en un video nuevo en vez de volver a escribirlas.

- **Qué hay:** `CATALOGO.md` (lista con foto, medidas y cómo se arma cada pieza) y las hojas `catalogo/hoja_0.jpg`, `catalogo/hoja_1.jpg`.
- **Antes de modelar una pieza para un video, se busca aquí.** Si está, se trae. Si se parece, se trae y se ajusta. Solo si no está, se modela.

## Cómo se usa en un video

El machote que funciona está en `ejemplo/animar.py`. Lo esencial:

```python
import bpy, math, os, sys
sys.path.insert(0, __import__('os').path.expanduser('~/Documents/VideoHub/films/_biblioteca'))
from comun_escena import *
from comun_render import argumentos, configurar_render, guardar_y_renderizar

MODO, F0, F1 = argumentos()
sc = nueva_escena()                 # PRIMERO la escena
SET = mesa_y_cuarto()
from ayudas import *                # DESPUÉS las piezas: al importarse crean sus materiales,
from formas import *                # y nueva_escena() borra todo lo que hubiera antes
from animacion import *
from movimiento import *
import piezas_gasolina as PG, piezas_taladro as PT, ejemplos_gasolina as EG, ejemplos_taladro as ET

COL = coleccion('piezas')
car = PG.carro('carro', COL); car['raiz'].location = (-0.3, 0, 0)
```

- El video nuevo **no lleva copias** de `comun_escena.py`, `comun_render.py` ni `ayudas.py`: usa las de aquí.
  Sus piezas propias van en su `piezas.py`, como siempre.
- La carpeta del video (`HERE`: donde están `video.json`, `words.json` y donde se guardan `animacion.blend` y los cuadros)
  es la del `animar.py` que se le pasa a Blender. No hay que configurar nada.
- Las piezas de dos familias pueden traer materiales con el mismo nombre (`M_acero`…): por eso se traen
  con `import … as PG`, no con `from … import *`.
- Medidas en mm (× `MM`), escena en metros, Z hacia arriba, la mesa en z = 0.

## Qué archivo es qué

| Archivo | Qué trae |
|---|---|
| `comun_escena.py` | Escena, materiales de foto, torno, cajas, cortes con booleanos, la mesa con su luz, claves, planos de cámara, etiquetas |
| `comun_render.py` | Ajustes de Cycles del canal (borrador y final de 1440x2560) |
| `ayudas.py` | Tubos, piezas de revolución, resortes, texto 3D, flechas, dedo, chispas, corriente que se ve correr, mover / girar / esconder |
| `formas.py` | Materiales transparentes y de gas, piezas recortadas de un contorno, prismas, `flujo()` (bolitas que recorren un camino), números, palomita, tache |
| `animacion.py` | `Voz` (tiempos sacados de `words.json`), cámaras por ancho (`plano`), `resaltar`, `flecha`, `esconder`, `Giro`, `Claves` |
| `movimiento.py` | Piezas con peso (`cae`, `caida`, `se_mece`, `resorte`, `amortigua`) cámaras que viajan y se detienen en la pieza (`recorrido`) y `revisar_que_se_vea`. Ver «Movimiento» |
| `piezas_gasolina.py`, `ejemplos_gasolina.py` | Motor en corte, bujía, inyector, tanque con su bomba, catalizador, carro, botella; balanza, atomizador, jeringa, pedales, báscula |
| `piezas_taladro.py`, `ejemplos_taladro.py` | Pila, imán, bobina, conmutador, armadura, escobillas, estator, mandril, taladro; muñecos, columpio, carrito, embudo, lápiz, contacto, clavija, aspiradora |
| `registro.py` | La lista de todo (de aquí sale el catálogo) |
| `calcar.py` | Calcar una foto de referencia: `camara_ref` (la cámara como la de la foto), `luz_pareja` y `foto_ref` (render del mismo tamaño que la foto). El método: `CALCAR_REFERENCIA.md` |
| `tools/comparar_ref.py` | La hoja foto contra modelo: lado a lado, encimadas, las orillas de la foto en naranja y los colores de cada una (con `.venv`, fuera de Blender) |
| `tools/render_planos.py` | Renderiza un video plano por plano, cargando solo lo que sale en cada uno. Lo usan los botones «Crear borrador» y «Empezar render» del Video Hub. Antes, `animar.py -- borrador` (o `final`) guarda la escena |
| `mano_piel.py`, `manos.py` | Manos que agarran sin atravesar nada (7-dic-2026, «El candado de maleta»): `nueva_mano()` hecha al grueso de lo que sostiene, `agarra()` la acomoda en la postura que no atraviesa (malla contra malla) y `revisa_manos()` vuelve a medir ya animado. Toda mano que agarre algo va así, no a ojo. Ejemplo: `candado-de-maleta/animar.py` |
| `tools/buscar_parpadeos.py` | Antes de armar cada borrador: busca cuadros sueltos (parpadeos) y cuenta los cortes en `frames_borrador` (con `.venv`). Si sale un parpadeo, no se arma el borrador |
| `polyhaven.py` | Fondos de luz (HDRI), texturas y modelos escaneados de Poly Haven, bajados una vez a `polyhaven/` (ver abajo) |

## Antes de cada borrador (7-dic-2026)

El borrador del candado salió con 14 notas por saltarse esto. Antes de renderizar:
1. **Cortes:** una sola toma por lugar (ver «Movimiento»). Se cuentan: uno por cada cambio de lugar, ninguno más.
2. **`revisar_que_se_vea`** sin ningún «NO SE VE».
3. **Manos:** `revisa_manos()` de `manos.py` sin ningún ATRAVIESA.
4. **Tiempos:** ninguna escena con el tiempo corrido y **nunca un cuadro prestado** (un cuadro de una escena metido en otra para la hoja de cuadros sale como parpadeo). Si `escenas.json` trae escenas de menos de 0.8 s, primero se corrige la tabla del guion y se vuelve a «Armar escenas».
5. Después de renderizar: `tools/buscar_parpadeos.py frames_borrador` sin ningún parpadeo, y luego `componer.py borrador`.

## Movimiento (todos los videos nuevos, desde el 4-dic-2026)

El usuario lo pidió («que se vean con más motion») y aprobó la prueba de `ejemplo-movimiento/`.
Antes, la cámara arrancaba y terminaba parada en cada plano: iba casi quieta en 2 de cada 3 segundos.

1. **Cámara como Stupy Doo (desde el 5-dic-2026): `recorrido`, no `plano_vivo`.** Medido en sus videos:
   la cámara **viaja rápido (0.7 a 1.3 s) a la pieza que nombra la voz y se queda quieta 1 a 2.5 s** mientras la pieza hace lo suyo.
   - **Una sola toma por lugar:** sin cortes mientras se siga en el mismo aparato; solo se corta al cambiar de lugar (la puerta → la máquina).
   - Cada parada va **en el segundo de la palabra** (`V.cuando('esa es la guia')`), nunca repartida a partes iguales en la escena.
   - El objetivo es **la pieza misma** (`maq['guia']`, una lista de piezas) con un encuadre `'detalle' | 'cerca' | 'medio' | 'abierto'`:
     la pieza nombrada **llena el cuadro**. Abre y cierra: de cerca a la pieza, se aleja para ver el aparato, vuelve a acercarse.
   - **`revisar_que_se_vea(...)` antes de renderizar:** dice si la pieza queda fuera del centro, cortada, chica (menos de 30 % del cuadro) o tapada.
     Todo lo que diga NO SE VE se corrige antes del borrador. Luego un cuadro de cada parada (`render_planos.py ... rangos=`).
   - El gancho (primeros 3 s) puede seguir con `plano_vivo`: ahí manda la regla de acción desde el cuadro 1.
   - **La pieza nombrada se enciende en naranja del logo** mientras la cámara la mira: `resaltar([pieza], t, t_siguiente, 0.6, NARANJA)`.
     La máquina casi siempre es gris sobre gris; sin esto la pieza se pierde en el teléfono.
   - **Nítido:** `recorrido(..., f=22.0)` en las tomas de cerca. Con f 11 todo lo de alrededor sale borroso y se ve sucio.
   - **Abre y cierra:** al empezar cada parte (y antes de algo que pasa en otro punto del aparato) una parada `'abierto'` o de 0.3–0.4 m
     con la máquina entera, y luego otra vez de cerca. Así siempre se sabe dónde está la pieza.
   - **Un sonido en cada viaje:** `escribir_cues(efectos_fijos, sonidos_del_recorrido(VIAJE))` pone un «fuush» al salir y un clic suave al llegar; luego `node make-audio.js`.
   - **En cada pausa la pieza hace algo** (calca, gira, baja, saca virutas). Si en una pausa no se mueve nada, se alarga o se mueve la animación, no la cámara.
2. **Sin palabras clave ni subtítulos dibujados.** El 5-dic-2026 se probaron frases grandes arriba como Stupy Doo y el usuario dijo
   «quítame los subtítulos, horrible». No se usa `exportar_palabras`. Las etiquetas con flecha de las piezas sí se quedan; los subtítulos van en el `.es.srt`.
3. **Las piezas pesan:** llegan con `cae` (o `caida` / `resorte`), chocan en un segundo exacto y rebotan tantito. Nada entra flotando ni frena solo.
   Lo que recibe el golpe se mece (`se_mece`) y la cámara da una sacudidita (`golpes=[(t, 0.02 a 0.035)]`).
4. **Antes de un golpe, un instante de impulso** (la pieza se hace tantito para atrás) y, entre golpe y golpe, un respiro: rápido, lento, rápido.
5. **El aparato se arma en cascada:** una pieza tras otra, con 0.3 a 1 s entre choques, al ritmo de la voz. No todas juntas.
6. **Cada choque tiene su sonido en ese mismo cuadro** (`cues.json`) y los letreros entran de golpe cuando su pieza ya está en su lugar (`componer.py` de la plantilla).
7. `configurar_render(MODO, barrido=True)`: el barrido de movimiento también sale en el borrador.
8. Se sigue leyendo todo: si la pieza que se explica no se ve nítida al menos un segundo, se baja la velocidad ahí.

Ejemplo corto: `ejemplo/animar.py`. Piezas con peso: `../ejemplo-movimiento/animar.py`. Cámara que viaja: `../plantilla-blender/animar.py` (busca `VIAJE`).
Las luces puntuales que queden dentro de un vidrio llevan `visible_camera = visible_transmission = visible_glossy = False`, o se ve la bolita.

## Poly Haven: materiales y objetos de foto real (desde el 29-nov-2026)

Todo es CC0: se puede usar en videos con ganancias, sin dar crédito. Lo único que no se usa son las fotos de ejemplo
y el logo de su página. Se escoge en polyhaven.com (o con `buscar`) y se usa por su id:

```python
import polyhaven as PH                                   # después de nueva_escena() y mesa_y_cuarto()
PH.cielo_hdri('brown_photostudio_02', fuerza=0.8, solo_luz=True)   # reflejos y luz de un estudio real; la cámara sigue viendo el cuarto
SET['mesa'].data.materials.clear(); SET['mesa'].data.materials.append(PH.material_pbr('cherry_veneer', escala=1.5))
m = PH.material_pbr('metal_plate_02', escala=4.0, color=(0.9, 0.9, 1.0))   # color tiñe la textura
objs = PH.traer_modelo('flathead_screwdriver', COL)       # objs[0] es el vacío que se mueve
```

- Desde la terminal: `../.venv/Scripts/python.exe polyhaven.py buscar textures wood` · `… bajar hdris brown_photostudio_02 2k`.
- `material_pbr` se proyecta en caja con las coordenadas del objeto: sirve en piezas hechas con código, sin UV.
  `escala` = repeticiones por metro.
- Cada textura trae su color real: «american_walnut_veneer» es gris clarito, «cherry_veneer» crema. Mírala antes en la página.
- Los modelos vienen como en su foto (el desarmador, parado): se acuestan girando `objs[0]`. Ya vienen en metros.
- Con el HDRI encima de las luces de `mesa_y_cuarto()` la escena se aclara: bajar `fuerza` (0.5 a 0.8) o la ventana.
- Prueba con y sin: `blender -b --factory-startup --python tools/prueba_polyhaven.py -- antes|con <foto.png>` (usa el procesador).

## Cómo se agrega una pieza

1. La pieza se hace en el video que la necesita, con el método de siempre (AnyMachine: piezas reales, una por una).
2. Cuando el video queda aprobado, su función se pasa a un módulo de aquí (`piezas_<tema>.py`) tal como quedó.
   Tiene que recibir `(name, col, …)`, no depender de nada del video (tiempos, posiciones) y decir en su
   primera línea qué es, dónde queda su origen y qué devuelve.
3. Se apunta en `registro.py` y se rehace el catálogo:

```
"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python tools/catalogo.py -- <clave>
../.venv/Scripts/python.exe tools/hoja_catalogo.py
```

   (`-- probar` solo arma y mide, sin fotos; `-- cpu` saca las fotos con el procesador si la tarjeta está en un render.)
4. Se mira la foto nueva. Si la pieza no arma, `CATALOGO.md` lo dice en su renglón.

## Lo que no cambia

- Los videos ya hechos (taladro, gasolina, lata, garra, bocina) conservan sus propias copias y no se tocan.
- Lo que cambie aquí cambia para todos los videos nuevos: una pieza ya usada no se modifica de forma que se vea distinta;
  si hace falta otra versión, se le agrega una opción o se hace una función nueva.
- Colores: el amarillo del canal para resaltar; el rojo no se usa como acento (las caras de corte van en azul pizarra).

## Trampas de Blender 5.3 (aprendidas en «serie-luces», 29-nov-2026)

- Las llaves de forma nuevas (`shape_key_add`) nacen con `value = 1.0`: ponerlas en 0 a mano antes de animarlas.
- Una luz puntual metida dentro de una pieza opaca (un foco que brilla) no alumbra nada: a la pieza, `visible_shadow = False`.
- Pelo de partículas: `hair_length` es 4 × `normal_factor`; no tocar `normal_factor` o salen pelos de metros.
- `animacion.orbita()` para planos que dan la vuelta (en vez de `plano()` con dos claves en línea recta).

## Miniaturas mientras corre el render final (Video Hub, 29-nov-2026)

- Las hace el trabajo `hacer_miniaturas` del despertador (Claude sin ventana), en la fila ligera, mientras la tarjeta de video renderiza.
- Nunca se abre para guardar `animacion_final.blend`: se copia a `revisar/mini/escena_mini.blend` y se trabaja sobre la copia.
- En el script: `configurar_render('final')`, luego `usar_cpu()` (Cycles en el procesador, la mitad de los hilos) y `render_cuadros([cuadros], carpeta)` hacia `revisar/mini/`.
- La A «por dentro» puede llevar su propia cámara o corte en esa copia (`miniatura_escena.py` en la carpeta del video). La B y la C, cuadros del video.
- Salida: `miniaturas/miniatura <A|B|C> - <nombre>.jpg` y `... (ingles).jpg`, con el machote de `camion-basura/miniaturas.py`.
