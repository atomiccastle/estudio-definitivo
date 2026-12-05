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
from movimiento import *            # piezas con peso (cae, se_mece, resorte) y cámaras que no frenan en los cortes (plano_vivo): ver «Movimiento» en el LEEME de la biblioteca
# import piezas_gasolina as PG, piezas_taladro as PT, ejemplos_gasolina as EG, ejemplos_taladro as ET   # las piezas que hagan falta

# ---------------------------------------------------------------- tiempos de la voz (segundos, de words.json)
T = dict(entra=0.3, nombre=1.2, fin=DUR)

# ---------------------------------------------------------------- piezas (medidas en mm × MM)
col = coleccion('piezas')
M_acento = mat('plastico_amarillo', (1.0, 0.578, 0.010), 0.35, coat=0.3)        # #FFC81A, el sello del canal
cubo = box('cubo', (60 * MM, 60 * MM, 60 * MM), (0, 0, 30 * MM), col, M_acento, bevel=4 * MM)

# ---------------------------------------------------------------- animación
T_CHOCA = T['entra'] + 0.28
cae(cubo, T_CHOCA, 0.12, gira=40)                            # cae con peso, rebota tantito y choca en T_CHOCA (ahí va su sonido)

# ---------------------------------------------------------------- planos de cámara
CENTRO = Vector((0, 0, 30 * MM))
SHOTS = [   # paradas: (segundo, punto que se mira, ancho que se ve en m, az, el). La cámara nunca se detiene y az siempre crece
    plano_vivo([(0.0, CENTRO, 0.26, -124, 24), (T_CHOCA, CENTRO, 0.20, -114, 18), (DUR, CENTRO, 0.13, -90, 11)], golpes=[(T_CHOCA, 0.025)]),
]
revisar_planos(SHOTS); planos(SHOTS)

# ---------------------------------------------------------------- etiquetas con flecha (componer.py las dibuja)
A = {'cubo': ancla('cubo', cubo, (0, 0, 30))}                 # arriba del cubo
ETIQ = [   # texto, desde, hasta, ancla
    ('CUBO', T['nombre'], 2.8, 'cubo'),
]
exportar_etiquetas(ETIQ, A)

# ---------------------------------------------------------------- render
configurar_render(MODO, barrido=True)            # barrido también en el borrador; vidrio=True si hay vidrio o agua
guardar_y_renderizar('animacion.blend', F0, F1)
