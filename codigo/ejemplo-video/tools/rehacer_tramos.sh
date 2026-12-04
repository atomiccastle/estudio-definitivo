#!/bin/bash
# Vuelve a renderizar en frames_borrador/ solo los tramos de cuadros que cambiaron (borrando antes sus PNG: el render no sobrescribe).
#   bash tools/rehacer_tramos.sh 1-428 724-881 ...        (avance en revisar/rehacer.log)
cd ~/Documents/VideoHub/films/serie-luces
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
echo "INICIO $(date)" >> revisar/rehacer.log
for r in "$@"; do
  a=${r%-*}; b=${r#*-}
  for ((f=a; f<=b; f++)); do rm -f "$(printf 'frames_borrador/f_%04d.png' $f)"; done
  echo "TRAMO $a-$b $(date)" >> revisar/rehacer.log
  "$BL" -b animacion.blend -s $a -e $b -a >> revisar/rehacer_blender.log 2>&1
done
echo "LISTO $(date)" >> revisar/rehacer.log
