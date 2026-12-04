// Instagram: los reels de una cuenta AJENA con sus vistas, su mediana y el outlier de cada uno. Solo lee.
// Se corre con la extensión de Claude (javascript_tool) en el Chrome Dev del usuario, en una pestaña abierta en
//   https://www.instagram.com/<cuenta>/reels/
// Ojo 1: el número de la cuadrícula puede traer Facebook + Instagram sumados si la cuenta publica cruzado
//        (así pasa en el perfil de tu canal). Sirve para comparar los reels de UNA cuenta entre sí, no entre redes.
// Ojo 2: si la extensión de vidIQ sigue instalada, pega un «0.4x» junto a las vistas; aquí se ignora y el outlier se calcula solo.
await new Promise(r => setTimeout(r, 3500));
const aNum = s => { const m = String(s || '').replace(/,/g, '').match(/([\d.]+)\s*([KMB])?/i); if (!m) return null; return Math.round(parseFloat(m[1]) * ({ K: 1e3, M: 1e6, B: 1e9 }[(m[2] || '').toUpperCase()] || 1)); };
const mediana = a => { const b = a.filter(x => x != null).sort((x, y) => x - y); if (!b.length) return null; const m = Math.floor(b.length / 2); return b.length % 2 ? b[m] : Math.round((b[m - 1] + b[m]) / 2); };
const vistos = new Map();
const lee = () => { for (const a of document.querySelectorAll('a[href*="/reel/"]')) {
  const id = a.getAttribute('href').split('/reel/')[1].replace(/\/.*$/, ''); const img = a.querySelector('img');
  if (!vistos.has(id)) vistos.set(id, { id, vistas: aNum(a.innerText.trim().split(/\s+/)[0]), texto: img && img.alt ? img.alt.slice(0, 120) : null });
} };
for (let i = 0; i < 3; i++) { lee(); window.scrollBy(0, 1500); await new Promise(r => setTimeout(r, 1400)); }
lee(); window.scrollTo(0, 0);
const reels = [...vistos.values()].slice(0, 36);
const cab = ((document.querySelector('header') || {}).innerText || '').replace(/\s+/g, ' ');
JSON.stringify({
  cuenta: location.pathname.split('/')[1], seguidores: aNum((cab.match(/([\d.,]+[KMB]?)\s+(followers|seguidores)/i) || [])[1]), mediana: mediana(reels.map(r => r.vistas)),
  nota: 'Del más nuevo al más viejo. La cuadrícula no trae fecha ni título completo.',
  reels: reels.map(v => { const otros = mediana(reels.filter(x => x.id !== v.id).map(x => x.vistas)); return { ...v, outlier: otros ? Math.round(10 * v.vistas / otros) / 10 : null }; }),
});
