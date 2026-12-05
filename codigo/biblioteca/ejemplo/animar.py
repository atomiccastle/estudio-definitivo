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
from movimiento import *                 # piezas con peso y cámaras que no frenan en los cortes (reglas en LEEME.md, «Movimiento»)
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
T_BOT = T['gasolina'] + 0.36                                          # el segundo exacto en que la botella toca la mesa: ahí van su sonido y la sacudida
cae(bot, T_BOT, 0.14, gira=40)                                        # cae con peso y rebota tantito
resaltar([bot], T['gasolina'] + 0.6, T['enchufa'])
flecha('flecha_botella', tuple(BOT_P * 1000 + Vector((0, 0, 300))), (0, 0, -1), 60, T['gasolina'] + 0.6, T['enchufa'], COL)
T_CLIC = T['enchufa'] + 0.60                                          # la clavija toma impulso hacia atrás y entra de golpe
def entra_clavija(t):
    if t < T_CLIC - 0.16: return -60 - 12 * suave01((t - T['enchufa'] - 0.1) / 0.3)
    return -72 * (1 - min(1.0, (t - T_CLIC + 0.16) / 0.16) ** 2)
hornea(cla, 'location', 1, lambda t: PAR_P.y + entra_clavija(t) * MM)

# ---------------------------------------------------------------- cámaras: se piden por el ancho que se quiere ver (el cuadro es 9:16)
# Cada plano pasa por sus paradas (segundo, punto, ancho en m, az, el) sin detenerse y llega al corte en movimiento; az siempre crece: todas giran al mismo lado
BOT_M, PAR_M = tuple(BOT_P + mm(0, 0, 110)), tuple(PAR_P + mm(0, -40, 150))
SHOTS = [
    plano_vivo([(0.0, K(0, 0, 80), 0.66, -108, 26), (0.7, K(0, 0, 80), 0.56, -100, 21), (T['gasolina'], K(30, 0, 80), 0.48, -84, 15)], lente=40),
    plano_vivo([(T['gasolina'], BOT_M, 0.40, -112, 18), (T_BOT, BOT_M, 0.34, -104, 14), (T['enchufa'], BOT_M, 0.25, -84, 9)], golpes=[(T_BOT, 0.025)]),
    plano_vivo([(T['enchufa'], PAR_M, 0.42, -92, 15), (T_CLIC, PAR_M, 0.32, -80, 11), (DUR, PAR_M, 0.22, -62, 7)], golpes=[(T_CLIC, 0.02)], lente=45),
]
revisar_planos(SHOTS); planos(SHOTS)

# ---------------------------------------------------------------- etiquetas (componer.py las dibuja, con el inglés debajo)
A = {'botella': ancla('botella', bot, (0, -45, 150))}
exportar_etiquetas([('GASOLINA', T['gasolina'] + 0.3, T['enchufa'] - 0.1, 'botella')], A)

configurar_render(MODO, barrido=True)          # el barrido de movimiento también en el borrador
guardar_y_renderizar('animacion.blend', F0, F1)
