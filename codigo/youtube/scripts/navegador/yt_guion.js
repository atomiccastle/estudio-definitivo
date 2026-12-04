// YouTube: el texto hablado de un video AJENO (su transcripción), con el gancho y el ritmo. Solo lee.
// Se corre con la extensión de Claude (javascript_tool) en el Chrome Dev del usuario, en una pestaña abierta en
//   https://www.youtube.com/watch?v=<id>     (también sirve para Shorts: se abre con watch?v=, no con /shorts/)
// Abre el panel «Transcript» de la página (el mismo botón que usa cualquier persona) y lo lee.
// Regresa: el gancho (lo que se dice en los primeros 5 segundos), palabras, palabras por segundo y el texto completo.
await new Promise(r => setTimeout(r, 3500));
const vid = document.querySelector('video'); if (vid) vid.pause();
const panelDe = () => [...document.querySelectorAll('ytd-engagement-panel-section-list-renderer')].find(p => /transcript/i.test(p.getAttribute('target-id') || ''));
const segmentos = () => {
  const p = panelDe(); if (!p) return [];
  const nuevos = [...p.querySelectorAll('transcript-segment-view-model')].map(s => s.innerText.replace(/\s+/g, ' ').trim());
  const viejos = [...p.querySelectorAll('ytd-transcript-segment-renderer')].map(s => s.innerText.replace(/\s+/g, ' ').trim());
  return (nuevos.length ? nuevos : viejos).map(t => {
    const m = t.match(/^(\d+):(\d{2})(?::(\d{2}))?\s*(?:\d+\s*(?:hours?|minutes?|seconds?|horas?|minutos?|segundos?)[\s,]*)*(.*)$/i);
    if (!m) return null;
    const seg = m[3] != null ? (+m[1]) * 3600 + (+m[2]) * 60 + (+m[3]) : (+m[1]) * 60 + (+m[2]);
    return { seg, texto: m[4].trim() };
  }).filter(Boolean);
};
if (!segmentos().length) {
  const mas = document.querySelector('#expand, tp-yt-paper-button#expand'); if (mas) mas.click();
  await new Promise(r => setTimeout(r, 1200));
  // Hay varios botones «Show transcript» en la página (algunos escondidos): se prueban uno por uno, primero los visibles.
  const botones = [...document.querySelectorAll('button, yt-button-shape button')]
    .filter(e => /^\s*(show transcript|mostrar transcripci[oó]n)/i.test((e.getAttribute('aria-label') || '') + ' ' + e.textContent) || /^\s*(show transcript|mostrar transcripci[oó]n)/i.test(e.textContent))
    .sort((a, b) => (b.offsetParent ? 1 : 0) - (a.offsetParent ? 1 : 0));
  for (const b of botones) {
    b.click();
    for (let i = 0; i < 5 && !segmentos().length; i++) await new Promise(r => setTimeout(r, 800));
    if (segmentos().length) break;
  }
}
const s = segmentos();
const dur = vid && isFinite(vid.duration) ? Math.round(vid.duration) : (s.length ? s[s.length - 1].seg + 5 : null);
const texto = s.map(x => x.texto).join(' ').replace(/\[[^\]]*\]/g, '').replace(/\s+/g, ' ').trim();
const palabras = texto ? texto.split(' ').length : 0;
JSON.stringify(s.length ? {
  titulo: document.title.replace(/^\(\d+\)\s*/, '').replace(/ - YouTube$/, ''), segundos: dur, palabras, palabras_por_segundo: dur ? Math.round(100 * palabras / dur) / 100 : null,
  gancho_primeros_5_s: s.filter(x => x.seg < 5).map(x => x.texto).join(' ').replace(/\[[^\]]*\]/g, '').trim(),
  primera_frase: (texto.match(/^[^.?!]*[.?!]/) || [texto.slice(0, 160)])[0],
  texto,
} : { error: 'Este video no tiene transcripción en YouTube (o el botón cambió de lugar).' });
