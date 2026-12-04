#!/usr/bin/env node
// Los números PRIVADOS del canal de YouTube (los de YouTube Studio), sin abrir el navegador.
// Usa el permiso de solo lectura que dio el usuario (yt_permiso.js). No puede cambiar nada del canal.
//
//   node yt_privado.js videos [--dias 28]        cada video: vistas, vistas con interés, cuánto ven, suscriptores que dejó
//   node yt_privado.js canal [--dias 28]         el canal día por día
//   node yt_privado.js fuentes [<id>] [--dias 28]  de dónde llegan las vistas (feed de Shorts, búsqueda, etc.)
//   node yt_privado.js publico [--dias 28]       edad, sexo y países de quien ve
//   node yt_privado.js retencion <id>            la curva del video: qué parte sigue viendo en cada momento
//   node yt_privado.js todo [--dias 28]          videos + fuentes de cada uno + retención de cada uno (para la revisión diaria)
//   node yt_privado.js informe "<métricas>" ["<dimensiones>"] ["<filtros>"] [--dias 28]   consulta libre
//
// Todo sale en JSON. Los datos de YouTube Analytics llevan de 1 a 3 días de retraso: lo de hoy y ayer puede venir incompleto.
// La app de Google está en producción desde el 28-nov-2026: el permiso ya no se vence solo. Si dice que ya no sirve: node yt_permiso.js
const fs = require('fs');
const F_ENV = require('os').homedir() + '/Documents/VideoHub/films/.env';
const leeEnv = n => { try { const m = fs.readFileSync(F_ENV, 'utf8').match(new RegExp('^' + n + '=(.*)$', 'm')); return m ? m[1].trim().replace(/^["']|["']$/g, '') : ''; } catch { return ''; } };
const dia = d => new Date(d).toLocaleDateString('sv');
const red = (n, d = 1) => n == null ? null : Math.round(n * 10 ** d) / 10 ** d;

let FICHA = null;
async function ficha() {
  if (FICHA) return FICHA;
  const refresco = leeEnv('YOUTUBE_REFRESH_TOKEN');
  if (!refresco) throw new Error('no hay permiso guardado; corre: node yt_permiso.js');
  const r = await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ client_id: leeEnv('YOUTUBE_CLIENT_ID'), client_secret: leeEnv('YOUTUBE_CLIENT_SECRET'), refresh_token: refresco, grant_type: 'refresh_token' }) });
  const j = await r.json();
  if (!r.ok) throw new Error(j.error === 'invalid_grant' ? 'el permiso de Google ya no sirve (¿se quitó el acceso o cambió la contraseña?); el usuario lo renueva con: node yt_permiso.js' : 'Google contestó: ' + (j.error || r.status));
  return FICHA = j.access_token;
}
// Una consulta a YouTube Analytics. Regresa una lista de objetos {columna: valor}.
async function informe(metricas, { dimensiones = '', filtros = '', orden = '', max = 0, desde, hasta } = {}) {
  const p = { ids: 'channel==MINE', startDate: desde, endDate: hasta, metrics: metricas };
  if (dimensiones) p.dimensions = dimensiones; if (filtros) p.filters = filtros; if (orden) p.sort = orden; if (max) p.maxResults = max;
  const r = await fetch('https://youtubeanalytics.googleapis.com/v2/reports?' + new URLSearchParams(p), { headers: { authorization: 'Bearer ' + await ficha() } });
  const j = await r.json();
  if (!r.ok) return { error: ((j.error || {}).message || 'YouTube contestó ' + r.status).slice(0, 220) };
  const cols = (j.columnHeaders || []).map(c => c.name);
  return (j.rows || []).map(f => Object.fromEntries(f.map((v, i) => [cols[i], v])));
}
async function titulos(ids) {
  const out = {};
  for (let i = 0; i < ids.length; i += 50) {
    const r = await fetch('https://www.googleapis.com/youtube/v3/videos?' + new URLSearchParams({ part: 'snippet,contentDetails', id: ids.slice(i, i + 50).join(',') }), { headers: { authorization: 'Bearer ' + await ficha() } });
    const j = await r.json();
    for (const it of j.items || []) { const d = String(it.contentDetails.duration).match(/PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/) || []; out[it.id] = { titulo: it.snippet.title, publicado: it.snippet.publishedAt, segundos: (+d[1] || 0) * 3600 + (+d[2] || 0) * 60 + (+d[3] || 0) }; }
  }
  return out;
}
const FUENTES = { SHORTS: 'Feed de Shorts', YT_SEARCH: 'Búsqueda de YouTube', SUBSCRIBER: 'Suscriptores y página de inicio', YT_CHANNEL: 'Página del canal', RELATED_VIDEO: 'Videos sugeridos', YT_OTHER_PAGE: 'Otras páginas de YouTube',
  EXT_URL: 'Fuera de YouTube', NO_LINK_OTHER: 'Directo o desconocido', PLAYLIST: 'Listas', NOTIFICATION: 'Notificaciones', HASHTAGS: 'Hashtags', SOUND_PAGE: 'Página del sonido', END_SCREEN: 'Pantalla final', ADVERTISING: 'Anuncios', SHORTS_CONTENT_LINKS: 'Enlaces en Shorts' };

async function videos(o) {
  // Se piden primero todas las métricas; si YouTube rechaza alguna, se repite sin ella y se dice cuál faltó.
  const juegos = ['views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost,likes,comments,shares',
    'views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost,likes,comments,shares'];
  let filas, falto = null;
  for (const m of juegos) { filas = await informe(m, { ...o, dimensiones: 'video', orden: '-views', max: 50 }); if (!filas.error) break; falto = 'engagedViews (vistas con interés): ' + filas.error; }
  if (filas.error) return filas;
  const t = await titulos(filas.map(f => f.video));
  const out = filas.map(f => { const x = t[f.video] || {}; return {
    id: f.video, titulo: x.titulo || null, publicado: x.publicado ? dia(x.publicado) : null, segundos: x.segundos || null,
    vistas: f.views, vistas_con_interes: f.engagedViews ?? null, se_quedaron_pct: f.engagedViews != null && f.views ? red(100 * f.engagedViews / f.views) : null,
    minutos_vistos: f.estimatedMinutesWatched, segundos_que_ven: f.averageViewDuration, parte_del_video_pct: red(f.averageViewPercentage),
    suscriptores_que_dejo: f.subscribersGained - f.subscribersLost, me_gusta: f.likes, comentarios: f.comments, compartidos: f.shares }; });
  return falto ? { aviso: 'YouTube no entregó ' + falto, videos: out } : out;
}
const canal = o => informe('views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost,likes,comments,shares', { ...o, dimensiones: 'day', orden: 'day' });
async function fuentes(id, o) {
  const f = await informe('views,estimatedMinutesWatched', { ...o, dimensiones: 'insightTrafficSourceType', orden: '-views', filtros: id ? 'video==' + id : '' });
  if (f.error) return f;
  const total = f.reduce((a, x) => a + x.views, 0);
  return f.map(x => ({ fuente: FUENTES[x.insightTrafficSourceType] || x.insightTrafficSourceType, vistas: x.views, pct: total ? red(100 * x.views / total) : null }));
}
async function publico(o) {
  const [edad, pais] = [await informe('viewerPercentage', { ...o, dimensiones: 'ageGroup,gender', orden: '-viewerPercentage' }), await informe('views', { ...o, dimensiones: 'country', orden: '-views', max: 12 })];
  const total = Array.isArray(pais) ? pais.reduce((a, x) => a + x.views, 0) : 0;
  return { edad_y_sexo: edad.error ? edad : edad.map(x => ({ edad: x.ageGroup.replace('age', ''), sexo: { male: 'hombres', female: 'mujeres' }[x.gender] || 'sin dato', pct: red(x.viewerPercentage) })),
    paises: pais.error ? pais : pais.map(x => ({ pais: x.country, vistas: x.views, pct_de_los_12: total ? red(100 * x.views / total) : null })) };
}
async function retencion(id, o) {
  const f = await informe('audienceWatchRatio,relativeRetentionPerformance', { ...o, dimensiones: 'elapsedVideoTimeRatio', filtros: 'video==' + id, orden: 'elapsedVideoTimeRatio' });
  if (f.error) return f;
  const t = (await titulos([id]))[id] || {};
  const en = p => { const x = f.find(y => y.elapsedVideoTimeRatio >= p); return x ? red(100 * x.audienceWatchRatio) : null; };
  return { id, titulo: t.titulo || null, segundos: t.segundos || null,
    siguen_viendo_pct: { al_inicio: en(0.01), al_5_pct: en(0.05), al_10_pct: en(0.1), al_25_pct: en(0.25), a_la_mitad: en(0.5), al_75_pct: en(0.75), al_final: en(0.99) },
    nota: 'Qué parte de quienes empezaron sigue viendo en cada punto. Puede pasar de 100 si la gente lo repite.',
    curva: f.map(x => [red(x.elapsedVideoTimeRatio, 2), red(100 * x.audienceWatchRatio)]) };
}

(async () => {
  const [cmd, ...resto] = process.argv.slice(2);
  const valor = (n, d) => { const i = resto.indexOf('--' + n); return i >= 0 ? resto[i + 1] : d; };
  const args = resto.filter((a, i) => !a.startsWith('--') && !['--dias'].includes(resto[i - 1]));
  const dias = Number(valor('dias', 28));
  const o = { desde: dia(Date.now() - dias * 86400000), hasta: dia(Date.now()) };
  let out;
  if (cmd === 'videos') out = await videos(o);
  else if (cmd === 'canal') out = await canal(o);
  else if (cmd === 'fuentes') out = await fuentes(args[0], o);
  else if (cmd === 'publico') out = await publico(o);
  else if (cmd === 'retencion') out = await retencion(args[0], o);
  else if (cmd === 'informe') out = await informe(args[0], { ...o, dimensiones: args[1] || '', filtros: args[2] || '' });
  else if (cmd === 'todo') {
    const v = await videos(o); const lista = Array.isArray(v) ? v : (v.videos || []);
    for (const x of lista) { x.fuentes = await fuentes(x.id, o); const r = await retencion(x.id, o); x.siguen_viendo_pct = r.error ? r : r.siguen_viendo_pct; }
    out = { periodo: o, leido: new Date().toISOString(), aviso: v.aviso || null, videos: lista };
  }
  else { console.error('Uso: node yt_privado.js videos|canal|fuentes|publico|retencion|todo|informe …  (ver el encabezado del archivo)'); process.exit(1); }
  console.log(JSON.stringify(out, null, 1));
})().catch(e => { console.error('ERROR: ' + e.message); process.exit(1); });
