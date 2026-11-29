# Fase 33 — avance verificable, publicación bloqueada

Base: 6c302bf2844ba96efad7e96e8ab4cc87b3b7038b, CI 46314220951 (success). Inventario de la base: 1305 llamadas; 54 indicios de inglés; 230 dinámicas. Los indicios no representan una cobertura semántica.

Se añaden 20 sustituciones de interfaz en Nyx (8 con acentos experimentales). Se conservan formatos, escapes y longitud de los literales; se amplía el inventario para incluir create_mbox_text y lv_label_ins_text. Quedan cadenas indirectas y revisión semántica. Consultar resultados de compilación/renderizado en CI.

## Registros de redistribución pendientes

- **atmosphere** (1.12.2): pending; dependencia: pending; 5 aviso(s) de licencia. No aprobado. Revisar fuente correspondiente exacta de los binarios 4e3f37038 y dependencias de la distribución.
- **fusee** (1.12.2 (2026-11-13)): pending; dependencia: pending; 5 aviso(s) de licencia. No aprobado. El binario corregido se publicó después de la release; confirmar commit exacto y fuente correspondiente.
- **hekate-nyx** (6.5.5 / 1.9.5): pending; dependencia: pending; 2 aviso(s) de licencia. No aprobado. Revisar dependencias y res.pak; para la variante modificada se conserva fuente completa y licencia en el kit.
- **hekate-payload** (6.5.5): pending; dependencia: pending; 2 aviso(s) de licencia. No aprobado. Fuente oficial de la release y variante localizada por separado; falta confirmar obligaciones completas.
- **jksv** (12/02/2025): pending; dependencia: pending; 1 aviso(s) de licencia. No aprobado. Fuente correspondiente y submódulos pendientes.
- **checkpoint** (5.3.0): pending; dependencia: pending; 3 aviso(s) de licencia. No aprobado. Fuente correspondiente y dependencias pendientes.
- **goldleaf** (1.2.1): pending; dependencia: pending; 1 aviso(s) de licencia. No aprobado. Fuente correspondiente y dependencias pendientes.
- **ascent-toolbox** (1.1.0): pending; dependencia: pending; 1 aviso(s) de licencia. No aprobado. Fuente correspondiente y dependencias pendientes.
- **switch-time** (0.1.6): pending; dependencia: pending; 2 aviso(s) de licencia. No aprobado. Conservar ambos avisos; verificar otras dependencias.
- **nx-activity-log** (1.6.0): pending; dependencia: pending; 2 aviso(s) de licencia. No aprobado. Conservar aviso de tallbl0nde y revisar dependencias. La licencia del submódulo de traducciones no se ha establecido.
- **nx-ovlloader** (2.0.4): pending; dependencia: pending; 1 aviso(s) de licencia. No aprobado. Conservar aviso ISC y revisar dependencias.
- **ultrahand** (2.6.1): pending; dependencia: pending; 4 aviso(s) de licencia. No aprobado. Revisar alcance de SUB_LICENSE, atribuciones, recursos y fuente correspondiente.
- **ovl-sysmodules** (1.3.2): pending; dependencia: pending; 1 aviso(s) de licencia. No aprobado. Fuente correspondiente y dependencias pendientes.
- **status-monitor** (1.4.1): pending; dependencia: pending; 3 aviso(s) de licencia. No aprobado. Fuente correspondiente y dependencias pendientes.
- **awoo** (1.3.6): pending; dependencia: pending; 2 aviso(s) de licencia. No aprobado. Conservar aviso MIT de Adubbz y fuente correspondiente.
- **linkalho** (2.0.2): pending; dependencia: pending; 2 aviso(s) de licencia. No aprobado. Fuente correspondiente y dependencias pendientes.
- **wiliwili** (1.6.0): pending; dependencia: pending; 3 aviso(s) de licencia. No aprobado. Revisar dependencias y recursos para la variante Switch. libpdr carece de permiso explícito en los archivos revisados; faltan dependencias transitivas de borealis.
- **sphaira** (1.1.1): pending; dependencia: pending; 2 aviso(s) de licencia. No aprobado. Fuente correspondiente a la variante Switch, recursos y dependencias pendientes.
- **edizon-se** (3.8.37a): pending; dependencia: pending; 4 aviso(s) de licencia. No aprobado. Fuente correspondiente, recursos y dependencias pendientes.
- **sys-clk** (2.0.2): pending; dependencia: pending; 12 aviso(s) de licencia. No aprobado. Conservar aviso Beerware; revisar licencias de gestor, overlay, módulo y dependencias.
- **hbl** (2.4.5): pending; dependencia: pending; 1 aviso(s) de licencia. No aprobado. Conservar copyright y revisar dependencias.
- **hbmenu** (3.6.1): pending; dependencia: pending; 1 aviso(s) de licencia. No aprobado. Conservar copyright y revisar dependencias.

No se autoriza redistribución por disponer únicamente de licencia o referencia a un árbol. El ensamblador sigue bloqueando los perfiles públicos antes de descargar sus activos. Falta resolver o retirar los activos pendientes de una distribución pública funcional; no se certifica 100 %.

La aprobación física previa queda como evidencia histórica; `physical_console_validated` se restablece a false para esta revisión. No se modifica master.

## Segunda revisión de Fase 33

35 sustituciones adicionales de diagnósticos, avisos y etiquetas de Nyx. Se mantienen las llamadas y argumentos C, formatos y escapes; los búferes no amplían literales. Las dos fuentes de diagnóstico nuevas se fijan a SHA-256 del árbol del kit de Fase 32, sin modificaciones previas. Los candidatos que no cumplen los límites no se marcan como traducidos. El CI debe validar el binario resultante.

## Exclusión explícita de perfiles públicos

El auditor genera una lista de activos elegibles y excluidos por perfil y registra los componentes base faltantes. Se exige un perfil completo antes de descargar o generar un paquete público. Los ensamblados locales de desarrollo conservan su comportamiento; no se autorizan para redistribución. La exclusión no elimina los registros pendientes ni habilita una publicación vacía.
