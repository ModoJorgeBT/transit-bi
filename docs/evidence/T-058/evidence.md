# T-058 — verificada

Objetivos: OB-006. Requisitos: RF-006, AN-005 a AN-007, AN-010.

Duración en minutos 10→20 high, soporte mínimo y casos normales comprobados; promedio persistido concuerda con el fixture.

Límite: No se interpreta como velocidad ni duración de turnos.

Criterio: Referencias 10 y observado 20 con soporte suficiente generan high; casos normales y mínimo exacto verificados.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
