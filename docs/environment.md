# Entorno de referencia — T-004

Fecha: 2026-12-01. OB-008; RNF-002, ARQ-002, DEC-002 y DEC-004.

| Recurso observado | Valor |
| --- | --- |
| CPU | Intel Core i5-13420H, 8 núcleos y 12 procesadores lógicos |
| RAM física | 33 970 917 376 bytes, aproximadamente 31,64 GiB |
| Disco C: usado / libre | 283 452 801 024 / 227 396 644 864 bytes al consultar |
| Docker Desktop / Engine | 4.99.0 / 29.9.3, Linux x86_64 sobre WSL2 |
| Recursos visibles para Docker | 16 578 781 184 bytes (15,44 GiB), 12 CPU lógicas |
| Python / ODBC | Python 3.14.7 Windows x64; ODBC Driver 18 |
| SQL Server | 2022 Developer; versión histórica verificada 16.0.4325.4 |
| Migraciones seleccionadas | Flyway Community 13.13.0; JDBC; ADR-0009 |

Los recursos Docker son los visibles para el motor, no una reserva exclusiva del contenedor SQL. No se cambiaron límites, servicios, puertos ni volúmenes. CPU/RAM/disco se consultaron mediante CIM y Get-PSDrive; versiones y recursos Docker mediante `docker version` y `docker info` con formatos limitados, sin volcar configuración/secretos.

La imagen SQL está fijada por versión/digest en [runtime-versions.json](../infra/docker/config/runtime-versions.json). El inventario mezcla lecturas actuales de hardware/Docker con verificaciones históricas identificadas de Python/ODBC/SQL; no se afirma una nueva conexión SQL. Ver [entorno operativo y comandos](environment/README.md).

**T-004 tiene inventario y herramienta seleccionada; T-003 ya dispone de evidencia de instalación limpia y herramientas.** El usuario autorizó después la descarga previamente rechazada; se registra su resolución en EV-T-003. El lock ampliado y las versiones exactas están incorporados a runtime-versions.json. La imagen Linux Python, el migrador y sus migraciones se construirán/probarán en T-011/T-013/T-022; no se presentan como ejecutados. El digest de la futura imagen Flyway se fijará antes de ejecutarla.

Este inventario no es el benchmark del archivo completo de T-082/RNF-008 ni garantiza memoria suficiente para todos los servicios futuros. Las duraciones históricas de cada capa no sustituyen la medición de picos de memoria y recursos.
