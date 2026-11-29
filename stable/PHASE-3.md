# Fase 3 — inventario y overlays

CI anterior: cuatro ejecuciones satisfactorias. Inventario obtenido del archivo de referencia con SHA-256 fijado: 289 archivos, 277 en el directorio principal. Véase reference-inventory.json. Los CRC son metadatos del 7z, no hashes criptográficos de los archivos individuales.

Se añade el perfil de desarrollo overlays, que conserva el perfil homebrew y añade Ultrahand oficial v2.6.1 y nx-ovlloader v2.0.4. La versión es una elección propia, no una copia de los binarios chinos. El idioma español se configura con la clave default_lang=es de la sección ultrahand, verificada en libultrahand commit 7b17ef896919682d5ca5a0555f7854d8d91f2e49. El archivo es.json se conserva tal cual desde el tag oficial. Se retira boot2.flag del módulo del cargador para que no arranque por defecto.

`python scripts/stable_build.py --profile overlays --output build/stable-overlays`

No es una distribución lista para instalar. Faltan los overlays adicionales, configuraciones de arranque, traducción Nyx, auditoría de licencias y pruebas reales. El inventario de referencia no implica que todos sus contenidos sean redistribuibles.

## Diferencias de inventario frente a las notas

El paquete incluye además haze.nro, daybreak.nro, reboot_to_payload.nro y sys-clk-manager.nro. Incluye configuraciones de Atmosphère, Hekate, Ultrahand, Tesla y sys-clk, dos módulos en contents y recursos de arranque. Los 289 archivos incluyen documentación y herramientas fuera de la carpeta principal. Los archivos de la referencia no se copian automáticamente a la distribución ES.
