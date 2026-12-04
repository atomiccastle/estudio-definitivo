# POLY HAVEN · fondos de luz (HDRI), texturas y modelos escaneados de cosas reales, gratis y libres de derechos (CC0:
# se pueden usar en videos con ganancias, sin dar crédito). Se bajan una sola vez a _biblioteca/polyhaven/<tipo>/<id>/
# y de ahí los usan todos los videos. Empezado el 29-nov-2026.
#
# En Blender (después de nueva_escena()):
#   import polyhaven as PH
#   PH.cielo_hdri('studio_small_09')                       # luz y reflejos de un cuarto de verdad
#   PH.cielo_hdri('studio_small_09', solo_luz=True)        # igual, pero la cámara sigue viendo el fondo de antes
#   m = PH.material_pbr('oak_veneer_01', escala=2.0)       # madera, metal, plástico, tela… de foto (sin UV: se proyecta en caja)
#   objs = PH.traer_modelo('wooden_table_02', col)          # un modelo escaneado, con sus texturas
#
# Desde la terminal (Python de los videos o el de Blender):
#   python polyhaven.py buscar textures wood         # lista ids (tipo: hdris, textures, models)
#   python polyhaven.py bajar textures oak_veneer_01 2k
#
# La API pide que el programa diga su nombre (User-Agent). No pide claves. Las fotos de ejemplo y el logo de Poly Haven
# NO son libres: no se ponen en los videos (solo los archivos que se bajan aquí).
import os, sys, json, hashlib, urllib.request, urllib.parse

API = 'https://api.polyhaven.com'
AGENTE = 'blender-biblioteca-polyhaven/1.0'
CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'polyhaven')
TIPOS = ('hdris', 'textures', 'models')
# Los mapas de una textura que usa material_pbr (nombre en la API → para qué). Se baja el primero que exista de cada fila.
MAPAS = {'color': ('Diffuse', 'diff'), 'rugosidad': ('Rough', 'rough'), 'normal': ('nor_gl',), 'relieve': ('Displacement', 'disp'),
         'metal': ('Metal', 'metal'), 'arm': ('arm',)}


def _pide(ruta):
    req = urllib.request.Request(API + ruta, headers={'User-Agent': AGENTE})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


def _baja(url, destino, md5=None):
    """Baja un archivo si no está (o si su md5 no cuadra). Escribe primero a .parcial: un corte no deja archivos rotos."""
    if os.path.exists(destino) and (not md5 or hashlib.md5(open(destino, 'rb').read()).hexdigest() == md5):
        return destino
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    req = urllib.request.Request(url, headers={'User-Agent': AGENTE})
    with urllib.request.urlopen(req, timeout=300) as r, open(destino + '.parcial', 'wb') as f:
        while True:
            b = r.read(1 << 20)
            if not b: break
            f.write(b)
    if md5 and hashlib.md5(open(destino + '.parcial', 'rb').read()).hexdigest() != md5:
        os.remove(destino + '.parcial'); raise RuntimeError('Poly Haven: el archivo llegó dañado: ' + url)
    os.replace(destino + '.parcial', destino)
    return destino


def buscar(tipo='textures', texto=None, categoria=None):
    """[(id, nombre, categorías)] de Poly Haven. texto busca en el id, el nombre, las categorías y las etiquetas."""
    if tipo not in TIPOS: raise ValueError('tipo: ' + ', '.join(TIPOS))
    q = {'type': tipo}
    if categoria: q['categories'] = categoria
    todos = _pide('/assets?' + urllib.parse.urlencode(q))
    t = (texto or '').lower()
    out = []
    for k, v in todos.items():
        hay = ' '.join([k, v.get('name', '')] + v.get('categories', []) + v.get('tags', [])).lower()
        if not t or all(p in hay for p in t.split()): out.append((k, v.get('name', k), v.get('categories', [])))
    return sorted(out)


def _elige(formatos, preferidos):
    for f in preferidos:
        if f in formatos: return formatos[f]
    return None


def bajar(tipo, id_, res='2k'):
    """Baja un HDRI, una textura o un modelo y devuelve {archivo o mapas, carpeta}. Si ya está bajado, no vuelve a bajarlo."""
    if tipo not in TIPOS: raise ValueError('tipo: ' + ', '.join(TIPOS))
    dir_ = os.path.join(CARPETA, tipo, id_)
    hecho = os.path.join(dir_, 'bajado_' + res + '.json')
    if os.path.exists(hecho): return json.load(open(hecho, encoding='utf-8'))
    files = _pide('/files/' + urllib.parse.quote(id_))
    def de(arbol, preferidos):
        if not arbol: return None
        r = arbol.get(res) or arbol.get('2k') or arbol.get('1k') or next(iter(arbol.values()))
        return _elige(r, preferidos)
    out = {'tipo': tipo, 'id': id_, 'res': res, 'carpeta': dir_}
    if tipo == 'hdris':
        f = de(files.get('hdri'), ('hdr', 'exr'))
        if not f: raise RuntimeError('Poly Haven: ' + id_ + ' no tiene HDRI')
        out['archivo'] = _baja(f['url'], os.path.join(dir_, os.path.basename(f['url'])), f.get('md5'))
    elif tipo == 'textures':
        out['mapas'] = {}
        for uso, nombres in MAPAS.items():
            if uso == 'arm' and 'rugosidad' in out['mapas']: continue   # ya tiene rugosidad suelta: el combinado no hace falta
            for n in nombres:
                f = de(files.get(n), ('jpg', 'png', 'exr'))
                if f:
                    out['mapas'][uso] = _baja(f['url'], os.path.join(dir_, os.path.basename(f['url'])), f.get('md5')); break
        if 'color' not in out['mapas']: raise RuntimeError('Poly Haven: ' + id_ + ' no tiene color (¿es una textura?)')
    else:
        f = de(files.get('blend'), ('blend',))
        if not f: raise RuntimeError('Poly Haven: ' + id_ + ' no tiene archivo .blend')
        out['archivo'] = _baja(f['url'], os.path.join(dir_, os.path.basename(f['url'])), f.get('md5'))
        for rel, g in (f.get('include') or {}).items():   # sus texturas, en las carpetas que el .blend espera
            _baja(g['url'], os.path.join(dir_, *rel.split('/')), g.get('md5'))
    json.dump(out, open(hecho, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out


# ---------------------------------------------------------------- en Blender
def cielo_hdri(id_, fuerza=1.0, giro=0.0, res='2k', solo_luz=False):
    """El cielo de la escena con un HDRI: luz suave y reflejos de un lugar real (lo que más ayuda a que el metal, el vidrio
    y el plástico se vean de foto). giro en grados. solo_luz=True: alumbra y se refleja, pero la cámara sigue viendo
    el color del cielo de antes (por ejemplo el del cuarto de mesa_y_cuarto())."""
    import bpy, math
    f = bajar('hdris', id_, res)['archivo']
    sc = bpy.context.scene
    viejo = sc.world.node_tree.nodes.get('Background').inputs['Color'].default_value[:] if sc.world and sc.world.use_nodes and sc.world.node_tree.nodes.get('Background') else (0.22, 0.21, 0.20, 1)
    w = bpy.data.worlds.new('hdri_' + id_); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value[2] = math.radians(giro)
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(f, check_existing=True)
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = fuerza
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    if solo_luz:
        fondo = nt.nodes.new('ShaderNodeBackground'); fondo.inputs['Color'].default_value = viejo
        fondo.inputs['Strength'].default_value = sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value if sc.world and sc.world.node_tree.nodes.get('Background') else 0.6
        lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
        nt.links.new(bg.outputs['Background'], mx.inputs[1]); nt.links.new(fondo.outputs['Background'], mx.inputs[2])
        nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
    else:
        nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    sc.world = w
    return w


def material_pbr(id_, nombre=None, escala=1.0, res='2k', relieve=0.3, color=None):
    """Material de foto con las texturas de Poly Haven (color, rugosidad, normal, relieve, metal). Se proyecta en caja con
    las coordenadas del objeto, así sirve en las piezas hechas con código aunque no tengan UV. escala: repeticiones por metro.
    color (r, g, b) opcional: multiplica el color de la textura (para teñirla con la paleta del canal)."""
    import bpy
    d = bajar('textures', id_, res)['mapas']
    m = bpy.data.materials.new(nombre or 'ph_' + id_); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (escala, escala, escala)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    def imagen(uso, datos=True):
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(d[uso], check_existing=True)
        im.projection = 'BOX'; im.projection_blend = 0.25
        if datos: im.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        return im
    col = imagen('color', datos=False)
    if color:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        nt.links.new(col.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*color, 1)
        nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    else:
        nt.links.new(col.outputs['Color'], b.inputs['Base Color'])
    if 'arm' in d and 'rugosidad' not in d:   # ambiente, rugosidad y metal juntos en un solo archivo
        arm = imagen('arm'); sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(arm.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'], b.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], b.inputs['Metallic'])
    else:
        if 'rugosidad' in d: nt.links.new(imagen('rugosidad').outputs['Color'], b.inputs['Roughness'])
        if 'metal' in d: nt.links.new(imagen('metal').outputs['Color'], b.inputs['Metallic'])
    normal = None
    if 'normal' in d:
        nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(imagen('normal').outputs['Color'], nm.inputs['Color']); normal = nm.outputs['Normal']
    if relieve and 'relieve' in d:   # relieve barato (bump), sin subdividir la pieza
        bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = relieve; bu.inputs['Distance'].default_value = 0.002
        nt.links.new(imagen('relieve').outputs['Color'], bu.inputs['Height'])
        if normal: nt.links.new(normal, bu.inputs['Normal'])
        normal = bu.outputs['Normal']
    if normal: nt.links.new(normal, b.inputs['Normal'])
    return m


def traer_modelo(id_, col=None, res='1k'):
    """Trae un modelo escaneado (con sus texturas) a la escena. Devuelve sus objetos; los sin papá quedan colgados de un
    vacío '<id>' (el que se mueve y se escala). Los modelos de Poly Haven ya vienen en metros."""
    import bpy
    f = bajar('models', id_, res)['archivo']
    with bpy.data.libraries.load(f, link=False, relative=False) as (de, a):
        a.objects = list(de.objects)
    col = col or bpy.context.scene.collection
    raiz = bpy.data.objects.new(id_, None); col.objects.link(raiz)
    objs = []
    for o in a.objects:
        if o is None or o.type in ('CAMERA', 'LIGHT'): continue
        col.objects.link(o); objs.append(o)
        if o.parent is None: o.parent = raiz
    bpy.ops.file.make_paths_absolute()
    return [raiz] + objs


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if len(a) >= 2 and a[0] == 'buscar':
        for k, n, c in buscar(a[1], ' '.join(a[2:]) or None): print(k.ljust(34), n, '-', ', '.join(c))
    elif len(a) >= 3 and a[0] == 'bajar':
        print(json.dumps(bajar(a[1], a[2], a[3] if len(a) > 3 else '2k'), ensure_ascii=False, indent=1))
    else:
        print(__doc__ or 'uso: polyhaven.py buscar <tipo> [texto] | bajar <tipo> <id> [res]')
