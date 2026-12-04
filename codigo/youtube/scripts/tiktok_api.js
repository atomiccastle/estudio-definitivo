#!/usr/bin/env node
// Los números de la cuenta propia de TikTok SIN navegador (entrada oficial de TikTok, app en modo «Sandbox»).
// Usa el permiso de solo lectura que dio el usuario (tiktok_permiso.js); la ficha diaria se renueva sola.
//
//   node tiktok_api.js todo       la cuenta (seguidores, me gusta, videos) y cada video con sus números
//   node tiktok_api.js cuenta     solo la cuenta
//
// Da de cada video: vistas, me gusta, comentarios, compartidos, duración y fecha.
// NO da (eso sigue en TikTok Studio, en Chrome Dev): tiempo promedio, % que lo vio completo, de dónde llega la
// gente, público y seguidores que dejó cada video.
const { ficha } = require('./tiktok_permiso.js');
const G = 'https://open.tiktokapis.com/v2/';
async function pide(ruta, cuerpo) {
  const r = await fetch(G + ruta, { method: cuerpo ? 'POST' : 'GET', headers: { authorization: 'Bearer ' + await ficha(), 'content-type': 'application/json' }, body: cuerpo ? JSON.stringify(cuerpo) : undefined });
  const j = await r.json().catch(() => ({})); const e = j.error || {};
  if (e.code && e.code !== 'ok') return { error: 'TikTok contestó: ' + e.code + (e.message ? ' (' + e.message.slice(0, 120) + ')' : '') + (/access_token|scope/.test(e.code) ? '; si no se arregla solo, el usuario renueva el permiso con: node tiktok_permiso.js' : '') };
  return j.data || {};
}
async function cuenta() {
  const d = await pide('user/info/?fields=display_name,follower_count,likes_count,video_count');
  return d.error ? d : { cuenta: d.user.display_name, seguidores: d.user.follower_count, me_gusta: d.user.likes_count, videos: d.user.video_count };
}
async function videos() {
  const out = []; let cursor;
  for (let i = 0; i < 10; i++) {
    const d = await pide('video/list/?fields=id,title,create_time,duration,view_count,like_count,comment_count,share_count,share_url', { max_count: 20, ...(cursor ? { cursor } : {}) });
    if (d.error) return out.length ? out : d;
    for (const v of d.videos || []) out.push({ id: v.id, titulo: (v.title || '').split('\n')[0].slice(0, 110), publicado: new Date(v.create_time * 1000).toISOString(), segundos: v.duration,

      vistas: v.view_count, me_gusta: v.like_count, comentarios: v.comment_count, compartidos: v.share_count, enlace: (v.share_url || '').split('?')[0] });
    if (!d.has_more) break; cursor = d.cursor;
  }
  return out;
}
(async () => {
  const cmd = process.argv[2];
  let out;
  if (cmd === 'cuenta') out = await cuenta();
  else if (cmd === 'todo') out = { leido: new Date().toISOString(), cuenta: await cuenta(), videos: await videos() };
  else { console.error('Uso: node tiktok_api.js todo|cuenta'); process.exit(1); }
  console.log(JSON.stringify(out, null, 1));
})().catch(e => { console.error('ERROR: ' + e.message); process.exit(1); });
