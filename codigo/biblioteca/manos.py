# Manos que agarran sin atravesar nada (de «El candado de maleta», 7-dic-2026).
# Notas de ese borrador: el guante atravesado por la llave, la mano enterrada en la mesa, las manos que traspasaban el candado. Antes había
# una sola mano (la pinza, que junta las dos yemas) copiada en todos lados y puesta a ojo. Ahora:
#   1. nueva_mano(): una mano hecha para lo que sostiene (el hueco entre el índice y el pulgar es el grueso de la pieza, medido en la malla).
#   2. agarra(): la pinza queda en la pieza y la mano gira alrededor de ella hasta la postura que NO atraviesa nada (malla contra malla).
#   3. revisa_manos(): con todo ya animado, vuelve a medir en los cuadros donde algo se mueve. Un ATRAVIESA se corrige antes del borrador.
# Uso (ejemplo real: candado-de-maleta/animar.py, busca «nueva_mano» y «agarra»):
#   import manos as MN
#   m = MN.nueva_mano('mano_de_la_llave', 5.5, COL, guante=M['guante'], manga=M['tela_c'], muneca=-75.0)
#   MN.agarra(m, punto, eje_indice_a_pulgar, hacia_donde_va_el_brazo, [la_llave, el_candado, la_mesa]); m['raiz'].parent = la_llave
#   MN.MANOS.append(('la de la llave', m, [el_candado, la_mesa], [(1, 0.2), (1, 0.6)]))      # (escena, parte de la escena) a revisar
#   …al final, ya animado: MN.revisa_manos(lambda n, u: fr(U(n, u)))
import os, math
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from ayudas import actualizar, todos
import mano_piel as MP

DE_MANO = set()                                   # los nombres de todo lo que es parte de una mano
MANOS = []                                        # (nombre, mano, estorbos, [(escena, u), …]) para revisa_manos()


def _mallas(objs, manos=True):
    """Vértices (en el mundo) y caras de esas piezas con todo lo que llevan pegado, ya con sus modificadores, en el cuadro en que se esté.
    manos=False: sin las manos que cuelguen de ellas (una mano no es estorbo de sí misma ni de otra que ocupa su lugar en otra escena)."""
    actualizar(); dg = bpy.context.evaluated_depsgraph_get(); vs, ps = [], []
    for o in objs:
        for x in todos(o):
            if x.type != 'MESH' or (not manos and x.name in DE_MANO): continue
            e = x.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world.copy(); n = len(vs)
            vs += [mw @ v.co for v in me.vertices]; ps += [tuple(n + i for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    return vs, ps


def _arbol(objs, manos=True):
    vs, ps = _mallas(objs, manos)
    return BVHTree.FromPolygons(vs, ps) if ps else None


def cuerpo_de(m): return [o for o in m['raiz'].children_recursive if o.type == 'MESH' and (o.name.endswith('_piel') or o.name.endswith('_manga'))]


def nueva_mano(nombre, hueco, col, pose='pinza_puno', muneca=-55.0, guante=None, manga=None, largo_brazo=900):
    """Una mano que sostiene algo de `hueco` mm de grueso (poses de mano_piel.POSES: pinza_puno, pinza_alta para 14 mm o más, llave, placa…).
    Se arma, se mide el hueco que le quedó en la malla y, si no es el pedido, se rehace una vez con la diferencia.
    guante: material del guante (la piel se cambia por él). manga: material de la manga. muneca: grados que se dobla la muñeca
    (para que el antebrazo salga del cuadro). El hueco nunca baja de 3 mm: con menos, las dos yemas se pegan al remallar la piel."""
    hueco = max(3.0, hueco); abre = hueco - 0.87                     # al suavizar la piel, el hueco crece casi 0.9 mm
    for vuelta in range(2):
        m = MP.mano(nombre, col, pose, m_manga=manga, largo_brazo=largo_brazo, abre=abre, muneca_dobla=muneca)
        g = MP.pinza(m); sale = g['hueco'] * 1000
        if abs(sale - hueco) < 0.3 or vuelta: break
        for o in [m['raiz']] + list(m['raiz'].children_recursive): bpy.data.objects.remove(o, do_unlink=True)
        abre -= sale - hueco
    assert 0.5 * hueco < sale < hueco + 3, ('la pinza no quedó del grueso pedido', nombre, hueco, sale)
    if guante is not None:
        for o in m['raiz'].children_recursive:
            if o.type == 'MESH' and not o.name.endswith('_manga'): o.data = o.data.copy(); o.data.materials[0] = guante
    m['pinza'] = g; DE_MANO.update(o.name for o in [m['raiz']] + list(m['raiz'].children_recursive))
    print(f'MANO {nombre} · hueco pedido {hueco:.1f} mm, salió {sale:.2f}')
    return m


def agarra(m, punto, eje, brazo, estorbos, pasos=60):
    """Acomoda la mano m (todavía sin colgar de nada): el centro de su pinza en `punto` (metros del mundo), con el eje índice→pulgar a lo
    largo de `eje`. Prueba `pasos` giros alrededor de ese eje y se queda con el que no atraviesa ningún estorbo (mallas) y deja el antebrazo
    lo más cerca de `brazo`. Si ninguno queda limpio, avisa con ATRAVIESA y deja el que menos. Devuelve cuántas caras se enciman.
    Después de agarrar, cuelga la mano de la pieza (m['raiz'].parent = pieza, guardando su matriz) para que se muevan juntas."""
    raiz = m['raiz']; raiz.parent = None; raiz.matrix_world = Matrix.Identity(4)
    vs, ps = _mallas(cuerpo_de(m)); V = np.array([tuple(v) for v in vs])         # la mano en su propio sistema (su raíz está en el origen)
    g = m['pinza']; e_h, c_h, f_h = Vector(g['eje']), Vector(g['centro']), Vector(raiz['brazo'])
    A = Vector(eje).normalized(); R0 = e_h.rotation_difference(A).to_matrix(); otros = _arbol(estorbos, manos=False); mejor = None; tabla = []
    for k in range(pasos):
        R = Matrix.Rotation(2 * math.pi * k / pasos, 3, A) @ R0; t = Vector(punto) - R @ c_h
        n = len(BVHTree.FromPolygons((V @ np.array(R).T + np.array(t)).tolist(), ps).overlap(otros)) if otros else 0
        ang = (R @ f_h).angle(Vector(brazo)); tabla.append(n)
        if mejor is None or (n, ang) < mejor[:2]: mejor = (n, ang, R, t)
    if os.environ.get('AGARRE_VER'): print('AGARRE', raiz.name, 'caras encimadas en cada giro:', tabla)
    n, ang, R, t = mejor
    raiz.matrix_world = Matrix.Translation(t) @ R.to_4x4(); actualizar()
    print(f'AGARRE {raiz.name} · ' + ('no atraviesa nada' if not n else f'ATRAVIESA ({n} caras encimadas: {que_toca(m, estorbos)})') + f' · el antebrazo quedó a {math.degrees(ang):.0f}° del pedido')
    return n


def que_toca(m, estorbos):
    """Con qué piezas se encima la mano donde está ahora (las tres peores), para saber qué corregir."""
    a = _arbol(cuerpo_de(m)); cuenta = {}
    for o in estorbos:
        for x in todos(o):
            if x.type != 'MESH' or x.name in DE_MANO: continue
            dg = bpy.context.evaluated_depsgraph_get(); e = x.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world.copy()
            b = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear()
            k = len(a.overlap(b))
            if k: cuenta[x.name] = k
    return ', '.join(f'{k} {v}' for k, v in sorted(cuenta.items(), key=lambda kv: -kv[1])[:3])


def revisa_manos(cuadro_de, ultimo=None):
    """Con todo ya animado: en cada (escena, u) apuntado en MANOS, ¿la mano atraviesa algo? cuadro_de(n, u) da el número de cuadro.
    Lo que diga ATRAVIESA se corrige antes del borrador. Devuelve cuántos cuadros salieron mal."""
    sc = bpy.context.scene; malos = 0
    for nombre, m, estorbos, donde_ in MANOS:
        for n, u in donde_:
            f = cuadro_de(n, u); f = min(ultimo, f) if ultimo else f
            sc.frame_set(f); a, b = _arbol(cuerpo_de(m)), _arbol(estorbos, manos=False); k = len(a.overlap(b)) if a and b else 0
            if k: malos += 1; print(f'MANO {nombre} · escena {n}, cuadro {f}: ATRAVIESA ({k} caras encimadas: {que_toca(m, estorbos)})')
    print('MANOS REVISADAS:', 'ninguna atraviesa nada' if not malos else f'{malos} cuadros por corregir'); sc.frame_set(1)
    return malos
