#!/bin/bash
# Espera a que termine el render del camión (Blender con camion-basura/animar.py) y luego renderiza en la tarjeta local
# los cuadros del borrador que falten (los que ya trajo la L40S se brincan: use_overwrite = False).
cd ~/Documents/VideoHub/films/serie-luces
while powershell -NoProfile -Command "if (Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\" | Where-Object { \$_.CommandLine -like '*animar.py -- final*' }) { exit 0 } else { exit 1 }"; do sleep 120; done
echo "camion termino $(date)" >> revisar/borrador_local.log
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b animacion.blend -t 6 -a >> revisar/borrador_local.log 2>&1
echo "BORRADOR LOCAL LISTO $(date)" >> revisar/borrador_local.log
