#!/usr/bin/env node
// Permiso para leer los números de la página de Facebook y de la cuenta de Instagram SIN navegador
// (la entrada oficial de Meta, «Graph API»). Se corre UNA vez después de que el usuario pega tres datos.
//
//   node meta_permiso.js            cambia el permiso corto (1 hora) por el permiso de la página, que no se vence
//   node meta_permiso.js --probar   revisa que el permiso guardado siga sirviendo y qué deja leer
//
// Antes, en el archivo de llaves tienen que estar (los pega el usuario, nunca en el chat):
//   META_APP_ID=       el identificador de su app de Meta
//   META_APP_SECRET=   la clave secreta de esa app
//   META_USER_TOKEN=   el permiso corto que da el «Explorador de la API Graph» (empieza con EAA; dura como 1 hora)
// El programa escribe solo: META_PAGE_TOKEN, META_PAGE_ID, META_IG_ID, y borra META_USER_TOKEN porque ya no sirve.
// Nada se imprime. Según la guía de Meta (leída el 27-nov-2026), el permiso de página que sale de un permiso
// largo de usuario no tiene fecha de vencimiento; se cae solo si el usuario cambia su contraseña, quita la app
// o pierde su papel en la página.
const fs = require('fs');
const F_ENV = require('os').homedir() + '/Documents/VideoHub/films/.env';
const V = 'v27.0', G = 'https://graph.facebook.com/' + V + '/';
const PAGINA_ESPERADA = process.argv[2] || '';   // si administras varias páginas: node meta_permiso.js <ID de la página>
const leeEnv = n => { try { const m = fs.readFileSync(F_ENV, 'utf8').match(new RegExp('^' + n + '=(.*)$', 'm')); return m ? m[1].trim().replace(/^["']|["']$/g, '') : ''; } catch { return ''; } };
function guardaEnv(n, v) {
  let s = fs.readFileSync(F_ENV, 'utf8');
  if (new RegExp('^' + n + '=', 'm').test(s)) s = s.replace(new RegExp('^' + n + '=.*$', 'm'), () => n + '=' + v);
  else s = s.replace(/\s*$/, '\n') + n + '=' + v + '\n';
  fs.writeFileSync(F_ENV, s);
}
async function pide(ruta, params = {}, permiso = null) {
  const r = await fetch(G + ruta + '?' + new URLSearchParams(params), permiso ? { headers: { authorization: 'Bearer ' + permiso } } : {});
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.error) { const e = j.error || {}; throw new Error('Meta contestó: ' + (e.message || r.status) + (e.code ? ' (código ' + e.code + ')' : '')); }
  return j;
}
const APP = leeEnv('META_APP_ID'), SECRETO = leeEnv('META_APP_SECRET');

async function prueba() {
  const p = leeEnv('META_PAGE_TOKEN'), pag = leeEnv('META_PAGE_ID'), ig = leeEnv('META_IG_ID');
  if (!p || !pag) { console.log('Todavía no hay permiso de página guardado. Corre: node meta_permiso.js'); process.exit(2); }
  const d = (await pide('debug_token', { input_token: p }, APP + '|' + SECRETO)).data || {};
  console.log('Permiso de página: ' + (d.is_valid ? 'sirve' : 'NO sirve') + '. Vence: ' + (d.expires_at ? new Date(d.expires_at * 1000).toLocaleDateString('es-MX') : 'no tiene fecha') + '.');
  console.log('Deja hacer: ' + (d.scopes || []).join(', '));
  const f = await pide(pag, { fields: 'name,followers_count,fan_count' }, p);
  console.log('Facebook: ' + f.name + ', ' + f.followers_count + ' seguidores.');
  if (ig) { const i = await pide(ig, { fields: 'username,followers_count,media_count' }, p); console.log('Instagram: @' + i.username + ', ' + i.followers_count + ' seguidores, ' + i.media_count + ' publicaciones.'); }
  else console.log('Instagram: no quedó ligada ninguna cuenta (falta el permiso instagram_basic o la cuenta no está unida a la página).');
  const faltan = ['pages_read_engagement', 'read_insights', 'instagram_basic', 'instagram_manage_insights'].filter(x => !(d.scopes || []).includes(x));
  if (faltan.length) console.log('OJO, faltan estos permisos: ' + faltan.join(', ') + '. Hay que volver a sacar el permiso corto marcándolos.');
}

(async () => {
  if (!APP || !SECRETO) { console.log('Faltan META_APP_ID y META_APP_SECRET en el archivo de llaves.'); process.exit(1); }
  if (process.argv.includes('--probar')) return prueba();
  const corto = leeEnv('META_USER_TOKEN');
  if (!corto) { console.log('Falta META_USER_TOKEN en el archivo de llaves (el permiso corto del Explorador de la API Graph).'); process.exit(1); }
  // 1) permiso corto → permiso largo de usuario (unos 60 días)
  const largo = (await pide('oauth/access_token', { grant_type: 'fb_exchange_token', client_id: APP, client_secret: SECRETO, fb_exchange_token: corto })).access_token;
  // 2) permiso largo de usuario → permiso de la página (sin vencimiento)
  const cuentas = (await pide('me/accounts', { fields: 'id,name,access_token,tasks,instagram_business_account{id,username}', limit: 50 }, largo)).data || [];
  if (!cuentas.length) { console.log('Ese permiso no trae ninguna página. Al sacarlo hay que marcar pages_show_list y escoger tu página en la ventana de Facebook.'); process.exit(3); }
  const pag = cuentas.find(c => c.id === PAGINA_ESPERADA) || cuentas[0];
  guardaEnv('META_PAGE_TOKEN', pag.access_token); guardaEnv('META_PAGE_ID', pag.id);
  guardaEnv('META_IG_ID', (pag.instagram_business_account || {}).id || '');
  guardaEnv('META_USER_TOKEN', '');   // el corto ya no sirve para nada
  console.log('Permiso guardado para la página «' + pag.name + '»' + (cuentas.length > 1 ? ' (había ' + cuentas.length + ' páginas; se escogió esa)' : '') + '.');
  await prueba();
})().catch(e => { console.log('ERROR: ' + e.message); process.exit(1); });
