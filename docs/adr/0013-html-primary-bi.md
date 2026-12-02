# ADR-0013 — HTML como visualización principal; modelo y DAX conservados

Estado: aceptada por instrucción expresa del usuario, ratificada el 2026-12-02.
Referencias: OB-003–OB-008; T-069–T-085; DEC-006; BI-001–BI-015; CA-005/CA-011.

## Contexto y alternativas

El modelo TMSL, las consultas M y las medidas DAX existen y se verificaron con el motor nativo. El descriptor PBIP no contiene reporte. Se consideraron terminar exclusivamente un reporte Desktop o entregar las dos vistas HTML conectadas a los mismos snapshots. El usuario autorizó HTML para visualizar y revisar el producto desde VS Code.

## Decisión

La entrega visual principal es el dashboard HTML de FastAPI, con páginas estratégica y operativa, autenticación reader/operator y consultas parametrizadas por snapshot. El modelo de diez tablas, catorce relaciones y diecisiete medidas DAX se conserva como artefacto semántico adicional; un PBIP vacío no se presenta como reporte terminado.

BI-001/002/003 mantienen el diseño de hechos, dimensiones, roles geográficos y filtros; el refresh de la entrega principal se realiza mediante la API sobre vistas Gold fijadas al mismo snapshot/análisis. T-074/T-075 y CA-005 se verifican sobre HTML. T-076 concilia SQL/API/HTML y reutiliza las ejecuciones DAX documentadas, sin afirmar que un PBIP haya sido abierto/refrescado.

## Consecuencias

La visualización funciona en navegador o Simple Browser de VS Code, sin licencias de publicación ni servicios externos. Las credenciales permanecen en memoria del navegador, nunca en enlaces, exportaciones ni Git. Las explicaciones reales existentes se leen sin nuevas llamadas al proveedor. El reporte PBIP nativo se declara fuera de esta entrega visual y queda como mejora opcional explícita.

## Seguridad aceptada por el usuario

El usuario decidió no rotar la clave Azure que el handoff reportó expuesta. Se registra ese riesgo, sin copiar la clave ni afirmar que quedó remediado. Las verificaciones de cierre no efectuarán llamadas pagadas; reutilizarán el manifiesto real y emplearán proveedor simulado para fallos y presupuestos. Esta excepción no autoriza nuevas llamadas ni altera reglas, cifras o severidades.
