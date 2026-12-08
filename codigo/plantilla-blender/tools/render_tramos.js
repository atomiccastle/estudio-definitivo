// Renderiza solo unos tramos del borrador (ronda de notas), con render_planos.py de la biblioteca (plano por plano, cargando solo lo que sale).
//   node tools/render_tramos.js <rangos> [pct]        rangos: 1-244,340-617,1579   ·   pct: 37 (el del borrador)
// Antes hay que apartar los cuadros viejos de esos tramos (tools/apartar_cuadros.js): render_planos.py solo hace los que faltan.
// Todo lo que dice Blender queda en revisar/render_tramos.log; aquí salen los renglones de avance.
const { spawn } = require('child_process'), fs = require('fs'), path = require('path');
const raiz = path.dirname(__dirname), [rangos, pct = '37'] = process.argv.slice(2);
const log = fs.createWriteStream(path.join(raiz, 'revisar', 'render_tramos.log'));
const t0 = Date.now();
const b = spawn('C:/Program Files/Blender Foundation/Blender 5.3/blender.exe', ['-b', '--factory-startup', '--python',
  require('os').homedir() + '/Documents/VideoHub/films/_biblioteca/tools/render_planos.py', '--', path.join(raiz, 'animacion.blend'), path.join(raiz, 'frames_borrador'), 'pct=' + pct, 'rangos=' + rangos],
  { cwd: raiz, windowsHide: true });
let resto = '';
const ve = d => { log.write(d); resto += d; const ls = resto.split(/\r?\n/); resto = ls.pop(); for (const l of ls) if (/^PLANO|^PLANOS|RENDER LISTO|AVISO|Error|Traceback/.test(l)) console.log(l); };
b.stdout.on('data', ve); b.stderr.on('data', ve);
b.on('close', c => { log.end(); console.log('— ' + Math.round((Date.now() - t0) / 60000) + ' min · sale ' + c); });
