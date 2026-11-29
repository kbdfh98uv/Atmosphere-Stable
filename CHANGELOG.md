# Changelog — Atmosphere Stable ES

## Sin publicar — candidato de desarrollo

- Sincronización con Atmosphère 1.12.2, HBL 2.4.5, hbmenu 3.6.1 y Fusée oficial corregido.
- Hekate 6.5.5 y Nyx 1.9.5 localizados parcialmente (160 y 388 sustituciones base).
- Variante experimental de caracteres españoles y verificación en framebuffer de host y recursos originales.
- Cinco perfiles reproducibles, 15 NRO registrados incluyendo DBI local opcional y seis overlays, sin servicios adicionales iniciados por defecto.
- Inventarios SHA-256, cabeceras y selección exacta de miembros ZIP, informes de integración.
- Identidad gráfica experimental con siete BMP deterministas.
- Auditoría de 26 activos y dos componentes embebidos, conservación de avisos y bloqueo de redistribución.
- Informe de validación final del CI y guía de comprobación física.

Pendiente: traducción total y cumplimiento de licencias. La configuración probada por el usuario superó la validación física y visual (véase el registro posterior). No publicar como release definitiva ni fusionar hasta cerrar los controles restantes.

## Revisiones posteriores a la fase 24 (sin publicar)

- 16 caracteres españoles experimentales; pruebas de framebuffer Hekate y composición de recursos Nyx.
- Traducciones indirectas y controles de longitud decodificada.
- Seis activos restringidos a descarga local explícita; bloqueo de redistribución pública por falta de cumplimiento documentado.
- Procedencia de 20 referencias y 29 dependencias directas, con 27 evidencias de licencia y dos pendientes.

## Validación física comunicada — 2026-11-29 (sin publicar)

- El usuario confirma el funcionamiento de Hekate 6.5.5 ES, Nyx 1.9.5 ES, la identidad BMP, las minúsculas y mayúsculas acentuadas sin recortes ni errores y el arranque de Atmosphère 1.12.2.
- Configuración ensayada: variante acentuada con identidad gráfica del commit `897007d7fa21f2876d238325b24f03e0cc169cf8`, CI `46309074643`. El ensamblado local en Windows verificó 98 archivos, sin diferencias.
- El modelo de consola, versión del firmware y hashes individuales del ensayo no fueron aportados; la aprobación se limita a la configuración probada y no abarca todas las revisiones ni operaciones de escritura o restauración.
- Se registra la solicitud de publicación y fusión del mantenedor. La localización integral y los 22 registros de cumplimiento público pendientes mantienen `release_ready: false`.

## Revisiones adicionales (sin publicar)

- Traducciones y diagnósticos: Hekate 167 y Nyx 475 sustituciones base; inventario de llamadas de presentación para revisión.
- Conservación exacta de evidencias de licencia en Windows y pruebas CI específicas.
- 51 rutas de avisos principales y 11 rutas de avisos de SDL/GLFW preservadas; auditoría de redistribución aún abierta.
- Se conserva la aprobación física del commit 897007d; la revisión de textos posterior requiere nueva comprobación de la variante modificada.
