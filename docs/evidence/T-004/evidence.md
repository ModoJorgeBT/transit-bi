# EV-T-004 — inventario y selección de migraciones

- OB-008; RNF-002, ARQ-002, DEC-002 y DEC-004. Dependencia T-003.
- Lecturas reales: CIM CPU/RAM, Get-PSDrive y `docker version` / `docker info` con formatos limitados. El sandbox bloqueó la primera lectura; se completó con autorización de permisos de solo lectura.
- Resultado: [inventario](../../environment.md) y [runtime-versions.json](../../../infra/docker/config/runtime-versions.json), sin cambios de recursos Docker ni servicios.
- Runtime Python/ODBC/SQL: evidencia histórica en docs/environment, identificada como tal. Imagen SQL fijada por versión/digest. Selección humana: Flyway Community 13.13.0, ADR-0009 y release oficial verificado.
- La selección no acredita instalación de Flyway ni ejecución de migraciones. Imagen/digest del migrador y pruebas corresponden a T-011/T-013/T-022.
- Estado: terminada al verificarse T-003. Versiones exactas ampliadas y hash del lock incorporados al manifiesto runtime. La evidencia anterior se conserva en validation-before-authorization.json; no se repite ni se inventa una lectura nueva del hardware. No acredita benchmark, picos de memoria, migrador instalado o RNF-008 completo.
