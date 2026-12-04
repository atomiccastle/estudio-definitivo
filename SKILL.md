---
name: estudio-definitivo
description: El estudio completo para hacer Shorts y reels en 3D que explican cómo funciona un aparato por dentro. Cubre todo el proceso, del tema a la publicación. Úsala siempre que el usuario pida algo de sus videos o de su canal, aunque no la nombre. Por ejemplo, escoger un tema, escribir o corregir un guion, preparar la voz, armar la escena en Blender, hacer o corregir un borrador, sonido y música, render final, miniatura, título, descripción, hashtags, etiquetas, subtítulos, publicar en YouTube, Facebook, Instagram o TikTok, revisar cómo le fue a un video, o preparar una computadora nueva para hacer videos.
---

# Estudio Definitivo

Cómo hacer Shorts verticales en 3D de foto real que arman un aparato frente al espectador y enseñan la pieza que esconde. Aquí está el orden del trabajo y qué leer en cada paso.

**Lo del usuario manda.** Si su proyecto tiene un `CLAUDE.md`, una guía de guiones, un estilo o una biblioteca de piezas propios, léelos primero: son más nuevos que esta copia y ganan donde choquen. Si no los tiene, usa lo de aquí y pregúntale lo que es suyo: nombre y logo del canal, colores, voz y público.

Habla en el idioma del usuario, con palabras sencillas. Donde dice **(aprueba)**, se entrega y se espera su visto bueno: lo que sigue cuesta horas de render, dinero o sale a internet.

## Skills de apoyo

Cárgalas si están instaladas; `referencias/instalar.md` dice de dónde salen.

| Skill | Para qué |
|---|---|
| `motion-video-director` | Dirección, ritmo y revisión del video. Se vuelve a cargar en cada tarea de video, también en correcciones |
| `anymachine` (en `codigo/anymachine/GUIA.md`) | Construir cualquier aparato en 3D, pieza por pieza |
| `sound-effects` | Efectos de sonido libres y cómo pegarlos a la imagen |

## El proceso

1. **Tema (aprueba).** Lee `referencias/temas.md`; para un radar o validar un tema a fondo, `referencias/investigar-y-medir.md`. Se le da una lista numerada y escoge.
2. **Guion (aprueba).** Lee `referencias/guion.md` completo y los guiones anteriores del usuario, para no repetir el gancho. Cada dato lleva fuente. Ejemplo de narración: `ejemplos/guion-maquina-de-monedas.md`.
3. **Voz (aprueba el gasto).** `referencias/voz-y-sonido.md`. Una sola toma, y solo con el guion aprobado.
4. **Escena 3D.** `referencias/reglas-de-video.md` y `codigo/biblioteca/LEEME.md`. Antes de modelar una pieza se busca en `codigo/biblioteca/CATALOGO.md`; lo nuevo se calca de una foto real con `CALCAR_REFERENCIA.md`.
5. **Borrador (aprueba).** A media resolución y con sonido, en la vista previa (`codigo/vista-previa/`). Ahí el usuario deja notas sobre el cuadro.
6. **Render final, solo cuando lo pide.** 1440x2560, uno a la vez. Dile antes cuánto va a tardar.
7. **Título, textos y miniatura (aprueba).** `referencias/titulos-y-textos.md`.
8. **Publicar (aprueba cada video).** `referencias/publicar.md`.
9. **Aprender.** Con `referencias/investigar-y-medir.md`. A los 2 o 3 días se compara el video con los otros del canal a la misma edad, cada red por separado. Lo que se aprende se anota con su prueba; con menos de 10 casos se marca «por probar».

## Lo que nunca se hace

- Publicar, contestar comentarios o cambiar un video publicado sin un «sí» para ese video.
- Gastar en voz o imágenes sin permiso.
- Escribir claves o contraseñas en el chat o en un archivo que se suba a internet. Viven en `.env`.
- Copiar frases, chistes o cierres de otro creador. De un viral se aprende la estructura.
- Inventar un dato o una pieza. Sin fuente, se quita.
- Dos renders a la vez en la misma tarjeta de video.
