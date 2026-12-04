# BIBLIOTECA DEL CANAL · ejemplos de casa de «Las chispas de tu taladro».
#   import ejemplos_taladro as ET
# Los ejemplos de casa que nombra la voz, como escenas 3D: la cuerda, el columpio, el carrito con freno, el embudo,
# el lápiz, el enchufe de la pared con su clavija, la aspiradora, la palomita y el tache. Todo en mm, centrado en su origen.
import bpy, math, random
from mathutils import Vector
from ayudas import *
from piezas_taladro import (M_amarillo, M_rojo, M_azul, M_blanco, M_tinta, M_hule, M_acero, M_laton, M_madera, M_negro, M_carbon,
                    M_cable_negro, M_alu)

M_palo = mat('madera_munieco', (0.72, 0.52, 0.32), 0.5)
M_cuerda = mat('cuerda', (0.62, 0.50, 0.30), 0.8, bump=True, bump_scale=2500, bump_strength=0.5)
M_verde = mat_luz('palomita', (0.08, 0.85, 0.22), 2.2)
M_tache = mat_luz('tache', (0.95, 0.06, 0.04), 2.2)
M_agua = mat_luz('agua', (0.10, 0.45, 1.0), 0.8)
M_agua.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.08
M_pared = mat('pared_pintada', (0.80, 0.76, 0.68), 0.7, bump=True, bump_scale=300, bump_strength=0.08)
M_placa = mat('placa', (0.92, 0.92, 0.90), 0.25, coat=0.5)
M_hueco = mat('hueco', (0.004, 0.004, 0.005), 0.9)
M_grafito = mat('grafito', (0.035, 0.035, 0.04), 0.4, metal=0.3)


def munieco(name, col, m):
    """Muñequito de madera (cuerpo de color y cabeza de madera). Origen en los pies."""
    e = vacio(name, (0, 0, 0), col)
    c = revol(name + '_cuerpo', [(0, 0), (6.5, 0), (7.5, 2), (7.2, 18), (5.0, 25), (0, 26)], col, m, steps=32)
    h = esfera(name + '_cabeza', 6.6, (0, 0, 31), col, M_palo, seg=20)
    for o in (c, h): pegar(o, e)
    return e


def cuerda(name, col):
    """Cuatro muñequitos jalan la misma cuerda, amarrada a una caja pesada. Devuelve (raíz, [muñecos], caja, cuerda)."""
    raiz = vacio(name, (0, 0, 0), col)
    cj = caja(name + '_caja', (52, 48, 44), (62, 0, 22), col, M_madera, bisel=1.5); cj.parent = raiz
    for k, z in enumerate((10, 34)):
        f = caja(f'{name}_fleje{k}', (53, 49, 3), (62, 0, z), col, M_tinta, bisel=0.3); f.parent = raiz
    cu = tubo(name + '_cuerda', [(36, 0, 24), (10, 0, 22.5), (-40, 0, 22), (-112, 0, 22)], 1.3, col, M_cuerda, lados=8); cu.parent = raiz
    ms = []
    for k, (x, m) in enumerate(((-18, M_amarillo), (-46, M_rojo), (-74, M_azul), (-102, M_blanco))):
        mu = munieco(f'{name}_m{k}', col, m); mu.location = Vector((x, (9 if k % 2 else -9), 0)) * MM
        mu.rotation_euler = (0, D2R(-16), 0); mu.parent = raiz; ms.append(mu)
    return raiz, ms, cj, cu


def columpio(name, col):
    """Columpio de parque con un muñequito. Devuelve (raíz, pivote): el pivote se gira sobre Y para mecerlo."""
    raiz = vacio(name, (0, 0, 0), col)
    for sg in (1, -1):
        for d in (1, -1):
            p = tubo(f'{name}_pata{sg}{d}', [(d * 34, sg * 30, 0), (0, sg * 30, 112)], 2.2, col, M_rojo, lados=10); p.parent = raiz
    b = tubo(name + '_barra', [(0, -33, 112), (0, 33, 112)], 2.4, col, M_rojo, lados=10); b.parent = raiz
    piv = vacio(name + '_piv', Vector((0, 0, 112)) * MM, col); piv.parent = raiz
    for sg in (1, -1):
        c = tubo(f'{name}_cadena{sg}', [(0, sg * 13, 0), (0, sg * 13, -82)], 0.7, col, M_acero, lados=6); c.parent = piv
    a = caja(name + '_asiento', (16, 32, 3), (0, 0, -83.5), col, M_tinta, bisel=0.8); a.parent = piv
    mu = munieco(name + '_m', col, M_amarillo); mu.location = Vector((0, 0, -82)) * MM; mu.parent = piv
    return raiz, piv


def carrito(name, col):
    """Carrito de juguete con el freno de mano puesto (la palanca amarilla levantada). Devuelve (raíz, [llantas])."""
    raiz = vacio(name, (0, 0, 0), col)
    partes = [caja(name + '_cuerpo', (84, 38, 16), (0, 0, 19), col, M_rojo, bisel=5),
              caja(name + '_cabina', (40, 33, 15), (-4, 0, 33), col, M_rojo, bisel=5),
              caja(name + '_vidrio', (30, 34, 9), (-4, 0, 34), col, M_tinta, bisel=2),
              caja(name + '_defensa', (4, 36, 5), (42, 0, 14), col, M_acero, bisel=1.5),
              caja(name + '_freno', (4, 4, 20), (14, 0, 42), col, M_amarillo, bisel=1.5),
              esfera(name + '_freno_bola', 4.2, (14, 0, 53), col, M_amarillo, seg=16)]
    for o in partes: o.parent = raiz
    partes[4].rotation_euler.y = D2R(-20)
    ll = []
    for x in (-27, 27):
        for y in (-20, 20):
            w = cil(f'{name}_llanta{x}{y}', 10, 8, (x, y, 10), col, M_hule, eje='y', verts=32); w.parent = raiz
            r = cil(f'{name}_rin{x}{y}', 5, 8.6, (x, y, 10), col, M_acero, eje='y', verts=5, bisel=False); r.parent = w
            pegar(r, w); ll.append(w)
    return raiz, ll


def embudo(name, col):
    """Embudo amarillo sobre un tripié de alambre, con un vaso abajo. Devuelve la raíz. La boca está en z = 150, el pico en z = 62."""
    raiz = vacio(name, (0, 0, 0), col)
    em = revol(name + '_embudo', [(40, 150), (39, 146), (6, 96), (5.5, 62)], col, M_amarillo, grosor=1.6, steps=64); em.parent = raiz
    an = toro(name + '_aro', 24.5, 1.2, (0, 0, 122), col, M_acero); an.parent = raiz
    for k in range(3):
        a = D2R(90 + 120 * k)
        p = tubo(f'{name}_pata{k}', [(24.5 * math.cos(a), 24.5 * math.sin(a), 122), (52 * math.cos(a), 52 * math.sin(a), 0)], 1.2, col, M_acero, lados=8); p.parent = raiz
    v = revol(name + '_vaso', [(0, 1.5), (19, 1.5), (23, 46), (24, 46), (20, 0), (0, 0)], col, M_blanco, steps=48); v.parent = raiz
    return raiz


def gotas(name, col, padre, t0, t1, n=34, semilla=4):
    """Gotas de agua que caen regadas en la boca del embudo, resbalan juntándose y salen por el pico en un hilito."""
    rr = random.Random(semilla); out = []
    for i in range(n):
        ti = t0 + (t1 - t0) * i / n; a = rr.uniform(0, 2 * math.pi); r0 = rr.uniform(8, 35)
        g = esfera(f'{name}{i:02d}', 2.3, (0, 0, 0), col, M_agua, seg=10); g.parent = padre
        z_toca = 96 + (r0 - 6) * (50 / 33.0)                      # donde pega en el cono
        p0 = Vector((r0 * math.cos(a), r0 * math.sin(a), 215)) * MM; p1 = Vector((r0 * math.cos(a), r0 * math.sin(a), z_toca + 3)) * MM
        p2 = Vector((3.0 * math.cos(a), 3.0 * math.sin(a), 98)) * MM; p3 = Vector((0, 0, 62)) * MM; p4 = Vector((0, 0, 8)) * MM
        mueve(g, ti, p0, 'LINEAR'); mueve(g, ti + 0.22, p1, 'LINEAR'); mueve(g, ti + 0.55, p2, 'LINEAR'); mueve(g, ti + 0.68, p3, 'LINEAR'); mueve(g, ti + 0.85, p4, 'LINEAR')
        escala(g, ti + 0.55, 1.0); escala(g, ti + 0.68, (0.7, 0.7, 1.9))
        visible_ranges(g, [(ti, ti + 0.85)]); out.append(g)
    return out


def lapiz(name, col):
    """Lápiz amarillo. La punta de grafito está en el origen y el lápiz sube por +z local."""
    e = vacio(name, (0, 0, 0), col)
    partes = [revol(name + '_grafito', [(0, 0), (0.25, 0.1), (1.15, 4.2), (0, 4.2)], col, M_grafito, steps=24),
              revol(name + '_madera', [(1.15, 4.2), (3.55, 15)], col, M_palo, steps=24),
              cylinder(name + '_cuerpo', 3.6 * MM, 120 * MM, (0, 0, 75 * MM), (0, 0, 0), M_amarillo, col, verts=6, bevel=False),
              cylinder(name + '_casquillo', 3.75 * MM, 9 * MM, (0, 0, 139.5 * MM), (0, 0, 0), M_laton, col, verts=24),
              cylinder(name + '_goma', 3.5 * MM, 8 * MM, (0, 0, 147 * MM), (0, 0, 0), M_rojo, col, verts=24)]
    for o in partes: pegar(o, e)
    return e


def pared_enchufe(name, col):
    """Un pedazo de pared con su contacto doble (de frente a la cámara, que mira hacia +Y). La cara de la placa queda en y = 0."""
    raiz = vacio(name, (0, 0, 0), col)
    p = caja(name + '_pared', (300, 16, 260), (0, 11, 130), col, M_pared, bisel=1); p.parent = raiz
    z = caja(name + '_zoclo', (300, 20, 26), (0, 9, 13), col, M_blanco, bisel=2); z.parent = raiz
    pl = caja(name + '_placa', (70, 3, 114), (0, 1.5, 110), col, M_placa, bisel=1.2); pl.parent = raiz
    for k, zc in enumerate((132, 88)):
        c = caja(f'{name}_contacto{k}', (34, 1.2, 28), (0, -0.3, zc), col, M_placa, bisel=3); c.parent = raiz
        for x in (-6.35, 6.35):
            r = caja(f'{name}_ranura{k}{x}', (1.9, 1.0, 7.5), (x, -0.75, zc + 2), col, M_hueco, bisel=0.2); r.parent = raiz
        t = cil(f'{name}_tierra{k}', 2.3, 1.0, (0, -0.75, zc - 8), col, M_hueco, eje='y', verts=20, bisel=False); t.parent = raiz
    tr = cil(name + '_tornillo', 2.6, 1.2, (0, -0.4, 110), col, M_acero, eje='y', verts=20); tr.parent = raiz
    return raiz


def clavija(name, col, cable_a=((0, -40, 0), (0, -70, -20), (-30, -110, -78), (-120, -150, -82), (-260, -160, -82))):
    """Clavija de dos patas. El origen es la cara que pega con la placa; las patas salen hacia +Y. El cable va pegado a ella."""
    e = vacio(name, (0, 0, 0), col)
    partes = [caja(name + '_cuerpo', (27, 24, 20), (0, -12, 0), col, M_hule, bisel=4),
              revol(name + '_cuello', [(7.5, 0), (6.2, 8), (4.6, 18)], col, M_hule, steps=24)]
    partes[1].rotation_euler.x = D2R(90); partes[1].location = Vector((0, -23, 0)) * MM
    for x in (-6.35, 6.35):
        partes.append(caja(f'{name}_pata{x}', (1.5, 17, 6.3), (x, 8.5, 0), col, M_laton, bisel=0.3))
    c = tubo(name + '_cable', [tuple(v) for v in suave(cable_a, n=10)], 3.4, col, M_cable_negro, lados=10)
    for o in partes + [c]: pegar(o, e)
    return e


def aspiradora(name, col):
    """Aspiradora de tambor, sencilla: cuerpo rojo acostado, llantas, manguera y asa. El frente mira a +X."""
    raiz = vacio(name, (0, 0, 0), col)
    cu = revol(name + '_cuerpo', [(0, -95), (40, -93), (58, -75), (62, -40), (62, 50), (52, 78), (30, 92), (0, 95)], col, M_rojo, eje='x', steps=64)
    cu.location.z = 66 * MM; cu.parent = raiz
    fr_ = revol(name + '_franja', [(62.6, -8), (63.2, -4), (63.2, 12), (62.6, 16)], col, M_tinta, eje='x', steps=64); fr_.location.z = 66 * MM; fr_.parent = raiz
    for y in (-58, 58):
        w = cil(f'{name}_llanta{y}', 34, 12, (-38, y, 34), col, M_hule, eje='y', verts=40); w.parent = raiz
        r = cil(f'{name}_rin{y}', 16, 13, (-38, y, 34), col, M_acero, eje='y', verts=24); r.parent = raiz
    asa = tubo(name + '_asa', [tuple(v) for v in suave([(-40, 0, 126), (-25, 0, 150), (25, 0, 150), (40, 0, 126)], n=8)], 5, col, M_tinta, lados=12); asa.parent = raiz
    mg = tubo(name + '_manguera', [tuple(v) for v in suave([(92, 0, 66), (130, -6, 78), (175, -40, 150), (190, -110, 210), (150, -200, 190)], n=10)], 13, col, M_tinta, lados=14)
    mg.parent = raiz
    return raiz


def palomita(name, col):
    e = vacio(name, (0, 0, 0), col)
    t = tubo(name + '_t', [(-14, 0, 2), (-4, 0, -10), (16, 0, 14)], 3.0, col, M_verde, lados=10); t.parent = e
    return e


def tache(name, col):
    e = vacio(name, (0, 0, 0), col)
    for k, pts in enumerate(([(-12, 0, -12), (12, 0, 12)], [(-12, 0, 12), (12, 0, -12)])):
        t = tubo(f'{name}_{k}', pts, 3.0, col, M_tache, lados=10); t.parent = e
    return e
