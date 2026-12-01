# ADR-0002 — Docker Compose para el entorno local

- Fecha: 2026-12-01
- Estado: aceptada en la arquitectura solicitada; implementación completa pendiente
- Requisitos: RNF-002, ARQ-001 a ARQ-004, ARQ-008, SEG-009
- Tareas: T-012, T-013, T-022, T-025, T-029, T-081, T-083

## Contexto y alternativas

El proyecto académico necesita describir los servicios locales y su configuración en archivos revisables. Se consideran instalación manual de todos los servicios, Docker Compose y un orquestador distribuido.

## Decisión

Usar Compose para SQL Server y, conforme se implementen, migrador, API y worker. Mantener Power BI Desktop fuera de los contenedores. Una instalación manual dispersaría el procedimiento; un orquestador distribuido excede el MVP local.

## Consecuencias y validación

Versionar imágenes y configuración; declarar healthchecks, dependencias y persistencia. Compose no crea por sí solo el esquema de negocio ni garantiza disponibilidad productiva. El archivo inicial contiene únicamente SQL Server; la operación completa se verifica con PR-005 y PR-013, incluyendo reinicio y restauración. Terraform queda reservado para una evolución fuera del MVP.
