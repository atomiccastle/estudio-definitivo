# Escena y animación de ESTE video. Es el único archivo de Python que se edita en cada video:
# las piezas, cuándo entra cada una, los planos de cámara y las etiquetas.
# (Lo que se repite está en comun_escena.py y comun_render.py; la duración y las escenas, en video.json.)
#   blender -b --factory-startup --python animar.py -- borrador            → solo guarda animacion.blend
#   blender -b --factory-startup --python animar.py -- borrador 1 0        → renderiza todo en frames_borrador/
#   blender -b --factory-startup --python animar.py -- final 1 0           → render final en frames_final/
#   (… borrador 31 60 → solo los cuadros 31 a 60; se puede repartir y reanudar: no sobrescribe cuadros hechos)
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, __import__('os').path.expanduser('~/Documents/VideoHub/films/_biblioteca'))   # la biblioteca del canal manda: piezas ya hechas, ayudas y cámaras (ver su LEEME.md y CATALOGO.md)
from comun_escena import *
from comun_render import argumentos, configurar_render, guardar_y_renderizar

MODO, F0, F1 = argumentos()
sc = nueva_escena()
SET = mesa_y_cuarto()
from ayudas import *                 # después de nueva_escena(): las piezas crean sus materiales al importarse
from formas import *
from animacion import *             # Voz (tiempos de words.json), plano (cámaras por ancho), resaltar, flecha, Giro…
# import piezas_gasolina as PG, piezas_taladro as PT, ejemplos_gasolina as EG, ejemplos_taladro as ET   # las piezas que hagan falta

# ---------------------------------------------------------------- tiempos de la voz (segundos, de words.json)
T = dict(entra=0.3, nombre=1.2, fin=DUR)

# ---------------------------------------------------------------- piezas (medidas en mm × MM)
col = coleccion('piezas')
M_acento = mat('plastico_amarillo', (1.0, 0.578, 0.010), 0.35, coat=0.3)        # #FFC81A, el sello del canal
cubo = box('cubo', (60 * MM, 60 * MM, 60 * MM), (0, 0, 30 * MM), col, M_acento, bevel=4 * MM)

# ---------------------------------------------------------------- animación
entra(cubo, T['entra'], 120, dur=0.8)                        # cae desde 12 cm arriba
key(cubo, 'rotation_euler', T['entra'], math.radians(-40), index=2)
key(cubo, 'rotation_euler', T['entra'] + 0.8, 0.0, index=2)
visible_ranges(cubo, [(T['entra'], DUR)])

# ---------------------------------------------------------------- planos de cámara
CENTRO = Vector((0, 0, 30 * MM))
SHOTS = [
    # t0, t1, (cámara a, mira a), (cámara b, mira b), lente, f
    (0.0, DUR, ((0.30, -0.42, 0.20), CENTRO), ((0.22, -0.32, 0.15), CENTRO), 50, 4.0),
]
planos(SHOTS)

# ---------------------------------------------------------------- etiquetas con flecha (componer.py las dibuja)
A = {'cubo': ancla('cubo', cubo, (0, 0, 30))}                 # arriba del cubo
ETIQ = [   # texto, desde, hasta, ancla
    ('CUBO', T['nombre'], 2.8, 'cubo'),
]
exportar_etiquetas(ETIQ, A)

# ---------------------------------------------------------------- render
configurar_render(MODO)            # vidrio=True si hay vidrio o agua
guardar_y_renderizar('animacion.blend', F0, F1)
