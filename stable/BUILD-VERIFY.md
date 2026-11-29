# Guía de ensamblado y verificación (desarrollo)

Los cinco perfiles se construyen en un directorio nuevo de la computadora. No ejecutan ni escriben en la consola. No usar una tarjeta SD activa como destino. Python 3.10+ e Internet son necesarios.

```sh
python scripts/stable_build.py --profile tools --output build/stable-tools
python scripts/stable_inventory.py build/stable-tools
```

El inventario registra perfil, componentes, SHA-256 de los archivos descargados y de cada archivo final. La verificación detecta archivos faltantes, nuevos o modificados, sin corregirlos ni borrar datos. No es una firma criptográfica: conservar una copia confiable del inventario separada del paquete. No usarlo para comparar una SD en funcionamiento, que contiene datos y configuraciones legítimamente cambiantes.

## Idiomas comprobados en fuente

| Aplicación | Versión | Español disponible |
| --- | --- | --- |
| Goldleaf | 1.2.1 | es y es-419 |
| Awoo Installer | 1.3.6 | es-419 |
| Checkpoint | 5.3.0 | es |
| Sphaira | 1.1.1 | es |
| DBI | 921 | es-419 (opcional local, licencia de binario pendiente) |
| Ultrahand | 2.6.1 | es (configuración integrada) |

Los archivos de idioma de Goldleaf, Awoo y Checkpoint se comprobaron en las etiquetas correspondientes. Esto no demuestra que la traducción esté completa o se seleccione automáticamente al ejecutar el binario. No se modificaron configuraciones de idioma sin comprobar su formato.

## Componentes que permanecen pendientes

N-Xplorer: repositorios de referencia y upstream sin release disponible en el endpoint consultado. Tencent Switcher GUI: 0.1.1 sin digest publicado, frente a 0.1.2 del paquete chino. CommonProblemResolver 0.3.4: digest publicado, pero requiere revisar sus acciones y compatibilidad antes de añadirlo. Las demás herramientas de mantenimiento de bajo nivel no se incorporan automáticamente. No se distribuyen aquí binarios de procedencia o licencia sin verificar.

La distribución no está validada para uso en una consola real. La comprobación de hashes no demuestra compatibilidad funcional ni seguridad de una operación.

## Integración conjunta de desarrollo

La opción `--hekate-bin` exige el SHA-256 correspondiente, Nyx localizado y `--experimental-boot`. Solo modifica el directorio temporal nuevo; sustituye conjuntamente `payload.bin` y `bootloader/update.bin` para que las dos copias de Hekate coincidan. El límite de tamaño es el mismo que en CI. El perfil por defecto conserva las versiones oficiales. El CI integra ambos binarios ASCII de la misma ejecución en `tools`, comprueba los hashes, recursos y servicios desactivados y publica únicamente el inventario, no la SD ni los binarios adicionales. No incluye el prototipo de acentos. No se considera un paquete validado en hardware ni se recomienda instalarlo sobre una SD existente.
