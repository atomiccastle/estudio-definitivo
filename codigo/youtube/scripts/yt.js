#!/usr/bin/env node
// Herramientas propias del canal para investigar YouTube SIN vidIQ y sin llaves.
// Leen las páginas públicas de YouTube (las mismas que ve cualquiera) y hacen las cuentas aquí.
//
//   node yt.js video <id|url> [...]            vistas exactas, fecha, likes, etiquetas, descripción
//   node yt.js canal <UC…|@handle|url> [N]     los últimos Shorts de un canal, su mediana y el outlier de cada uno
//   node yt.js buscar "<frase>" [--semana|--mes|--anio] [--vistas] [--max 25]
//                                               Shorts de la búsqueda, con outlier y vistas por hora
//   node yt.js virales <archivo.txt|UC…,UC…> [--dias 30] [--min 3]
//                                               los Shorts recientes de varios canales que más le ganaron a su canal
//   node yt.js sugerencias "<frase>" [--preguntas]   lo que YouTube sugiere al escribir
//   node yt.js guion <id|url>                  el texto hablado del video (subtítulos), si YouTube lo da
//   node yt.js global "<frase>" [--dias 30] [--idioma es|en] [--region MX] [--max 50]
//                                               (con llave) los Shorts más vistos de TODO YouTube sobre esa frase, con outlier
//   node yt.js descubrir [--tags a,b] [--dias 30] [--min-vistas 30000]
//                                               canales que NO están en las listas con un Short reciente fuerte (por hashtags)
//   node yt.js nuevos [lista.txt] [--horas 72] lo que subieron los canales de la lista y cuáles van despegando
//   node yt.js tema "<aparato>" [--en "<nombre en inglés>"] [--palabras a,b] [--palabras-en a,b]
//                                               ¿ya está hecho? quién, cuándo, cómo le fue, y un veredicto
//   node yt.js formas [resultado.json|lista.txt]   qué forma de título está ganando
//   node yt.js prueba                          revisa que cada parte siga funcionando
//
// Todo sale en JSON por la salida estándar. Agregar --tabla para una tabla de texto.
// Outlier = vistas del video ÷ mediana de vistas de los otros Shorts recientes de su canal (1 = normal).
// Vistas por hora = vistas ÷ horas desde que se publicó. «Subiendo» = vistas ganadas por hora desde la
// última vez que este programa vio el video (se guarda en datos/yt_vistas.json).
const fs = require('fs');
const path = require('path');

const DATOS = require('os').homedir() + '/Documents/VideoHub/youtube-datos';
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36';
const HEAD = { 'user-agent': UA, 'accept-language': 'en-US,en;q=0.9', cookie: 'CONSENT=YES+1; SOCS=CAI; PREF=hl=en&gl=MX' };
const espera = ms => new Promise(r => setTimeout(r, ms));
let ultima = 0;

// FRENO PROPIO (27-nov-2026): ese día, con unas 600 páginas de video en hora y media, YouTube dejó de entregarlas
// (manda a su aviso de «demasiadas peticiones» durante un rato). Por eso:
//   - se lee más despacio (una página cada 900 ms),
//   - se lleva la cuenta del día en datos/yt_uso.json y se avisa al pasar de 400,
//   - y si YouTube frena, el programa PARA en seco en vez de insistir (insistir alarga el castigo).
const PAUSA = 900, AVISO_DIA = 400, TOPE_DIA = 700;
const F_USO = require('os').homedir() + '/Documents/VideoHub/youtube-datos/yt_uso.json';
const HOY = new Date().toLocaleDateString('sv');   // el día de aquí, no el de Londres
let USO; try { USO = JSON.parse(fs.readFileSync(F_USO, 'utf8')); } catch { USO = {}; }
if (USO.dia !== HOY) USO = { dia: HOY, paginas: 0, frenado_hasta: 0 };
let FRENADO = Date.now() < (USO.frenado_hasta || 0);
const guardaUso = () => { try { fs.mkdirSync(path.dirname(F_USO), { recursive: true }); fs.writeFileSync(F_USO, JSON.stringify(USO)); } catch {} };
function frena() { FRENADO = true; USO.frenado_hasta = Date.now() + 45 * 60000; guardaUso(); }
const avisoFreno = () => FRENADO ? 'YouTube frenó las lecturas (demasiadas hoy: ' + USO.paginas + '). Esperar hasta las ' + new Date(USO.frenado_hasta).toLocaleTimeString('es-MX', { hour: '2-digit', minute: '2-digit' }) + ' y volver a correr; lo que sí se leyó va en el resultado.' : null;

async function pagina(url) {
  if (FRENADO) return { status: 429, text: '' };
  if (USO.paginas >= TOPE_DIA && !process.argv.includes('--sin-tope')) { FRENADO = true; USO.frenado_hasta = Date.now() + 3600000; return { status: 429, text: '' }; }
  const falta = PAUSA - (Date.now() - ultima); if (falta > 0) await espera(falta);
  ultima = Date.now(); USO.paginas++;
  const u = url + (url.includes('?') ? '&' : '?') + 'hl=en&gl=MX';
  for (let i = 0; i < 2; i++) {
    try {
      const r = await fetch(u, { headers: HEAD, redirect: 'manual' });
      // 302 a google.com/sorry o 429 = YouTube pide parar.
      if (r.status === 429 || (r.status >= 300 && r.status < 400 && /sorry|consent/.test(r.headers.get('location') || ''))) { frena(); return { status: 429, text: '' }; }
      if (r.status >= 300 && r.status < 400) { const r2 = await fetch(new URL(r.headers.get('location'), u).href, { headers: HEAD }); return { status: r2.status, text: await r2.text() }; }
      return { status: r.status, text: await r.text() };
    } catch (e) { if (i === 1) throw e; await espera(1500); }
  }
  return { status: 0, text: '' };
}
const sinAcentos = s => String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const LISTA_ES = path.join(__dirname, '..', 'references', 'canales.txt'), LISTA_EN = path.join(__dirname, '..', 'references', 'canales-ingles.txt');
const leeLista = a => fs.existsSync(a) ? fs.readFileSync(a, 'utf8').split(/\r?\n/).map(l => l.split('#')[0].trim()).filter(Boolean) : String(a).split(',').map(x => x.trim()).filter(Boolean);

// ───────── LA LLAVE OFICIAL DE YOUTUBE (agregada el 27-nov-2026) ─────────
// Con la llave (YOUTUBE_API_KEY en el archivo de llaves), los datos de videos y canales salen de la entrada oficial
// de YouTube (YouTube Data API v3): exactos, con fecha, y SIN el freno de las páginas. Sin llave todo sigue
// funcionando como antes, leyendo las páginas públicas.
// El permiso gratis son 10,000 unidades al día: un video o un canal cuesta de 1 a 3; una búsqueda en todo YouTube, 100.
// La llave viaja en un encabezado, nunca en la dirección, y nunca se imprime.
const F_ENV = require('os').homedir() + '/Documents/VideoHub/films/.env';
function leeLlave() {
  if (process.env.YOUTUBE_API_KEY) return process.env.YOUTUBE_API_KEY.trim();
  try { const x = fs.readFileSync(F_ENV, 'utf8').match(/^YOUTUBE_API_KEY=(.*)$/m); return x ? x[1].trim().replace(/^["']|["']$/g, '') : ''; } catch { return ''; }
}
const LLAVE = process.argv.includes('--sin-llave') ? '' : leeLlave();
const TOPE_UNIDADES = 9500;
let API_CAIDA = null;
async function api(recurso, params, costo = 1) {
  if (!LLAVE) return { error: 'no hay llave de YouTube' };
  if (API_CAIDA) return { error: API_CAIDA };
  if ((USO.unidades || 0) + costo > TOPE_UNIDADES) return { error: API_CAIDA = 'se acabó el permiso gratis de YouTube por hoy (10,000 unidades); vuelve mañana' };
  try {
    const r = await fetch('https://www.googleapis.com/youtube/v3/' + recurso + '?' + new URLSearchParams(params), { headers: { 'x-goog-api-key': LLAVE, accept: 'application/json' } });
    USO.unidades = (USO.unidades || 0) + costo;
    const j = await r.json();
    if (r.ok) return j;
    const razon = ((((j.error || {}).errors || [])[0] || {}).reason || '') + ' ' + ((j.error || {}).status || ''); const msg = (j.error || {}).message || '';
    if (/playlistNotFound|channelNotFound/.test(razon) || r.status === 404) return { error: 'no existe', noExiste: true };
    if (/quota|rateLimit/i.test(razon)) API_CAIDA = 'se acabó el permiso gratis de YouTube por hoy (10,000 unidades); vuelve mañana';
    else if (/API key not valid|keyInvalid|API_KEY_INVALID/i.test(razon + msg)) API_CAIDA = 'la llave de YouTube no es válida (revisar que esté completa en el archivo de llaves)';
    else if (/accessNotConfigured|SERVICE_DISABLED|has not been used|is disabled/i.test(razon + msg)) API_CAIDA = 'falta activar «YouTube Data API v3» en el proyecto de Google Cloud (paso 3)';
    else if (/blocked|API_KEY_SERVICE_BLOCKED|referer|restrict/i.test(razon + msg)) API_CAIDA = 'la llave está restringida a otra cosa: en sus restricciones debe estar marcada «YouTube Data API v3»';
    return { error: API_CAIDA || ('la entrada oficial de YouTube contestó ' + r.status + ' (' + razon.trim() + ')') };
  } catch (e) { return { error: 'no se pudo llegar a la entrada oficial de YouTube: ' + e.message }; }
}
const segISO = d => { const x = String(d || '').match(/P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/) || []; return (+x[1] || 0) * 86400 + (+x[2] || 0) * 3600 + (+x[3] || 0) * 60 + (+x[4] || 0); };
// Hasta 50 videos por petición (1 unidad). Regresa cada uno con la misma forma que video().
async function videosApi(ids) {
  const out = new Map();
  for (let i = 0; i < ids.length; i += 50) {
    const r = await api('videos', { part: 'snippet,statistics,contentDetails', id: ids.slice(i, i + 50).join(','), maxResults: 50 });
    if (r.error) return r;
    for (const it of r.items || []) {
      const sn = it.snippet || {}, st = it.statistics || {};
      const vistas = st.viewCount != null ? Number(st.viewCount) : null, likes = st.likeCount != null ? Number(st.likeCount) : null;
      const horas = sn.publishedAt ? Math.max(1, (Date.now() - new Date(sn.publishedAt).getTime()) / 3600000) : null;
      const v = { id: it.id, titulo: sn.title, canal: sn.channelTitle, canalId: sn.channelId, publicado: sn.publishedAt || null, segundos: segISO((it.contentDetails || {}).duration),
        vistas, likes, comentarios: st.commentCount != null ? Number(st.commentCount) : null,
        interaccion_pct: likes != null && vistas ? red(100 * likes / vistas, 1) : null, vistas_por_hora: horas && vistas != null ? red(vistas / horas, 1) : null,
        subiendo_por_hora: anotaVistas(it.id, vistas), etiquetas: sn.tags || [], descripcion: sn.description || '', _subtitulos: [], fuente: 'llave' };
      VIDEOS[it.id] = { t: Date.now(), v }; out.set(it.id, v);
    }
  }
  return ids.map(id => out.get(id)).filter(Boolean);
}
// Un canal con sus Shorts recientes, ya con fecha y vistas exactas (3 unidades).
async function canalApi(ref, cuantos = 30, { fresco = false } = {}) {
  let p, x;
  if (/^UC[\w-]{22}$/.test(ref)) p = { id: ref };
  else if ((x = String(ref).match(/channel\/(UC[\w-]{22})/))) p = { id: x[1] };
  else p = { forHandle: '@' + (String(ref).match(/@([\w.\-]+)/) || [null, String(ref)])[1] };
  const clave = 'llave:' + (p.id || p.forHandle);
  const cache = CANALES[clave];
  if (cache && Date.now() - cache.leido < (fresco ? 20 * 60000 : 6 * 3600000) && cache.shorts.length) return cache;
  const c = await api('channels', { part: 'snippet,statistics', ...p });
  if (c.error) return { ref, error: c.error };
  const it = (c.items || [])[0]; if (!it) return { ref, error: 'no encontré ese canal' };
  const id = it.id;
  // «UUSH…» es la lista que YouTube arma con solo los Shorts del canal; «UU…», todo lo que subió.
  let pl = await api('playlistItems', { part: 'contentDetails', playlistId: 'UUSH' + id.slice(2), maxResults: 50 }), soloShorts = true;
  if (pl.error || !(pl.items || []).length) {
    if (pl.error && !pl.noExiste) return { ref, error: pl.error };
    pl = await api('playlistItems', { part: 'contentDetails', playlistId: 'UU' + id.slice(2), maxResults: 50 }); soloShorts = false;
    if (pl.error && !pl.noExiste) return { ref, error: pl.error };
  }
  let vs = await videosApi((pl.items || []).map(y => y.contentDetails.videoId)); if (vs.error) return { ref, error: vs.error };
  if (!soloShorts) vs = vs.filter(v => v.segundos <= 185);
  vs = vs.sort((a, b) => new Date(b.publicado) - new Date(a.publicado)).slice(0, cuantos);
  const med = mediana(vs.map(v => v.vistas));
  const out = { canal: it.snippet.title, canalId: id, suscriptores: it.statistics.hiddenSubscriberCount ? null : Number(it.statistics.subscriberCount), mediana: med, leido: Date.now(), fuente: 'llave',
    shorts: vs.map(v => ({ id: v.id, titulo: v.titulo, vistas: v.vistas, publicado: v.publicado, segundos: v.segundos, outlier: med ? red(v.vistas / med, 1) : null })) };
  CANALES[clave] = out; CANALES['llave:' + id] = out;
  return out;
}
// Con llave se usa la entrada oficial; si no hay llave, o la entrada falla, se leen las páginas como antes.
async function video(idOUrl) {
  if (LLAVE && !API_CAIDA) {
    const id = idDe(idOUrl); if (!id) return { error: 'no entendí el video: ' + idOUrl };
    const g = VIDEOS[id]; if (g && Date.now() - g.t < 45 * 60000) return { ...g.v };
    const r = await videosApi([id]);
    if (Array.isArray(r)) return r[0] || { id, error: 'ese video no existe o es privado' };
  }
  return videoPagina(idOUrl);
}
async function canal(ref, cuantos = 30, opc = {}) {
  if (LLAVE && !API_CAIDA) { const c = await canalApi(ref, cuantos, opc); if (!c.error || !API_CAIDA) return c; }
  return canalPagina(ref, cuantos, opc);
}
// GLOBAL: los Shorts MÁS VISTOS de TODO YouTube sobre una frase en los últimos días, de cualquier canal.
// Es lo que hacía vidIQ y lo propio no podía. Cuesta unas 100 a 180 unidades por búsqueda.
async function global(frase, { dias = 30, idioma = 'es', region = null, max = 50, canales = 25 } = {}) {
  if (!LLAVE) return { error: 'Este comando necesita la llave de YouTube (YOUTUBE_API_KEY en el archivo de llaves).' };
  const p = { part: 'id', type: 'video', q: frase, order: 'viewCount', videoDuration: 'short', maxResults: Math.min(50, max), publishedAfter: new Date(Date.now() - dias * 86400000).toISOString() };
  if (idioma) p.relevanceLanguage = idioma; if (region) p.regionCode = region;
  const b = await api('search', p, 100); if (b.error) return b;
  const vs = await videosApi((b.items || []).map(y => (y.id || {}).videoId).filter(Boolean)); if (vs.error) return vs;
  const out = [], vistos = new Set();
  for (const v of vs.filter(y => y.segundos <= 185).sort((a, c) => (c.vistas || 0) - (a.vistas || 0))) {
    // El outlier se saca para los canales de los videos más vistos (cada canal nuevo cuesta 3 unidades).
    if (vistos.size < canales || vistos.has(v.canalId)) { vistos.add(v.canalId); out.push(limpia(await conOutlier(v))); } else out.push(limpia(v));
  }
  return out.sort((a, c) => (c.outlier ?? -1) - (a.outlier ?? -1) || (c.vistas || 0) - (a.vistas || 0));
}
function sacaJson(text, nombre) {
  const i = text.indexOf(nombre + ' = {'); const j = i < 0 ? text.indexOf(nombre + '"] = {') : i;
  if (j < 0) return null;
  const ini = text.indexOf('{', j); let prof = 0, enTexto = false, esc = false;
  for (let k = ini; k < text.length; k++) {
    const c = text[k];
    if (enTexto) { if (esc) esc = false; else if (c === '\\') esc = true; else if (c === '"') enTexto = false; continue; }
    if (c === '"') enTexto = true; else if (c === '{') prof++; else if (c === '}') { prof--; if (prof === 0) { try { return JSON.parse(text.slice(ini, k + 1)); } catch { return null; } } }
  }
  return null;
}
function busca(o, clave, out = []) {
  if (!o || typeof o !== 'object') return out;
  if (Array.isArray(o)) { for (const x of o) busca(x, clave, out); return out; }
  for (const k of Object.keys(o)) { if (k === clave) out.push(o[k]); busca(o[k], clave, out); }
  return out;
}
// «3.4K views», «1.2M views», «582,767 views», «No views» → número
function aNumero(s) {
  if (s == null) return null;
  const m = String(s).replace(/,/g, '').match(/([\d.]+)\s*([KMB])?/i);
  if (!m) return /no views/i.test(String(s)) ? 0 : null;
  const mult = { K: 1e3, M: 1e6, B: 1e9 }[(m[2] || '').toUpperCase()] || 1;
  return Math.round(parseFloat(m[1]) * mult);
}
const mediana = a => { const b = a.filter(x => x != null).sort((x, y) => x - y); if (!b.length) return null; const m = Math.floor(b.length / 2); return b.length % 2 ? b[m] : Math.round((b[m - 1] + b[m]) / 2); };
const idDe = s => { const m = String(s).match(/(?:v=|shorts\/|youtu\.be\/|^)([\w-]{11})(?:[?&/]|$)/); return m ? m[1] : null; };
const red = (n, d = 1) => n == null ? null : Math.round(n * 10 ** d) / 10 ** d;

// Memoria entre corridas: canales ya leídos (6 horas) y vistas de cada video con su hora.
fs.mkdirSync(DATOS, { recursive: true });
const F_VISTAS = path.join(DATOS, 'yt_vistas.json'), F_CANALES = path.join(DATOS, 'yt_canales.json');
const lee = f => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return {}; } };
const VISTAS = lee(F_VISTAS), CANALES = lee(F_CANALES);
function guardaTodo() {
  fs.writeFileSync(F_VISTAS, JSON.stringify(VISTAS)); fs.writeFileSync(F_CANALES, JSON.stringify(CANALES)); guardaUso();
  try { for (const k of Object.keys(VIDEOS)) if (Date.now() - VIDEOS[k].t > 6 * 3600000) delete VIDEOS[k]; fs.writeFileSync(F_VIDEOS, JSON.stringify(VIDEOS)); } catch {}
}
function anotaVistas(id, vistas) {
  if (vistas == null) return null;
  const h = VISTAS[id] = VISTAS[id] || []; const ahora = Date.now(); let subiendo = null;
  const previa = h.filter(p => ahora - p[0] > 20 * 60000).slice(-1)[0];
  if (previa) subiendo = red((vistas - previa[1]) / ((ahora - previa[0]) / 3600000), 1);
  h.push([ahora, vistas]); if (h.length > 40) h.splice(0, h.length - 40);
  return subiendo;
}

const F_VIDEOS = path.join(DATOS, 'yt_videos.json'); const VIDEOS = lee(F_VIDEOS);
async function videoPagina(idOUrl) {
  const id = idDe(idOUrl); if (!id) return { error: 'no entendí el video: ' + idOUrl };
  const guardado = VIDEOS[id]; if (guardado && Date.now() - guardado.t < 45 * 60000) return { ...guardado.v };
  const r = await pagina('https://www.youtube.com/watch?v=' + id);
  const p = sacaJson(r.text, 'ytInitialPlayerResponse');
  if (!p || !p.videoDetails) return { id, error: 'YouTube no dio los datos (' + r.status + ')' };
  const d = p.videoDetails, mf = (p.microformat || {}).playerMicroformatRenderer || {};
  const vistas = Number(d.viewCount), fecha = mf.publishDate || mf.uploadDate || null;
  const horas = fecha ? Math.max(1, (Date.now() - new Date(fecha).getTime()) / 3600000) : null;
  const likes = (r.text.match(/"likeCount":"?(\d+)/) || [])[1];
  const com = (r.text.match(/"commentCount":\{"simpleText":"([\d.,KM]+)"/) || r.text.match(/"contextualInfo":\{"runs":\[\{"text":"([\d.,KM]+)"/) || [])[1];
  const out = {
    id, titulo: d.title, canal: d.author, canalId: d.channelId, publicado: fecha, segundos: Number(d.lengthSeconds),
    vistas, likes: likes ? Number(likes) : null, comentarios: aNumero(com),
    interaccion_pct: likes && vistas ? red(100 * Number(likes) / vistas, 1) : null,
    vistas_por_hora: horas ? red(vistas / horas, 1) : null,
    subiendo_por_hora: anotaVistas(id, vistas),
    etiquetas: d.keywords || [], descripcion: d.shortDescription || '',
    _subtitulos: ((p.captions || {}).playerCaptionsTracklistRenderer || {}).captionTracks || [],
  };
  VIDEOS[id] = { t: Date.now(), v: out };
  return out;
}

async function canalPagina(ref, cuantos = 30, { fresco = false } = {}) {
  let base;
  if (/^UC[\w-]{22}$/.test(ref)) base = 'https://www.youtube.com/channel/' + ref;
  else if (/^https?:/.test(ref)) base = ref.replace(/\/(shorts|videos|featured)?\/?$/, '');
  else base = 'https://www.youtube.com/' + (ref.startsWith('@') ? ref : '@' + ref);
  const cache = CANALES[base];
  if (cache && Date.now() - cache.leido < (fresco ? 20 * 60000 : 6 * 3600000) && cache.shorts.length) return cache;
  const r = await pagina(base + '/shorts');
  const d = sacaJson(r.text, 'ytInitialData');
  if (!d) return { ref, error: 'YouTube no dio los datos (' + r.status + ')' };
  const meta = busca(d, 'channelMetadataRenderer')[0] || {};
  const subs = (JSON.stringify(d).match(/"([\d.,]+[KMB]?) subscribers"/) || [])[1];
  const shorts = busca(d, 'shortsLockupViewModel').slice(0, cuantos).map(s => ({
    id: (((s.onTap || {}).innertubeCommand || {}).reelWatchEndpoint || {}).videoId || idDe((s.entityId || '').replace('shorts-shelf-item-', '')),
    titulo: ((s.overlayMetadata || {}).primaryText || {}).content || null,
    vistas: aNumero(((s.overlayMetadata || {}).secondaryText || {}).content),
  })).filter(s => s.id);
  const med = mediana(shorts.map(s => s.vistas));
  const out = { canal: meta.title || null, canalId: meta.externalId || null, suscriptores: aNumero(subs), mediana: med, leido: Date.now(),
    shorts: shorts.map(s => ({ ...s, outlier: med ? red(s.vistas / med, 1) : null })) };
  CANALES[base] = out; if (out.canalId) CANALES['https://www.youtube.com/channel/' + out.canalId] = out;
  return out;
}

// Outlier de un video: sus vistas entre la mediana de los OTROS Shorts recientes de su canal.
async function conOutlier(v) {
  if (v.error || !v.canalId) return v;
  const c = await canal(v.canalId);
  if (c.error) return { ...v, outlier: null };
  const otros = c.shorts.filter(s => s.id !== v.id).map(s => s.vistas);
  const med = mediana(otros);
  return { ...v, suscriptores: c.suscriptores, mediana_del_canal: med, shorts_del_canal: otros.length, outlier: med ? red(v.vistas / med, 1) : null };
}

async function buscar(frase, { cuando = null, porVistas = false, max = 25 } = {}) {
  // Filtro de YouTube: tipo Shorts (9) y, si se pide, fecha de subida (semana 3, mes 4, año 5).
  // Ojo (27-nov-2026): YouTube regresa «sin resultados» si se pide Shorts + orden por vistas.
  // Por eso «--vistas» junta dos búsquedas y ordena aquí:
  //   1) Shorts con la fecha pedida (sin orden), y
  //   2) videos ordenados por vistas con la misma fecha, de los que se quedan los de 3 minutos o menos.
  const cod = { semana: 3, mes: 4, anio: 5 }[cuando];
  const sp = bytes => encodeURIComponent(Buffer.from(bytes).toString('base64'));
  const url = bytes => 'https://www.youtube.com/results?search_query=' + encodeURIComponent(frase) + '&sp=' + sp(bytes);
  const f1 = [...(cod ? [0x08, cod] : []), 0x10, 0x09];
  const r = await pagina(url([0x12, f1.length, ...f1]));
  const d = sacaJson(r.text, 'ytInitialData');
  if (!d) return { error: 'YouTube no dio la búsqueda (' + r.status + ')' };
  let ids = busca(d, 'shortsLockupViewModel').map(s => (((s.onTap || {}).innertubeCommand || {}).reelWatchEndpoint || {}).videoId)
    .concat(busca(d, 'videoRenderer').map(v => v.videoId)).filter(Boolean);
  if (porVistas) {
    const f2 = [...(cod ? [0x08, cod] : []), 0x10, 0x01];
    const r2 = await pagina(url([0x08, 0x03, 0x12, f2.length, ...f2]));
    const d2 = sacaJson(r2.text, 'ytInitialData');
    const seg = t => { const p = String(t || '').split(':').map(Number); return p.some(isNaN) ? null : p.reduce((a, x) => a * 60 + x, 0); };
    const cortos = d2 ? busca(d2, 'videoRenderer').filter(v => { const s = seg((v.lengthText || {}).simpleText); return s != null && s <= 185; }).map(v => v.videoId) : [];
    ids = cortos.concat(ids);
  }
  ids = [...new Set(ids)].slice(0, porVistas ? max * 2 : max);
  let out = [];
  for (const id of ids) out.push(limpia(await conOutlier(await video(id))));
  out = out.filter(v => !v.error && (!porVistas || v.segundos <= 185));
  if (porVistas) out = out.sort((x, y) => (y.vistas || 0) - (x.vistas || 0)).slice(0, max);
  return out;
}

async function virales(canales, { dias = 30, min = 3 } = {}) {
  const out = [];
  for (const ref of canales) {
    const c = await canal(ref);
    if (c.error) { out.push({ canal: ref, error: c.error }); continue; }
    // La pestaña de Shorts no trae fechas: se abren solo los que le ganan a su canal para ver fecha y vistas exactas.
    for (const s of c.shorts.filter(x => x.outlier != null && x.outlier >= min).slice(0, 6)) {
      const v = await video(s.id); if (v.error) continue;
      const edad = v.publicado ? (Date.now() - new Date(v.publicado).getTime()) / 86400000 : null;
      if (edad != null && edad > dias) continue;
      const otros = c.shorts.filter(x => x.id !== s.id).map(x => x.vistas), med = mediana(otros);
      out.push(limpia({ ...v, suscriptores: c.suscriptores, mediana_del_canal: med, outlier: med ? red(v.vistas / med, 1) : null }));
    }
  }
  return out.sort((a, b) => (b.outlier || 0) - (a.outlier || 0));
}

// ───────── Lo que se agregó el 27-nov-2026 (lo que faltaba frente a vidIQ y cosas que vidIQ no hace) ─────────

// Los Shorts que YouTube junta bajo un hashtag (página pública). Trae videos de canales que no conocemos.
async function hashtag(tag) {
  const r = await pagina('https://www.youtube.com/hashtag/' + encodeURIComponent(String(tag).replace(/^#/, '')) + '/shorts');
  const d = sacaJson(r.text, 'ytInitialData');
  if (!d) return { error: 'YouTube no dio el hashtag ' + tag + ' (' + r.status + ')' };
  return busca(d, 'shortsLockupViewModel').map(s => ({
    id: (((s.onTap || {}).innertubeCommand || {}).reelWatchEndpoint || {}).videoId || idDe((s.entityId || '').replace('shorts-shelf-item-', '')),
    vistas: aNumero(((s.overlayMetadata || {}).secondaryText || {}).content),
  })).filter(s => s.id);
}

// DESCUBRIR: canales que NO están en las listas y que tienen un Short reciente con muchas vistas.
// Sale de los hashtags del nicho. Es lo que tapa el hueco de «virales de canales que no conocemos».
async function descubrir(tags, { dias = 30, minVistas = 30000, conocidos = [], max = 50 } = {}) {
  const ya = new Set(conocidos); const cand = new Map(); const fallas = [];
  for (const t of tags) {
    const h = await hashtag(t);
    if (h.error) { fallas.push(h.error); continue; }
    for (const s of h) if (s.vistas != null && s.vistas >= minVistas && !cand.has(s.id)) cand.set(s.id, { ...s, hashtag: t });
  }
  const out = [];
  for (const c of [...cand.values()].slice(0, max)) {
    const v = await video(c.id); if (v.error || ya.has(v.canalId)) continue;
    const edad = v.publicado ? (Date.now() - new Date(v.publicado).getTime()) / 86400000 : null;
    if (edad == null || edad > dias || v.segundos > 185) continue;
    out.push({ ...limpia(await conOutlier(v)), hashtag: c.hashtag, canal_nuevo: true });
  }
  out.sort((a, b) => (b.outlier || 0) - (a.outlier || 0));
  if (fallas.length) out.push({ canal: 'hashtags', error: fallas.join('; ') });
  return out;
}

// NUEVOS: lo que subieron los canales de la lista en las últimas horas, y cuáles ya van despegando.
// Sirve para saber el mismo día si alguien sacó un tema del banco, y qué tema está arrancando fuerte.
async function nuevos(canales, { horas = 72, porCanal = LLAVE ? 30 : 3 } = {}) {
  const out = [];
  for (const ref of canales) {
    const c = await canal(ref, 30, { fresco: true });
    if (c.error) { out.push({ canal: ref, error: c.error }); continue; }
    for (const s of c.shorts.slice(0, porCanal)) {       // la pestaña de Shorts viene del más nuevo al más viejo
      const v = await video(s.id); if (v.error) continue;
      const edad = v.publicado ? (Date.now() - new Date(v.publicado).getTime()) / 3600000 : null;
      if (edad == null || edad > horas) break;
      const med = mediana(c.shorts.filter(x => x.id !== s.id).map(x => x.vistas));
      out.push({ ...limpia(v), suscriptores: c.suscriptores, mediana_del_canal: med, outlier: med ? red(v.vistas / med, 1) : null,
        horas_publicado: red(edad, 0), ya_le_gano_a_su_canal: med ? v.vistas >= med : null });
    }
  }
  return out.sort((a, b) => (b.vistas_por_hora || 0) - (a.vistas_por_hora || 0));
}

// TEMA: ¿ya está hecho este aparato? Quién del nicho lo hizo, cuándo y cómo le fue; qué hay en YouTube
// este mes y este año; cómo lo busca la gente. Al final da un veredicto, que es solo una guía.
const VACIAS = new Set('como funciona funcionan porque para sirve dentro tiene esta este esto esos esas unas unos tus the how works does why your what inside'.split(' '));
function palabrasDe(frase, extra) {
  if (extra) return String(extra).split(',').map(x => sinAcentos(x).trim()).filter(Boolean);
  const w = sinAcentos(frase).split(/[^a-z0-9ñ]+/).filter(x => x.length > 3 && !VACIAS.has(x));
  return w.slice(0, 1).map(x => x.replace(/(es|s)$/, ''));       // por defecto, el nombre del aparato (la primera palabra con peso)
}
async function tema(frase, { en = null, palabras = null, palabrasEn = null, listas = [] } = {}) {
  const claves = palabrasDe(frase, palabras), clavesEn = en ? palabrasDe(en, palabrasEn) : [];
  const toca = (titulo, ks) => { const t = sinAcentos(titulo); return ks.some(k => t.includes(k)); };
  const corto = v => ({ id: v.id, titulo: v.titulo, canal: v.canal, suscriptores: v.suscriptores ?? null, vistas: v.vistas, outlier: v.outlier ?? null, publicado: (v.publicado || '').slice(0, 10) || null, segundos: v.segundos ?? null });
  // 1) Los canales de las listas
  const nicho = [];
  for (const ref of listas) {
    const c = await canal(ref); if (c.error) continue;
    for (const s of c.shorts) if (toca(s.titulo, claves.concat(clavesEn))) nicho.push({ ...s, canal: c.canal, suscriptores: c.suscriptores });
  }
  nicho.sort((a, b) => (b.vistas || 0) - (a.vistas || 0));
  for (const s of nicho.slice(0, 8)) { const v = await video(s.id); if (!v.error) { s.publicado = v.publicado; s.segundos = v.segundos; s.vistas = v.vistas; } }
  // 2) YouTube: este mes y los más vistos del año
  const filtra = (l, ks) => Array.isArray(l) ? l.filter(v => toca(v.titulo, ks)) : [];
  const mes = filtra(await buscar(frase, { cuando: 'mes', max: 20 }), claves);
  const anio = filtra(await buscar(frase, { cuando: 'anio', porVistas: true, max: 20 }), claves);
  const ingles = en ? filtra(await buscar(en, { cuando: 'anio', porVistas: true, max: 15 }), clavesEn) : null;
  const sug = await sugerencias(frase);
  // 3) Cuentas y veredicto
  const todos = [...new Map([...mes, ...anio].map(v => [v.id, v])).values()];
  // Si YouTube no dejó abrir algún video del nicho (por tantas lecturas), su fecha se toma de las búsquedas.
  for (const s of nicho) { const v = todos.find(x => x.id === s.id); if (v && !s.publicado) { s.publicado = v.publicado; s.segundos = v.segundos; s.vistas = v.vistas; } }
  const mejorMes = mes.slice().sort((a, b) => (b.vistas || 0) - (a.vistas || 0))[0];
  const outs = todos.map(v => v.outlier).filter(x => x != null);
  const hace = f => f ? (Date.now() - new Date(f).getTime()) / 86400000 : null;
  const reciente = nicho.filter(s => s.publicado && hace(s.publicado) <= 30);
  let veredicto;
  if (mes.length >= 8) veredicto = 'Muy hecho este mes: ' + mes.length + ' videos en YouTube en 30 días (el mejor, ' + mejorMes.vistas + ' vistas, de ' + mejorMes.canal + '). Solo vale con una pieza o un ángulo que no esté en esos títulos.';
  else if (reciente.some(s => s.vistas >= 100000)) veredicto = 'Un canal del nicho lo sacó hace menos de un mes y le fue bien: el aparato jala, pero hay que tomar otra pieza u otro ángulo.';
  else if (reciente.length) veredicto = 'Un canal del nicho lo sacó hace menos de un mes y no le fue muy bien: revisar cómo lo contó antes de escogerlo.';
  else if (todos.length >= 10) veredicto = 'Ya hay varios videos del tema en YouTube; solo vale con un ángulo que no esté (ver los títulos).';
  else if (todos.length <= 2 && (!ingles || ingles.length >= 2)) veredicto = 'Casi nadie lo ha hecho en español' + (ingles && ingles.length ? ' y en inglés sí existe: buen candidato.' : '.');
  else veredicto = 'Hay pocos videos del tema: está libre, pero la señal de interés también es poca.';
  return {
    tema: frase, palabras_buscadas: claves.concat(clavesEn),
    veredicto,
    en_los_canales_del_nicho: nicho.slice(0, 12).map(corto),
    youtube_este_mes: mes.map(corto), youtube_mas_vistos_del_anio: anio.slice(0, 12).map(corto),
    en_ingles: ingles ? ingles.slice(0, 10).map(corto) : 'no se pidió (agregar --en "<nombre en inglés>")',
    cuentas: { videos_encontrados: todos.length, mediana_de_vistas: mediana(todos.map(v => v.vistas)), mediana_de_outlier: mediana(outs.map(x => Math.round(x * 10))) == null ? null : mediana(outs.map(x => Math.round(x * 10))) / 10 },
    como_lo_busca_la_gente: sug,
  };
}

// FORMAS: qué forma de título está ganando. Junta los títulos por su forma y compara su outlier.
const FORMAS = [
  ['¿Cómo sabe [la máquina] que…?', /^\W*c[oó]mo (sabe|decide)/i],
  ['[La pieza] NO es / NO está de adorno', /\bNO\b\s+(es|est[aá]n?|son|deben?|sirven?|gira)/],
  ['¿Cómo funciona…?', /c[oó]mo funciona|how .* works?/i],
  ['Cómo se hace / Así se hace', /c[oó]mo se (hace|construye|fabrica)|as[ií] se hace|how .* (is|are) made/i],
  ['¿Qué pasa si…? / Si haces esto…', /qu[eé] pasa(r[ií]a)? si|^\W*si |what happens if/i],
  ['¿Qué hay dentro…? / Por dentro', /qu[eé] hay dentro|por dentro|what.?s inside|inside/i],
  ['El truco / El secreto', /truco|secreto|secret/i],
  ['¿Por qué…?', /^\W*por qu[eé]|^\W*why/i],
  ['Le habla a quien mira (tu, tus)', /\b(tu|tus|your)\b/i],
];
function formas(videos) {
  const g = new Map();
  for (const v of videos.filter(x => !x.error && x.titulo)) {
    const f = (FORMAS.find(([, re]) => re.test(v.titulo)) || ['Otra forma'])[0];
    if (!g.has(f)) g.set(f, []); g.get(f).push(v);
  }
  const m10 = a => { const m = mediana(a.filter(x => x != null).map(x => Math.round(x * 10))); return m == null ? null : m / 10; };
  return [...g.entries()].map(([forma, l]) => {
    const mejor = l.slice().sort((a, b) => (b.outlier || 0) - (a.outlier || 0))[0];
    return { forma, videos: l.length, canales: new Set(l.map(v => v.canal)).size, mediana_de_outlier: m10(l.map(v => v.outlier)), mediana_de_vistas: mediana(l.map(v => v.vistas)),
      mejor: mejor.titulo + ' (' + mejor.canal + ', ' + mejor.vistas + ' vistas, ' + mejor.outlier + '×)', seguro: l.length >= 10 && new Set(l.map(v => v.canal)).size >= 3 ? 'sí' : 'por probar (pocos casos o de un solo canal)' };
  }).sort((a, b) => (b.mediana_de_outlier || 0) - (a.mediana_de_outlier || 0));
}

// PRUEBA: revisa que cada parte siga funcionando (YouTube cambia sus páginas sin avisar).
async function prueba() {
  const pasos = [
    ['llave de YouTube: video', async () => { if (!LLAVE) throw new Error('no hay llave pegada'); const v = await videosApi(['WkNiJa0AE2g']); if (v.error) throw new Error(v.error); return v[0].vistas > 0 && !!v[0].publicado; }],
    ['llave de YouTube: canal', async () => { if (!LLAVE) throw new Error('no hay llave pegada'); const c = await canalApi('UChHviuobkh3Uuzao-zFJAag', 30, { fresco: true }); if (c.error) throw new Error(c.error); return c.shorts.length > 0 && c.mediana > 0; }],
    ['página pública: video', async () => { const v = await videoPagina('WkNiJa0AE2g'); return v.vistas > 0 && !!v.publicado; }],
    ['página pública: canal', async () => { const c = await canalPagina('UChHviuobkh3Uuzao-zFJAag', 30, { fresco: true }); return !c.error && c.shorts.length > 0 && c.mediana > 0; }],
    ['buscar', async () => { const b = await buscar('cómo funciona por dentro', { max: 2 }); return Array.isArray(b) && b.length > 0; }],
    ['buscar --vistas', async () => { const b = await buscar('cómo funciona por dentro', { cuando: 'mes', porVistas: true, max: 2 }); return Array.isArray(b) && b.length > 0; }],
    ['hashtag (descubrir)', async () => { const h = await hashtag('comofunciona'); return Array.isArray(h) && h.length > 0 && h.some(x => x.vistas != null); }],
    ['sugerencias', async () => (await sugerencias('cómo funciona el cajero')).length > 0],
  ];
  const out = [];
  for (const [nombre, f] of pasos) { let ok = false, nota = ''; try { ok = !!(await f()); } catch (e) { nota = e.message; } const esPagina = !/^llave/.test(nombre); out.push({ parte: nombre, resultado: ok ? 'bien' : FRENADO && esPagina ? 'FRENADO' : 'FALLA', nota: !ok && FRENADO && esPagina ? 'YouTube frenó las páginas; no es que esté roto. Esperar y repetir.' : nota }); }
  return out;
}

async function sugerencias(frase, { preguntas = false } = {}) {
  const pide = async q => {
    const r = await fetch('https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=es&gl=MX&q=' + encodeURIComponent(q), { headers: { 'user-agent': UA } });
    const b = await r.arrayBuffer(); let t;
    try { t = new TextDecoder('utf-8', { fatal: true }).decode(b); } catch { t = new TextDecoder('latin1').decode(b); }
    try { return JSON.parse(t)[1] || []; } catch { return []; }
  };
  const semillas = preguntas ? ['por qué ', 'cómo ', 'para qué sirve ', 'qué es ', 'cuánto '].map(p => p + frase) : [frase, frase + ' '];
  const out = [];
  for (const s of semillas) { for (const x of await pide(s)) if (!out.includes(x)) out.push(x); await espera(200); }
  return out;
}

async function guion(idOUrl) {
  const v = await videoPagina(idOUrl); if (v.error) return v;
  const pistas = v._subtitulos; if (!pistas.length) return { id: v.id, titulo: v.titulo, error: 'este video no tiene subtítulos en YouTube' };
  const p = pistas.find(x => /^es/.test(x.languageCode)) || pistas[0];
  const r = await fetch(p.baseUrl + '&fmt=json3', { headers: HEAD });
  let texto = '';
  try { texto = (JSON.parse(await r.text()).events || []).map(e => (e.segs || []).map(s => s.utf8).join('')).join(' ').replace(/\s+/g, ' ').trim(); } catch {}
  if (!texto) return { id: v.id, titulo: v.titulo, error: 'YouTube no entregó el texto de los subtítulos; se puede sacar con el Whisper de la computadora' };
  return { id: v.id, titulo: v.titulo, canal: v.canal, idioma: p.languageCode, segundos: v.segundos, palabras: texto.split(' ').length, texto };
}

function limpia(v) { const { _subtitulos, descripcion, ...r } = v; return { ...r, descripcion: (descripcion || '').slice(0, 300) }; }
function tabla(filas) {
  if (!Array.isArray(filas)) return JSON.stringify(filas, null, 1);
  return filas.map(v => v.error ? '! ' + (v.canal || v.id) + ': ' + v.error :
    [String(v.outlier ?? '—').padStart(7) + '×', String(v.vistas).padStart(9), (String(v.vistas_por_hora ?? '—') + '/h').padStart(10), (v.publicado || '').slice(0, 10),
      (Math.floor(v.segundos / 60) + ':' + String(v.segundos % 60).padStart(2, '0')).padStart(5), ((v.canal || '') + ' (' + (v.suscriptores ?? '?') + ')').slice(0, 30).padEnd(30), (v.titulo || '').slice(0, 70)].join('  ')).join('\n');
}

(async () => {
  const [cmd, ...resto] = process.argv.slice(2);
  const bandera = n => resto.includes('--' + n);
  const valor = (n, def) => { const i = resto.indexOf('--' + n); return i >= 0 ? resto[i + 1] : def; };
  const CON_VALOR = ['--max', '--dias', '--min', '--tags', '--min-vistas', '--en', '--palabras', '--palabras-en', '--horas', '--listas', '--idioma', '--region', '--canales'];
  const args = resto.filter((a, i) => !a.startsWith('--') && !CON_VALOR.includes(resto[i - 1]));
  const listas = () => String(valor('listas', LISTA_ES + ',' + LISTA_EN)).split(',').flatMap(leeLista);
  let out;
  if (cmd === 'video') { out = []; for (const a of args) out.push(limpiaLarga(await conOutlier(await video(a)))); }
  else if (cmd === 'canal') out = await canal(args[0], Number(args[1]) || 30);
  else if (cmd === 'buscar') out = await buscar(args[0], { cuando: bandera('semana') ? 'semana' : bandera('mes') ? 'mes' : bandera('anio') ? 'anio' : null, porVistas: bandera('vistas'), max: Number(valor('max', 25)) });
  else if (cmd === 'virales') {
    const lista = fs.existsSync(args[0]) ? fs.readFileSync(args[0], 'utf8').split(/\r?\n/).map(l => l.split('#')[0].trim()).filter(Boolean) : args[0].split(',');
    out = await virales(lista, { dias: Number(valor('dias', 30)), min: Number(valor('min', 3)) });
  }
  else if (cmd === 'sugerencias') out = await sugerencias(args[0], { preguntas: bandera('preguntas') });
  else if (cmd === 'guion') out = await guion(args[0]);
  else if (cmd === 'descubrir') out = await descubrir(String(valor('tags', 'comofunciona,pordentro,asifunciona,ingenieria,mecanica,howitworks,engineeringexplained')).split(','),
    { dias: Number(valor('dias', 30)), minVistas: Number(valor('min-vistas', 30000)), conocidos: listas(), max: Number(valor('max', 50)) });
  else if (cmd === 'nuevos') out = await nuevos(args[0] ? leeLista(args[0]) : leeLista(LISTA_ES), { horas: Number(valor('horas', 72)) });
  else if (cmd === 'tema') out = await tema(args[0], { en: valor('en', null), palabras: valor('palabras', null), palabrasEn: valor('palabras-en', null), listas: listas() });
  else if (cmd === 'formas') {
    // Recibe un resultado ya guardado (.json de virales, buscar, descubrir o nuevos) o una lista de canales (.txt).
    const a = args[0] || LISTA_ES;
    // Con una lista de canales se usan TODOS sus Shorts recientes (unos 30 por canal), los que pegaron y los que no:
    // así la comparación no sale solo de ganadores.
    let vs;
    if (/\.json$/i.test(a)) vs = JSON.parse(fs.readFileSync(a, 'utf8'));
    else { vs = []; for (const ref of leeLista(a)) { const c = await canal(ref); if (!c.error) vs.push(...c.shorts.map(s => ({ ...s, canal: c.canal }))); } }
    out = formas(vs);
  }
  else if (cmd === 'global') out = await global(args[0], { dias: Number(valor('dias', 30)), idioma: valor('idioma', 'es'), region: valor('region', null), max: Number(valor('max', 50)), canales: Number(valor('canales', 25)) });
  else if (cmd === 'prueba') { out = await prueba(); guardaTodo(); console.log('Hoy: ' + USO.paginas + ' páginas leídas y ' + (USO.unidades || 0) + ' de 10,000 unidades de la llave.\n' + out.map(p => p.resultado.padEnd(9) + p.parte + (p.nota ? '  (' + p.nota + ')' : '')).join('\n')); process.exit(out.some(p => p.resultado !== 'bien') ? 2 : 0); }
  else { console.error('Uso: node yt.js video|canal|buscar|global|virales|sugerencias|guion|descubrir|nuevos|tema|formas|prueba …  (ver el encabezado del archivo)'); process.exit(1); }
  guardaTodo();
  if (avisoFreno()) console.error('AVISO: ' + avisoFreno());
  if (USO.unidades > 7000) console.error('AVISO: van ' + USO.unidades + ' de 10,000 unidades de la llave de YouTube hoy.');
  if (!avisoFreno() && USO.paginas > AVISO_DIA) console.error('AVISO: van ' + USO.paginas + ' páginas de YouTube leídas hoy; arriba de ' + TOPE_DIA + ' el programa se detiene solo para que YouTube no frene.');
  console.log(bandera('tabla') && Array.isArray(out) && (!out[0] || 'vistas' in out[0] || out[0].error) ? tabla(out) : JSON.stringify(out, null, 1));
})().catch(e => { console.error('ERROR:', e.message); process.exit(1); });

function limpiaLarga(v) { const { _subtitulos, ...r } = v; return r; }
