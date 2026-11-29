# Fase 30 — revisión adicional de localización y compatibilidad Windows

Se añaden 12 sustituciones de Nyx (465 acumuladas) y 1 de Hekate (167 acumuladas), con 5 ocurrencias acentuadas adicionales. Se preservan códigos de color, formatos, sintaxis y longitud de los literales de búfer. Se omiten 10 candidatos por formato o longitud. No se cambian selectores ni mapas de botones. La traducción sigue incompleta: no se interpreta el recuento de sustituciones como porcentaje de cobertura.

Se preservan los bytes exactos de las licencias y evidencias de fuente mediante .gitattributes; la prueba Windows usa core.autocrlf=true para reproducir el problema del ensamblado local. No se relaja ninguna comprobación de hash. La aprobación física registrada corresponde a los binarios de 897007d, no demuestra por sí misma el comportamiento de esta revisión.
