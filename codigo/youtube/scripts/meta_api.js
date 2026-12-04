#!/usr/bin/env node
// Los números de Facebook y de Instagram, cada red por separado, SIN navegador.
// Usa la entrada oficial de Meta (Graph API) con el permiso de solo lectura de la página (meta_permiso.js).
//
//   node meta_api.js todo [--max 25]     cada reel con sus números de Facebook y los de Instagram, aparte
//   node meta_api.js facebook            solo los reels de la página de Facebook
//   node meta_api.js instagram           solo los reels de Instagram
//   node meta_api.js cuentas             seguidores de la página y de la cuenta de Instagram
//   node meta_api.js curva <id de reel de Facebook>   cuántos siguen viendo en cada momento
//
// REGLA DEL CANAL: cada red se mide por separado y nunca se restan ni se mezclan. Aquí el número de Facebook
// sale del reel de Facebook y el de Instagram del reel de Instagram. «vistas_fb_segun_instagram» y
// «vistas_sumadas» vienen del lado de Instagram solo como comprobación; no se usan para reportar.
// Los datos de Meta pueden llevar hasta 48 horas de retraso en algunos números (lo dice su guía).
const fs = require('fs');
const F_ENV = require('os').homedir() + '/Documents/VideoHub/films/.env';
const leeEnv = n => { try { const m = fs.readFileSync(F_ENV, 'utf8').match(new RegExp('^' + n + '=(.*)$', 'm')); return m ? m[1].trim().replace(/^["']|["']$/g, '') : ''; } catch { return ''; } };
const T = leeEnv('META_PAGE_TOKEN'), PAG = leeEnv('META_PAGE_ID'), IG = leeEnv('META_IG_ID');
const G = 'https://graph.facebook.com/v27.0/';
const red = (n, d = 1) => n == null ? null : Math.round(n * 10 ** d) / 10 ** d;
async function pide(ruta, params = {}) {
  const r = await fetch(G + ruta + '?' + new URLSearchParams(params), { headers: { authorization: 'Bearer ' + T } });
  const j = await r.json().catch(() => ({}));
  if (j.error) { const e = j.error; return { error: (/expired|invalid|session/i.test(e.message || '') && [190, 102].includes(e.code) ? 'el permiso de Meta ya no sirve (¿cambió la contraseña de Facebook?); hay que sacarlo otra vez: recetas, «permiso de Meta»' : 'Meta contestó: ' + (e.message || '').slice(0, 160)) + ' (código ' + e.code + ')' }; }
  return j;
}
const valores = ins => Object.fromEntries((ins.data || []).map(m => [m.name, m.values && m.values[0] ? m.values[0].value : (m.total_value || {}).value]));
const suma = o => o && typeof o === 'object' ? Object.values(o).reduce((a, b) => a + (Number(b) || 0), 0) : null;
const clave = s => String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9 ]/g, '').replace(/\s+/g, ' ').trim().slice(0, 40);

// La curva de Facebook viene como {"0":0.99,"1":0.97,…}: partes iguales del video, de inicio a fin.
function curvaFb(graf, segundos) {
  if (!graf || typeof graf !== 'object') return null;
  const pts = Object.keys(graf).map(Number).sort((a, b) => a - b).map(k => graf[k]); const n = pts.length; if (!n) return null;
  const enParte = p => red(100 * pts[Math.min(n - 1, Math.round(p * (n - 1)))]);
  // Los primeros puntos, con el segundo que de verdad les toca (en un video de 128 s hay un punto cada 3.2 s).
  const paso = segundos ? segundos / (n - 1) : null; const inicio = {};
  if (paso) for (const k of [1, 2, 3]) if (k < n) inicio['a_los_' + Math.round(k * paso) + '_s'] = red(100 * pts[k]);
  return { resumen: { ...inicio, a_la_mitad: enParte(0.5), al_75_pct: enParte(0.75), al_final: enParte(1) }, puntos: n, segundos_entre_puntos: paso ? red(paso) : null, curva: pts.map(x => red(100 * x)) };
}
async function facebook(max = 25) {
  const l = await pide(PAG + '/video_reels', { fields: 'id,description,created_time,length,permalink_url,views,comments.summary(true).limit(0)', limit: max });
  if (l.error) return l;
  const out = [];
  for (const r of l.data || []) {
    const v = valores(await pide(r.id + '/video_insights', {}));
    const soc = v.post_video_social_actions || {};
    const c = curvaFb(v.post_video_retention_graph, r.length);
    out.push({ id: r.id, titulo: (r.description || '').split('\n')[0].slice(0, 110), publicado: r.created_time, segundos: red(r.length, 0), enlace: r.permalink_url ? 'https://www.facebook.com' + r.permalink_url : null,
      vistas: r.views ?? v.fb_reels_total_plays ?? null, primeras_vistas: v.blue_reels_play_count ?? null, repeticiones: v.fb_reels_replay_count ?? null,
      me_gusta: suma(v.post_video_likes_by_reaction_type), comentarios: soc.COMMENT ?? ((r.comments || {}).summary || {}).total_count ?? 0, compartidos: soc.SHARE ?? 0,
      seguidores_ganados: v.post_video_followers ?? null, segundos_promedio: v.post_video_avg_time_watched != null ? red(v.post_video_avg_time_watched / 1000) : null,
      minutos_vistos: v.post_video_view_time != null ? Math.round(v.post_video_view_time / 60000) : null,
      siguen_viendo_pct: c ? c.resumen : null, _curva: c });
  }
  return out;
}
async function instagram(max = 25) {
  if (!IG) return { error: 'no hay cuenta de Instagram ligada al permiso' };
  const l = await pide(IG + '/media', { fields: 'id,caption,media_type,media_product_type,permalink,timestamp,like_count,comments_count', limit: max });
  if (l.error) return l;
  const out = [];
  for (const m of (l.data || []).filter(x => x.media_product_type === 'REELS')) {
    // Se piden por grupos: si una métrica no existe para ese reel, Meta rechaza todo el grupo.
    const v = {};
    for (const grupo of ['views,reach,saved,shares,likes,comments,total_interactions,ig_reels_avg_watch_time,ig_reels_video_view_total_time', 'reels_skip_rate', 'reposts', 'facebook_views,crossposted_views']) {
      const r = await pide(m.id + '/insights', { metric: grupo }); if (!r.error) Object.assign(v, valores(r));
    }
    out.push({ id: m.id, titulo: (m.caption || '').split('\n')[0].slice(0, 110), publicado: m.timestamp, enlace: m.permalink,
      vistas: v.views ?? null, personas: v.reach ?? null, me_gusta: v.likes ?? m.like_count ?? null, comentarios: v.comments ?? m.comments_count ?? null, compartidos: v.shares ?? null,
      guardados: v.saved ?? null, republicados: v.reposts ?? null, interacciones: v.total_interactions ?? null,
      segundos_promedio: v.ig_reels_avg_watch_time != null ? red(v.ig_reels_avg_watch_time / 1000) : null, minutos_vistos: v.ig_reels_video_view_total_time != null ? Math.round(v.ig_reels_video_view_total_time / 60000) : null,
      pasaron_de_largo_pct: v.reels_skip_rate ?? null,   // % que lo saltó en los primeros 3 segundos
      vistas_fb_segun_instagram: v.facebook_views ?? null, vistas_sumadas: v.crossposted_views ?? null });
  }
  return out;
}
async function cuentas() {
  const f = await pide(PAG, { fields: 'name,followers_count,fan_count' });
  const i = IG ? await pide(IG, { fields: 'username,followers_count,media_count' }) : { error: 'sin Instagram' };
  return { facebook: f.error ? f : { pagina: f.name, seguidores: f.followers_count }, instagram: i.error ? i : { cuenta: i.username, seguidores: i.followers_count, publicaciones: i.media_count } };
}
async function todo(max) {
  const [c, fb, ig] = [await cuentas(), await facebook(max), await instagram(max)];
  const reels = [], usados = new Set();
  const lf = Array.isArray(fb) ? fb : [], li = Array.isArray(ig) ? ig : [];
  for (const f of lf) {
    // El mismo video en las dos redes: mismo inicio de texto, o publicado con menos de 3 horas de diferencia.
    const par = li.find(i => !usados.has(i.id) && clave(i.titulo) === clave(f.titulo)) || li.find(i => !usados.has(i.id) && Math.abs(new Date(i.publicado) - new Date(f.publicado)) < 3 * 3600000 && clave(i.titulo).slice(0, 15) === clave(f.titulo).slice(0, 15));
    if (par) usados.add(par.id);
    const { _curva, ...ff } = f;
    reels.push({ titulo: f.titulo, publicado: f.publicado, facebook: ff, instagram: par || 'no está en Instagram (o no se pudo emparejar)' });
  }
  for (const i of li.filter(x => !usados.has(x.id))) reels.push({ titulo: i.titulo, publicado: i.publicado, facebook: 'no está en Facebook (o no se pudo emparejar)', instagram: i });
  return { leido: new Date().toISOString(), cuentas: c, errores: [fb.error, ig.error].filter(Boolean), reels: reels.sort((a, b) => new Date(b.publicado) - new Date(a.publicado)) };
}

(async () => {
  if (!T || !PAG) { console.error('No hay permiso de Meta guardado. Corre: node meta_permiso.js'); process.exit(1); }
  const [cmd, ...resto] = process.argv.slice(2);
  const i = resto.indexOf('--max'); const max = i >= 0 ? Number(resto[i + 1]) : 25;
  let out;
  if (cmd === 'todo') out = await todo(max);
  else if (cmd === 'facebook') out = (await facebook(max));
  else if (cmd === 'instagram') out = await instagram(max);
  else if (cmd === 'cuentas') out = await cuentas();
  else if (cmd === 'curva') { const r = await pide(resto[0], { fields: 'length,description' }); const v = valores(await pide(resto[0] + '/video_insights', { metric: 'post_video_retention_graph' })); out = r.error ? r : { id: resto[0], titulo: (r.description || '').slice(0, 80), segundos: red(r.length, 0), ...curvaFb(v.post_video_retention_graph, r.length) }; }
  else { console.error('Uso: node meta_api.js todo|facebook|instagram|cuentas|curva <id>'); process.exit(1); }
  if (Array.isArray(out)) out = out.map(({ _curva, ...x }) => x);
  console.log(JSON.stringify(out, null, 1));
})().catch(e => { console.error('ERROR: ' + e.message); process.exit(1); });
