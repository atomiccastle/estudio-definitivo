# BIBLIOTECA DEL CANAL · formas y materiales generales que nacieron dentro de las piezas de la gasolina:
# materiales que dejan ver a través, piezas recortadas de un contorno, prismas, «cosas que fluyen», números y marcas.
#   from formas import *        (después de nueva_escena())
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
from ayudas import *

def mat_alfa(name, color, alfa, rough=0.15, luz=0.0):
    """Material que deja ver a través (plástico transparente, líquido, gas). Barato: no usa vidrio de verdad."""
    m, nt, b = nodes_mat(name)
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Alpha'].default_value = alfa
    if luz:
        b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = luz
    return m


def mat_gas(name):
    """La mezcla dentro del cilindro: color, qué tanto se ve y qué tanto brilla se animan cuadro por cuadro."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    col = nt.nodes.new('ShaderNodeRGB'); col.name = 'color'; col.outputs[0].default_value = (0.5, 0.7, 1.0, 1)
    alfa = nt.nodes.new('ShaderNodeValue'); alfa.name = 'alfa'; alfa.outputs[0].default_value = 0.0
    luz = nt.nodes.new('ShaderNodeValue'); luz.name = 'luz'; luz.outputs[0].default_value = 1.0
    ruido = nt.nodes.new('ShaderNodeTexNoise'); ruido.inputs['Scale'].default_value = 55.0; ruido.inputs['Detail'].default_value = 3
    tc = nt.nodes.new('ShaderNodeTexCoord'); fase = nt.nodes.new('ShaderNodeValue'); fase.name = 'fase'
    suma = nt.nodes.new('ShaderNodeVectorMath'); suma.operation = 'ADD'
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(fase.outputs[0], comb.inputs['Z']); nt.links.new(tc.outputs['Object'], suma.inputs[0]); nt.links.new(comb.outputs[0], suma.inputs[1])
    nt.links.new(suma.outputs[0], ruido.inputs['Vector'])
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY_ADD'; m1.inputs[1].default_value = 0.7; m1.inputs[2].default_value = 0.65
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.use_clamp = True
    nt.links.new(ruido.outputs['Fac'], m1.inputs[0]); nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(alfa.outputs[0], m2.inputs[1])
    nt.links.new(col.outputs[0], em.inputs['Color']); nt.links.new(luz.outputs[0], em.inputs['Strength'])
    nt.links.new(m2.outputs[0], mix.inputs['Fac']); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    sin_luz(m)
    return m


def mat_panal(name='panal_ceramica'):
    """La cerámica del catalizador: crema con canalitos cuadrados (se ven como rayas en el corte y como rejilla en la punta)."""
    m, nt, b = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    def rayas(sal):
        a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = 1.0 / 0.0045; a.inputs[2].default_value = 0.36   # el corte cae en y = 0: sin este corrimiento las rayas parpadean
        f = nt.nodes.new('ShaderNodeMath'); f.operation = 'FRACT'; g = nt.nodes.new('ShaderNodeMath'); g.operation = 'LESS_THAN'; g.inputs[1].default_value = 0.72
        nt.links.new(sep.outputs[sal], a.inputs[0]); nt.links.new(a.outputs[0], f.inputs[0]); nt.links.new(f.outputs[0], g.inputs[0]); return g
    gy, gz = rayas('Y'), rayas('Z')
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; nt.links.new(gy.outputs[0], mx.inputs[0]); nt.links.new(gz.outputs[0], mx.inputs[1])
    ramp = nt.nodes.new('ShaderNodeMixRGB'); ramp.inputs[1].default_value = (0.80, 0.74, 0.60, 1); ramp.inputs[2].default_value = (0.10, 0.08, 0.06, 1)
    nt.links.new(mx.outputs[0], ramp.inputs['Fac']); nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8
    return m


def arco(cx, cz, r, a0, a1, n=16):
    return [(cx + r * math.cos(D2R(a0 + (a1 - a0) * i / n)), cz + r * math.sin(D2R(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def perfil_xz(name, lazos, col, m, grueso, bisel=0.4, y=0.0):
    """Pieza recortada de un contorno dibujado en el plano XZ (mm), con grueso (mm) a lo largo de Y, centrada en y."""
    c = curva2d(name + '_c', lazos, col, m, alto=max(0.01, grueso / 2 - bisel), bisel=bisel)
    actualizar(); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(c.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(c, do_unlink=True)
    me.transform(Matrix.Translation((0, y * MM, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if not me.materials: me.materials.append(m)
    try: o.modifiers.new('suave', 'SMOOTH_BY_ANGLE')
    except Exception: pass
    return o


def prisma_y(name, tri, y0, y1, col, m):
    """Prisma: un polígono del plano XZ (mm) estirado de y0 a y1."""
    bm = bmesh.new()
    a = [bm.verts.new((x * MM, y0 * MM, z * MM)) for x, z in tri]; b = [bm.verts.new((x * MM, y1 * MM, z * MM)) for x, z in tri]
    bm.faces.new(a); bm.faces.new(b[::-1]); n = len(tri)
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m); return o


def flujo(name, pts, tramos, n, r, m, dur, col, padre=None, disperso=2.0, r_fin=None, semilla=1, aplasta=1.0):
    """Bolitas que recorren un camino (pts en mm, locales a padre) una tras otra durante los tramos [(t0, t1)].
    Cada una tarda dur segundos en recorrerlo; van separadas parejo. r_fin: tamaño al llegar (crecen o se achican)."""
    rr = random.Random(semilla); P = [Vector(p) for p in pts]; M = len(P); objs = []
    largo = [0.0]
    for a, b in zip(P, P[1:]): largo.append(largo[-1] + (b - a).length)
    fr_ = [l / largo[-1] for l in largo]
    paso = dur + 2.0 / FPS
    for i in range(n):
        o = esfera(f'{name}_{i:02d}', r, (0, 0, 0), col, m, seg=10); o.visible_shadow = False
        if padre is not None: o.parent = padre
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=1); o.keyframe_insert('location', frame=1)
        off = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))) * disperso
        for t0, t1 in tramos:
            ts = t0 + (i / n) * paso
            while ts < t1 - 0.05:
                for j in range(M):
                    tj = ts + fr_[j] * dur
                    o.location = (P[j] + off * (0.4 + 0.6 * rr.random())) * MM; o.keyframe_insert('location', frame=fr(tj))
                    k = fr_[j]; s = (1 + ((r_fin / r) - 1) * k) if r_fin else 1.0
                    s *= min(1.0, k * 8 + 0.15)
                    o.scale = (s, s, s * aplasta); o.keyframe_insert('scale', frame=fr(tj))
                o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=fr(ts + dur) + 1)
                o.keyframe_insert('scale', frame=max(1, fr(ts) - 1))
                ts += paso
        for fc in fcurves_of(o):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        objs.append(o)
    return objs


def prisma_z(name, poli, z0, z1, col, m):
    """Prisma: un polígono del plano XY (mm) estirado de z0 a z1."""
    bm = bmesh.new(); a = [bm.verts.new((x * MM, y * MM, z0 * MM)) for x, y in poli]; b = [bm.verts.new((x * MM, y * MM, z1 * MM)) for x, y in poli]
    bm.faces.new(a[::-1]); bm.faces.new(b); n = len(poli)
    for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m); return o


_M = {}
def _m(k):
    """Materiales de las marcas, creados la primera vez que se piden."""
    if k not in _M or _M[k].name not in bpy.data.materials:
        _M[k] = {'numero': lambda: mat_luz('numero_display', AMARILLO, 3.0), 'verde': lambda: mat_luz('palomita_verde', (0.10, 0.75, 0.25), 1.6),
                 'tache': lambda: mat_luz('tache_azul', (0.10, 0.20, 0.55), 1.2)}[k]()
    return _M[k]


def numero(name, txt, tam, loc_mm, col, padre, rot=(0, 0, 0), m=None, extrude=0.3):
    """Número o texto corto en 3D (tam en mm), del amarillo del canal y con luz propia."""
    o = texto3d(name, txt, tam, loc_mm, col, m or _m('numero'), rot=rot, extrude=extrude)
    if padre is not None: o.parent = padre
    return o


def palomita(name, col, m=None):
    """Palomita (✓) de 30 mm, acostada en el plano XZ viendo a −Y."""
    piv = vacio(name, (0, 0, 0), col)
    a = tubo(name + '_t', [(-12, 0, 0), (-3, 0, -10), (14, 0, 13)], 2.6, col, m or _m('verde'), lados=10); a.parent = piv
    return piv


def tache(name, col, m=None):
    """Tache (✗) de 24 mm, en el plano XZ viendo a −Y. Azul pizarra: el rojo no se usa en el canal."""
    e = vacio(name, (0, 0, 0), col)
    for k, pts in enumerate(([(-12, 0, -12), (12, 0, 12)], [(-12, 0, 12), (12, 0, -12)])):
        t = tubo(f'{name}_{k}', pts, 3.0, col, m or _m('tache'), lados=10); t.parent = e
    return e


# ---------------------------------------------------------------- la marca del canal (logo + «TU CANAL»): va en algún objeto de CADA video
_MARCA = {}
_PROP = {'h': 400 / 1360, 'v': 1000 / 800, 'logo': 1.0}                      # alto / ancho de cada imagen de marca/
def _mat_marca(forma, luz=0.0):
    k = (forma, round(luz, 2)); m = _MARCA.get(k)
    if m is None or m.name not in bpy.data.materials:
        m, nt, b = nodes_mat('marca_canal_' + forma + ('_luz' if luz else ''))
        ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'marca', {'h': 'logo_nombre_h.png', 'v': 'logo_nombre_v.png', 'logo': 'logo.png'}[forma])
        tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(ruta, check_existing=True); tx.extension = 'EXTEND'
        nt.links.new(tx.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.35; b.inputs['Coat Weight'].default_value = 0.4
        if luz:
            nt.links.new(tx.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = luz
        _MARCA[k] = m
    return m


def calcomania_canal(name, col, ancho, forma='h', luz=0.0):
    """El logo y el nombre del canal en una calcomanía plana de `ancho` mm, parada y de frente a −Y. Origen: su centro.
    forma: 'h' logo y nombre en renglón (3.4 : 1), 'v' logo arriba y nombre abajo (4 : 5) o 'logo' solo el logo (1 : 1).
    luz: brillo propio (para un letrero encendido). Se pega 0.2 mm delante de una cara plana."""
    alto = ancho * _PROP[forma]; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    f = bm.faces.new([bm.verts.new((x * MM, 0, z * MM)) for x, z in ((-ancho / 2, -alto / 2), (ancho / 2, -alto / 2), (ancho / 2, alto / 2), (-ancho / 2, alto / 2))])
    for lp, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = q
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(_mat_marca(forma, luz))
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.visible_shadow = False; return o


def etiqueta_curva_canal(name, col, r, z0, ang=80.0, forma='h', n=24):
    """La marca del canal impresa sobre un cilindro de radio r (mm) con eje Z: una tira curva de `ang` grados centrada en el frente (−Y),
    que empieza en la altura z0 (mm). Su alto sale del ancho del arco. Para botellas, latas y tubos."""
    arco = r * D2R(ang); alto = arco * _PROP[forma]; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    aa = [D2R(-90 - ang / 2 + ang * i / n) for i in range(n + 1)]
    ab = [bm.verts.new((r * MM * math.cos(a), r * MM * math.sin(a), z0 * MM)) for a in aa]; ar = [bm.verts.new((v.co.x, v.co.y, (z0 + alto) * MM)) for v in ab]
    for i in range(n):
        f = bm.faces.new((ab[i], ab[i + 1], ar[i + 1], ar[i]))
        for lp, q in zip(f.loops, ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))): lp[uv].uv = q
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(_mat_marca(forma))
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.visible_shadow = False; return o
