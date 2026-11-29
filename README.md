# Atmosphere Stable ES

Distribución independiente de Atmosphère para Nintendo Switch, orientada a estabilidad, facilidad de mantenimiento y una experiencia en español.

> En desarrollo. Todavía no existe una versión ES validada para instalar en una consola. El ensamblado base no equivale al paquete completo de rumla3434.

## Base técnica

- Atmosphère 1.12.2 (HBL 2.4.5, hbmenu 3.6.1), soporte básico para firmware 23.5.0.
- Fusée oficial corregido el 13/11/2026.
- Hekate 6.5.5 / Nyx 1.9.5.
- Código fuente oficial sincronizado con `3e8915011e1de89f595462d929c1cc3294470896`.
- Los binarios base se fijan por SHA-256; no se recompilan ni se modifican en el ensamblador.

## Objetivos

Conservar la selección útil de herramientas de la distribución china, evaluar cada licencia y traducción, mantener desactivados por defecto los servicios adicionales que consumen memoria y documentar en español las decisiones y las limitaciones. No prometer inmunidad a bloqueos ni compatibilidad sin pruebas.

## Desarrollo

- [Manifiesto de componentes](stable/components.json)
- [Plan de localización](translations/README.md)
- [Estado y decisiones](stable/README.md)
- [Documentación oficial de Atmosphère](README.upstream.md)
- [Créditos y licencias](CREDITS.md)

Para ensamblar únicamente la base oficial en un directorio nuevo, con Python 3.10+ e Internet:

```sh
python3 scripts/stable_build.py --output build/stable-base
```

Este comando no instala nada en la consola. No incluye todavía las aplicaciones, configuraciones de arranque ni traducciones pendientes. No copiarlo a una tarjeta SD en uso como si fuera una release completa.

## Procedencia

[Atmosphère oficial](https://github.com/Atmosphere-NX/Atmosphere) · [Atmosphere-Stable de rumla3434](https://github.com/rumla3434/Atmosphere-Stable) · [Hekate](https://github.com/CTCaer/hekate).

## Prueba de integración Nyx (desarrollo)

El CI genera un artefacto de Nyx 1.9.5 ES experimental y verifica su integración con los recursos oficiales de Hekate 6.5.5. Las entradas CFW emuMMC, CFW sysMMC y OFW se generan solo con `--experimental-boot`; el arranque automático está desactivado y emuMMC exige una configuración existente. No se crea ni modifica una emuMMC. No se garantiza protección frente a bloqueos. La variante normal no cambia. El binario localizado requiere `--nyx-bin` y `--nyx-sha256` de un CI de confianza. No instalar el resultado como release estable.

El perfil `extras` experimental añade aplicaciones y overlays seleccionados de archivos ZIP verificados. Solo extrae un miembro NRO/OVL identificado por nombre; no importa configuraciones ni banderas de arranque de terceros. La funcionalidad, recursos adicionales, traducciones y licencias de redistribución siguen pendientes de revisión. No se publica como release.

El perfil `tools` amplía extras con Sphaira, EdiZon-SE y sys-clk sin arranque automático ni perfiles de frecuencias. DBI 921 en español latinoamericano queda como descarga local opcional (`--local-dbi`), no se incluye en los artefactos publicados mientras no se aclare el permiso sobre su binario. Los componentes no están validados en consola.

El trabajo `experimental-kit` prepara un artefacto combinado de Hekate/Nyx ES con fuentes, licencias, parches y comprobaciones. Es un kit experimental de validación, no un paquete SD completo ni una release instalable. Consulte [sus instrucciones](stable/EXPERIMENTAL-KIT.md).

Cada ensamblado genera `STABLE-INVENTORY.json` para comprobar posteriormente los archivos del directorio de salida. Véase la [guía de ensamblado y verificación](stable/BUILD-VERIFY.md). La auditoría de idiomas confirma español disponible en Goldleaf, Awoo y Checkpoint, sin garantizar su selección automática.

## Integración conjunta de desarrollo

La opción `--hekate-bin` exige el SHA-256 correspondiente, Nyx localizado y `--experimental-boot`. Solo modifica el directorio temporal nuevo; sustituye conjuntamente `payload.bin` y `bootloader/update.bin` para que las dos copias de Hekate coincidan. El límite de tamaño es el mismo que en CI. El perfil por defecto conserva las versiones oficiales. El CI integra ambos binarios ASCII de la misma ejecución en `tools`, comprueba los hashes, recursos y servicios desactivados y publica únicamente el inventario, no la SD ni los binarios adicionales. No incluye el prototipo de acentos. No se considera un paquete validado en hardware ni se recomienda instalarlo sobre una SD existente.

Fase 19: [variante conjunta acentuada experimental](stable/PHASE-19.md), separada de los perfiles oficiales y ASCII. No probada en hardware.

Se localizó la prerelease de N-Xplorer y se incorporó a tools como descarga local de desarrollo, pendiente de licencia. Tencent 0.1.2 queda en auditoría antes de integrarlo.

Tencent Switcher 0.1.2 se fija con digest calculado en CI y NRO exacto. Los 15 NRO de referencia se registran con DBI opcional local; N-Xplorer y Tencent siguen bloqueados para redistribución hasta aclarar sus licencias. No se publica la distribución SD.

Identidad visual original de desarrollo: opción `--brand` con `--experimental-boot`. Véase [Fase 22](stable/PHASE-22.md). Los perfiles oficiales mantienen sus recursos originales.

La auditoría de licencias está en [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md). El comando `python scripts/release_guard.py --require-ready` bloquea la redistribución integral mientras queden revisiones pendientes.

Consulta el [borrador de notas](RELEASE-NOTES-DRAFT.md), [changelog](CHANGELOG.md) y [lista de validación física](stable/CONSOLE-VALIDATION.md). No se autoriza publicación ni merge a master.

## Separación de perfiles públicos y módulos locales

Los perfiles predeterminados excluyen permanentemente los seis activos con derechos no resueltos: EdiZon Overlay, TinWoo, N-Xplorer, Tencent Switcher GUI, DBI y DBI ES-419. Se descargan exclusivamente mediante `--local-module` (repetible) o `--local-dbi`. Los inventarios registran el ámbito local de los activos. El flag `--public` valida el subconjunto seleccionado antes de descargar, rechaza cualquier módulo opcional y sigue bloqueado mientras existan evidencias de cumplimiento pendientes. El hecho de excluir seis activos no aprueba automáticamente los otros veinte activos ni los dos componentes embebidos. Las referencias de fuente y dependencias directas se inventarían en `stable/source-provenance/`; su presencia no demuestra correspondencia con los ejecutables.
