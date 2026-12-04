// Vista previa local de un video hecho con código.
// Sirve una página en http://127.0.0.1:8780 que dibuja el video en vivo desde su código (no un mp4),
// con su audio, controles, escenas, texto de la voz y recarga automática cuando cambia un archivo del video.
// Solo escucha en 127.0.0.1: no sale nada de la computadora. No necesita instalar nada (solo Node).
//
//   node server.js <carpeta-del-video> [--port 8780] [--no-open]
//   node server.js <carpeta-del-video> --remap-notes     (acomoda las notas a la voz nueva y termina)
//
// Notas: <video>/notas/notas.json (datos), <video>/notas/<id>.jpg (cuadro con la zona marcada), <video>/NOTAS.md (resumen).
//
// Lo que espera del video (lo mismo que ya usa para hacer render):
//   index.html con window.renderOut(t) síncrono, window.READY = true y, si las hay, window.VH_SCENES = [{name,t0,t1}]
//   audio/mix.wav (o .mp3/.m4a) con la voz, la música y los efectos
//   opcional: words.json ([[inicio, fin, "palabra"], …]) o un .srt con el texto de la voz
'use strict';
const http = require('http'), fs = require('fs'), path = require('path'), { exec } = require('child_process');

const args = process.argv.slice(2);
const flag = (n, d) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : d; };
const PORT = +flag('--port', 8780);
const FILM = path.resolve(args.find((a, i) => !a.startsWith('--') && args[i - 1] !== '--port') || '.');
const HERE = __dirname;
if (!fs.existsSync(path.join(FILM, 'index.html'))) { console.error(`No encuentro index.html en ${FILM}`); process.exit(1); }

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif',
  '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.ogg': 'audio/ogg',
  '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json',
  '.mp4': 'video/mp4', '.srt': 'text/plain; charset=utf-8', '.txt': 'text/plain; charset=utf-8',
};
// carpetas que no son parte del video (renders, cuadros de prueba, dependencias)
// (las notas tampoco recargan el video: no son parte de él)
// (frames_* son los cuadros que va guardando Blender y los .blend se guardan al renderizar: sin esto recarga cada segundo)
const IGNORE = /(^|[\\/])(render|snaps|out|chunks[^\\/]*|frames_[^\\/]*|node_modules|\.videohub|\.git|tmp|profiles|notas)([\\/]|$)|^NOTAS\.md$|\.tmp-\d+$|\.blend\d*$/;
const NOTAS = require('./notas.js');

// ---------- datos del video ----------
function wavSeconds(file) {
  try {
    const b = fs.readFileSync(file); let p = 12, rate = 0;
    while (p + 8 <= b.length) {
      const id = b.toString('ascii', p, p + 4), size = b.readUInt32LE(p + 4);
      if (id === 'fmt ') rate = b.readUInt32LE(p + 16);           // bytes por segundo
      if (id === 'data' && rate) return Math.min(size, b.length - p - 8) / rate;
      p += 8 + size + (size & 1);
    }
  } catch (e) { }
  return null;
}
function findAudio() {
  for (const f of ['audio/mix.wav', 'audio/mix.mp3', 'audio/mix.m4a', 'audio/final.wav', 'audio/master.wav', 'mix.wav'])
    if (fs.existsSync(path.join(FILM, f))) return f;
  return null;
}
function readFps() {
  for (const f of ['render.js', 'render.mjs']) {
    try { const m = fs.readFileSync(path.join(FILM, f), 'utf8').match(/\bFPS\s*=\s*\+?\(?\s*(?:process\.env\.FPS\s*\|\|\s*)?(\d+)/); if (m) return +m[1]; } catch (e) { }
  }
  return 30;
}
function readDuration() {
  // la duración guardada para el render, si existe
  try { const d = JSON.parse(fs.readFileSync(path.join(FILM, '.videohub/project.json'), 'utf8')); const v = +(d.live?.dur || d.render?.env?.DUR); if (v > 0) return v; } catch (e) { }
  return null;
}
function srtToWords(txt) {
  const out = [], ts = s => { const m = s.match(/(\d+):(\d+):(\d+)[,.](\d+)/); return m ? +m[1] * 3600 + +m[2] * 60 + +m[3] + +m[4] / 1000 : 0; };
  for (const blk of txt.replace(/\r/g, '').split(/\n\n+/)) {
    const lines = blk.split('\n'), i = lines.findIndex(l => l.includes('-->'));
    if (i < 0) continue;
    const [a, b] = lines[i].split('-->'); out.push([ts(a), ts(b), lines.slice(i + 1).join(' ').trim()]);
  }
  return out;
}
function findWords() {
  const cands = [];
  const walk = (dir, depth) => {
    if (depth > 3) return;
    let ents = []; try { ents = fs.readdirSync(dir, { withFileTypes: true }); } catch (e) { return; }
    for (const e of ents) {
      const p = path.join(dir, e.name);
      if (IGNORE.test(path.relative(FILM, p))) continue;
      if (e.isDirectory()) walk(p, depth + 1);
      else if (/^words(_\w+)?\.json$/i.test(e.name) || /\.srt$/i.test(e.name)) cands.push(p);
    }
  };
  walk(FILM, 0);
  // primero el texto de la voz que está más arriba en la carpeta (words.json del video, no el de una voz vieja
  // guardada en assets/vo/v1/), y a la misma altura el .json antes que el .srt
  const hondo = p => path.relative(FILM, p).split(path.sep).length;
  cands.sort((a, b) => (hondo(a) - hondo(b)) || ((/\.json$/i.test(a) ? 0 : 1) - (/\.json$/i.test(b) ? 0 : 1)));
  for (const f of cands) {
    try {
      if (/\.srt$/i.test(f)) return { file: path.relative(FILM, f), words: srtToWords(fs.readFileSync(f, 'utf8')), phrases: true };
      const j = JSON.parse(fs.readFileSync(f, 'utf8'));
      const words = (Array.isArray(j) ? j : j.words || []).map(w => Array.isArray(w) ? w : [w.s ?? w.start, w.e ?? w.end, w.w ?? w.word ?? w.text]);
      return { file: path.relative(FILM, f), words, phrases: false };
    } catch (e) { }
  }
  return { file: null, words: [], phrases: false };
}
function info() {
  const audio = findAudio();
  const audioDur = audio && /\.wav$/i.test(audio) ? wavSeconds(path.join(FILM, audio)) : null;
  return { name: path.basename(FILM), folder: FILM, fps: readFps(), dur: readDuration(), audio, audioDur, ...findWords() };
}

// ---------- notas ----------
function notesNow() {
  const data = NOTAS.load(FILM), w = findWords().words, fps = readFps();
  if (NOTAS.remap(data, w, fps)) { NOTAS.save(FILM, data, w, fps); console.log('la voz cambió: notas acomodadas'); }
  return data;
}
function readBody(req, limit = 25e6) {
  return new Promise((ok, no) => {
    let n = 0; const parts = [];
    req.on('data', c => { n += c.length; if (n > limit) { no(new Error('demasiado grande')); req.destroy(); } else parts.push(c); });
    req.on('end', () => ok(Buffer.concat(parts).toString('utf8'))); req.on('error', no);
  });
}
if (args.includes('--remap-notes')) {   // para usar después de regenerar la voz, sin abrir la página
  const d = notesNow(); NOTAS.save(FILM, d, findWords().words, readFps());   // también reescribe NOTAS.md
  console.log(`${d.notes.length} notas revisadas contra la voz actual; NOTAS.md reescrito.`); process.exit(0);
}

// ---------- recarga automática ----------
const clients = new Set();
let timer = null, lastChange = '';
let notesTimer = null;
function changed(file) {
  // si alguien cambia notas.json desde fuera (por ejemplo Claude marcando notas como hechas), la página las vuelve a leer
  if (file && /^notas[\\/]notas\.json$/.test(file)) {
    clearTimeout(notesTimer);
    notesTimer = setTimeout(() => { for (const res of clients) res.write(`data: ${JSON.stringify({ notes: true })}\n\n`); }, 200);
    return;
  }
  if (!file || IGNORE.test(file)) return;
  lastChange = file;
  clearTimeout(timer);
  timer = setTimeout(() => { for (const res of clients) res.write(`data: ${JSON.stringify({ file: lastChange })}\n\n`); console.log('cambió', lastChange, '→ recargando'); }, 150);
}
try { fs.watch(FILM, { recursive: true }, (ev, f) => changed(f && String(f))); }
catch (e) { console.warn('No pude vigilar la carpeta:', e.message); }

// ---------- servidor ----------
function send(res, code, body, type) { res.writeHead(code, { 'Content-Type': type || 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' }); res.end(body); }
function serveFile(res, file, req) {
  fs.stat(file, (err, st) => {
    if (err || !st.isFile()) { console.log('no existe:', req.url); return send(res, 404, 'No existe'); }
    const type = MIME[path.extname(file).toLowerCase()] || 'application/octet-stream';
    const range = req.headers.range && req.headers.range.match(/bytes=(\d*)-(\d*)/);
    if (range) {   // el audio pide pedazos al brincar de segundo
      const a = range[1] ? +range[1] : 0, b = Math.min(range[2] ? +range[2] : st.size - 1, st.size - 1);
      // archivo vacío o pedazo fuera del archivo (p. ej. mix.wav mientras se vuelve a escribir): 416 en vez de tumbar el servidor
      if (st.size === 0 || a > b) { res.writeHead(416, { 'Content-Range': `bytes */${st.size}`, 'Cache-Control': 'no-store' }); return res.end(); }
      res.writeHead(206, { 'Content-Type': type, 'Content-Range': `bytes ${a}-${b}/${st.size}`, 'Accept-Ranges': 'bytes', 'Content-Length': b - a + 1, 'Cache-Control': 'no-store' });
      return fs.createReadStream(file, { start: a, end: b }).pipe(res);
    }
    res.writeHead(200, { 'Content-Type': type, 'Content-Length': st.size, 'Accept-Ranges': 'bytes', 'Cache-Control': 'no-store' });
    fs.createReadStream(file).pipe(res);
  });
}
const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://x'), p = decodeURIComponent(url.pathname);
  if (p === '/' || p === '/index.html') return serveFile(res, path.join(HERE, 'player.html'), req);
  if (p === '/favicon.ico') { res.writeHead(204); return res.end(); }
  if (p === '/api/info') return send(res, 200, JSON.stringify(info()), MIME['.json']);
  if (p === '/api/notes' && req.method === 'GET') {
    try { return send(res, 200, JSON.stringify(notesNow()), MIME['.json']); } catch (e) { return send(res, 500, String(e.message)); }
  }
  if (p === '/api/notes' && req.method === 'PUT') {
    return readBody(req).then(b => {
      const inc = JSON.parse(b), data = NOTAS.load(FILM);
      data.notes = (inc.notes || []).filter(n => n && /^n[a-z0-9]+$/.test(n.id));
      const saved = NOTAS.save(FILM, data, findWords().words, readFps());
      send(res, 200, JSON.stringify(saved), MIME['.json']);
    }).catch(e => send(res, 400, String(e.message)));
  }
  if (p === '/api/note-image' && req.method === 'POST') {
    return readBody(req).then(b => send(res, 200, JSON.stringify({ image: NOTAS.saveImage(FILM, url.searchParams.get('id'), b) }), MIME['.json']))
      .catch(e => send(res, 400, String(e.message)));
  }
  if (p === '/events') {
    res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store', Connection: 'keep-alive' });
    res.write('retry: 1000\n\n'); clients.add(res);
    const ping = setInterval(() => res.write(': ping\n\n'), 20000);
    req.on('close', () => { clearInterval(ping); clients.delete(res); });
    return;
  }
  if (p.startsWith('/film/')) {
    const file = path.resolve(FILM, '.' + p.slice(5));
    if (!file.startsWith(FILM)) return send(res, 403, 'No');   // nada fuera de la carpeta del video
    return serveFile(res, file, req);
  }
  send(res, 404, 'No existe');
});
server.listen(PORT, '127.0.0.1', () => {
  const url = `http://127.0.0.1:${PORT}`;
  console.log(`Vista previa de "${path.basename(FILM)}" en ${url}  (Ctrl+C para cerrar)`);
  if (!args.includes('--no-open')) exec(process.platform === 'win32' ? `start "" "${url}"` : process.platform === 'darwin' ? `open "${url}"` : `xdg-open "${url}"`);
});
server.on('error', e => { console.error(e.code === 'EADDRINUSE' ? `El puerto ${PORT} ya está en uso (¿ya está abierta la vista previa?). Usa --port 8781.` : e.message); process.exit(1); });
