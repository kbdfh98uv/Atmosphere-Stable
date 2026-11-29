# Borrador de notas de versión — NO PUBLICAR

Atmosphere Stable ES es una distribución independiente en desarrollo, basada en Atmosphère 1.12.2 y Hekate 6.5.5 / Nyx 1.9.5. Su objetivo es facilitar el uso en español y el mantenimiento reproducible.

Incluye compilaciones experimentales localizadas, selección de aplicaciones y overlays, identidad gráfica opcional y verificación de integridad. Los perfiles oficiales permanecen disponibles. El kit experimental contiene únicamente los binarios localizados y sus fuentes; no es un paquete SD completo. Los componentes externos se descargan localmente con SHA-256 fijado.

**Estado:** el usuario confirmó la validación física de la variante acentuada con identidad gráfica (commit `897007d7fa21f2876d238325b24f03e0cc169cf8`, CI `46309074643`). Hekate, Nyx, recursos BMP, caracteres acentuados sin recortes y arranque de Atmosphère funcionaron correctamente en la consola probada. El ensamblado local verificó 98 archivos. No se aportaron modelo ni firmware de la consola. No se declara localización al 100 %, soporte de todas las revisiones de Switch ni seguridad de operaciones de mantenimiento. Los permisos de redistribución y dependencias aún deben cerrarse. DBI es opcional; no se incluyen firmware propietario, claves ni juegos.

La solicitud del mantenedor de fusionar y publicar está registrada. La publicación definitiva y la fusión siguen bloqueadas por la traducción incompleta y la falta de aprobación documental de redistribución pública de 22 registros. Consultar stable/release-readiness.json, THIRD-PARTY-NOTICES.md y `python scripts/release_guard.py --profile tools --require-ready`. No se crea etiqueta definitiva mientras `release_ready` sea falso.

Las revisiones posteriores incorporan textos adicionales, un inventario de presentación y avisos de fuente. Los binarios posteriores al commit validado físicamente requieren una comprobación breve adicional. La distribución pública sigue bloqueada por la auditoría de cumplimiento.
