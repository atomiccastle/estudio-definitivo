// Notas de la vista previa: se guardan en <video>/notas/notas.json (todos los datos), una imagen por nota en
// <video>/notas/<id>.jpg, y un resumen fácil de leer en <video>/NOTAS.md que se reescribe en cada guardado.
// Si cambia la voz (words.json o .srt), cada nota se mueve sola al punto equivalente de la voz nueva.
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto');

const PARA = ['Animación', 'Guion', 'Texto en pantalla', 'Imagen', 'Audio'];
const pad = n => String(n).padStart(2, '0');
const fmtTime = (t, fps) => { const f = Math.round(t * fps), ff = f % fps, s = Math.floor(f / fps); return `${pad(Math.floor(s / 60))}:${pad(s % 60)}:${pad(ff)}`; };
const norm = s => String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]/g, '');
const wordsHash = words => words && words.length ? crypto.createHash('sha1').update(JSON.stringify(words)).digest('hex').slice(0, 16) : null;

function paths(film) {
  const dir = path.join(film, 'notas');
  return { dir, json: path.join(dir, 'notas.json'), md: path.join(film, 'NOTAS.md') };
}
function load(film) {
  try { const d = JSON.parse(fs.readFileSync(paths(film).json, 'utf8')); if (Array.isArray(d.notes)) return d; } catch (e) { }
  return { version: 1, wordsHash: null, notes: [] };
}
function writeAtomic(file, text) {
  const tmp = file + '.tmp-' + process.pid;
  fs.writeFileSync(tmp, text); fs.renameSync(tmp, file);
}

// ---------- anclar una nota a la voz ----------
function wordIndexAt(t, words) {
  let i = -1;
  for (let k = 0; k < words.length; k++) { if (words[k][0] <= t + 1e-6) i = k; else break; }
  return Math.max(0, i);
}
function anchorFor(t, words) {
  if (!words || !words.length) return null;
  const i = wordIndexAt(t, words), a = Math.max(0, i - 3), b = Math.min(words.length, i + 4);
  return { index: i, offset: +(t - words[i][0]).toFixed(4), dur: +Math.max(0.01, words[i][1] - words[i][0]).toFixed(4), ctx: words.slice(a, b).map(w => norm(w[2])), pos: i - a };
}
function phraseAround(j, words) { return words.slice(Math.max(0, j - 6), j + 7).map(w => w[2]).join(' '); }
function remapOne(note, words, fps) {
  const A = note.anchor; if (!A || !A.ctx) return false;
  const toks = words.map(w => norm(w[2]));
  let best = -1, bestScore = -1, bestDist = 1e9;
  for (let j = 0; j < words.length; j++) {
    let score = 0;
    for (let k = 0; k < A.ctx.length; k++) { const q = j - A.pos + k; if (q >= 0 && q < toks.length && toks[q] === A.ctx[k] && A.ctx[k]) score += k === A.pos ? 2 : 1; }
    const dist = Math.abs(j - A.index);
    if (score > bestScore || (score === bestScore && dist < bestDist)) { best = j; bestScore = score; bestDist = dist; }
  }
  const need = Math.min(3, A.ctx.filter(Boolean).length + 1);
  const from = note.time;
  if (best < 0 || bestScore < need) { note.moved = { from, lost: true, date: new Date().toISOString() }; return true; }
  const w = words[best], wd = Math.max(0.01, w[1] - w[0]);
  const nt = A.offset <= A.dur ? w[0] + (A.offset / A.dur) * wd : w[1] + (A.offset - A.dur);
  const frame = Math.max(0, Math.round(nt * fps));
  if (frame === note.frame) { note.anchor = anchorFor(frame / fps, words); return false; }
  note.frame = frame; note.t = frame / fps; note.time = fmtTime(note.t, fps);
  note.voice = phraseAround(best, words);
  note.anchor = anchorFor(note.t, words);
  note.moved = { from, to: note.time, date: new Date().toISOString() };
  return true;
}
// mueve las notas si la voz cambió desde la última vez; devuelve true si cambió algo
function remap(data, words, fps) {
  const h = wordsHash(words);
  if (!h || h === data.wordsHash) return false;
  let changed = false;
  if (data.wordsHash) for (const n of data.notes) changed = remapOne(n, words, fps) || changed;
  for (const n of data.notes) if (!n.anchor) { n.anchor = anchorFor(n.t, words); changed = true; }
  data.wordsHash = h;
  return true;
}

// ---------- NOTAS.md ----------
function where(x, y) {
  const v = y < 1 / 3 ? 'arriba' : y < 2 / 3 ? 'al centro' : 'abajo', hz = x < 1 / 3 ? 'a la izquierda' : x < 2 / 3 ? 'al centro' : 'a la derecha';
  return v === 'al centro' && hz === 'al centro' ? 'en el centro' : `${v} ${hz}`;
}
function zoneText(m, W, H) {
  if (!m) return 'todo el cuadro (sin marca)';
  const px = v => Math.round(v * W), py = v => Math.round(v * H), pc = v => Math.round(v * 100);
  if (m.type === 'point') return `punto en x=${px(m.x)}, y=${py(m.y)} px (${pc(m.x)}% del ancho, ${pc(m.y)}% del alto), ${where(m.x, m.y)}`;
  return `zona de x=${px(m.x)}–${px(m.x + m.w)}, y=${py(m.y)}–${py(m.y + m.h)} px (${pc(m.x)}–${pc(m.x + m.w)}% del ancho, ${pc(m.y)}–${pc(m.y + m.h)}% del alto), ${where(m.x + m.w / 2, m.y + m.h / 2)}`;
}
function md(film, data) {
  const name = path.basename(film);
  const byT = (a, b) => a.t - b.t;
  const pend = data.notes.filter(n => n.status !== 'hecha').sort(byT), done = data.notes.filter(n => n.status === 'hecha').sort(byT);
  const L = [];
  L.push(`# Notas de «${name}»`, '');
  L.push(`Escrito solo por la vista previa cada vez que se guarda una nota (no lo edites a mano: los datos están en \`notas/notas.json\`).`);
  L.push(`Actualizado: ${new Date().toLocaleString('es-MX')} · **${pend.length} pendientes**, ${done.length} hechas.`, '');
  const one = (n, i) => {
    const W = n.size?.w || 1080, H = n.size?.h || 1920;
    L.push(`### ${i + 1}. ${n.time} · ${n.para}${n.status === 'hecha' ? ' · ✅ hecha' : ''}`, '');
    L.push(`- **Momento:** ${n.time} (segundo ${n.t.toFixed(3)}, cuadro ${n.frame})`);
    L.push(`- **Bloque:** ${n.scene || '—'}`);
    L.push(`- **Para:** ${n.para}`);
    L.push(`- **Zona:** ${zoneText(n.mark, W, H)}`);
    L.push(`- **Voz en ese momento:** ${n.voice ? '«' + n.voice + '»' : 'sin voz'}`);
    if (n.moved && n.moved.lost) L.push(`- **Ojo:** la voz cambió y no encontré el punto equivalente; sigue en ${n.time}.`);
    else if (n.moved) L.push(`- **Movida:** la voz cambió; pasó de ${n.moved.from} a ${n.moved.to}.`);
    L.push(`- **Imagen:** ![cuadro ${n.time}](${n.image || ''})`);
    L.push(`- **Qué cambiar:**`, '');
    for (const line of String(n.text || '').split('\n')) L.push(`  > ${line}`);
    L.push('', `<sub>id ${n.id} · creada ${new Date(n.created).toLocaleString('es-MX')}${n.updated && n.updated !== n.created ? ' · editada ' + new Date(n.updated).toLocaleString('es-MX') : ''}</sub>`, '');
  };
  L.push('## Pendientes', '');
  if (!pend.length) L.push('_Ninguna._', ''); pend.forEach(one);
  L.push('## Hechas', '');
  if (!done.length) L.push('_Ninguna._', ''); done.forEach(one);
  return L.join('\n');
}

function save(film, data, words, fps) {
  const p = paths(film);
  fs.mkdirSync(p.dir, { recursive: true });
  for (const n of data.notes) if (!n.anchor && words && words.length) n.anchor = anchorFor(n.t, words);
  if (words && words.length && !data.wordsHash) data.wordsHash = wordsHash(words);
  writeAtomic(p.json, JSON.stringify(data, null, 2));
  writeAtomic(p.md, md(film, data));
  // imágenes de notas borradas
  const keep = new Set(data.notes.map(n => n.id));
  for (const f of fs.readdirSync(p.dir)) { const m = f.match(/^(n[a-z0-9]+)\.jpg$/); if (m && !keep.has(m[1])) try { fs.unlinkSync(path.join(p.dir, f)); } catch (e) { } }
  return data;
}
function saveImage(film, id, dataUrl) {
  if (!/^n[a-z0-9]+$/.test(id)) throw new Error('id inválido');
  const m = String(dataUrl).match(/^data:image\/jpeg;base64,(.+)$/); if (!m) throw new Error('imagen inválida');
  const p = paths(film); fs.mkdirSync(p.dir, { recursive: true });
  writeAtomic(path.join(p.dir, id + '.jpg'), Buffer.from(m[1], 'base64'));
  return `notas/${id}.jpg`;
}

module.exports = { PARA, load, save, saveImage, remap, fmtTime, anchorFor };
