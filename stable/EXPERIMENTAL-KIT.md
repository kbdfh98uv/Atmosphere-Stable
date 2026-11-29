# Kit de validación — Hekate 6.5.5 / Nyx 1.9.5 ES

EXPERIMENTAL. NO es una release de Atmosphere Stable, no ha sido probado en consola y no debe utilizarse para operaciones de escritura, restauración, particionado, AutoRCM ni mantenimiento de eMMC.

Contiene los dos artefactos compilados por la misma ejecución de CI, sus parches, licencias, identificadores y hashes SHA-256. Se incluyen además archivos de código fuente completo correspondientes a cada binario localizado y el método de compilación.

Los binarios no sustituyen automáticamente ninguna instalación. Los perfiles del ensamblador mantienen las versiones oficiales por defecto. El kit no contiene los recursos res.pak de Hekate ni firmware ni ejecutables de otras aplicaciones.

## Procedencia y construcción

- Fuente fijada: https://github.com/CTCaer/hekate/tree/8e1392df4569ac501a115867056b13c361429e9e
- Referencia de localización: https://github.com/LopezTutoriales/Hekate-ESP/tree/e3b4fbdab79d4ee57d9eff6325d19958c1b41107
- Imagen de compilación: devkitpro/devkitarm@sha256:116afba8df8453961de2936ffab20dd441edf4d682856c1ec8b0e53d7ed0bbf5
- Hekate: make -j2 en el directorio raíz de su fuente localizada.
- Nyx: make -C nyx -j2 en el directorio raíz de su fuente localizada.
- El workflow conserva el entorno devkitARM y fija su imagen por digest.

## Validación pendiente

Comprobar visualmente los textos, iconos, anchuras y navegación no destructiva en una consola compatible. Registrar modelo, firmware, medio de arranque y versión exacta; no utilizar este kit para operaciones destructivas. Las comprobaciones de CI solo prueban compilación, integridad y ensamblado, no comportamiento físico.

Se conserva la atribución a CTCaer, LopezTutoriales y los demás autores en el código fuente y las licencias. No se afirma que las traducciones estén completas.
