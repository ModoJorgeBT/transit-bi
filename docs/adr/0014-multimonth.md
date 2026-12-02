# ADR-0014 — T-086: períodos mensuales parametrizados

Estado: implementación autorizada por el usuario, 2026-12-02. OB-001–OB-008; RF-001–003, DAT-001–006, API-002/009/013/014, DQ-003, BI-001/014.

Contexto: el contrato y la interfaz iniciales fijaban enero de 2024, aunque las tablas admitían archivos y snapshots distintos. Incorporar más datos exigía alinear validación, calidad y consumidores.

Alternativas: añadir excepciones por cada mes produciría cambios repetidos; crear una base por mes duplicaría infraestructura y catálogos. Se elige parametrizar el calendario dentro del mismo warehouse, manteniendo publicaciones independientes. La consecuencia es que cada consulta debe fijar su período o snapshot y nunca interpretar el total global como un mes.

El período será un parámetro YYYY-MM validado, con límite superior exclusivo calculado por calendario. No se codificará febrero ni se deducirá el mes a partir de la primera fila. La API/worker transmitirán el período al manifiesto y calidad; las URLs oficiales se construyen en servidor con host fijo. El mismo hash de viajes no podrá registrarse para otro mes. Un catálogo geográfico idéntico puede reutilizarse entre meses.

Cada mes conserva su archivo, SourceFile, ejecución y snapshot. La publicación activa es única por servicio/período; enero y su calidad original siguen siendo válidos. La regla de fuera de período cambia del mes nominal fijo al mes registrado. No se cambian umbrales, otras reglas ni las migraciones ya aplicadas. Los viajes nuevos usan quality-month-v2; enero conserva quality-v1 y su caché histórica.

Se conserva el esquema físico compatible y las columnas adicionales se reportan y permanecen en el original: soporte multimes no implica inventar métricas para cambios de esquema. Los catálogos congelados conservan sus límites y los códigos nuevos siguen marcados como desconocidos. Los timestamps se interpretan como hora local informada; no se reconstruye duración UTC de horas ambiguas por DST.

La pantalla permite elegir una publicación mensual y ajusta límites/etiquetas de calendario. Las consultas M ya fijan IDs; no se mezclan snapshots para sumar meses. Comparación multimes, nuevas tarifas/campos y detección intermensual son ampliaciones distintas.

Pruebas: meses de 28/29/30/31 días, cambio de año, fechas inválidas, schema, idempotencia, mismo hash con período contradictorio, selector de meses y regresión de enero. Febrero 2024 es una ejecución de validación del diseño genérico, no una adaptación específica. No se habilitan llamadas de IA.
