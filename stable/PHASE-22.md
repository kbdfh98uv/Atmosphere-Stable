# Fase 22 — identidad gráfica experimental

Diseño original de Atmosphere Stable ES: símbolo geométrico, paleta oscura azul/verde, tipografía pixelada coherente con el entorno de arranque. No usa marcas oficiales ni recursos gráficos extraídos de terceros. Las siete imágenes se generan de forma determinista mediante Python, sin fuentes externas. Se validan dimensiones, cabeceras BMP, canales alpha, tamaño de búfer y SHA-256 contra los valores obtenidos en la prueba local.

- Bootlogo: 720x1280, orientado como los ejemplos de Hekate.
- Fondo Nyx: 1280x720, sin textos que tapen controles.
- Cinco iconos: 192x192 (switch, payload, EMU, SYS, OFW). Identificadores y color, sin depender solo del color para distinguir los modos.

La opción --brand exige --experimental-boot y solo instala recursos en un directorio nuevo. Las tres entradas conservan todas sus opciones de arranque, únicamente añaden la ruta del icono. No se modifica el res.pak ni los iconos originales. Los perfiles predeterminados conservan la identidad oficial. El CI de la variante conjunta acentuada valida también estos siete recursos. No se verifica la apariencia real hasta comprobarla en consola; por eso el diseño es candidato, no una identidad aprobada definitivamente. El bootlogo se usa cuando Hekate muestra el logo de arranque; no se reemplaza el splash interno del payload.
