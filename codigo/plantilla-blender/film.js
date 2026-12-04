// Vista previa de un video hecho en Blender: muestra el borrador (render/borrador.mp4) al tiempo que pide la vista previa.
// Las escenas y la duración salen de video.json. renderOut(t) dibuja el cuadro que el video tiene listo; si el tiempo
// brinca, el video se mueve ahí, y si avanza parejo, se reproduce solo (sin sonido: el audio lo pone la vista previa).
(function () {
  'use strict';
  const cv = document.getElementById('c'), g = cv.getContext('2d');
  const v = document.getElementById('v');
  let DUR = 1e9, listo = { json: false, video: false };
  const avisa = () => { if (listo.json && listo.video) window.READY = true; };
  function mensaje(txt) {
    g.fillStyle = '#1C2131'; g.fillRect(0, 0, cv.width, cv.height);
    g.fillStyle = '#fff'; g.font = '20px sans-serif'; g.textAlign = 'center';
    txt.split('\n').forEach((l, i) => g.fillText(l, cv.width / 2, cv.height / 2 + i * 28));
  }
  fetch('video.json', { cache: 'no-store' }).then(r => r.json()).then(j => {
    DUR = +j.duracion || DUR;
    window.VH_SCENES = (j.escenas || []).map(e => ({ name: e.name, t0: +e.t0, t1: +e.t1 }));
    if (j.titulo) document.title = j.titulo + ' (borrador)';
  }).catch(e => { console.error('video.json', e); window.VH_SCENES = []; })
    .finally(() => { listo.json = true; avisa(); });

  let lastT = -1, lastWall = 0;
  function draw() { if (v.readyState >= 2) g.drawImage(v, 0, 0, cv.width, cv.height); }
  window.renderOut = function (t) {
    t = Math.max(0, Math.min(DUR, +t || 0));
    if (v.error || !v.duration) return;
    const now = performance.now();
    const advancing = lastT >= 0 && t > lastT && t - lastT < 0.25 && now - lastWall < 250;
    if (advancing) {
      if (v.paused) { v.currentTime = t; v.play().catch(() => { }); }
      else if (Math.abs(v.currentTime - t) > 0.2) v.currentTime = t;
    } else {
      if (!v.paused) v.pause();
      if (Math.abs(v.currentTime - t) > 0.017) v.currentTime = t;
    }
    lastT = t; lastWall = now;
    draw();
  };
  v.addEventListener('seeked', draw);
  v.addEventListener('loadeddata', () => {
    if (v.videoWidth) { cv.width = v.videoWidth; cv.height = v.videoHeight; }
    v.currentTime = 0; draw(); listo.video = true; avisa();
  });
  v.addEventListener('error', () => {
    mensaje('Todavía no hay borrador.\nRenderiza y corre componer.py borrador\n(render/borrador.mp4)');
    listo.video = true; avisa();
  });
  setTimeout(() => { listo.video = listo.json = true; avisa(); }, 8000);
})();
