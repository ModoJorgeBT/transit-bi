# ADR-0005 — Políticas Silver y conservación sin DELETE

- Fecha: 2026-12-01
- Estado: aceptada por solicitud explícita del usuario
- Contrato: spec.md 3.0.0, sección 6.1
- Tareas: T-017, T-035 a T-040, T-077

## Contexto

El usuario define políticas del MVP: excluir de Gold fechas ausentes/fuera del mes, duración no positiva/superior a 24 horas y distancia NULL/negativa. Mantener importes negativos, pasajeros irregulares, total NULL y distancia cero como advertencias. Ninguna fila de Bronze o Silver deberá eliminarse físicamente.

El paquete original utilizaba DELETE/INSERT al reprocesar Silver y eliminaba Gold del archivo. También difería de la especificación anterior, que advertía sin rechazar por duración extrema/distancia inválida y almacenaba seis decimales.

## Decisión

Adoptar DECIMAL(19,4), duración DATEDIFF_BIG en segundos y las nueve reglas aplicables en Silver, mapeadas sin renumerar IDs históricos. Usar 1–6 pasajeros como rango del paquete para la advertencia; no es una norma oficial TLC. NULL de distancia se distingue de cero.

Modificar `02_silver.sql`: materializar la clasificación temporalmente y aplicar UPDATE/INSERT dentro de una transacción, nunca DELETE de tablas persistentes. Impedir reprocesar un archivo con Gold existente hasta implementar publicación versionada. La copia original exacta permanece en `docs/imports/TRANSIT_BI_DataWarehouse/02_silver.original.sql`.

Mantener todas las causas críticas en `dq_reason`; advertencias en flags y una vista de conteos no excluyentes por regla. Detectar signos negativos antes del redondeo para no ocultar valores pequeños. Zonas desconocidas se resolverán en Gold, conservando los códigos originales en Silver.

## Consecuencias y validación

Los umbrales son decisiones de diseño. DATEDIFF cuenta límites de segundo, no ofrece precisión subsegundo para duración. Elegibilidad de registro y elegibilidad de cada KPI siguen separadas: conservar un importe negativo no obliga a incluirlo en todas las medidas económicas.

Verificar casos sintéticos en SQL Server aislado, incluidos NULL frente a cero, 86 400/86 401 segundos, advertencias, causas múltiples y reproceso con DELETE bloqueado por trigger. Después transformar el archivo real y conciliar Bronze = Silver total = elegibles + rechazados. Este alcance no construye Gold ni completa toda la plataforma SDD.
