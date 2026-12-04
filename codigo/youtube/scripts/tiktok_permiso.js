#!/usr/bin/env node
// Permiso para leer la cuenta propia de TikTok SIN navegador (entrada oficial de TikTok, en modo «Sandbox»,
// que no pide revisión de la app). Se corre UNA vez; dura un año.
//
//   node tiktok_permiso.js            abre TikTok para que el dueño de la cuenta dé el permiso
//   node tiktok_permiso.js --probar   revisa que el permiso guardado siga sirviendo
//
// Antes, en el archivo de llaves (los pega el usuario, nunca en el chat):
//   TIKTOK_CLIENT_KEY=      «Client key» de su app en developers.tiktok.com
//   TIKTOK_CLIENT_SECRET=   «Client secret» de esa app
// Y en la app de TikTok (producto Login Kit, plataforma Desktop) tiene que estar registrada esta dirección de regreso:
//   http://127.0.0.1:8792/callback/
// El programa escribe solo TIKTOK_REFRESH_TOKEN, TIKTOK_ACCESS_TOKEN y TIKTOK_ACCESS_HASTA. Nada se imprime.
// Permisos que pide: user.info.basic, user.info.stats, video.list (solo leer).
const fs = require('fs');
const http = require('http');
const crypto = require('crypto');
const { spawn } = require('child_process');
const F_ENV = require('os').homedir() + '/Documents/VideoHub/films/.env';
const PUERTO = 8792, REGRESO = 'http://127.0.0.1:' + PUERTO + '/callback/';
const PERMISOS = 'user.info.basic,user.info.stats,video.list';
const leeEnv = n => { try { const m = fs.readFileSync(F_ENV, 'utf8').match(new RegExp('^' + n + '=(.*)$', 'm')); return m ? m[1].trim().replace(/^["']|["']$/g, '') : ''; } catch { return ''; } };
function guardaEnv(n, v) {
  let s = fs.readFileSync(F_ENV, 'utf8');
  if (new RegExp('^' + n + '=', 'm').test(s)) s = s.replace(new RegExp('^' + n + '=.*$', 'm'), () => n + '=' + v);
  else s = s.replace(/\s*$/, '\n') + n + '=' + v + '\n';
  fs.writeFileSync(F_ENV, s);
}
const CLAVE = leeEnv('TIKTOK_CLIENT_KEY'), SECRETO = leeEnv('TIKTOK_CLIENT_SECRET');

async function pideFicha(cuerpo) {
  const r = await fetch('https://open.tiktokapis.com/v2/oauth/token/', { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ client_key: CLAVE, client_secret: SECRETO, ...cuerpo }) });
  const j = await r.json().catch(() => ({}));
  if (!j.access_token) throw new Error('TikTok contestó: ' + (j.error_description || j.error || r.status));
  guardaEnv('TIKTOK_ACCESS_TOKEN', j.access_token); guardaEnv('TIKTOK_ACCESS_HASTA', String(Date.now() + (j.expires_in || 86400) * 1000 - 600000));
  if (j.refresh_token) guardaEnv('TIKTOK_REFRESH_TOKEN', j.refresh_token);   // TikTok a veces entrega uno nuevo: siempre se guarda el último
  return j;
}
// La ficha de acceso dura un día; se renueva sola con el permiso de un año.
async function ficha() {
  const a = leeEnv('TIKTOK_ACCESS_TOKEN'), hasta = Number(leeEnv('TIKTOK_ACCESS_HASTA') || 0);
  if (a && Date.now() < hasta) return a;
  const refresco = leeEnv('TIKTOK_REFRESH_TOKEN');
  if (!refresco) throw new Error('no hay permiso de TikTok guardado; corre: node tiktok_permiso.js');
  return (await pideFicha({ grant_type: 'refresh_token', refresh_token: refresco })).access_token;
}
async function prueba() {
  const r = await fetch('https://open.tiktokapis.com/v2/user/info/?fields=display_name,follower_count,likes_count,video_count', { headers: { authorization: 'Bearer ' + await ficha() } });
  const j = await r.json().catch(() => ({}));
  const u = (j.data || {}).user;
  if (!u) throw new Error('TikTok contestó: ' + ((j.error || {}).message || (j.error || {}).code || r.status));
  console.log('Permiso de TikTok bien. Cuenta: ' + u.display_name + ', ' + u.follower_count + ' seguidores, ' + u.video_count + ' videos.');
}

module.exports = { ficha, leeEnv };
if (require.main === module) (async () => {
  if (!CLAVE || !SECRETO) { console.log('Faltan TIKTOK_CLIENT_KEY y TIKTOK_CLIENT_SECRET en el archivo de llaves.'); process.exit(1); }
  if (process.argv.includes('--probar')) return prueba();
  const estado = crypto.randomBytes(16).toString('hex');
  const verificador = crypto.randomBytes(48).toString('base64url');
  const reto = crypto.createHash('sha256').update(verificador).digest('hex');   // TikTok lo pide en hexadecimal
  const dir = 'https://www.tiktok.com/v2/auth/authorize/?' + new URLSearchParams({ client_key: CLAVE, scope: PERMISOS, response_type: 'code', redirect_uri: REGRESO, state: estado, code_challenge: reto, code_challenge_method: 'S256' });
  const servidor = http.createServer(async (pide, da) => {
    const u = new URL(pide.url, REGRESO);
    if (!u.pathname.startsWith('/callback')) { da.writeHead(404); return da.end(); }
    const pagina = t => { da.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); da.end('<body style="font-family:sans-serif;padding:40px;font-size:20px">' + t + '</body>'); };
    if (u.searchParams.get('error')) { pagina('No se dio el permiso. Puedes cerrar esta pestaña.'); console.log('No se dio el permiso (' + u.searchParams.get('error') + ': ' + (u.searchParams.get('error_description') || '') + ').'); servidor.close(); process.exit(4); }
    if (u.searchParams.get('state') !== estado || !u.searchParams.get('code')) { da.writeHead(400); return da.end('Petición que no es de este programa.'); }
    try {
      await pideFicha({ code: u.searchParams.get('code'), grant_type: 'authorization_code', redirect_uri: REGRESO, code_verifier: verificador });
      pagina('Listo. El permiso de TikTok quedó guardado en tu computadora. Ya puedes cerrar esta pestaña.');
      console.log('Permiso guardado en el archivo de llaves.');
      servidor.close();
      try { await prueba(); } catch (e) { console.log('El permiso se guardó, pero la prueba falló: ' + e.message); process.exit(7); }
      process.exit(0);
    } catch (e) { if (!da.headersSent) pagina('Algo falló: ' + e.message); console.log('ERROR: ' + e.message); servidor.close(); process.exit(5); }
  });
  servidor.listen(PUERTO, '127.0.0.1', () => {
    console.log('Se va a abrir TikTok. Entra con la cuenta del canal y dale a «Autorizar».');
    console.log('Esperando el permiso (hasta 5 minutos)…');
    if (!process.argv.includes('--no-abrir')) spawn('rundll32', ['url.dll,FileProtocolHandler', dir], { detached: true, stdio: 'ignore' }).unref();
  });
  setTimeout(() => { console.log('Se acabó el tiempo sin recibir el permiso. Vuelve a correr el comando.'); process.exit(6); }, 5 * 60000);
})().catch(e => { console.log('ERROR: ' + e.message); process.exit(1); });
