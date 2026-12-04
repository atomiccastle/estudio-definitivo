// Mezcla audio/mix.wav: voz (video.json → "voz") + efectos (cues.json) + fondo de cuarto bajito + música
// que baja sola cuando habla la voz. Volumen para Shorts (−14 LUFS, −1.5 dBTP).
//   node make-audio.js
// cues.json: [[segundo, "archivo", volumen, "qué es"], …]  (opcional un 5.º número: cuántos segundos dura, 1 s si no)
//   El archivo es de la biblioteca CC0 del skill sound-effects (p. ej. "whoosh/fs-683101-quick-woosh.ogg")
//   o de la carpeta del video (p. ej. "assets/sfx/mio.wav").
// Sin voz (todavía no está el MP3 de ElevenLabs) mezcla solo efectos, fondo y música.
'use strict';
const { execFileSync } = require('child_process'), path = require('path'), fs = require('fs');
const ROOT = __dirname;
const SFX = require('os').homedir() + '/.claude/skills/sound-effects/sfx';
const V = JSON.parse(fs.readFileSync(path.join(ROOT, 'video.json'), 'utf8'));
const DUR = +V.duracion;
const CUES = fs.existsSync(path.join(ROOT, 'cues.json')) ? JSON.parse(fs.readFileSync(path.join(ROOT, 'cues.json'), 'utf8')) : [];

const srcOf = f => fs.existsSync(path.join(ROOT, f)) ? path.join(ROOT, f) : `${SFX}/${f}`;
const durOf = f => +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString().trim();
for (const [, f] of CUES) if (!fs.existsSync(srcOf(f))) throw new Error(`No encuentro el efecto ${f}`);

const voz = V.voz && fs.existsSync(path.join(ROOT, V.voz)) ? path.join(ROOT, V.voz) : null;
const musica = V.musica && fs.existsSync(path.join(ROOT, V.musica)) ? path.join(ROOT, V.musica) : null;
const ambiente = V.ambiente ? srcOf(V.ambiente) : null;
if (!voz) console.log('AVISO: sin voz (' + (V.voz || 'no está en video.json') + '): mezclo solo efectos y música');

const args = ['-y', '-loglevel', 'error'], parts = [], mixIn = [];
let n = 0;
const fmt = 'aresample=48000,aformat=channel_layouts=stereo';
if (voz) {
  args.push('-i', voz);
  parts.push(`[${n++}:a]${fmt},apad=whole_dur=${DUR}${musica ? ',asplit=2[v][vsc]' : '[v]'}`); mixIn.push('[v]');
}
if (ambiente && fs.existsSync(ambiente)) {
  args.push('-i', ambiente);
  parts.push(`[${n++}:a]${fmt},aloop=loop=-1:size=2e9,atrim=0:${DUR},volume=${V.ambiente_vol ?? 0.12}[amb]`); mixIn.push('[amb]');
}
if (musica) {
  const vueltas = Math.max(0, Math.ceil(DUR / durOf(musica)) - 1);
  args.push('-stream_loop', String(vueltas), '-i', musica);
  const fo = V.musica_fuera ?? Math.min(3, DUR / 3);
  // "musica_env": [[segundo, factor], …] en video.json: la música sube y baja con la historia (se une con líneas rectas)
  let envf = '';
  if (Array.isArray(V.musica_env) && V.musica_env.length > 1) {
    const E = V.musica_env, seg = [];
    for (let i = 0; i < E.length - 1; i++) {
      const [a, fa] = E[i], [b, fb] = E[i + 1];
      if (b > a) seg.push(`gte(t,${a})*lt(t,${b})*(${fa}+(${fb - fa})*(t-${a})/${b - a})`);
    }
    seg.push(`gte(t,${E[E.length - 1][0]})*${E[E.length - 1][1]}`);
    envf = `,volume=eval=frame:volume='${seg.join('+')}'`;
  }
  parts.push(`[${n++}:a]${fmt},atrim=0:${DUR},volume=${V.musica_vol ?? 0.2}${envf},afade=t=in:d=${Math.min(0.3, DUR / 4)},afade=t=out:st=${DUR - fo}:d=${fo}${voz ? '[mus0]' : '[mus]'}`);
  if (voz) parts.push('[mus0][vsc]sidechaincompress=threshold=0.04:ratio=5:attack=30:release=450:makeup=1[mus]');
  mixIn.push('[mus]');
}
CUES.forEach(([t, f, vol, , largo], i) => {
  const src = srcOf(f); args.push('-i', src);
  const ms = Math.max(0, Math.round(t * 1000)), len = Math.min(durOf(src), largo || 1.0), fd = Math.min(0.15, len / 3);
  parts.push(`[${n++}:a]${fmt},atrim=0:${len.toFixed(3)},afade=t=out:st=${(len - fd).toFixed(3)}:d=${fd.toFixed(3)},volume=${vol},adelay=${ms}|${ms},apad=whole_dur=${DUR}[s${i}]`);
  mixIn.push(`[s${i}]`);
});
if (!mixIn.length) throw new Error('No hay nada que mezclar (ni voz, ni música, ni efectos)');
// el primero de la mezcla fija la duración: un silencio de DUR segundos
args.push('-f', 'lavfi', '-t', String(DUR), '-i', 'anullsrc=r=48000:cl=stereo');
parts.push(`[${n++}:a]${fmt}[sil]`);
parts.push(`[sil]${mixIn.join('')}amix=inputs=${mixIn.length + 1}:normalize=0:duration=first,atrim=0:${DUR},loudnorm=I=-16:TP=-4.5:LRA=11,aresample=48000[out]`);
fs.mkdirSync(path.join(ROOT, 'audio'), { recursive: true });
// la gráfica de filtros va en un archivo: con muchos efectos la orden pasa del límite de Windows
fs.writeFileSync(path.join(ROOT, 'audio', 'filtros.txt'), parts.join(';'));
args.push('-/filter_complex', 'audio/filtros.txt', '-map', '[out]', '-c:a', 'pcm_s16le', 'audio/mix.wav');
execFileSync('ffmpeg', args, { cwd: ROOT, stdio: 'inherit' });
console.log(`audio/mix.wav listo (${DUR} s, ${voz ? 'con voz, ' : ''}${CUES.length} efectos)`);
