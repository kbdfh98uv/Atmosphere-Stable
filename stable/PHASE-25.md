# Fase 25 — mayúsculas experimentales

Se añaden siete mayúsculas acentuadas a las nueve anteriores. Hekate usa una tabla de 8x8 y las dos escalas de su renderizador. Nyx usa una segunda página 8bpp con composición de las fuentes originales, manteniendo la línea inferior y una fila sin tinta entre acento y cuerpo. Los códigos A0–A6 coinciden con el intervalo de control de mapas de botones; se autorizan únicamente en llamadas directas de presentación (no búferes ni mapas de botones). No es Unicode general. Las variantes ASCII permanecen disponibles. Pruebas: framebuffer Hekate firmado/no firmado, 48 composiciones con recursos reales Nyx, guardas y comprobación de separación. No es prueba del renderizador completo de Nyx en consola.

Reglas de acentuación adicionales: 9 ocurrencias nuevas y 3 reglas actualizadas en Nyx; 0 ocurrencias nuevas y 1 reglas actualizadas en Hekate. No se declara traducción al 100 %. Las cadenas indirectas y los menús aún deben revisarse y el hardware permanece sin validar.

Corrección CI 46307265660: se omitieron 1 reglas nuevas que correspondían a un estado intermedio de la localización ASCII. Se simuló la aplicación secuencial de todas las reglas contra los nueve archivos fuente fijados y se comprobó el recuento de cada regla restante.
