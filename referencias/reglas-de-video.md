# Reglas de video (imagen, movimiento y render)

Salen de las notas de revisión de varios videos. Cumplirlas desde el primer borrador baja mucho las correcciones: un video hecho con este método recibió 2 notas; otro, sin él, rondas de 30.

## Contenido
1. El gancho · 2. Lo que se ve · 3. Cámara y ritmo · 4. Letreros · 5. Luz y color · 6. Marca · 7. Antes del borrador · 8. Render · 9. Corregir con notas

## 1. El gancho (los primeros 3 segundos)
- Desde el cuadro 1 algo se mueve con fuerza y la cámara entra. Nunca una imagen parada.
- Primer golpe visual antes de medio segundo, con un sonido fuerte en ese mismo cuadro.
- La acción más llamativa que el video sí explica. Se puede adelantar de 0.5 a 1 s lo más fuerte y regresar al armado.
- La frase del gancho se ve mientras se dice.
- Se revisan los cuadros de 0, 0.5, 1, 2 y 3 s.

## 2. Lo que se ve
- **Cada frase del guion tiene su acción visible.** Si dice «le marcas», se ve la herramienta que marca. Los ejemplos de casa se ven, no solo se nombran.
- Las piezas son como las reales, calcadas de fotos, en su orden y lugar verdaderos. El aparato **se arma poco a poco**: cada pieza se monta cuando la voz la nombra.
- **Se mueven los objetos, no solo la cámara**.
- Las acciones las hace una mano o una herramienta de verdad. Las piezas no se atraviesan ni flotan.
- Nada queda cortado en el aire: un cable termina en su clavija y en un enchufe.
- Cuando el guion cambia de tema, cambia la escena. No se repiten planos para rellenar.
- Lo que «no pasa» se enseña con un fantasma y una X. Cosas opuestas llevan colores opuestos.
- Al meterse a un mecanismo, medio segundo que ubique dónde está la pieza.
- Todo en 3D. El 2D solo donde el usuario lo pida, y sin transición de 2D a 3D.

## 3. Cámara y ritmo
**Movimiento** (con `codigo/biblioteca/movimiento.py`; reglas completas en «Movimiento» de `codigo/biblioteca/LEEME.md`; ejemplo en `codigo/ejemplo-movimiento/`):
- **La cámara viaja y se detiene** (`recorrido`): llega rápido (0.7 a 1.3 s) a la pieza que nombra la voz, en el segundo de esa palabra (`V.cuando`),
  y se queda quieta 1 a 2.5 s mientras la pieza hace lo suyo. Así lo hacen los canales de este estilo que más crecen (medido en sus videos).
- **Una sola toma por lugar:** sin cortes mientras se siga en el mismo aparato; solo se corta al cambiar de lugar.
- El objetivo es la pieza misma con un encuadre `'detalle' | 'cerca' | 'medio' | 'abierto'`: **la pieza nombrada llena el cuadro**.
- **`revisar_que_se_vea` antes de renderizar:** avisa si la pieza queda fuera del centro, cortada, chica o tapada. Nada de NO SE VE en el borrador; luego un cuadro de cada parada.
- **La pieza nombrada se enciende** en el color de acento del canal mientras la cámara la mira (`resaltar(..., NARANJA)`): una máquina gris sobre gris no se distingue en el teléfono.
- **Nítido de cerca:** `recorrido(..., f=22.0)`. **Abre y cierra:** una parada abierta con el aparato entero al empezar cada parte, y otra vez de cerca.
- **Un sonido en cada viaje:** `sonidos_del_recorrido` pone un «fuush» al salir y un clic suave al llegar (`escribir_cues`, luego `node make-audio.js`).
- **En cada pausa la pieza hace algo** (calca, gira, baja). Si no se mueve nada, se cambia la animación, no la cámara.
- El gancho (primeros 3 s) puede ir con `plano_vivo`, la cámara que no se detiene: ahí manda la acción desde el cuadro 1.
- Sin frases grandes ni subtítulos dibujados sobre el video (se probaron y se veían mal): los subtítulos van en un `.srt` activable. Las etiquetas con flecha de las piezas sí; si salen varias juntas, `componer.py` las pone en columna a un lado, sin taparlas.
- Las piezas pesan: caen (`cae`), chocan en un segundo exacto, rebotan tantito y lo que recibe el golpe se mece (`se_mece`). La cámara da una sacudidita en el choque. Nada entra flotando.
- Antes de un golpe, un instante de impulso; el aparato se arma en cascada, una pieza tras otra, al ritmo de la voz.
- Cada choque con su sonido en ese mismo cuadro; los letreros entran de golpe cuando su pieza ya llegó.
- `configurar_render(MODO, barrido=True)`: el barrido de movimiento también en el borrador.
- Si `revisar_planos` avisa «CAMARA FUERA DEL CUARTO», la cámara atraviesa una pared y el cuadro sale gris.

**Ritmo:**
- Algo cambia cada 2 a 3 segundos. Ningún plano quieto de más de 3 s.
- Se alterna acercamiento y plano abierto; nada de media pantalla vacía.
- Las tomas de cerca van nítidas: abertura de 3 % de la distancia o menos.
- El último segundo lleva movimiento y sonido, y empalma con el primer cuadro.
- La duración no se recorta para «mejorar» el ritmo: se trabaja con cámara, cortes y sonido.

## 4. Letreros
- Nombre en español y, debajo y más chico, el término técnico real en inglés. Nunito Black, blanco con borde de tinta.
- Centrados entre el 17 y el 70 % del alto y lejos del 16 % derecho, donde tapan los botones de Shorts.
- Letra que se lea en el teléfono sin tapar la pieza.
- Una flecha nunca apunta a la cámara: de punta parece bolita. Sin anillos ni círculos alrededor de las cosas.
- **Sin subtítulos dibujados.** Cada video lleva un `.es.srt` para activarlos (`tools/words_a_srt.py`).

## 5. Luz y color
- Luces suaves donde se vean los colores y los detalles. Sin color de cine, sin quemados ni zonas muy oscuras. AgX «Base Contrast».
- Un solo color de acento, y solo para lo importante: la pieza nueva, la luz, la señal. Un ejemplo probado: amarillo `#FFC81A` sobre fondo azul noche `#1C2131`, objetos azul pizarra `#3A4568`, madera de nogal `#8A5E40` y contorno de tinta `#0D111D`. Cada canal usa los suyos.
- Materiales y objetos comunes: primero Poly Haven (`polyhaven.py`, CC0).

## 6. Marca
El logo y el nombre del canal van en un objeto que salga varias veces (`calcomania_canal` o `etiqueta_curva_canal` de `formas.py`; las imágenes se hacen con `tools/hacer_marca.py`), en cosas de acompañamiento y no sobre el aparato que se explica. Sin logos de otras marcas.

## 7. Antes del borrador
1. Fotos reales, ficha de la foto y cada pieza real como su propio objeto (`piezas.py`).
2. Una foto de prueba de todas las piezas juntas.
3. La animación aparte (`animar.py`), con los tiempos de `words.json`.
4. Un cuadro de cada plano (`tools/planos.py`), corregido en 3 o 4 pasadas: encuadres, dedos que tapan, flechas de punta, piezas escondidas.
5. Los cortes contados: uno por cada cambio de lugar, ninguno más, y `revisar_que_se_vea` (de `movimiento.py`) sin ningún «NO SE VE». En los primeros 8 s, un cambio de lugar como máximo.
6. Toda mano que agarra algo se hace con `nueva_mano()` y `agarra()` de `manos.py`, y `revisa_manos()` no da ningún ATRAVIESA en todo el movimiento.
7. Los tiempos sin correr y sin cuadros prestados: si la tabla del guion no coincide con la voz, salen escenas de menos de un segundo que se ven como parpadeos. Primero se arreglan los tiempos; no se renderiza así.
8. Ya renderizado, `tools/buscar_parpadeos.py frames_borrador` sin ningún parpadeo antes de armar el borrador.
9. El último plano acaba en el mismo lugar y encuadre que el primer cuadro (regla J del guion).
La lista completa, con el porqué de cada punto, está en «Antes de cada borrador» de `codigo/biblioteca/LEEME.md`.

Un video completo de ejemplo está en `codigo/ejemplo-video/` (10 segundos con el movimiento nuevo en `codigo/ejemplo-movimiento/`); el machote para empezar, en `codigo/plantilla-blender/`.

## 8. Render
- Blender 5.3 sin ventana: `blender -b --factory-startup --python animar.py -- borrador 1 0`. Escena en metros; las medidas en mm × 0.001.
- **Final: 1440x2560 como mínimo.** Cycles con GPU, 8 muestras adaptativas (0.08), limpiador OIDN, rebotes cortos y datos persistentes. Todo ya está en `comun_render.py`.
- Medido en la Radeon 780M: de 1 a 1.7 s por cuadro en borrador y 6.2 s en final (unas 7 horas para 2:17). En otra tarjeta, mide unos cuadros antes de decir cuánto tarda.
- No se baja la calidad para ir más rápido.

## 9. Corregir con notas
Cuando dice «Corrige el video con las notas que dejé»:
1. Lee `NOTAS.md` completo y abre la imagen de cada nota (`notas/<id>.jpg`).
2. Corrige **todas** las pendientes según su «Para» (Animación, Guion, Texto en pantalla, Imagen, Audio). Sin parches: si hay que rehacer una parte, se rehace.
3. Una nota de Guion cambia la voz y gasta créditos: se pregunta antes.
4. Renderiza **solo los cuadros de las escenas que cambiaron** (`tools/render_planos.py`), con medio segundo de margen, y revisa las uniones. Completo solo si cambió la voz o algo que se ve en todo el video.
5. En `notas/notas.json`, marca cada una con `"status": "hecha"` y su `"respuesta"` en una línea. No se borran notas. Luego corre la vista previa con `--remap-notes` para que `NOTAS.md` se reescriba.
6. Di qué se hizo en cada nota y cuál no se pudo, con el porqué.
