# Fase 2 — integración y localización

El perfil `base` conserva exactamente los componentes oficiales de la fase 1. El perfil de desarrollo `homebrew` añade seis aplicaciones NRO con versiones fijas y SHA-256 publicados por sus repositorios:

- JKSV, Checkpoint, Goldleaf, Ascent Toolbox, SwitchTime, NX Activity Log.

`python scripts/stable_build.py --profile homebrew --output build/stable-homebrew`

Los perfiles todavía no son releases instalables: faltan configuraciones de arranque, localización, auditoría de licencias y pruebas de hardware. No se publican los binarios de terceros hasta revisar sus licencias.

## Localización

Ultrahand upstream v2.6.1 contiene `lang/es.json`: https://github.com/ppkantorski/Ultrahand-Overlay/blob/v2.6.1/lang/es.json. Se priorizará esa traducción sobre modificar binarios. Falta verificar el cargador compatible, la ubicación efectiva del idioma y su selección.

Nyx 1.9.5 tiene interfaz en C en `nyx/nyx_gui/frontend` del tag v6.5.5 de Hekate. No se ha verificado un mecanismo externo de idiomas; se requiere revisar y compilar una localización desde fuentes antes de distribuirla.

## Inventario de referencia

El workflow descarga el 7z original, comprueba su tamaño y SHA-256, lista archivos sin ejecutarlos ni extraerlos y guarda únicamente el inventario JSON como artefacto. El resultado se usará para comparar rutas y componentes.
