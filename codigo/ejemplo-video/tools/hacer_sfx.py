# Sonidos propios de «la serie de luces», hechos con osciladores y ruido filtrado (sin licencias de por medio).
#   ../.venv/Scripts/python.exe tools/hacer_sfx.py   → assets/sfx/*.wav
import os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(HERE, 'assets', 'sfx'), exist_ok=True)
SR = 48000
rng = np.random.default_rng(23)


def banda(x, lo, hi): return sosfilt(butter(4, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def baja(x, hi): return sosfilt(butter(4, hi, 'lowpass', fs=SR, output='sos'), x)
def env(n, a, r):
    e = np.ones(n); na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na) ** 1.5; e[-nr:] = np.linspace(1, 0, nr) ** 1.5; return e
def guarda(nombre, x, pico=0.8):
    x = x / (np.max(np.abs(x)) + 1e-9) * pico
    sf.write(os.path.join(HERE, 'assets', 'sfx', nombre), np.stack([x, x], 1).astype(np.float32), SR, subtype='PCM_16'); print(nombre, round(len(x) / SR, 2), 's')
def ruido(n): return rng.standard_normal(n)
def T_(d): n = int(d * SR); return n, np.arange(n) / SR


# el filamento se funde: «tink» de vidrio y un chasquido chiquito
n, t = T_(0.5)
tink = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in ((4200, 30, 1), (6900, 45, 0.5), (9800, 60, 0.3)))
chas = banda(ruido(n), 2000, 9000) * np.exp(-t * 80)
guarda('fundir.wav', (tink + 0.8 * chas) * env(n, 0.001, 0.1), 0.6)
# el foco solo truena con 120 V: destello «fwip» y chasquido más fuerte
n, t = T_(0.6)
fw = banda(ruido(n), 600, 6000) * np.exp(-t * 14) * np.clip(t * 60, 0, 1)
guarda('trueno_foco.wav', (fw + 0.7 * tink[:n] if len(tink) >= n else fw) * env(n, 0.001, 0.15), 0.8)
# zumbido eléctrico de 60 Hz (la corriente corriendo), 3 s
n, t = T_(3.0)
hum = sum(np.sin(2 * np.pi * 60 * k * t) * a for k, a in ((1, 0.4), (2, 1.0), (3, 0.5), (4, 0.3), (6, 0.15)))
guarda('zumbido.wav', hum * env(n, 0.3, 0.6), 0.35)
# la serie se prende: un «fuum» cálido que sube
n, t = T_(0.9)
up = np.sin(2 * np.pi * np.cumsum(120 + 180 * t) / SR) * 0.5 + 0.4 * banda(ruido(n), 300, 2500) * t
guarda('prende.wav', up * env(n, 0.4, 0.3), 0.45)
# la serie se apaga: un golpe sordo que baja
n, t = T_(0.6)
dn = np.sin(2 * np.pi * np.cumsum(260 * np.exp(-t * 5) + 40) / SR) * np.exp(-t * 6)
guarda('apaga.wav', dn * env(n, 0.002, 0.2), 0.6)
# chispas de un corto: chisporroteo
n, t = T_(1.4)
ch = banda(ruido(n), 2500, 12000) * (rng.random(n) < 0.02).astype(float); ch = np.convolve(ch, np.exp(-np.arange(250) / 30), 'same')
zz = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.25 * banda(ruido(n), 200, 1500)
guarda('corto.wav', (1.5 * ch + zz) * env(n, 0.002, 0.25), 0.75)
# la clavija entra / sale del tomacorriente
n, t = T_(0.25)
cl = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1800, 60), (3300, 90))) + 0.6 * banda(ruido(n), 1500, 7000) * np.exp(-t * 120)
guarda('clavija.wav', cl * env(n, 0.001, 0.05), 0.6)
# el fusible se funde: «pip» seco
n, t = T_(0.3)
guarda('fusible.wav', (np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 50) + banda(ruido(n), 3000, 10000) * np.exp(-t * 70)) * env(n, 0.001, 0.06), 0.55)
# el foco cae en la mesa y rueda: dos golpecitos de vidrio y un rodar
n, t = T_(1.6); x = np.zeros(n)
for t0, a in ((0.0, 1.0), (0.17, 0.5), (0.29, 0.3)):
    k = int(t0 * SR); m = n - k; tt = np.arange(m) / SR
    x[k:] += a * sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in ((2900, 40), (5100, 55), (7600, 70)))
x += 0.15 * banda(ruido(n), 800, 4000) * np.clip((t - 0.3) * 4, 0, 1) * np.exp(-np.clip(t - 0.3, 0, None) * 2.5) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
guarda('cae_foco.wav', x * env(n, 0.001, 0.3), 0.6)
# la tirita de dos metales: tic metálico chiquito
n, t = T_(0.15)
guarda('tic.wav', (np.sin(2 * np.pi * 5200 * t) * np.exp(-t * 90) + 0.3 * banda(ruido(n), 4000, 12000) * np.exp(-t * 150)) * env(n, 0.0005, 0.03), 0.4)
# la capa del derivador se derrite: chisporroteo suave
n, t = T_(1.3)
sz = banda(ruido(n), 3000, 11000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 17 * t))) * np.exp(-t * 1.5)
guarda('derrite.wav', sz * env(n, 0.05, 0.3), 0.35)
# el agua de la manguera, 3.5 s
n, t = T_(3.5)
guarda('agua.wav', (banda(ruido(n), 400, 5000) * (0.8 + 0.2 * np.sin(2 * np.pi * 4 * t)) + 0.3 * baja(ruido(n), 300)) * env(n, 0.1, 0.25), 0.4)
# el dedo saca / mete el foco: roce de plástico
n, t = T_(0.4)
guarda('roce.wav', banda(ruido(n), 1200, 6000) * np.exp(-t * 8) * env(n, 0.01, 0.1), 0.35)
# la puertita de la clavija se corre
n, t = T_(0.35)
guarda('puertita.wav', (banda(ruido(n), 1500, 7000) * np.abs(np.sin(2 * np.pi * 30 * t)) + np.sin(2 * np.pi * 2400 * t) * np.exp(-np.clip(t - 0.3, 0, None) * 80) * (t > 0.3)) * env(n, 0.01, 0.04), 0.4)
