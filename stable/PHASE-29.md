# Fase 29 — prueba de dibujo Nyx en framebuffer de host

Se extraen sin modificar las funciones fijadas lv_vletter, las consultas y extensión de fuentes de lv_font, y el decodificador de un byte lv_txt_ascii_next de LVGL. Se compilan con tipos de fuente originales, extensión española y los mapas reales de res.pak verificado. Un adaptador VDB de host registra cada escritura en píxeles y comprueba que los 16 glifos consecutivos de cada una de las tres fuentes coincidan exactamente con sus bitmaps, no escriban fuera de su celda, no se superpongan y conserven las guardas de memoria. Se ejecuta con char firmado y no firmado y sanitizadores. No es una prueba de la composición completa de ventanas ni del hardware Switch. Los códigos A0–A6 continúan restringidos a etiquetas directas, no a mapas de botones.

No se modifica el binario mediante este ensayo ni se declara localización completa.
