# Fase 21 — aplicaciones restantes, preparación

Las API de latest excluyen prereleases. Se consulta la lista completa y se encuentra N-Xplorer 0.7.1-crash-fix, recompilado el 15/11/2025 según sus notas. Se fija el SHA-256 publicado y se integra en tools, solo ensamblado local de desarrollo. N-Xplorer no contiene LICENSE en el árbol consultado: no se autoriza redistribución de ese binario. No se garantiza compatibilidad actual. La traducción permanece pendiente.

Tencent Switcher GUI 0.1.2 es una prerelease publicada el 20/08/2022 (asset 75315057, 2.920.213 bytes). El digest no está publicado. Se añade una auditoría de dos descargas HTTPS del ZIP oficial sin ejecutarlo ni extraerlo a disco. Solo después de confirmar el hash y estructura se fija el valor en el manifiesto. La licencia GPLv3 del archivo LICENSE contrasta con la restricción de uso comercial del README: se necesita aclaración antes de redistribuir. No se activa automáticamente el programa ni se modifican opciones de HOS.

Los seis overlays siguen incluidos en el perfil tools, con cargador y sys-clk desactivados. No se incorporan automáticamente payloads de mantenimiento que pueden alterar firmware, NAND o configuración de hardware. Esta fase queda abierta hasta verificar Tencent y el nuevo CI.
