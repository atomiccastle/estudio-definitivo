// TikTok: los videos de una cuenta AJENA con sus vistas, su mediana y el outlier de cada uno. Solo lee.
// Se corre con la extensión de Claude (javascript_tool) en el Chrome Dev del usuario, en una pestaña abierta en
//   https://www.tiktok.com/@<cuenta>
// Es el «canal» de yt.js pero para TikTok: sirve para ver qué le pegó a otra cuenta.
// Outlier = vistas del video ÷ mediana de los otros videos de la cuenta que se alcanzan a ver.
await new Promise(r => setTimeout(r, 2500));
const aNum = s => { const m = String(s || '').replace(/,/g, '').match(/([\d.]+)\s*([KMB])?/i); if (!m) return null; return Math.round(parseFloat(m[1]) * ({ K: 1e3, M: 1e6, B: 1e9 }[(m[2] || '').toUpperCase()] || 1)); };
const mediana = a => { const b = a.filter(x => x != null).sort((x, y) => x - y); if (!b.length) return null; const m = Math.floor(b.length / 2); return b.length % 2 ? b[m] : Math.round((b[m - 1] + b[m]) / 2); };
window.scrollBy(0, 1800); await new Promise(r => setTimeout(r, 1500)); window.scrollTo(0, 0);
const videos = [...document.querySelectorAll('[data-e2e="user-post-item"]')].map(e => {
  const a = e.querySelector('a[href*="/video/"]'); const img = e.querySelector('img');
  return { id: a ? a.href.split('/video/')[1].split('?')[0] : null, vistas: aNum((e.querySelector('[data-e2e="video-views"]') || {}).textContent),
    fijado: /Pinned|Fijado/i.test(e.textContent), titulo: img ? (img.alt || '').replace(/ created by .*$/, '').slice(0, 120) : null };
}).filter(v => v.id).slice(0, 35);
const q = s => ((document.querySelector(s) || {}).textContent || '').trim() || null;
const med = mediana(videos.map(v => v.vistas));
JSON.stringify({
  cuenta: q('[data-e2e="user-subtitle"]') || location.pathname.replace('/@', ''), nombre: q('[data-e2e="user-title"]'),
  seguidores: aNum(q('[data-e2e="followers-count"]')), me_gusta: aNum(q('[data-e2e="likes-count"]')), mediana: med,
  nota: 'TikTok no muestra la fecha en la cuadrícula; los videos vienen del más nuevo al más viejo (primero los fijados).',
  videos: videos.map(v => { const otros = mediana(videos.filter(x => x.id !== v.id).map(x => x.vistas)); return { ...v, outlier: otros ? Math.round(10 * v.vistas / otros) / 10 : null }; }),
});
