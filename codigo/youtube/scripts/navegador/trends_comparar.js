// Google Trends: cuánto se busca una palabra EN YOUTUBE comparada con otras (hasta 5). Solo lee.
// Es lo que reemplaza el «volumen de búsqueda» de vidIQ. No da búsquedas al mes: da un número de 0 a 100
// que solo sirve para comparar las palabras que se pidieron juntas.
// Se corre con la extensión de Claude (javascript_tool) en el Chrome Dev del usuario, en una pestaña abierta en
//   https://trends.google.com/trends/explore?date=today%203-m&geo=MX&gprop=youtube&hl=es&q=palabra1,palabra2,palabra3
//   (geo=MX México; quitar geo para todo el mundo; date=today%2012-m para un año)
// Consejo: no mezclar una palabra muy general (lavadora) con nombres de piezas; aplasta a las demás a 0.
// Ojo: no regresar la dirección de la página en el resultado (la extensión lo bloquea).
await new Promise(r => setTimeout(r, 6000));
const tablas = [...document.querySelectorAll('table')].map(t => t.innerText.replace(/‪|‬/g, '').split('\n').map(l => l.trim()).filter(Boolean));
const cuerpo = document.body.innerText.replace(/\s+/g, ' ');
const donde = (cuerpo.match(/(México|Todo el mundo|[A-ZÁÉÍÓÚ][\wáéíóúñ ]+), (Últimos \d+ (días|meses)|[^,]{3,30}) ?, Búsqueda de YouTube/) || [''])[0];
// La primera tabla trae la media de cada palabra; la segunda, día por día.
const t0 = (tablas[0] || []).join(' ');
const m = t0.match(/^x1\s+(.*?)\s+Media\s+([\d\s<]+)$/);
let medias = null;
if (m) {
  const nums = m[2].trim().split(/\s+/).map(x => x === '<1' ? 0.5 : Number(x));
  const terminos = new URLSearchParams(location.search).get('q').split(',');
  medias = terminos.map((t, i) => ({ palabra: t, interes_medio: nums[i] })).sort((a, b) => b.interes_medio - a.interes_medio);
}
JSON.stringify(medias ? { donde, escala: '0 a 100, solo comparable entre estas palabras', medias, ultimos_dias: (tablas[1] || []).slice(-8).join(' | ') }
  : { error: 'No encontré la tabla de Google Trends (¿cambió la página o pidió verificación?)', muestra: cuerpo.slice(0, 300) });
