# EJEMPLO: un video mínimo armado solo con piezas de la biblioteca (sirve de machote y de prueba).
#   blender -b --factory-startup --python animar.py -- borrador            → guarda animacion.blend
#   blender -b --factory-startup --python animar.py -- borrador 75 75      → y renderiza el cuadro 75 en frames_borrador/
import bpy, math, os, sys
sys.path.insert(0, __import__('os').path.expanduser('~/Documents/VideoHub/films/_biblioteca'))      # la biblioteca del canal
from comun_escena import *
from comun_render import argumentos, configurar_render, guardar_y_renderizar

MODO, F0, F1 = argumentos()
sc = nueva_escena()                      # primero la escena; las piezas se importan después (al importarse crean sus materiales)
SET = mesa_y_cuarto()
from ayudas import *
from formas import *
from animacion import *
import piezas_gasolina as PG, ejemplos_taladro as ET

# ---------------------------------------------------------------- tiempos: salen de la voz (words.json)
V = Voz()
T = V.tiempos(carro='este es el carro', gasolina='y esta es su gasolina', enchufa='asi se enchufa')

# ---------------------------------------------------------------- piezas (cada una en su lugar de la mesa, en metros)
COL = coleccion('piezas')
CAR_P, BOT_P, PAR_P = Vector((-0.20, 0.05, 0)), Vector((0.16, -0.10, 0)), Vector((0.42, 0.20, 0))
K = punto_de(CAR_P)                                                   # K(x, y, z): un punto del carro (mm) en metros de la mesa
car = PG.carro('carro', COL, interior=False); car['raiz'].location = CAR_P
bot = PG.garrafa('botella', COL); bot.location = BOT_P
par = ET.pared_enchufe('pared', COL); par.location = PAR_P
cla = ET.clavija('clavija', COL); cla.location = PAR_P + mm(0, -60, 150)
PG.aplicar_cortes()                                                   # aplica los booleanos que traigan las piezas

# ---------------------------------------------------------------- animación
for ll in car['llantas']: giro_continuo(ll, 1, [(0, 0), (T['gasolina'], 360)])
entra(bot, T['gasolina'], 120, dur=0.5); ver([bot], [(T['gasolina'], DUR)])
resaltar([bot], T['gasolina'] + 0.6, T['enchufa'])
flecha('flecha_botella', tuple(BOT_P * 1000 + Vector((0, 0, 300))), (0, 0, -1), 60, T['gasolina'] + 0.6, T['enchufa'], COL)
mueve(cla, T['enchufa'], PAR_P + mm(0, -60, 150)); mueve(cla, T['enchufa'] + 0.6, PAR_P + mm(0, 0, 150))

# ---------------------------------------------------------------- cámaras: se piden por el ancho que se quiere ver (el cuadro es 9:16)
SHOTS = [
    plano(0.0, T['gasolina'], K(0, 0, 80), 0.62, None, 0.54, az=(-97, -93), el=(24, 20), lente=40),
    plano(T['gasolina'], T['enchufa'], tuple(BOT_P + mm(0, 0, 110)), 0.30, None, 0.26, az=(-82, -86), el=(14, 12)),
    plano(T['enchufa'], DUR, tuple(PAR_P + mm(0, -40, 150)), 0.40, None, 0.34, az=(-110, -104), el=(10, 8), lente=45),
]
revisar_planos(SHOTS); planos(SHOTS)

# ---------------------------------------------------------------- etiquetas (componer.py las dibuja, con el inglés debajo)
A = {'botella': ancla('botella', bot, (0, -45, 150))}
exportar_etiquetas([('GASOLINA', T['gasolina'] + 0.3, T['enchufa'] - 0.1, 'botella')], A)

configurar_render(MODO)
guardar_y_renderizar('animacion.blend', F0, F1)
