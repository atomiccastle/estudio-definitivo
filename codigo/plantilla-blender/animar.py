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
from movimiento import *            # piezas con peso (cae, se_mece, resorte), cámara que viaja a la pieza y se detiene (recorrido) y revisar_que_se_vea: ver «Movimiento» en el LEEME de la biblioteca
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
# Como Stupy Doo: la cámara viaja rápido a la pieza que nombra la voz y se queda quieta mientras pasa la acción.
# paradas: (segundo en que la voz la nombra, la pieza o un punto, encuadre 'detalle'|'cerca'|'medio'|'abierto' o ancho en m, az, el)
VIAJE = [(0.0, CENTRO, 0.26, -124, 24), (T['nombre'], cubo, 'cerca', -110, 20)]
SHOTS = [recorrido(VIAJE, fin=DUR, golpes=[(T_CHOCA, 0.025)], f=22.0)]     # f 22: nítido de cerca
revisar_planos(SHOTS); planos(SHOTS)
revisar_que_se_vea([(T['nombre'], cubo, None, 0, 0)])        # ¿la pieza nombrada llena el cuadro y nada la tapa? Corregir todo NO SE VE
resaltar([cubo], T['nombre'], DUR, 0.6, NARANJA)              # la pieza que nombra la voz se enciende en el naranja del logo
escribir_cues([[T['entra'] - 0.05, 'whoosh/fs-683101-quick-woosh.ogg', 0.3, 'cae el cubo'],
               [T_CHOCA, 'impact/kenney-impact-impactsoft-heavy-000.ogg', 0.4, 'el cubo pega en la mesa']],
              sonidos_del_recorrido(VIAJE))                   # un fuush en cada viaje de cámara y un clic al llegar → node make-audio.js

# ---------------------------------------------------------------- etiquetas con flecha (componer.py las dibuja)
A = {'cubo': ancla('cubo', cubo, (0, 0, 30))}                 # arriba del cubo
ETIQ = [   # texto, desde, hasta, ancla
    ('CUBO', T['nombre'], 2.8, 'cubo'),
]
exportar_etiquetas(ETIQ, A)

# ---------------------------------------------------------------- render
configurar_render(MODO, barrido=True)            # barrido también en el borrador; vidrio=True si hay vidrio o agua
guardar_y_renderizar('animacion.blend', F0, F1)
