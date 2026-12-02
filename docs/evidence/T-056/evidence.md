# T-056 — verificada

Objetivos: OB-006. Requisitos: RF-006, AN-005 a AN-008.

Demanda 100→0 high, 100→110 normal, mínimo de mediana 20 y sin soporte mínimo observado; caída a cero persistida en SQL.

Límite: Demanda representa viajes registrados, no solicitudes no atendidas.

Criterio: Referencias 100 y observado 0 generan high; observado 110 normal; mediana menor de 20 no evaluable.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
