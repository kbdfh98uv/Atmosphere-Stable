# Fase 23 — auditoría de licencias (parcial; redistribución bloqueada)

Se comprobó la presencia y texto de licencia en las referencias de cada versión seleccionada, con 16 copias de licencias deduplicadas por Git blob SHA-1 y un catálogo de 26 activos + 2 componentes embebidos. La evidencia se verifica automáticamente; se incluye en el ensamblado local el aviso general y las licencias aplicables, registrados por SHA-256 en el inventario. Se conserva LICENSE original de Atmosphère.

No se puede declarar cumplimiento integral: faltan fuentes correspondientes exactas y dependencias, permisos de los componentes sin licencia detectada y aclaración de los términos de Tencent. El guard de release exige estado aprobado, evidencia, fuente verificada y aprobación explícita. La CI comprueba que la publicación permanezca bloqueada en el estado actual; no publica los binarios de terceros. La licencia y fuentes de las variantes propias se conservan en sus kits experimentales.

Ver THIRD-PARTY-NOTICES.md y stable/license-audit.json. Se requiere revisión individual de cumplimiento antes de publicar. No se modifica master.
