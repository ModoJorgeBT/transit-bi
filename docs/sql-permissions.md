# Permisos locales — T-014

OB-008; SEG-002, SEG-004, SEG-006. Credenciales únicamente en `.env`.

| Identidad | Permisos | Límites |
| --- | --- | --- |
| transit_migrator | db_owner exclusivamente en la base de destino; Flyway con historial/checksums | Sin sysadmin ni creación de bases; bootstrap local separado |
| transit_worker | SELECT/INSERT Bronze; SELECT/INSERT/UPDATE Silver y ops; procesos Silver/Gold; lectura/inserción Gold | Sin DDL; sin UPDATE/DELETE Bronze; sin DELETE Silver; evidencia de evaluaciones/alertas inmutable |
| transit_api | SELECT de estado/publicaciones/análisis/alertas y vistas analíticas | Sin DML, DDL ni lectura Bronze; permiso de encolado se añadirá al procedimiento específico en fase C |
| transit_powerbi | Vistas Gold/auditoría en el rol nuevo | Sin DML/DDL; la identidad existente conserva además el SELECT del modelo físico ya autorizado |

Los roles están en V002; los permisos por objeto/esquema, en V010. Las cuentas
de servidor se crean explícitamente con `prepare_phase_b.py`; contraseñas
aleatorias nunca forman parte de una migración o de una imagen. El migrador
se limita a las bases aprovisionadas para esta aplicación; no es administrador
del servidor. `sa` solo se usa en bootstrap y healthcheck local del motor.

Las pruebas reales en una base aislada usan EXECUTE AS y verifican tanto
HAS_PERMS_BY_NAME como denegaciones efectivas de SELECT Bronze/INSERT Gold para
API y BI. Migrador ejecuta DDL real por JDBC; worker conecta desde Linux por ODBC
sin sysadmin. Resultados: [integración](evidence/phase-b/integration.json) y
[adopción](evidence/phase-b/adoption.json).

No se conceden permisos SQL ad hoc al futuro agente IA. El comportamiento de
enqueue/lease y sus permisos específicos sigue en T-026 a T-030; definir las
identidades no acredita que la API o el worker ya estén implementados.
