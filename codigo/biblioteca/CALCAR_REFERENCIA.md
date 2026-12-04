# Calcar una foto de referencia

Desde el 2-dic-2026. Cómo se hace que una pieza o un aparato se vea **como el de la foto**: silueta, proporciones,
piezas, materiales y colores. Va dentro del método de siempre (skill `anymachine`, `LEEME.md` de esta biblioteca y
el método del taladro); esto detalla su paso de «comparar con la foto».

Adaptado del método «reference image match» de [blender-skills](https://github.com/arjun988/blender-skills) (licencia MIT),
que está hecho para videojuegos y con Blender abierto. Aquí se trabaja sin ventana, con scripts, en metros y con Cycles.

No se busca que quede idéntico a la foto píxel por píxel: se busca que se **acerque pasada por pasada** hasta que
nadie note la diferencia en el video.

## Las reglas

1. **La ficha va antes de modelar.** Sin ficha no se escribe geometría (abajo está el machote).
2. **Primero la cámara.** Con la cámara mal, todo lo demás parece mal y se corrige lo que no es.
3. **De lo grande a lo chico, en tres niveles:** silueta, profundidad y detalle. Nunca tornillos antes de la silueta.
4. **Se compara después de cada nivel**, con la hoja de `tools/comparar_ref.py`, no a ojo de memoria.
5. **Si la pieza ya existe** (en la biblioteca o en el video), se mejora; no se rehace desde cero.
6. **Las medidas salen de las fuentes** (ficha técnica, patente, tienda), no de la foto. La foto da proporciones, forma y color.
7. **Una luz que se prende lleva su propio material.** Nunca se anima la emisión de un material compartido por varias piezas:
   se prenden todas a la vez o la carcasa sale blanca.
8. **Sin marcas comerciales.** El logo del fabricante no se copia; la calcomanía del canal va en algún objeto (`calcomania_canal`).

## Paso 0: la ficha de la foto

Se guarda en `films/<video>/ref/<objeto>/FICHA.md`, junto a las fotos (cada una con la página de donde salió). Corta:

```markdown
## Ficha: <objeto>

**Fotos:** frente.jpg (tienda X), corte.png (patente US…), …
**Medidas reales:** largo × ancho × alto en mm, y de dónde salen.

1. **Las piezas grandes** (de 3 a 5): …
2. **Proporciones:** por ejemplo, la tapa es un tercio del alto; el mango, 1.5 veces el cuerpo.
3. **La cámara de la foto:** de frente, de lado o tres cuartos; desde arriba o abajo; lente normal (50 a 85 mm) o de
   celular de cerca (24 a 28 mm); cuánto del cuadro ocupa el objeto.
4. **La luz de la foto:** de dónde viene, si las sombras son suaves o duras. (Solo para entender la foto: la luz del video
   sigue siendo la del canal.)
5. **Colores** (de `comparar_ref.py`, no inventados): claro, oscuro, metal, plástico, vidrio, el de acento.
6. **Materiales:** metal, plástico, hule, vidrio; mate, satinado o brillante; desgaste (ninguno, leve).
7. **Lo que no puede faltar** (3 o más): la pieza del título, las que nombra la voz, lo que hace reconocible al objeto.
8. **En qué se aparta a propósito, y por qué:** sin el logo del fabricante, la calcomanía del canal, una pieza abierta para que se vea.
```

Los colores salen de la foto con la misma herramienta (se le pasa la foto dos veces):

```
../.venv/Scripts/python.exe tools/comparar_ref.py ref/cafetera/frente.jpg ref/cafetera/frente.jpg revisar/colores.jpg --recorte 120,40,880,960
```

## Paso 1: la cámara

En el script del objeto (`films/<video>/objetos/<objeto>.py`), después de armarlo:

```python
import sys; sys.path.insert(0, __import__('os').path.expanduser('~/Documents/VideoHub/films/_biblioteca'))
import calcar as CA
CA.camara_ref(raiz, dist_mm=420, azimut=35, elevacion=20, lente_mm=50)   # 0° = de frente (desde -Y), 90° = desde la derecha
CA.luz_pareja()                                                          # luz gris y suave, solo para comparar
CA.foto_ref('ref/cafetera/frente.jpg', 'revisar/cafetera_n1.png', cpu=True)   # mismo tamaño que la foto
```

- Se ajusta en este orden: el ángulo (azimut y elevación), el tamaño en el cuadro (`dist_mm`) y al último el lente.
- `cpu=True` mientras haya un render en la tarjeta de video. Nunca dos renders en la GPU. EEVEE no: deja bloques negros.
- Lista: el objeto mira hacia el mismo lado, desde el mismo ángulo, y ocupa lo mismo del cuadro que en la foto.

## Paso 2: la forma, en tres niveles

**Nivel 1, la silueta.** Solo las piezas grandes, con sus medidas y proporciones. Cada pieza real ya es su propio objeto
con su nombre en español (para armarla en pantalla después). Hoja de comparación: ¿la silueta cae sobre las orillas naranjas?

**Nivel 2, la profundidad.** Lo que hace que no parezca de juguete: ranuras, escalones, tapas hundidas, uniones entre
piezas, biseles en las esquinas, cilindros y piezas giradas (`lathe`) donde la foto no tiene cajas. Sin este nivel el
modelo se ve plano aunque tenga cien tornillos.

**Nivel 3, el detalle.** Tornillos, remaches, rejillas, botones, letras, cables que terminan en algo. Todo puesto sobre
su pieza y emparentado con ella; nada flotando en el origen. Detalle de verdad, modelado (no horneado).

## Paso 3: los materiales

- Los colores de la ficha. Primero Poly Haven (`polyhaven.py`); a mano solo si no hay.
- Que haya contraste entre piezas vecinas (claro contra oscuro): un solo gris parejo se ve de plástico barato.
- Metal: metálico 0.9 a 1.0 y rugosidad 0.25 a 0.6 según la foto. Plástico mate: 0.5 a 0.7. Vidrio: `configurar_render(vidrio=True)`.
- Las caras de corte, en azul pizarra (nunca rojo); el amarillo del canal solo para resaltar.

## Paso 4: la luz

Para comparar, `luz_pareja()`: así las diferencias son de forma y de color, no de luz. En la escena del video se
usa la del canal (`mesa_y_cuarto()`, luz suave, sin color de cine).

## Paso 5: la hoja y la lista de diferencias

```
../.venv/Scripts/python.exe tools/comparar_ref.py ref/cafetera/frente.jpg revisar/cafetera_n1.png revisar/cafetera_vs_ref.jpg
```

La hoja trae la foto, el modelo, los dos encimados y las orillas de la foto sobre el modelo, con los colores de cada uno
y si el modelo salió más claro o más oscuro. Con la hoja enfrente:

1. Se escriben **hasta 5 diferencias**, en este orden de importancia:
   cámara → silueta y proporciones → plano o de juguete (falta el nivel 2) → materiales parejos o de otro brillo →
   luz y brillo → falta algo que no puede faltar → cuánto detalle hay.
2. Se corrigen, se vuelve a sacar la foto y la hoja.
3. **Tres pasadas como máximo.** Si después de tres algo sigue lejos, se le enseña al usuario la hoja con lo que falta,
   en vez de seguir dándole vueltas.

## La calificación

Cada categoría queda **Igual**, **Cerca** o **Lejos**:

| Categoría | Qué se mira |
|---|---|
| Cámara | Mismo lado, mismo ángulo, mismo tamaño en el cuadro |
| Silueta | Proporciones y piezas grandes en su lugar; nada de más ni de menos |
| Profundidad | Ranuras, escalones y biseles; no parece caja |
| Materiales y colores | Metal que parece metal, contraste entre piezas, colores de la ficha |
| Lo que no puede faltar | Cada punto de la ficha, en su lugar |
| Detalle | Ni vacío ni amontonado, comparado con la foto |

**Pasa** si ninguna de las tres primeras está Lejos, «lo que no puede faltar» está Igual y al menos 5 de 6 están Igual o Cerca.
Se guarda junto a la hoja: `revisar/<objeto>_vs_ref.md` (pasada, calificación y las diferencias que quedan).

**No pasa nunca**, aunque lo demás esté bien, si:
- se ve el lado equivocado del objeto;
- falta una pieza que nombra la voz o que no puede faltar;
- hay una pieza inventada que no está ni en la foto ni en la fuente;
- algo flota en el aire o una pieza atraviesa a otra;
- se ve el logo de una marca comercial;
- una luz animada comparte material con la carcasa.

## Fallas de siempre

| Se ve | Por qué | Arreglo |
|---|---|---|
| De juguete, cuadrado | Faltó el nivel 2 | Ranuras, escalones, biseles y piezas giradas antes que más tornillos |
| Gris y plano | Un solo material, sin contraste | Pares claro/oscuro; rugosidad distinta entre piezas |
| Detalles regados | Sin padre o en el origen | Emparentar a su pieza y ponerlos sobre su superficie |
| Cuadro negro | La cámara quedó dentro del objeto | Subir `dist_mm` o bajar `clip_start` |
| Colores lavados o quemados | Brillo distinto al de la foto | Ver el brillo promedio de la hoja; ajustar materiales, no la luz del canal |
| El ángulo nunca cuadra | El lente no es el de la foto | Probar 28, 50 y 85 mm con el mismo encuadre |
