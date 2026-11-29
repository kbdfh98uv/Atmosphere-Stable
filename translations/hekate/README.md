# Hekate 6.5.5 — localización de interfaz de texto

Primera fase: 93 sustituciones en tres archivos de la base oficial fijada a 8e1392df4569ac501a115867056b13c361429e9e. Referencia española: LopezTutoriales/Hekate-ESP, commit e3b4fbdab79d4ee57d9eff6325d19958c1b41107, contrastado con el ZIP aportado. Se adaptan solo líneas de presentación y captions de menú, sin trasladar funciones de la versión 6.5.2, sin cambiar handlers, parámetros, rutas o versiones. Se preservan los formatos y saltos de línea. No se cambian las acciones de AutoRCM ni se habilita dicha función. Se mantienen las advertencias. ASCII provisional.

El CI compila el cargador con la imagen devkitARM fijada y comprueba los límites de tamaño indicados por el Makefile oficial. Genera únicamente un artefacto experimental independiente, no integra el payload en el ensamblador. Falta comprobar la compilación, revisar mensajes restantes, licencias de componentes y validar hardware. El binario oficial sigue siendo el utilizado por todos los perfiles.

## Kit de validación conjunto

El nuevo trabajo experimental-kit depende de las comprobaciones, la compilación de Hekate y la integración de Nyx. Verifica hashes y reconstruye los árboles de fuentes correspondientes a partir del commit fijado y los scripts de localización. Comprueba que el parche publicado se puede revertir sobre cada árbol, y empaqueta los binarios, fuentes, parches, licencias e instrucciones sin archivos binarios de terceros adicionales. No sustituye un payload oficial ni publica una release.

La variante experimental con caracteres españoles de un byte se describe en [fase 19](../../stable/PHASE-19.md).

Fase 20: 160 sustituciones acumuladas; mensajes de arranque y diagnóstico adicionales. Ver stable/PHASE-20.md.
