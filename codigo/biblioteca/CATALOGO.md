# Catálogo de la biblioteca del canal

Hecho por `tools/hoja_catalogo.py` el 2026-12-07. No se edita a mano: la lista vive en `registro.py`.
46 piezas listas para traer. Hojas de fotos: `catalogo/hoja_0.jpg`, `catalogo/hoja_1.jpg`. Cómo se usa: `LEEME.md`.

## Motor de gasolina y el camino de la gasolina

Módulo `piezas_gasolina.py` (se trae con `import piezas_gasolina as PG`).

| Foto | Pieza | Se arma con | Tamaño en mm (x · y · z) | Devuelve | Notas |
|---|---|---|---|---|---|
| <img src="catalogo/motor_en_corte.jpg" width="110"> | **motor_en_corte**<br>de «La gasolina de tu carro» | `PG.motor(n, col)` | 388 · 107 · 493<br>43 objetos | dict: raiz, bloque, caja, carter, cabeza, multiple, tubo_escape, P_adm, P_esc, ciguenal, piston, piston_cuerpo, biela, guia_admision, valvula_admision, resorte_admision, leva_admision, guia_escape, valvula_escape, resorte_escape, leva_escape | Devuelve un dict con las piezas. Todas cuelgan de d['raiz'] (el centro del cigüeñal). Motor de un cilindro en corte. Se anima con z_perno, ang_biela, alza_admision y alza_escape (grados del cigüeñal). |
| <img src="catalogo/bujia.jpg" width="110"> | **bujia**<br>de «La gasolina de tu carro» | `PG.bujia(n, col)` | 19 · 21 · 76<br>7 objetos | el vacío del que cuelga todo | Bujía de verdad: aislador blanco con costillas, tuerca hexagonal, rosca, electrodo del centro y el de tierra en «J». El origen es la punta del electrodo del centro; la bujía sube por +z. |
| <img src="catalogo/inyector.jpg" width="110"> | **inyector**<br>de «La gasolina de tu carro» | `PG.inyector(n, col)` | 19 · 35 · 67<br>6 objetos | el vacío del que cuelga todo | Inyector de gasolina: punta con la boquilla, anillos de hule, cuerpo de acero, conector de plástico y entrada de arriba. El origen es la boquilla; el inyector sube por +z. |
| <img src="catalogo/tanque_en_corte.jpg" width="110"> | **tanque_en_corte**<br>de «La gasolina de tu carro» | `PG.tanque(n, col)` | 345 · 143 · 191<br>61 objetos | dict: raiz, casco, gasolina, bomba, motorcito, flotador, salida, alto, alto_in | Un tramo del tanque de plástico, en corte, con la gasolina y el módulo de la bomba adentro. Origen: el centro del fondo del tanque. Devuelve dict: raiz, gasolina (su escala z es el nivel), bomba, motorcito… d["gasolina"].scale.z = nivel en mm; el flotador sigue el nivel. |
| <img src="catalogo/catalizador.jpg" width="110"> | **catalizador**<br>de «La gasolina de tu carro» | `PG.catalizador(n, col)` | 300 · 53 · 105<br>3 objetos | dict: raiz, lata, panal, largo | Lata de acero inoxidable con un cono a cada lado, en corte, con el panal de cerámica adentro. Su eje es X; el origen, su centro. |
| <img src="catalogo/carro.jpg" width="110"> | **carro**<br>de «La gasolina de tu carro» | `PG.carro(n, col, interior=False)` | 518 · 214 · 175<br>47 objetos | dict: raiz, cuerpo, llantas | Carrito de 50 cm (escala 1:8) con el frente hacia +X. Origen: el piso, al centro. Devuelve dict: raiz, cuerpo, llantas, tanque, motor… Escala 1:8 (50 cm). d["llantas"] giran sobre Y. |
| <img src="catalogo/carro_fantasma.jpg" width="110"> | **carro_fantasma**<br>de «La gasolina de tu carro» | `PG.carro(n, col, m_cuerpo=M_fantasma)` | 521 · 200 · 175<br>38 objetos | dict: raiz, cuerpo, llantas, tanque, tanque_gas, bomba, motor, P_linea, P_escape, catalizador | Carrito de 50 cm (escala 1:8) con el frente hacia +X. Origen: el piso, al centro. Devuelve dict: raiz, cuerpo, llantas, tanque, motor… El mismo carro transparente, con tanque, línea de gasolina, motor y escape a la vista. |
| <img src="catalogo/botella_1_litro.jpg" width="110"> | **botella_1_litro**<br>de «La gasolina de tu carro» | `PG.garrafa(n, col)` | 84 · 85 · 216<br>4 objetos | el vacío del que cuelga todo | Botella de un litro con la gasolina a la vista (22 cm de alto), tapa negra y etiqueta. Origen: el centro de su base. letrero="1 L" se puede cambiar. |
| <img src="catalogo/banco_de_motor.jpg" width="110"> | **banco_de_motor**<br>de «La gasolina de tu carro» | `PG.base_motor(n, col)` | 300 · 190 · 33<br>7 objetos | el vacío del que cuelga todo | Banco de fierro donde se atornilla el motor de muestra. Origen: el piso; el centro del cigüeñal queda a `alto` mm. |

## Ejemplos de casa (gasolina)

Módulo `ejemplos_gasolina.py` (se trae con `import ejemplos_gasolina as EG`).

| Foto | Pieza | Se arma con | Tamaño en mm (x · y · z) | Devuelve | Notas |
|---|---|---|---|---|---|
| <img src="catalogo/balanza.jpg" width="110"> | **balanza**<br>de «La gasolina de tu carro» | `EG.balanza(n, col)` | 281 · 87 · 177<br>9 objetos | dict: raiz, brazo, plato_izq, plato_der | Balanza de dos platos. Origen: el centro de su base. Devuelve dict: raiz, brazo (se ladea sobre Y), plato_izq, plato_der. d["brazo"] se ladea sobre Y. |
| <img src="catalogo/atomizador_perfume.jpg" width="110"> | **atomizador_perfume**<br>de «La gasolina de tu carro» | `EG.atomizador(n, col)` | 52 · 30 · 104<br>6 objetos | dict: raiz, cabeza, boquilla | Frasco de perfume con atomizador. Origen: el centro de su base; rocía hacia +X. Devuelve dict: raiz, cabeza (se aprieta), boquilla. d["cabeza"] se aprieta. |
| <img src="catalogo/jeringa.jpg" width="110"> | **jeringa**<br>de «La gasolina de tu carro» | `EG.jeringa(n, col)` | 124 · 33 · 33<br>11 objetos | dict: raiz, embolo, liquido | Jeringa de 20 ml acostada sobre +X (la punta en el origen, viendo a −X). Devuelve dict: raiz, embolo (se jala hacia +X), liquido (escala x). d["embolo"] se jala hacia +X; d["liquido"] crece con scale.x. |
| <img src="catalogo/pedales_bici.jpg" width="110"> | **pedales_bici**<br>de «La gasolina de tu carro» | `EG.pedalier(n, col)` | 178 · 118 · 229<br>16 objetos | dict: raiz, largo, giro, pedales | Pedales de bici (a escala): plato, dos bielas y dos pedales. El eje va por Y. Devuelve dict: raiz, giro (gira sobre Y), pedales [2], largo. d["giro"] gira sobre Y. |
| <img src="catalogo/bascula_cocina.jpg" width="110"> | **bascula_cocina**<br>de «La gasolina de tu carro» | `EG.bascula(n, col)` | 170 · 202 · 30<br>3 objetos | dict: raiz, pantalla | Báscula de cocina con pantalla. Origen: el centro de su base; el plato queda a 30 mm. Devuelve dict: raiz, pantalla (punto para los números). d["pantalla"] es el punto donde van los números. |

## Motor eléctrico y taladro

Módulo `piezas_taladro.py` (se trae con `import piezas_taladro as PT`).

| Foto | Pieza | Se arma con | Tamaño en mm (x · y · z) | Devuelve | Notas |
|---|---|---|---|---|---|
| <img src="catalogo/pila_aa.jpg" width="110"> | **pila_aa**<br>de «Las chispas de tu taladro» | `PT.pila(n, col)` | 51 · 15 · 15<br>5 objetos | el vacío del que cuelga todo | Pila AA (Ø14.5 × 50.5), acostada sobre X: el polo + mira a +X. Con los colores del canal. |
| <img src="catalogo/iman_barra.jpg" width="110"> | **iman_barra**<br>de «Las chispas de tu taladro» | `PT.iman(n, col)` | 44 · 28 · 12<br>4 objetos | el vacío del que cuelga todo | Imán de barra de escuela: la mitad de arriba roja (N) y la de abajo azul (S). 44 × 28 × 12, centrado en su origen. El rojo del polo norte es el color real del imán de escuela. |
| <img src="catalogo/soporte_con_buje.jpg" width="110"> | **soporte_con_buje**<br>de «Las chispas de tu taladro» | `PT.soporte(n, col)` | 14 · 26 · 58<br>5 objetos | el vacío del que cuelga todo | Poste con buje para el eje (el buje queda en el origen; la base, alto mm más abajo). |
| <img src="catalogo/eje.jpg" width="110"> | **eje**<br>de «Las chispas de tu taladro» | `PT.eje(n, col)` | 146 · 8 · 8<br>1 objetos | el objeto |  |
| <img src="catalogo/bobina.jpg" width="110"> | **bobina**<br>de «Las chispas de tu taladro» | `PT.bobina(n, col, mat_corriente('cobre_' + n))` | 47 · 35 · 3<br>1 objetos | el objeto | Bobina rectangular de alambre (plano XY local, normal Z; los lados largos van paralelos al eje X). Un solo tubo de punta a punta: un modificador Build la «enrolla». Con mat_corriente y corre() se ve pasar la corriente. |
| <img src="catalogo/conmutador.jpg" width="110"> | **conmutador**<br>de «Las chispas de tu taladro» | `PT.conmutador(n, col)` | 20 · 29 · 29<br>25 objetos | tupla de 2 | n barras de cobre alrededor de un buje aislante. La barra k queda centrada a k·(360/n)° contando desde abajo (-Z) hacia +Y; con n = 2 los huecos quedan en ±Y, justo donde rozan las escobillas. |
| <img src="catalogo/armadura.jpg" width="110"> | **armadura**<br>de «Las chispas de tu taladro» | `PT.armadura(n, col)` | 53 · 40 · 40<br>17 objetos | el vacío del que cuelga todo | Paquete de láminas con ranuras, el cobre dentro de cada ranura y el moño de cobre en cada extremo. Sin eje ni conmutador. |
| <img src="catalogo/puntas_al_conmutador.jpg" width="110"> | **puntas_al_conmutador**<br>de «Las chispas de tu taladro» | `PT.puntas_al_conmutador(n, col)` | 14 · 32 · 32<br>24 objetos | el vacío del que cuelga todo | Los alambres que bajan del moño de la armadura al gancho de cada barra del conmutador. |
| <img src="catalogo/escobilla_de_alambre.jpg" width="110"> | **escobilla_de_alambre**<br>de «Las chispas de tu taladro» | `PT.escobilla_alambre(n, col)` | 10 · 20 · 52<br>3 objetos | el vacío del que cuelga todo | La primera «escobilla»: un alambre de cobre con resorte que roza el conmutador. lado = -1 (frente, -Y) o +1 (atrás). |
| <img src="catalogo/escobilla_de_carbon.jpg" width="110"> | **escobilla_de_carbon**<br>de «Las chispas de tu taladro» | `PT.escobilla(n, col)` | 16 · 30 · 59<br>9 objetos | tupla de 3 | Escobilla de verdad: bloque de carbón en su tubo de latón, resorte, tapa y trencilla de cobre, sobre un poste. Devuelve (vacío, carbón, resorte). El carbón se gasta por la cara que roza: se anima con desgaste(). desgaste(carbon, resorte, claves) la va gastando. |
| <img src="catalogo/estator.jpg" width="110"> | **estator**<br>de «Las chispas de tu taladro» | `PT.estator(n, col, mat_corriente('cobre_campo_' + n, hilos=40, paso=0.02, fuerza=7.0))` | 51 · 66 · 89<br>9 objetos | tupla de 2 | Paquete de láminas con los polos arriba y abajo, y una bobina de campo en cada polo. Devuelve (vacío, [bobinas]). |
| <img src="catalogo/mandril_con_broca.jpg" width="110"> | **mandril_con_broca**<br>de «Las chispas de tu taladro» | `PT.mandril(n, col)` | 131 · 42 · 42<br>7 objetos | el vacío del que cuelga todo | Mandril con su broca; entra por x = 0 y la punta de la broca queda en x = 56 + broca. Gira sobre X. Gira sobre X. |
| <img src="catalogo/taladro.jpg" width="110"> | **taladro**<br>de «Las chispas de tu taladro» | `PT.taladro(n, col)` | 502 · 515 · 100<br>33 objetos | dict: raiz, tapa, mandril, gatillo, tapaesc | Taladro alrededor del motor (eje X en el origen). Devuelve un dict: raiz, tapa (la mitad de arriba, que se quita), mandril (gira), gatillo. rejillas: las ranuras sobre las escobillas, por donde se ven las chispas. Carcasa alrededor del motor; d["tapa"] se quita. |

## Ejemplos de casa (taladro)

Módulo `ejemplos_taladro.py` (se trae con `import ejemplos_taladro as ET`).

| Foto | Pieza | Se arma con | Tamaño en mm (x · y · z) | Devuelve | Notas |
|---|---|---|---|---|---|
| <img src="catalogo/munieco_madera.jpg" width="110"> | **munieco_madera**<br>de «Las chispas de tu taladro» | `ET.munieco(n, col, M_azul)` | 15 · 15 · 38<br>2 objetos | el vacío del que cuelga todo | Muñequito de madera (cuerpo de color y cabeza de madera). Origen en los pies. |
| <img src="catalogo/cuerda_con_muniecos.jpg" width="110"> | **cuerda_con_muniecos**<br>de «Las chispas de tu taladro» | `ET.cuerda(n, col)` | 207 · 49 · 46<br>12 objetos | tupla de 4 | Cuatro muñequitos jalan la misma cuerda, amarrada a una caja pesada. Devuelve (raíz, [muñecos], caja, cuerda). |
| <img src="catalogo/columpio.jpg" width="110"> | **columpio**<br>de «Las chispas de tu taladro» | `ET.columpio(n, col)` | 72 · 66 · 115<br>10 objetos | tupla de 2 | Columpio de parque con un muñequito. Devuelve (raíz, pivote): el pivote se gira sobre Y para mecerlo. El pivote se gira sobre Y para mecerlo. |
| <img src="catalogo/carrito_juguete.jpg" width="110"> | **carrito_juguete**<br>de «Las chispas de tu taladro» | `ET.carrito(n, col)` | 86 · 49 · 57<br>14 objetos | tupla de 2 | Carrito de juguete con el freno de mano puesto (la palanca amarilla levantada). Devuelve (raíz, [llantas]). |
| <img src="catalogo/embudo_con_vaso.jpg" width="110"> | **embudo_con_vaso**<br>de «Las chispas de tu taladro» | `ET.embudo(n, col)` | 92 · 94 · 150<br>6 objetos | el vacío del que cuelga todo | Embudo amarillo sobre un tripié de alambre, con un vaso abajo. Devuelve la raíz. La boca está en z = 150, el pico en z = 62. gotas(n, col, padre, t0, t1) le echa agua. |
| <img src="catalogo/lapiz.jpg" width="110"> | **lapiz**<br>de «Las chispas de tu taladro» | `ET.lapiz(n, col)` | 7 · 7 · 151<br>5 objetos | el vacío del que cuelga todo | Lápiz amarillo. La punta de grafito está en el origen y el lápiz sube por +z local. |
| <img src="catalogo/pared_con_contacto.jpg" width="110"> | **pared_con_contacto**<br>de «Las chispas de tu taladro» | `ET.pared_enchufe(n, col)` | 300 · 20 · 260<br>12 objetos | el vacío del que cuelga todo | Un pedazo de pared con su contacto doble (de frente a la cámara, que mira hacia +Y). La cara de la placa queda en y = 0. |
| <img src="catalogo/clavija_con_cable.jpg" width="110"> | **clavija_con_cable**<br>de «Las chispas de tu taladro» | `ET.clavija(n, col)` | 274 · 180 · 97<br>5 objetos | el vacío del que cuelga todo | Clavija de dos patas. El origen es la cara que pega con la placa; las patas salen hacia +Y. El cable va pegado a ella. |
| <img src="catalogo/aspiradora.jpg" width="110"> | **aspiradora**<br>de «Las chispas de tu taladro» | `ET.aspiradora(n, col)` | 299 · 271 · 224<br>8 objetos | el vacío del que cuelga todo | Aspiradora de tambor, sencilla: cuerpo rojo acostado, llantas, manguera y asa. El frente mira a +X. El cuerpo es rojo: cambiarle el color antes de usarla (el rojo no va en el canal). |

## Manos, flechas y chispas

Módulo `ayudas.py` (se trae con `from ayudas import *`).

| Foto | Pieza | Se arma con | Tamaño en mm (x · y · z) | Devuelve | Notas |
|---|---|---|---|---|---|
| <img src="catalogo/dedo.jpg" width="110"> | **dedo**<br>de «El hoyito de tu lata» | `dedo(n, col)` | 18 · 16 · 130<br>2 objetos | el vacío del que cuelga todo | Dedo de verdad (piel y uña). El vacío está en la punta; el dedo sube por +z local y la uña mira a +y local. orienta(dedo, hacia, uña) lo apunta. |
| <img src="catalogo/flecha.jpg" width="110"> | **flecha**<br>de «Las chispas de tu taladro» | `flecha3d(n, (0, 0, 0), (0, 0, 1), 60, col, mat_luz('flecha_' + n, AMARILLO, 3.2), grueso=1.6)` | 8 · 8 · 60<br>2 objetos | el vacío del que cuelga todo | Flecha de fuerza: nace en base (mm) y apunta hacia dirv. largo y grueso en mm. Devuelve el vacío de la base. animacion.flecha() la hace crecer y la esconde sola. |
| <img src="catalogo/flecha_curva.jpg" width="110"> | **flecha_curva**<br>de «Las chispas de tu taladro» | `flecha_curva(n, 30, 20, 300, (0, 0, 0), col, mat_luz('flechac_' + n, AMARILLO, 3.2), grueso=1.6, eje='y')` | 61 · 9 · 64<br>2 objetos | el vacío del que cuelga todo | Flecha en arco (para «gira hacia allá») de radio R (mm), de a0 a a1 grados alrededor del eje, centrada en cen (mm). |
| <img src="catalogo/chispas.jpg" width="110"> | **chispas**<br>de «Las chispas de tu taladro» | `chispero(n, None, (0, 0, 20), [(0.0, 9.0, 1.2)], col, n=8, radio=10.0, tam=2.4, luz=0.25, dir_=(0, -0.6, 1))` | 33 · 22 · 30<br>8 objetos | el vacío del que cuelga todo | Chispitas azules que saltan en cen (mm, local a padre) durante los tramos [(t0, t1, fuerza 0–1.5)]. Son n rayitas que cambian de lugar cada cuadro, y una luz chiquita que parpadea con ellas. cada=2: un cuadro sí y uno no. Chispitas azules que saltan durante sus tramos, con su luz. |

## Manos de piel

Módulo `mano_piel.py` (se trae con `import mano_piel as MP`).

| Foto | Pieza | Se arma con | Tamaño en mm (x · y · z) | Devuelve | Notas |
|---|---|---|---|---|---|
| <img src="catalogo/mano_de_piel.jpg" width="110"> | **mano_de_piel**<br>de «La esquina sin escuadra» | `MP.mano(n, col, pose='abierta', largo_brazo=180)` | 142 · 95 · 377<br>7 objetos | dict: raiz | Devuelve dict: raiz. Deja vacíos <name>_dedo0..3 (índice a meñique) y <name>_pulgar en las yemas. abre (mm): con una pose de agarre medido ('pinza_puno', 'llave'), cuánto queda libre entre el índice y el pulgar; pinza(d) dice dónde. muneca_dobla (grados): dobla la muñeca; + hacia la palma, − hacia el dorso (el antebrazo sube cuando los dedos bajan a la mesa). Mano derecha de una sola piel con su manga. Poses en POSES (abierta, empuja, agarra, puno, pinza_puno, pinza_alta, llave, placa). Para agarrar algo, mejor mano_que_agarra. |

## Manos que agarran sin atravesar nada

Módulo `manos.py` (se trae con `import manos as MN`).

| Foto | Pieza | Se arma con | Tamaño en mm (x · y · z) | Devuelve | Notas |
|---|---|---|---|---|---|
| <img src="catalogo/mano_que_agarra.jpg" width="110"> | **mano_que_agarra**<br>de «El candado de maleta» | `MN.nueva_mano(n, 8.0, col, largo_brazo=180)` | 118 · 251 · 278<br>7 objetos | dict: raiz, pinza | Una mano que sostiene algo de `hueco` mm de grueso (poses de mano_piel.POSES: pinza_puno, pinza_alta para 14 mm o más, llave, placa…). Se arma, se mide el hueco que le quedó en la malla y, si no es el pedido, se rehace una vez con la diferencia. guante: material del guante (la piel se cambia por él). manga: material de la manga. muneca: grados que se dobla la muñeca (para que el antebrazo salga del cuadro). El hueco nunca baja de 3 mm: con menos, las dos yemas se pegan al remallar la piel. Hecha al grueso de lo que sostiene (8 mm aquí). agarra(m, punto, eje, brazo, estorbos) la acomoda sin atravesar nada y revisa_manos() lo vuelve a medir ya animado. |

## Números, marcas y cosas que fluyen

Módulo `formas.py` (se trae con `from formas import *`).

| Foto | Pieza | Se arma con | Tamaño en mm (x · y · z) | Devuelve | Notas |
|---|---|---|---|---|---|
| <img src="catalogo/numero.jpg" width="110"> | **numero**<br>de «La gasolina de tu carro» | `numero(n, '10', 40, (0, 0, 0), col, None, rot=(1.5708, 0, 0), extrude=1.0)` | 31 · 0 · 22<br>1 objetos | el objeto | Número o texto corto en 3D (tam en mm), del amarillo del canal y con luz propia. |
| <img src="catalogo/palomita.jpg" width="110"> | **palomita**<br>de «La gasolina de tu carro» | `palomita(n, col)` | 30 · 5 · 27<br>1 objetos | el vacío del que cuelga todo | Palomita (✓) de 30 mm, acostada en el plano XZ viendo a −Y. |
| <img src="catalogo/tache.jpg" width="110"> | **tache**<br>de «Las chispas de tu taladro» | `tache(n, col)` | 28 · 6 · 28<br>2 objetos | el vacío del que cuelga todo | Tache (✗) de 24 mm, en el plano XZ viendo a −Y. Azul pizarra: el rojo no se usa en el canal. Azul pizarra (el del taladro era rojo). |
| <img src="catalogo/flujo.jpg" width="110"> | **flujo**<br>de «La gasolina de tu carro» | `flujo(n, [(0, 0, 0), (40, 0, 30), (90, 0, 34), (140, 0, 0)], [(0.0, 9.0)], 10, 5.0, mat_alfa('gota_' + n, (1.0, 0.55, 0.05), 0.9, rough=0.1, luz=1.6), 1.6, col)` | 133 · 11 · 38<br>10 objetos | lista de 10 objetos | Bolitas que recorren un camino (pts en mm, locales a padre) una tras otra durante los tramos [(t0, t1)]. Cada una tarda dur segundos en recorrerlo; van separadas parejo. r_fin: tamaño al llegar (crecen o se achican). Bolitas que recorren un camino: gasolina, aire, gases, calor, agua. |

## Ayudas (no son piezas)

| Módulo | Qué trae |
|---|---|
| `comun_escena.py` | nueva_escena, mat, mat_vidrio, mat_madera, lathe, box, cylinder, cut / cortador / aplicar_cortes (cortes con booleanos), mesa_y_cuarto, key, visible_ranges, entra, osc, planos, ancla, exportar_etiquetas |
| `comun_render.py` | argumentos, configurar_render (Cycles en la GPU, 1440x2560 en final), guardar_y_renderizar |
| `ayudas.py` | mat_luz, mat_corriente + corre (corriente que se ve correr), brillo, revol, tubo, suave, curva2d, caja, cil, toro, esfera, helice, ver, gira, mueve, escala, aparece, orienta, giro_continuo, texto3d, luz_tramos |
| `formas.py` | mat_alfa (transparente barato), mat_gas (gas animable), mat_panal, arco, perfil_xz (pieza recortada de un contorno), prisma_y, prisma_z |
| `animacion.py` | Voz (tiempos sacados de words.json), punto_de, camara / plano / revisar_planos (cámaras por ancho), piso_hasta_la_camara, resaltar, flecha, esconder, Giro (línea de tiempo), Claves (hornear cuadro por cuadro) |

## Piezas de videos viejos que falta pasar

Siguen dentro del archivo de su video. Se pasan a la biblioteca cuando un video nuevo las necesite.

| Pieza | Dónde está | Funciones |
|---|---|---|
| lata de refresco (con lengüeta, tapa que se abre, líquido y etiqueta) | `hoyito-lata/animar.py` | lata, lengueta_nueva, tapa_abierta, lata_logo, liquido_medio |
| popote, clavo, llave del domo, tapitas regadas | `hoyito-lata/animar.py` | mat_popote, clavo, llave_domo, regar_tapitas |
| máquina de garra, peluches, moneda, palanca y botón | `garra-peluches/animar.py` | peluche, moneda, palanca_a, apretar_boton |
| bocina con caja de madera, cono, imán y bobina | `agujero-bocina/bocina.py` | todo el archivo (se corre aparte y guarda bocina.blend) |
| enchufe de pared, clavija de tres patas y tierra física | `enchufe-prueba-movimiento y tierra-fisica` | están en JavaScript (motor viejo); hay que rehacerlos en Blender |
