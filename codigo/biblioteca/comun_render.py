# Ajustes de render que se repiten en todos los videos de Blender (sacados de agujero-bocina/animar.py).
# Cycles en la GPU (HIP, Radeon 780M). EEVEE no: en esta compu deja bloques negros.
#   from comun_render import argumentos, configurar_render, guardar_y_renderizar
import bpy, os, sys

from comun_escena import HERE          # la carpeta del video, no la de la biblioteca


def argumentos():
    """Lee lo que va después de '--':  [borrador|final] [cuadro_inicial] [cuadro_final]
    Sin cuadros: solo guarda el .blend. cuadro_final 0 (o sin poner con cuadro_inicial) = hasta el último cuadro."""
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    modo = a[0] if a else 'borrador'
    if modo not in ('borrador', 'final'):
        raise SystemExit(f'Modo desconocido: {modo} (usa borrador o final)')
    f0 = int(a[1]) if len(a) > 1 else None
    f1 = int(a[2]) if len(a) > 2 else 0
    return modo, f0, f1


def configurar_render(modo='borrador', vidrio=False, pct_borrador=37, carpeta=None, barrido=False):
    """Cycles: 8 muestras adaptativas (umbral 0.08), OIDN, rebotes cortos, datos persistentes, AgX,
    1440x2560 en final y pct_borrador % en borrador, PNG sin sobrescribir y con marcadores (se puede repartir y reanudar).
    vidrio=True sube los rebotes de transmisión (vidrio, agua): con 3 el vidrio se ve oscuro.
    barrido=True: el barrido de movimiento también sale en el borrador (videos con movimiento.py), para revisar lo mismo que se va a publicar."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'HIP'; prefs.get_devices()
    if hasattr(prefs, 'use_hiprt'): prefs.use_hiprt = False   # medido el 3-dic-2026: sin HIP-RT la 780M tarda menos (borrador 2.0 → 0.9 s por cuadro; final 10.9 → 8.5) y la imagen es la misma
    for d in prefs.devices: d.use = d.type == 'HIP'
    if not any(d.use for d in prefs.devices): print('AVISO: no encontré la GPU HIP, va a renderizar con el CPU')
    c = sc.cycles
    c.device = 'GPU'; c.samples = 8; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.08
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    for k, v in (('denoising_use_gpu', True), ('denoising_prefilter', 'FAST')):
        try: setattr(c, k, v)
        except Exception: pass
    c.max_bounces = 8 if vidrio else 3
    c.diffuse_bounces = 1; c.glossy_bounces = 1
    c.transmission_bounces = 8 if vidrio else 3
    c.transparent_max_bounces = 8; c.volume_bounces = 0
    c.caustics_reflective = False; c.caustics_refractive = False
    c.blur_glossy = 0.5; c.sample_clamp_indirect = 8.0   # 23-nov: menos chispitas que parpadean en el metal
    sc.render.use_persistent_data = True
    # color de foto
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Base Contrast'   # luz suave (22-nov-2026): sin contraste de cine
    except Exception: pass
    sc.render.film_transparent = False
    # tamaño: final nunca menos de 1440x2560 (9:16)
    sc.render.resolution_x, sc.render.resolution_y = 1440, 2560
    sc.render.resolution_percentage = 100 if modo == 'final' else pct_borrador
    sc.render.use_motion_blur = modo == 'final' or barrido
    sc['barrido'] = bool(barrido)         # lo lee tools/render_planos.py
    # salida: frames_<modo>/f_0001.png ...
    sc.render.image_settings.file_format = 'PNG'
    out_dir = carpeta or os.path.join(HERE, 'frames_' + modo); os.makedirs(out_dir, exist_ok=True)
    sc.render.filepath = os.path.join(out_dir, 'f_')
    sc.render.use_overwrite = False; sc.render.use_placeholder = True
    return out_dir


def guardar_y_renderizar(blend='animacion.blend', f0=None, f1=0):
    """Guarda el .blend (para abrirlo y moverse por la línea de tiempo) y, si hay cuadros, los renderiza."""
    sc = bpy.context.scene
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, os.environ.get('ANIM_BLEND', blend)))
    print('GUARDADO', blend)
    if f0 is None: return
    fin = sc.frame_end
    sc.frame_start = max(1, f0); sc.frame_end = min(f1, fin) if f1 else fin
    print('RENDER', sc.frame_start, '-', sc.frame_end, f'({sc.render.resolution_x * sc.render.resolution_percentage // 100}x'
          f'{sc.render.resolution_y * sc.render.resolution_percentage // 100})', flush=True)
    bpy.ops.render.render(animation=True)
    print('RENDER LISTO', sc.frame_start, sc.frame_end)


def usar_cpu(hilos=None):
    """Para las miniaturas mientras corre el render final: Cycles en el procesador (la tarjeta de video sigue con el render).
    Se llama después de configurar_render('final', ...). hilos: cuántos hilos del procesador (por omisión, la mitad)."""
    sc = bpy.context.scene
    sc.cycles.device = 'CPU'
    try: sc.cycles.denoising_use_gpu = False
    except Exception: pass
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = max(1, int(hilos or (os.cpu_count() or 2) // 2))
    sc.render.use_persistent_data = False   # una escena aparte: no comparte memoria con el render
    print('CPU', sc.render.threads, 'hilos', flush=True)


def render_cuadros(cuadros, carpeta, nombre='f_'):
    """Renderiza solo esos cuadros (lista de números) a carpeta/f_NNNN.png, con los ajustes que ya tenga la escena."""
    sc = bpy.context.scene
    os.makedirs(carpeta, exist_ok=True)
    salida = []
    for f in cuadros:
        sc.frame_set(int(f))
        sc.render.filepath = os.path.join(carpeta, f'{nombre}{int(f):04d}.png')
        bpy.ops.render.render(write_still=True)
        salida.append(sc.render.filepath)
        print('CUADRO', f, sc.render.filepath, flush=True)
    return salida
