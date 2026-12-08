# BIBLIOTECA DEL CANAL · la lista de todo lo que hay. De aquí salen CATALOGO.md y las fotos de catalogo/.
# Cada pieza: (clave, módulo, llamada de ejemplo, video donde nació, para qué sirve / cómo se anima)
# En la llamada: n = el nombre que llevará el objeto, col = la colección. Lo demás sale del módulo.
# Al agregar una pieza nueva a la biblioteca, se apunta aquí y se corre tools/catalogo.py.
GAS, TAL = 'La gasolina de tu carro', 'Las chispas de tu taladro'

PIEZAS = [
    # ---- motor de gasolina y el camino de la gasolina
    ('motor_en_corte', 'piezas_gasolina', "motor(n, col)", GAS, 'Motor de un cilindro en corte. Se anima con z_perno, ang_biela, alza_admision y alza_escape (grados del cigüeñal).'),
    ('bujia', 'piezas_gasolina', "bujia(n, col)", GAS, ''),
    ('inyector', 'piezas_gasolina', "inyector(n, col)", GAS, ''),
    ('tanque_en_corte', 'piezas_gasolina', "tanque(n, col)", GAS, 'd["gasolina"].scale.z = nivel en mm; el flotador sigue el nivel.'),
    ('catalizador', 'piezas_gasolina', "catalizador(n, col)", GAS, ''),
    ('carro', 'piezas_gasolina', "carro(n, col, interior=False)", GAS, 'Escala 1:8 (50 cm). d["llantas"] giran sobre Y.'),
    ('carro_fantasma', 'piezas_gasolina', "carro(n, col, m_cuerpo=M_fantasma)", GAS, 'El mismo carro transparente, con tanque, línea de gasolina, motor y escape a la vista.'),
    ('botella_1_litro', 'piezas_gasolina', "garrafa(n, col)", GAS, 'letrero="1 L" se puede cambiar.'),
    ('banco_de_motor', 'piezas_gasolina', "base_motor(n, col)", GAS, ''),
    # ---- ejemplos de casa (gasolina)
    ('balanza', 'ejemplos_gasolina', "balanza(n, col)", GAS, 'd["brazo"] se ladea sobre Y.'),
    ('atomizador_perfume', 'ejemplos_gasolina', "atomizador(n, col)", GAS, 'd["cabeza"] se aprieta.'),
    ('jeringa', 'ejemplos_gasolina', "jeringa(n, col)", GAS, 'd["embolo"] se jala hacia +X; d["liquido"] crece con scale.x.'),
    ('pedales_bici', 'ejemplos_gasolina', "pedalier(n, col)", GAS, 'd["giro"] gira sobre Y.'),
    ('bascula_cocina', 'ejemplos_gasolina', "bascula(n, col)", GAS, 'd["pantalla"] es el punto donde van los números.'),
    # ---- motor eléctrico y taladro
    ('pila_aa', 'piezas_taladro', "pila(n, col)", TAL, ''),
    ('iman_barra', 'piezas_taladro', "iman(n, col)", TAL, 'El rojo del polo norte es el color real del imán de escuela.'),
    ('soporte_con_buje', 'piezas_taladro', "soporte(n, col)", TAL, ''),
    ('eje', 'piezas_taladro', "eje(n, col)", TAL, ''),
    ('bobina', 'piezas_taladro', "bobina(n, col, mat_corriente('cobre_' + n))", TAL, 'Con mat_corriente y corre() se ve pasar la corriente.'),
    ('conmutador', 'piezas_taladro', "conmutador(n, col)", TAL, ''),
    ('armadura', 'piezas_taladro', "armadura(n, col)", TAL, ''),
    ('puntas_al_conmutador', 'piezas_taladro', "puntas_al_conmutador(n, col)", TAL, ''),
    ('escobilla_de_alambre', 'piezas_taladro', "escobilla_alambre(n, col)", TAL, ''),
    ('escobilla_de_carbon', 'piezas_taladro', "escobilla(n, col)", TAL, 'desgaste(carbon, resorte, claves) la va gastando.'),
    ('estator', 'piezas_taladro', "estator(n, col, mat_corriente('cobre_campo_' + n, hilos=40, paso=0.02, fuerza=7.0))", TAL, ''),
    ('mandril_con_broca', 'piezas_taladro', "mandril(n, col)", TAL, 'Gira sobre X.'),
    ('taladro', 'piezas_taladro', "taladro(n, col)", TAL, 'Carcasa alrededor del motor; d["tapa"] se quita.'),
    # ---- ejemplos de casa (taladro)
    ('munieco_madera', 'ejemplos_taladro', "munieco(n, col, M_azul)", TAL, ''),
    ('cuerda_con_muniecos', 'ejemplos_taladro', "cuerda(n, col)", TAL, ''),
    ('columpio', 'ejemplos_taladro', "columpio(n, col)", TAL, 'El pivote se gira sobre Y para mecerlo. Los tubos son rojos: cambiarles el color antes de usarlo.'),
    ('carrito_juguete', 'ejemplos_taladro', "carrito(n, col)", TAL, 'Es rojo: cambiarle el color antes de usarlo.'),
    ('embudo_con_vaso', 'ejemplos_taladro', "embudo(n, col)", TAL, 'gotas(n, col, padre, t0, t1) le echa agua.'),
    ('lapiz', 'ejemplos_taladro', "lapiz(n, col)", TAL, ''),
    ('pared_con_contacto', 'ejemplos_taladro', "pared_enchufe(n, col)", TAL, ''),
    ('clavija_con_cable', 'ejemplos_taladro', "clavija(n, col)", TAL, ''),
    ('aspiradora', 'ejemplos_taladro', "aspiradora(n, col)", TAL, 'El cuerpo es rojo: cambiarle el color antes de usarla (el rojo no va en el canal).'),
    # ---- manos, marcas y efectos
    ('dedo', 'ayudas', "dedo(n, col)", 'El hoyito de tu lata', 'orienta(dedo, hacia, uña) lo apunta.'),
    ('mano_de_piel', 'mano_piel', "mano(n, col, pose='abierta', largo_brazo=180)", 'La esquina sin escuadra', 'Mano derecha de una sola piel con su manga. Poses en POSES (abierta, empuja, agarra, puno, pinza_puno, pinza_alta, llave, placa). Para agarrar algo, mejor mano_que_agarra.'),
    ('mano_que_agarra', 'manos', "nueva_mano(n, 8.0, col, largo_brazo=180)", 'El candado de maleta', 'Hecha al grueso de lo que sostiene (8 mm aquí). agarra(m, punto, eje, brazo, estorbos) la acomoda sin atravesar nada y revisa_manos() lo vuelve a medir ya animado.'),
    ('flecha', 'ayudas', "flecha3d(n, (0, 0, 0), (0, 0, 1), 60, col, mat_luz('flecha_' + n, AMARILLO, 3.2), grueso=1.6)", TAL, 'animacion.flecha() la hace crecer y la esconde sola.'),
    ('flecha_curva', 'ayudas', "flecha_curva(n, 30, 20, 300, (0, 0, 0), col, mat_luz('flechac_' + n, AMARILLO, 3.2), grueso=1.6, eje='y')", TAL, ''),
    ('numero', 'formas', "numero(n, '10', 40, (0, 0, 0), col, None, rot=(1.5708, 0, 0), extrude=1.0)", GAS, ''),
    ('palomita', 'formas', "palomita(n, col)", GAS, ''),
    ('tache', 'formas', "tache(n, col)", TAL, 'Azul pizarra (el del taladro era rojo).'),
    ('flujo', 'formas', "flujo(n, [(0, 0, 0), (40, 0, 30), (90, 0, 34), (140, 0, 0)], [(0.0, 9.0)], 10, 5.0, mat_alfa('gota_' + n, (1.0, 0.55, 0.05), 0.9, rough=0.1, luz=1.6), 1.6, col)", GAS, 'Bolitas que recorren un camino: gasolina, aire, gases, calor, agua.', 45),
    ('chispas', 'ayudas', "chispero(n, None, (0, 0, 20), [(0.0, 9.0, 1.2)], col, n=8, radio=10.0, tam=2.4, luz=0.25, dir_=(0, -0.6, 1))", TAL, 'Chispitas azules que saltan durante sus tramos, con su luz.', 12),
]

# Ayudas que no son piezas (no llevan foto): dónde están y para qué.
AYUDAS = [
    ('comun_escena', 'nueva_escena, mat, mat_vidrio, mat_madera, lathe, box, cylinder, cut / cortador / aplicar_cortes (cortes con booleanos), mesa_y_cuarto, key, visible_ranges, entra, osc, planos, ancla, exportar_etiquetas'),
    ('comun_render', 'argumentos, configurar_render (Cycles en la GPU, 1440x2560 en final), guardar_y_renderizar'),
    ('ayudas', 'mat_luz, mat_corriente + corre (corriente que se ve correr), brillo, revol, tubo, suave, curva2d, caja, cil, toro, esfera, helice, ver, gira, mueve, escala, aparece, orienta, giro_continuo, texto3d, luz_tramos'),
    ('formas', 'mat_alfa (transparente barato), mat_gas (gas animable), mat_panal, arco, perfil_xz (pieza recortada de un contorno), prisma_y, prisma_z'),
    ('animacion', 'Voz (tiempos sacados de words.json), punto_de, camara / plano / revisar_planos (cámaras por ancho), piso_hasta_la_camara, resaltar, flecha, esconder, Giro (línea de tiempo), Claves (hornear cuadro por cuadro)'),
]

# Piezas de videos viejos que todavía viven dentro de su animar.py (un solo archivo largo). Se pasan a la biblioteca cuando se necesiten.
PENDIENTES = [
    ('lata de refresco (con lengüeta, tapa que se abre, líquido y etiqueta)', 'hoyito-lata/animar.py', 'lata, lengueta_nueva, tapa_abierta, lata_logo, liquido_medio'),
    ('popote, clavo, llave del domo, tapitas regadas', 'hoyito-lata/animar.py', 'mat_popote, clavo, llave_domo, regar_tapitas'),
    ('máquina de garra, peluches, moneda, palanca y botón', 'garra-peluches/animar.py', 'peluche, moneda, palanca_a, apretar_boton'),
    ('bocina con caja de madera, cono, imán y bobina', 'agujero-bocina/bocina.py', 'todo el archivo (se corre aparte y guarda bocina.blend)'),
    ('enchufe de pared, clavija de tres patas y tierra física', 'enchufe-prueba-movimiento y tierra-fisica', 'están en JavaScript (motor viejo); hay que rehacerlos en Blender'),
]
