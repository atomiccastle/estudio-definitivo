# Escribe cues.json (efectos de sonido de «la serie de luces») con los tiempos de tiempos.json (lo escribe animar.py),
# la música que sube y baja, las escenas y los letreros grandes en video.json.
# Regla del canal: un efecto nunca entra de golpe encima de una palabra; va después de la palabra (despues()), salvo los pegados a la imagen.
#   ../.venv/Scripts/python.exe tools/hacer_cues.py   → cues.json y video.json   (luego: node make-audio.js)
import json, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = json.load(open(os.path.join(HERE, 'words.json'), encoding='utf-8'))
V = json.load(open(os.path.join(HERE, 'video.json'), encoding='utf-8')); DUR = V['duracion']
T = json.load(open(os.path.join(HERE, 'tiempos.json'), encoding='utf-8'))


def despues(t):
    for a, b, _ in WORDS:
        if a - 0.02 <= t < b: return round(b + 0.04, 3)
    return round(t, 3)


C = []
def c(t, f, vol, que, largo=None, libre=False):
    t = max(0.0, t if libre else despues(t))
    if t < DUR - 0.05: C.append([round(t, 3), f, vol, que] + ([largo] if largo else []))


S = 'assets/sfx/'
WH2, DING, RIS = 'whoosh/fs393811.ogg', 'ding/kenney-interface-confirmation-001.ogg', 'riser/fs-685256-riser-sound-effect-short-wav.ogg'
MAL, OKS, POP = 'glitch/kenney-interface-glitch-002.ogg', 'ding/kenney-interface-confirmation-002.ogg', 'kit/pop.ogg'
# cortes de cámara: un soplido suave en cada cambio de plano
for t in T['planos'][1:]: c(t - 0.02, WH2, 0.14, 'corte', libre=True)
c(0.0, 'kit/whoosh.ogg', 0.3, 'la cámara llega', libre=True)
c(0.1, S + 'zumbido.wav', 0.18, 'la serie prendida', 3.0, libre=True)
c(T.get('t_gancho_funde', 4.5), S + 'fundir.wav', 0.6, 'se funde (gancho)', libre=True)
c(T.get('t_gancho_funde', 4.5) + 0.12, S + 'derrite.wav', 0.4, 'el derivador se activa (gancho)', libre=True)
# el foquito solo con 120 V
c(T['conectas'] + 0.85, S + 'clavija.wav', 0.6, 'entra la clavija', libre=True)
c(T['conectas'] + 0.9, S + 'zumbido.wav', 0.3, 'la corriente corre por el cable', round(T['t_trueno'] - T['conectas'] - 0.9, 2), libre=True)
c(T['t_trueno'], S + 'trueno_foco.wav', 0.75, 'el foco truena', libre=True)
# el filamento brilla y se derrite
c(T['adentro'] + 0.6, S + 'prende.wav', 0.35, 'el filamento se prende', libre=True)
c(T['derrite'] - 0.3, S + 'zumbido.wav', 0.25, 'sube el voltaje', 1.0, libre=True)
c(T['t_der'], S + 'fundir.wav', 0.7, 'el filamento se rompe', libre=True)
# la fila se arma foco por foco y se prende
for k in range(0, 50, 5): c(T['fila'] + 0.06 * k, POP, 0.12, 'aparece un foco', libre=True)
c(T['pasa'] + 0.5, S + 'prende.wav', 0.5, 'la serie se prende', libre=True)
c(T['pasa'] + 0.6, S + 'zumbido.wav', 0.18, 'la corriente', 3.0, libre=True)
c(T['reparten'] + 0.2, S + 'zumbido.wav', 0.15, 'la corriente', 3.0, libre=True)
c(T['n_serie'] + 0.3, DING, 0.22, 'letrero circuito en serie')
c(T['pero_serie'], S + 'zumbido.wav', 0.18, 'un solo camino', 3.0, libre=True)
c(T['rompe1'] + 0.6, S + 'fundir.wav', 0.65, 'se rompe un filamento', libre=True)
c(T['corta'] + 0.25, S + 'apaga.wav', 0.6, 'se apagan los cincuenta', libre=True)
# la manguera
c(T['manguera'] - 0.1, POP, 0.15, 'se aprieta el gatillo', libre=True)
c(T['manguera'] + 0.12, S + 'agua.wav', 0.4, 'sale el agua', round(T['t_dob'] + 0.3 - T['manguera'] - 0.12, 2), libre=True)
c(T['t_dob'], 'kit/pop.ogg', 0.2, 'se dobla', libre=True)
# el derivador
c(T['capa'] + 0.3, DING, 0.2, 'letrero capa aislante')
c(T['mientras'], S + 'zumbido.wav', 0.15, 'corriente por el filamento', 3.0, libre=True)
c(T['rompe2'] + 1.2, S + 'fundir.wav', 0.65, 'se rompe el filamento', libre=True)
c(T['rompe2'] + 1.25, S + 'apaga.wav', 0.5, 'se apaga', libre=True)
c(T['cae_v'] + 0.3, S + 'zumbido.wav', 0.35, 'le cae todo el voltaje', 1.6, libre=True)
c(T['capa_der'] + 0.2, S + 'derrite.wav', 0.55, 'la capa se derrite', libre=True)
c(T['brinca'] + 0.3, S + 'prende.wav', 0.45, 'la serie vuelve a prender', libre=True)
c(T['n_der'] + 0.3, DING, 0.24, 'letrero derivador')
# el que se cae
c(T['cae'] + 0.25, S + 'roce.wav', 0.4, 'sale el foco', libre=True)
c(T['cae'] + 0.75, S + 'cae_foco.wav', 0.6, 'el foco cae en la mesa', libre=True)
c(T['apaga2'] + 0.5, S + 'apaga.wav', 0.6, 'se apaga toda la fila', libre=True)
c(T['deja_v'], S + 'prende.wav', 0.4, 'vuelve a prender', libre=True)
for k, t in enumerate((T['deja_v'] + 0.8, T['antes'] + 0.3, T['demasiados'] + 0.4)): c(t, S + 'fundir.wav', 0.45 + 0.05 * k, 'se funden focos', libre=True)
c(T['brillan'] + 0.1, S + 'zumbido.wav', 0.22, 'brillan más', 2.0, libre=True)
c(T['chamba'] + 0.4 if 'chamba' in T else T['antes'] + 1.5, MAL, 0.18, 'la chamba')
c(T['quemaq'] - 0.8, S + 'derrite.wav', 0.5, 'el derivador se calienta', libre=True)
c(T['quemaq'], S + 'fundir.wav', 0.7, 'el derivador se quema', libre=True)
c(T['quemaq'] + 0.1, S + 'apaga.wav', 0.6, 'se apaga todo', libre=True)
# el corto y el fusible
c(T.get('t_cc', T['corto'] + 0.6), S + 'corto.wav', 0.6, 'los cobres se tocan: chispas del corto', libre=True)
c(T.get('t_cc', T['corto'] + 0.6) + 0.9, S + 'corto.wav', 0.4, 'más chispas', libre=True)
c(T['clavija'] + 0.5, S + 'puertita.wav', 0.5, 'se corre la puertita', libre=True)
c(T['t_fus'] - 0.1, S + 'fusible.wav', 0.7, 'se funde el fusible', libre=True)
c(T['t_fus'], S + 'apaga.wav', 0.45, 'se corta todo', libre=True)
c(T['n_fus'] + 0.3, DING, 0.24, 'letrero fusible')
# el foco intermitente
c(T['parpadea'], S + 'prende.wav', 0.35, 'serie prendida', libre=True)
TA, TC = T.get('t_corta_i', T['corta2'] + 0.4), T.get('t_prende_i', T['vuelve'] + 0.05)
c(T['adentro2'] + 1.2, S + 'zumbido.wav', 0.2, 'la tirita se calienta', round(TA - T['adentro2'] - 1.2, 2), libre=True)
c(TA, S + 'tic.wav', 0.6, 'la tirita se abre', libre=True); c(TA + 0.02, S + 'apaga.wav', 0.4, 'se apaga la fila', libre=True)
c(TC, S + 'tic.wav', 0.6, 'la tirita cierra', libre=True); c(TC + 0.02, S + 'prende.wav', 0.35, 'vuelve a prender', libre=True)
for d in (0.1, 0.6, 1.2, 1.7): c(T['n_int'] + d, S + 'tic.wav', 0.45, 'parpadea', libre=True)
c(T['n_int'] + 0.3, DING, 0.24, 'letrero foco intermitente')
# un tramo apagado y el consejo
c(T['poreso'] - 0.15, RIS, 0.2, 'por eso', libre=True)
c(T['tramo'] + 0.6, S + 'apaga.wav', 0.55, 'se apaga un tramo', libre=True)
c(T['desconecta'] + 0.3, S + 'clavija.wav', 0.6, 'sale la clavija', libre=True)
c(T['t_saca'] + 0.1, S + 'roce.wav', 0.5, 'sale el foco malo', libre=True)
c(T['t_mete'] + 0.6, S + 'roce.wav', 0.5, 'entra el foco nuevo', libre=True)
c(T['nunca'] + 1.25, S + 'clavija.wav', 0.6, 'entra la clavija', libre=True); c(T['nunca'] + 1.35, S + 'prende.wav', 0.45, 'prende todo', libre=True)
c(T['nunca'] + 1.5, OKS, 0.25, 'listo', libre=True)
# el LED
c(T['t_led'], S + 'fundir.wav', 0.4, 'el LED se muere', libre=True)
c(T['t_led'] + 0.3, S + 'zumbido.wav', 0.18, 'la corriente sigue', 2.0, libre=True)
# el cierre: parpadea a propósito
c(T['asique'], 'kit/whoosh.ogg', 0.3, 'se aleja la cámara', libre=True)
for d in (0.2, 0.75): c(T['punta2'] + d, S + 'tic.wav', 0.5, 'parpadea', libre=True)
t = T['apaga_prop'] - 0.4
while t < DUR - 0.3: c(t, S + 'tic.wav', 0.45, 'parpadea a propósito', libre=True); c(t + 0.55, S + 'tic.wav', 0.45, 'parpadea', libre=True); t += 1.1
C.sort(key=lambda x: x[0])
json.dump(C, open(os.path.join(HERE, 'cues.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

# la música sube y baja con la historia (sin quedarse plana)
env = [[0, 1.2], [0.3, 0.5], [1.0, 1.1], [T['pero0'], 0.9], [T['t_trueno'] - 0.2, 0.9], [T['t_trueno'], 0.25], [T['adentro'], 0.9],
       [T['t_der'] - 0.1, 1.0], [T['t_der'], 0.3], [T['n_fil'], 1.1], [T['fila'], 1.2], [T['n_serie'], 1.2], [T['corta'], 1.0], [T['corta'] + 0.3, 0.25],
       [T['manguera'], 0.9], [T['abajo'], 1.0], [T['rompe2'] + 1.1, 1.0], [T['rompe2'] + 1.3, 0.3], [T['brinca'], 0.6], [T['brinca'] + 0.5, 1.2],
       [T['n_der'], 1.3], [T['ahorasi'], 1.1], [T['apaga2'] + 0.4, 1.0], [T['apaga2'] + 0.6, 0.25], [T['deja_v'], 1.0], [T['queman'], 0.8],
       [T['quemaq'] + 0.1, 0.25], [T['corto'], 0.9], [T['t_fus'], 0.3], [T['n_fus'], 1.1], [T['parpadea'], 1.0], [T.get('t_corta_i', T['corta2'] + 0.4), 0.3],
       [T.get('t_prende_i', T['vuelve']), 1.2], [T['poreso'] - 0.4, 0.9], [T['poreso'] - 0.1, 0.3], [T['poreso'] + 0.8, 1.0], [T['situ'], 0.9], [T['nunca'] + 1.4, 1.2],
       [T['led'], 0.9], [T['asique'], 1.1], [T['punta2'], 1.3], [DUR, 1.3]]
V['musica'] = 'assets/music/lofi.mp3'; V['musica_vol'] = 0.2
V['ambiente'] = 'ambience/fs-329533-room-tone-in-an-apartment-livi.ogg'; V['ambiente_vol'] = 0.12
V['musica_env'] = [[round(a, 2), b] for a, b in sorted(env)]; V['musica_fuera'] = 0.4
ESC = [('Gancho: algo escondido en cada luz', 0.0), ('El foquito y el tomacorriente', T['foquito']), ('El filamento', T['adentro']),
       ('El circuito en serie', T['fila']), ('Un solo camino (la manguera)', T['pero_serie']), ('El derivador', T['abajo']),
       ('Falso final: el foco que se cae', T['ahorasi']), ('Más voltaje para los demás', T['deja_v']), ('El fusible', T['corto']),
       ('El foco intermitente', T['parpadea']), ('Por eso se apaga un tramo', T['poreso']), ('Consejo: cambia el foco', T['situ']),
       ('Las de LED', T['led']), ('Cierre: la serie completa', T['asique'])]
V['escenas'] = [{'name': n, 't0': round(a, 2), 't1': round(ESC[i + 1][1] if i + 1 < len(ESC) else DUR, 2)} for i, (n, a) in enumerate(ESC)]
V['letreros'] = [[round(T['foquito'] + 0.6, 2), round(T['pero0'] - 0.1, 2), '2.5 V'],
                 [round(T['pero0'] + 1.0, 2), round(T['conectas'] - 0.1, 2), '≈ 120 V'],
                 [round(T['cada'] - 1.6, 2), round(T['n_serie'] - 0.1, 2), '120 V ÷ 50 ≈ 2.5 V'],
                 [round(T['n_serie'] + 0.1, 2), round(T['pero_serie'] - 0.1, 2), 'CIRCUITO EN SERIE'],
                 [round(T['deja_v'] + 0.9, 2), round(T['brillan'] - 0.1, 2), '50 focos: 2.4 V'],
                 [round(T['brillan'], 2), round(T['demasiados'] - 0.2, 2), '45 focos: 2.7 V']]
json.dump(V, open(os.path.join(HERE, 'video.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(len(C), 'efectos -> cues.json')
