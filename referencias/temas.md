# Escoger el tema

Primero van las **máquinas y aparatos con un mecanismo escondido**: cosas que la gente usa y nunca ha visto por dentro.

## Las 4 preguntas
Un tema se propone si pasa las cuatro. Si el usuario quiere uno que reprueba, se le dice cuál y él decide.
1. **¿La gente lo ha tenido en la mano o lo ve seguido?** Sí: una bocina, un cargador. No: un submarino.
2. **¿Hay una pieza que se ve por fuera y la gente ya se preguntó para qué es?** Sí: el agujero de la bocina. No: un alambre que nadie ha visto.
3. **¿Te hace trampa, juega con tu dinero o desmiente algo que tú hiciste?** Sí: la garra de peluches floja a propósito. No basta un dato curioso.
4. **¿Se ve la pieza haciendo algo en los primeros 3 segundos?** Sí: la máquina corta el hilo de la moneda. No: empezar con una cifra.

## No llegar segundo
Busca qué sacaron los canales parecidos en las últimas 2 semanas. Si ya salió la misma pieza o el mismo ángulo, se toma otra pieza del aparato. Tampoco se hacen segundas partes de videos propios: cada tema es un aparato nuevo.

## Investigar con `yt.js`
Está en `codigo/youtube/scripts/`. Lee YouTube público y funciona sin llave, con un tope de lecturas al día; con `YOUTUBE_API_KEY` es más completo. La lista de canales del nicho está en `codigo/youtube/references/canales.txt`: agrega los tuyos. Todos los comandos, en `investigar-y-medir.md`.

```
node yt.js tema "<aparato>" --en "<nombre en inglés>"     ¿ya está hecho?, quién y cómo le fue
node yt.js buscar "<frase>" --anio --vistas               los Shorts más vistos
node yt.js sugerencias "<aparato>" --preguntas            cómo lo busca la gente
node yt.js virales ../references/canales.txt              lo que más le ganó a su propio canal
```

Compara por **outlier** (vistas del video contra lo normal de su canal), no por vistas: un canal chico que sacó 20 veces lo suyo enseña más que un canal gigante.
