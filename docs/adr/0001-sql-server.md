# ADR-0001 — SQL Server para almacenamiento y Data Warehouse

- Fecha: 2026-12-01
- Estado: aceptada en la arquitectura solicitada; implementación pendiente
- Requisitos: ARQ-002, ARQ-004, DW-001 a DW-018, SEG-002
- Tareas: T-004, T-011 a T-021, T-069, T-077

## Contexto

La arquitectura del proyecto define SQL Server para Bronze, Silver y Gold, con consumo desde Power BI. El MVP requiere restricciones, trazabilidad, consultas SQL y publicación consistente.

## Alternativas

- SQL Server: mantiene la tecnología de la arquitectura acordada y concentra las capas y permisos en un solo motor.
- PostgreSQL: alternativa relacional posible, pero supondría cambiar el contrato y verificar de nuevo dialecto, conectividad y operación.
- Archivos como único almacén: simplifican parte de la persistencia, pero no satisfacen el contrato de SQL Server ni su modelo de integridad.

## Decisión

Usar SQL Server 2022 Developer para el entorno académico. La selección se basa en el alcance y aprendizaje definidos, sin afirmar superioridad general de rendimiento sobre PostgreSQL.

## Consecuencias y validación

Se requieren compatibilidad x86-64, recursos locales, ODBC, revisión de licencia y permisos separados. Fijar imagen/digest en DEC-002 y verificar con PR-004, PR-012 y PR-013. No existe todavía un benchmark comparativo entre motores.
