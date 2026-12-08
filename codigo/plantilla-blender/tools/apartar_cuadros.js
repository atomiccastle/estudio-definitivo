// Aparta los cuadros del borrador que se van a volver a renderizar (no los borra: los pasa a revisar/<ronda>/cuadros_antes/),
// porque tools/render_planos.py de la biblioteca solo renderiza los que faltan:
//   node tools/apartar_cuadros.js <ronda> <rangos>        rangos como los de render_planos.py: 1-244,340-617,1579
const fs = require('fs'), path = require('path');
const raiz = path.dirname(__dirname), [ronda, rangos] = process.argv.slice(2);
const de = path.join(raiz, 'frames_borrador'), a = path.join(raiz, 'revisar', ronda, 'cuadros_antes');
fs.mkdirSync(a, { recursive: true });
let n = 0;
for (const r of rangos.split(',')) {
  const [x, y] = r.split('-').map(Number);
  for (let f = x; f <= (y || x); f++) {
    const nombre = 'f_' + String(f).padStart(4, '0') + '.png', p = path.join(de, nombre);
    if (!fs.existsSync(p)) continue;
    const q = path.join(a, nombre);
    if (fs.existsSync(q)) fs.unlinkSync(p); else fs.renameSync(p, q);   // el primero que se apartó es el del borrador anterior
    n++;
  }
}
console.log('APARTADOS', n, '→', a);
