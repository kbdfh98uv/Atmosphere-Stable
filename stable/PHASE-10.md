# Fase 10 — herramientas y localización existente

CI anterior satisfactorio: https://github.com/kbdfh98uv/Atmosphere-Stable/actions/runs/46296632998.

- Sphaira 1.1.1 procede del repositorio trasladado NaGaa95/sphaira (mismo ID 904411506). La versión de referencia era 1.0.9; se eligió la versión más reciente localizada. Incluye assets/romfs/i18n/es.json. La selección efectiva de idioma requiere comprobarse en consola.
- EdiZon-SE 3.8.37a procede de tomvita; no es el binario del paquete chino. Se selecciona el NRO, queda por comprobar la necesidad de recursos adicionales.
- sys-clk 2.0.2 procede del upstream retronx-team. Solo se seleccionan las tres rutas documentadas (gestor, overlay y módulo). No se incluye boot2.flag ni configuración de frecuencias. Compatibilidad con el firmware objetivo no verificada en hardware.
- DBI 921: DBIPatcher publica dos traducciones españolas. Se elige ES419, con el nombre translation.bin documentado por upstream. Se ofrece como opción local independiente; no se publica su binario ni se presume que la licencia MIT del proyecto traductor cubra DBI.

N-Xplorer: el origen de la versión de referencia no proporciona una release verificable. Tencent Switcher GUI: upstream presenta 0.1.1 sin digest publicado, en lugar de 0.1.2. Ambos quedan pendientes. No se copian archivos de la distribución china.

La auditoría de licencias, los recursos complementarios y la validación funcional siguen abiertos. El CI solo comprueba extracción, integridad y ausencia de inicio automático, no operaciones reales de hardware.

## Corrección de inventario

La ejecución 46296951032 rechazó Sphaira porque contiene dos NRO con el mismo nombre. El trabajo tools-inventory de la ejecución 46297079178 confirmó las rutas exactas: switch/sphaira/sphaira.nro (5.651.693 bytes, Switch) y nx2/switch/sphaira/sphaira.nro (4.631.489 bytes, Switch 2). Se selecciona exclusivamente la primera, sin admitir coincidencia por sufijo. Se fijan también las rutas reales de EdiZon y sys-clk. Una prueba de regresión verifica que un NRO de Switch 2 con el mismo nombre no se instala. La variante Switch 2 no está soportada por esta distribución.
