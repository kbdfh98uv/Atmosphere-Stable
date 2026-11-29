# Nyx en español — primera fase

## Auditoría de los ZIP aportados

Original: CTCaer/hekate commit 8e1392df4569ac501a115867056b13c361429e9e, Hekate 6.5.5/Nyx 1.9.5. Fork Aether: e68d7c7ae3f316c67ae71ac23bf74d687543b82a, Hekate 6.5.3/Nyx 1.9.3. Ambos contienen 438 archivos, 425 idénticos, 13 distintos. Los cambios netos incluyen README, versiones y soporte HOS posterior a 22.x. Los menús gui.c, gui_tools.c y gui_options.c son idénticos y en inglés; gui_info.c solo difiere en la tabla de fusibles y su formato, no aporta una traducción española. No se incorpora código del fork Aether.

## Trabajo propio

41 sustituciones auditadas en cuatro archivos de interfaz. Se conserva el nombre Hekate/Nyx y las tablas de firmware originales. El texto del botón Launch y su comparación de despacho se cambian juntos para preservar el comportamiento. Se mantienen símbolos, rutas, nombres técnicos y funciones. Las fuentes InterUI 20 y 30 de esta base contienen únicamente Unicode 32–126: se usan textos ASCII provisionales sin acentos para evitar glifos ausentes. Falta ampliar fuentes, revisar anchuras, traducir diálogos restantes, compilar con devkitARM y probar en hardware.

`python scripts/localize_nyx.py /ruta/hekate-oficial`

El script exige los SHA-256 exactos de los cuatro originales. No modifica ningún archivo hasta que todas las validaciones previas pasan. La CI comprueba que la localización se aplica al commit fijado; aún no compila el binario. El ensamblador de distribución sigue usando Nyx oficial sin cambios hasta validar la edición localizada.

Licencia del código upstream: GPL-2.0. Crédito: CTCaer y colaboradores.

## Segunda fase: Hekate ESP

Referencia: [LopezTutoriales/Hekate-ESP](https://github.com/LopezTutoriales/Hekate-ESP/tree/e3b4fbdab79d4ee57d9eff6325d19958c1b41107), Hekate 6.5.2 / Nyx 1.9.2, GPL-2.0. A partir de la comparación de ambos ZIP se seleccionaron 95 llamadas de presentación, adaptando la redacción y conservando los símbolos, argumentos, colores y saltos de línea. Total: 136 sustituciones en 9 archivos. No se traslada código funcional de la versión antigua. Se mantienen ASCII y las fuentes oficiales por ahora. Falta compilar y revisar la interfaz en hardware. Atribución: LopezTutoriales y colaboradores; CTCaer y colaboradores.

## Tercera fase: compilación experimental

Total de sustituciones: 138 en nueve archivos; 2 nuevas para confirmación de apagado y estado de emuMMC. El workflow compila solo Nyx con devkitARM, conserva el cargador oficial y publica un artefacto de CI separado (no una release) con el binario, parche, licencia, commit de fuente, digest de imagen de herramientas y SHA-256. La imagen de devkitARM usa etiqueta latest y el digest se registra en cada ejecución; queda pendiente fijarla una vez validada. El binario no se añade todavía a los perfiles Stable.

### Fuentes y caracteres españoles

En la fuente oficial, bdk/libs/lv_conf.h define LV_TXT_UTF8=0. Las tablas InterUI 20/30 y Ubuntu Mono solo incluyen el rango ASCII; las tablas de símbolos se encadenan en lv_font_builtin.c. Las imágenes de glifos de InterUI se leen de res.pak en direcciones y desplazamientos fijos. El fork ESP tampoco amplía estas tablas. No habilitar UTF-8 a ciegas: primero auditar los códigos de símbolos, diseñar una extensión de glifos sin colisiones, probar dibujo, anchura, recorte y navegación. Mientras tanto mantener texto ASCII.

Las pruebas automáticas no sustituyen las pruebas en una consola. El paquete experimental debe usar recursos oficiales coincidentes, no incluye el res.pak ni firmware y no modifica la instalación existente.

## Fase 6: integración de prueba

La ejecución 46295095951 generó nyx.bin con SHA-256 5ea613aed8cb1354bfb15040b2678f2200bc13f5ad70011eeed7e81325e6849d. Artefacto: https://github.com/kbdfh98uv/Atmosphere-Stable/actions/runs/46295095951/artifacts/15323287731. Se observaron advertencias del código LVGL y del segmento RWX; no se ha demostrado que sean nuevas. El compilador queda fijado al digest de imagen devkitpro/devkitarm@sha256:116afba8df8453961de2936ffab20dd441edf4d682856c1ec8b0e53d7ed0bbf5. La nueva tarea nyx-integration comprueba el artefacto de la misma ejecución y lo integra en una base temporal. No publica la imagen SD resultante. El perfil normal conserva Nyx oficial. El resultado requiere validación en consola.

## Fase 7 — menús, diálogos y corrección de seguridad

Se añaden 68 ocurrencias de cambios en títulos de ventana y botones de diálogo, con recuentos exactos por archivo. Los mapas de botones mantienen orden, códigos de control octales y acciones originales; los callbacks relevantes usan índices. Se ha detectado una comparación textual en gui_emmc_tools.c que seguía esperando Backup eMMC mientras la interfaz mostraba Copia eMMC. Se corrige el literal y se comprueba la coherencia antes de escribir archivos. Es una corrección crítica: el binario experimental anterior no debe usarse para operaciones eMMC. No se ha probado en hardware. Las cadenas siguen siendo ASCII y no se modifica el renderizador. Las traducciones añadidas se basan en la revisión de la fuente oficial y la terminología española existente.

## Fase 8 — instrucciones y rechazo de acciones desconocidas

CI de fase 7 en verde: https://github.com/kbdfh98uv/Atmosphere-Stable/actions/runs/46295659523. Se incorporan 30 llamadas de presentación multilínea, revisadas sobre la fuente oficial y contrastadas con el ZIP ESP (mensajes de batería, SD, eMMC, configuración y ayudas). Se preservan argumentos, escapes, formatos y marcadores de color. Total: 236 sustituciones, incluida la regla funcional de selección eMMC. El selector ahora distingue ambas etiquetas explícitamente y rechaza cualquier otra en lugar de asumir restauración. No se considera validación de hardware; no usar binarios previos para eMMC. No se han añadido tildes, no se modifica el renderizador.

## Fase 9 — diagnóstico de hardware

Se traducen 62 cadenas de presentación dentro de 14 llamadas en gui_info.c, preservando el orden de etiquetas y saltos de línea, formatos, colores y unidades. Total acumulado: 250 sustituciones de reglas (un bloque puede contener varias cadenas). No se modifican registros, claves ni cálculos de diagnóstico. Los textos son todavía ASCII y deben comprobarse visualmente por posibles recortes. CI previo de fase 8: https://github.com/kbdfh98uv/Atmosphere-Stable/actions/runs/46296040052.

## Fase 12 — mensajes de operaciones y advertencias

CI previo: https://github.com/kbdfh98uv/Atmosphere-Stable/actions/runs/46297477803. 22 ocurrencias de bloques de interfaz adicionales, con 66 sustituciones textuales. Total de reglas aplicadas a Nyx: 272. Se contrastaron los ZIP oficiales y español aportados. Los avisos conservan la distinción entre copia completa e incompleta, formateo de USER, eliminación de particiones y borrado posterior de archivos de instalación. Las reglas nuevas se marcan display-only y la herramienta valida automáticamente que no cambien la sintaxis ajena a literales, marcadores de color, escapes, iconos o formatos. Se agregan pruebas unitarias de la firma. No certifica corrección semántica ni ausencia de recortes; no hay prueba en consola.

## Fase 13: prototipo de caracteres españoles

El análisis anterior sobre un intervalo libre era incompleto: LV_BTNM_CTRL_CODE usa 0x80–0xBF como prefijos de control. No se asignan glifos ahí. Los símbolos de Hekate ocupan 0xC0–0xF1 y 0xFF tiene significado especial. El prototipo usa solamente 0xF2–0xFA (á é í ó ú ü ñ ¡ ¿), después de los iconos. Se mantiene la codificación de un byte; no es Unicode general. Las mayúsculas acentuadas quedan pendientes. Compone glifos 8bpp a partir de las fuentes existentes en res.pak una vez cargadas, con páginas independientes para InterUI 20/30 y Ubuntu Mono, sin tocar el archivo de recursos. Los glifos de muestra se aplican exclusivamente a etiquetas de diagnóstico. Es un experimento separado del Nyx habitual; la CI compila y prueba el compositor con datos sintéticos, pero no publica el binario ni lo integra. Falta inspección visual real, revisión de otros usos de esos bytes y prueba en hardware. El kit anterior sigue siendo ASCII.

## Fase 14: auditoría de mapas reales

CI del prototipo: https://github.com/kbdfh98uv/Atmosphere-Stable/actions/runs/46299562835 (verde). Se añade una auditoría independiente que descarga el ZIP oficial con digest fijado, lee únicamente res.pak, obtiene las dimensiones y desplazamientos de las tablas 8bpp del código fijado y ejecuta el mismo compositor C con 27 glifos reales. Comprueba límites, conservación del origen, anchura/altura, existencia de tinta, línea inferior y rotación de signos. Genera una hoja PNG ampliada y un JSON de dimensiones para revisión. Los seis renglones de la hoja muestran original y compuesto para InterUI 20, InterUI 30 y Ubuntu Mono, en ese orden; las columnas son á é í ó ú ü ñ ¡ ¿. Es una previsualización de bitmaps, no una captura de Nyx ni una prueba del renderizador completo. No cambia el binario habitual ni publica el prototipo.

## Fase 15 — aplicación controlada de acentos

La auditoría de recursos reales 46300144456 pasó los nueve trabajos. Se amplía el prototipo a 56 ocurrencias de llamadas de presentación en 9 archivos, con 94 usos de los nuevos códigos de glifos. Las reglas se generan a partir de las traducciones existentes, con un vocabulario explícito de palabras acentuadas; se excluyen botones directos, iconos, comparaciones, rutas y nombres de archivos. El script comprueba sintaxis ajena a literales, escapes originales y recuentos antes de escribir. Se mantiene como experimento separado: no se integra en el Nyx ASCII ni se publica como binario de distribución. No se han validado aún la ortografía de toda la interfaz, el aspecto de los glifos en pantalla ni el funcionamiento en hardware. Mayúsculas acentuadas pendientes.

## Fase 16 — revisión de textos pendientes y selectores

CI anterior 46300577663 completado correctamente, incluido el prototipo de acentos. Se incorporan 10 bloques de presentación con 39 cambios textuales (total Nyx 282). Se amplían créditos, información de hardware, ayuda USB y opciones de configuración, preservando formatos, iconos, argumentos y referencias técnicas. Se inspeccionan las comparaciones de texto de frontend: las dos comparaciones directas de etiquetas de LVGL en la fuente fijada corresponden a arranque (Launch) y selección de copia/restauración eMMC. Se añade un guard para la primera, además del ya existente para eMMC. No se afirma una auditoría exhaustiva de todos los posibles usos indirectos de texto. El prototipo acentuado sigue separado y no se altera su manifiesto de 56 reglas en esta fase. La revisión visual, traducción de otras aplicaciones y validación en consola permanecen pendientes.

Se sincroniza también la regla acentuada de identificación microSD con las cuatro etiquetas nuevas, manteniendo el prototipo compatible con el manifiesto base. Se añade una tilde adicional en potencia máxima.

Fase 19: integración de la variante acentuada en el kit experimental independiente, sin sustituir el Nyx ASCII por defecto. Consulte stable/PHASE-19.md.

Fase 20: 106 sustituciones adicionales, 388 acumuladas. 20 reglas nuevas acentuadas. Ver stable/PHASE-20.md.
