#!/usr/bin/env node
// Permiso para leer los números PRIVADOS del canal de YouTube (YouTube Analytics). Se corre UNA vez.
//
//   node yt_permiso.js            abre el navegador para que el dueño del canal dé el permiso
//   node yt_permiso.js --probar   solo revisa que el permiso guardado siga sirviendo
//
// Qué hace: abre la página de Google donde el usuario escoge su canal y le da «Permitir». Google regresa
// a esta computadora (127.0.0.1) un código, y con ese código se guarda un permiso duradero en el archivo
// de llaves (línea YOUTUBE_REFRESH_TOKEN=). El permiso es de SOLO LECTURA: no puede publicar, borrar ni
// cambiar nada del canal. Nada de esto se imprime ni se manda a ningún otro lado.
//
// Antes: en el archivo de llaves tienen que estar YOUTUBE_CLIENT_ID= y YOUTUBE_CLIENT_SECRET=
// (se crean en Google Cloud → Google Auth Platform → Clientes → «App de escritorio»).
const fs = require('fs');
const http = require('http');
const crypto = require('crypto');
const { exec } = require('child_process');

const F_ENV = require('os').homedir() + '/Documents/VideoHub/films/.env';
const PUERTO = 8791, REGRESO = 'http://127.0.0.1:' + PUERTO;
const PERMISOS = ['https://www.googleapis.com/auth/yt-analytics.readonly', 'https://www.googleapis.com/auth/youtube.readonly'];

const leeEnv = n => { try { const m = fs.readFileSync(F_ENV, 'utf8').match(new RegExp('^' + n + '=(.*)$', 'm')); return m ? m[1].trim().replace(/^["']|["']$/g, '') : ''; } catch { return ''; } };
function guardaEnv(n, v) {
  let s = fs.readFileSync(F_ENV, 'utf8');
  if (new RegExp('^' + n + '=', 'm').test(s)) s = s.replace(new RegExp('^' + n + '=.*$', 'm'), () => n + '=' + v);
  else s = s.replace(/\s*$/, '\n') + n + '=' + v + '\n';
  fs.writeFileSync(F_ENV, s);
}
const ID = leeEnv('YOUTUBE_CLIENT_ID'), SECRETO = leeEnv('YOUTUBE_CLIENT_SECRET');

async function fichaNueva(refresco) {
  const r = await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ client_id: ID, client_secret: SECRETO, refresh_token: refresco, grant_type: 'refresh_token' }) });
  const j = await r.json();
  if (!r.ok) throw new Error(j.error === 'invalid_grant' ? 'el permiso se venció o fue quitado: hay que darlo otra vez (node yt_permiso.js)' : 'Google contestó: ' + (j.error || r.status));
  return j.access_token;
}
async function prueba() {
  const refresco = leeEnv('YOUTUBE_REFRESH_TOKEN');
  if (!refresco) { console.log('Todavía no hay permiso guardado. Corre: node yt_permiso.js'); process.exit(2); }
  const ficha = await fichaNueva(refresco);
  const r = await fetch('https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&mine=true', { headers: { authorization: 'Bearer ' + ficha } });
  const j = await r.json();
  if (!r.ok) throw new Error('YouTube contestó ' + r.status + ': ' + ((j.error || {}).message || '').slice(0, 160));
  const c = (j.items || [])[0];
  if (!c) { console.log('El permiso sirve, pero esa cuenta de Google no tiene canal. Hay que darlo otra vez escogiendo el canal tu canal.'); process.exit(3); }
  console.log('Permiso bien. Canal: ' + c.snippet.title + ' (' + c.id + '), ' + c.statistics.subscriberCount + ' suscriptores.');
}

(async () => {
  if (!ID || !SECRETO) { console.log('Faltan YOUTUBE_CLIENT_ID y YOUTUBE_CLIENT_SECRET en el archivo de llaves (' + F_ENV + ').'); process.exit(1); }
  if (process.argv.includes('--probar')) return prueba();

  const estado = crypto.randomBytes(16).toString('hex');
  const dir = 'https://accounts.google.com/o/oauth2/v2/auth?' + new URLSearchParams({
    client_id: ID, redirect_uri: REGRESO, response_type: 'code', scope: PERMISOS.join(' '), access_type: 'offline', prompt: 'consent', state: estado });
  const servidor = http.createServer(async (pide, da) => {
    const u = new URL(pide.url, REGRESO);
    if (u.pathname !== '/') { da.writeHead(404); return da.end(); }
    const pagina = t => { da.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); da.end('<body style="font-family:sans-serif;padding:40px;font-size:20px">' + t + '</body>'); };
    if (u.searchParams.get('error')) { pagina('No se dio el permiso. Puedes cerrar esta pestaña.'); console.log('No se dio el permiso (' + u.searchParams.get('error') + ').'); servidor.close(); process.exit(4); }
    if (u.searchParams.get('state') !== estado || !u.searchParams.get('code')) { da.writeHead(400); return da.end('Petición que no es de este programa.'); }
    try {
      const r = await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ code: u.searchParams.get('code'), client_id: ID, client_secret: SECRETO, redirect_uri: REGRESO, grant_type: 'authorization_code' }) });
      const j = await r.json();
      if (!r.ok || !j.refresh_token) throw new Error('Google no entregó el permiso duradero (' + (j.error || 'sin refresh_token') + ')');
      guardaEnv('YOUTUBE_REFRESH_TOKEN', j.refresh_token);
      pagina('Listo. El permiso quedó guardado en tu computadora. Ya puedes cerrar esta pestaña.');
      console.log('Permiso guardado en el archivo de llaves.');
      servidor.close();
      await prueba();
      process.exit(0);
    } catch (e) { pagina('Algo falló: ' + e.message); console.log('ERROR: ' + e.message); servidor.close(); process.exit(5); }
  });
  servidor.listen(PUERTO, '127.0.0.1', () => {
    console.log('Se va a abrir el navegador. Entra con la cuenta de Google del canal, escoge «tu canal» y dale a «Permitir».');
    console.log('Si no se abre solo, copia esta dirección en tu navegador:\n\n' + dir + '\n');
    console.log('Esperando el permiso (hasta 5 minutos)…');
    // Se abre sin pasar por la consola de Windows, que cambia los «&» de la dirección y la rompe.
    if (!process.argv.includes('--no-abrir')) require('child_process').spawn('rundll32', ['url.dll,FileProtocolHandler', dir], { detached: true, stdio: 'ignore' }).unref();
  });
  setTimeout(() => { console.log('Se acabó el tiempo sin recibir el permiso. Vuelve a correr el comando.'); process.exit(6); }, 5 * 60000);
})().catch(e => { console.log('ERROR: ' + e.message); process.exit(1); });
