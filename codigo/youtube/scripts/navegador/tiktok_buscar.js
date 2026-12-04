// TikTok: resultados de una búsqueda de videos (de CUALQUIER cuenta). Solo lee.
// Se corre con la extensión de Claude (javascript_tool) en el Chrome Dev del usuario, en una pestaña abierta en
//   https://www.tiktok.com/search/video?q=<frase>
// Baja la página unas veces para cargar más tarjetas y regresa: cuenta, texto, me gusta, fecha y enlace.
// Ojo: el número de cada tarjeta de búsqueda son los ME GUSTA, no las vistas. Las vistas salen en el perfil
// de la cuenta (tiktok_perfil.js).
const aNum = s => { const m = String(s || '').replace(/,/g, '').match(/([\d.]+)\s*([KMB])?/i); if (!m) return null; return Math.round(parseFloat(m[1]) * ({ K: 1e3, M: 1e6, B: 1e9 }[(m[2] || '').toUpperCase()] || 1)); };
const vistos = new Map();
const lee = () => {
  for (const c of document.querySelectorAll('[data-e2e="search_video-item"]')) {
    const caja = c.closest('[class*="DivItemContainer"]') || c.parentElement;
    const a = caja.querySelector('a[href*="/video/"]'); if (!a) continue;
    const q = s => ((caja.querySelector(s) || {}).textContent || '').replace(/\s+/g, ' ').trim();
    const enlace = a.href.split('?')[0];
    vistos.set(enlace, {
      cuenta: (enlace.match(/@([^/]+)/) || [])[1], nombre: q('[data-e2e="search-card-user-unique-id"]'),
      me_gusta: aNum(q('[data-e2e="video-views"]')), texto: q('[data-e2e="search-card-video-caption"]').slice(0, 140),
      fecha: (caja.textContent.match(/(\d{4}-\d{1,2}-\d{1,2}|\d{1,2}-\d{1,2}|\d+\s*[dhw]\s*ago|hace\s+\d+\s*\w+)\s*$/i) || [])[1] || null, enlace,
    });
  }
};
for (let i = 0; i < 6; i++) { lee(); window.scrollBy(0, 1600); await new Promise(r => setTimeout(r, 1300)); }
lee(); window.scrollTo(0, 0);
JSON.stringify({ busqueda: new URL(location.href).searchParams.get('q'), nota: 'me_gusta, no vistas', videos: [...vistos.values()].sort((x, y) => (y.me_gusta || 0) - (x.me_gusta || 0)) });
