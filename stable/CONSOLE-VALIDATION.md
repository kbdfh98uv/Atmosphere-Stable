# Validación física en consola — checklist (experimental)

No es una release. No usar para mantenimiento, escritura, restauración, particionado, actualización de firmware, AutoRCM o modificación de eMMC. Las pruebas de hardware deben ser voluntarias, con una consola compatible ya funcional, una SD independiente y método de recuperación oficial conocido. No probar Switch 2.

## 1. Preparación en PC

- Seleccionar el último commit de stable-es con CI completo en verde. Descargar el artefacto **hekate-nyx-es-accented-validation** y el informe de esa misma ejecución. Comprobar distribution-commit.txt y source-commit.txt. Usar SHA256SUMS del artefacto de confianza, no hashes de una copia de procedencia desconocida.
- Guardar copia independiente del contenido de la SD habitual y de los datos necesarios para recuperación. No usar esa SD para la prueba. No sobrescribir ninguna instalación existente.
- Descomprimir el kit en un directorio local nuevo. Verificar SHA256SUMS (Linux: `sha256sum -c SHA256SUMS`; Windows: Get-FileHash -Algorithm SHA256, comparar con cada línea). El kit no es una SD completa.
- Clonar el repositorio, seleccionar exactamente el commit indicado en distribution-commit.txt. Construir en PC, no directamente en la SD. Usar los dos SHA-256 esperados que figuran en SHA256SUMS.

```sh
python scripts/stable_build.py --profile tools --experimental-boot --brand --hekate-bin /ruta/kit/hekate-es-accented.bin --hekate-sha256 HASH_HEKATE --nyx-bin /ruta/kit/nyx-es-accented.bin --nyx-sha256 HASH_NYX --output build/validation-es
python scripts/stable_inventory.py build/validation-es
```

El segundo comando debe devolver verified:true, missing:[], extra:[], changed:[]. Conservar el inventario por separado. La prueba no necesita DBI, módulos locales opcionales ni activar servicios. Confirmar que payload.bin y bootloader/update.bin tienen el mismo SHA-256. La opción --brand es experimental.

## 2. Preparación del equipo

- Registrar modelo/revisión, firmware, versión de Hekate/Nyx, commit, hash del payload, tipo de SD y método de arranque conocido. Usar una SD de prueba compatible y comprobada, con suficiente espacio; no formatear la SD habitual.
- Copiar el directorio verificado únicamente a esa SD de prueba vacía o preparada para ese propósito. Verificar los archivos copiados con el inventario antes de arrancar. No copiar firmware, claves, contenidos de juegos ni una configuración de emuMMC ajena.
- Conservar un payload oficial de recuperación compatible y asegurarse de poder arrancar la configuración habitual sin utilizar los binarios experimentales. Si no se dispone de recuperación probada, no iniciar la prueba.

## 3. Pruebas no destructivas (marcar PASS/FAIL/NO PROBADO)

| Prueba | Resultado | Evidencia |
| --- | --- | --- |
| Arranque de Hekate y entrada a Nyx | | |
| Texto de consola a 8/16 px, caracteres á é í ó ú ü ñ ¡ ¿ | | |
| Nyx: fuentes 20/30 y mono, acentos, signos e iconos | | |
| Interfaz principal, pestañas, desplazamiento, botones y retorno | | |
| Pantallas de información y diagnóstico solo lectura | | |
| Etiquetas eMMC copia/restauración: abrir y cancelar sin iniciar operación | | |
| Menú de arranque: distinguir emuMMC/sysMMC/OFW sin seleccionar sysMMC | | |
| Fondo, iconos EMU/SYS/OFW y orientación del bootlogo cuando corresponda | | |
| Reinicio/apagado normal y retorno a configuración oficial | | |

No introducir comandos, no confirmar operaciones de escritura ni restauración, no activar AutoRCM ni cambiar frecuencias. Si hay cuelgue, glifo incorrecto, botón inesperado o error de lectura, detener la prueba y regresar al entorno oficial mediante el método de recuperación conocido. Registrar capturas sin claves ni datos privados. No probar CFW sysMMC. La validación funcional de aplicaciones y de un emuMMC ya configurado y respaldado requiere un plan separado de un mantenedor; no crear o migrar emuMMC con el prototipo.

## 4. Antes de fusionar a master

- Completar localización y revisar ortografía, recortes y todos los selectores.
- Obtener aprobación documentada de hardware y de la identidad gráfica.
- Cerrar licencia y fuente correspondiente por cada componente redistribuido; excluir los no autorizados o mantenerlos exclusivamente como descarga local, actualizando manifiesto y auditoría.
- Ejecutar el CI final en el commit exacto que se pretende fusionar; todos los trabajos deben estar en verde.
- Revisar el informe y SHA-256, confirmar que no hay cambios inesperados y aprobar explícitamente la futura publicación. No marcar hardware_validated ni maintainer_release_approval sin evidencia. No fusionar ni etiquetar como definitiva hasta entonces.

## Registro de validación comunicada por el usuario — 2026-11-29

Commit ensayado: `897007d7fa21f2876d238325b24f03e0cc169cf8` (CI `46309074643`). Perfil tools, variante acentuada y con identidad gráfica. Verificación local en Windows: 98 archivos, sin faltantes, adicionales ni modificaciones. El usuario declara aprobados Hekate, Nyx, la identidad BMP, las letras acentuadas minúsculas y mayúsculas sin recortes y el arranque de Atmosphère 1.12.2. No se ha proporcionado modelo, firmware ni evidencia de las demás filas de la tabla; estas no se marcan como aprobadas. El resultado no certifica todas las consolas ni las operaciones destructivas. La publicación sigue condicionada a los demás controles.
