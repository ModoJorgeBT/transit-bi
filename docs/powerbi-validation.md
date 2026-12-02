# Conciliación BI — contrato 5.1.0

Entrega principal HTML autorizada; modelo y DAX conservados. No se acredita un reporte PBIP nativo.

| Comprobación | Resultado y evidencia |
| --- | --- |
| Modelo | Diez tablas, catorce relaciones 1:* de filtro único; BIM interpretado por TOM nativo. |
| DAX | Diecisiete medidas ejecutadas en Analysis Services de Power BI Desktop; oráculo PR-015, dimensión y población vacía aprobados: `evidence/bi/dax.json`. |
| SQL/API | Conteos exactos, importes/denominadores, fecha final exclusiva y ambas zonas: `evidence/api-anomalies/metric-oracle.json` y suites actuales de CI. |
| Refresh HTML | Dieciséis controles con el mes real, cuenta SELECT y agregados diarios/horarios/geográficos conciliados: `evidence/bi/refresh.json`. |
| Navegador real | Catorce controles, filtros de severidad en servidor, explicación Azure persistida, secciones completas y diseño móvil sin desborde: `evidence/bi/browser.json`. |
| Evidencia visual | `evidence/bi/strategic-desktop.png`, `operational-desktop.png`, `real-explanation.png`, `strategic-mobile.png`. |

USD se muestra con dos decimales; millas/minutos/promedios y porcentajes usan dos decimales. Las puertas de detección no usan esos redondeos. Los conteos corresponden a viajes aceptados; el importe elegible excluye negativos/nulos y difiere del total firmado histórico. Calidad por regla no aparenta responder a pago/destino. Alertas no responden a destino, pago, proveedor o tarifa.

No se enviaron solicitudes nuevas al proveedor para esta conciliación. El manifiesto real de T-068 y su cotejo con SQL se conservaron por separado de los fixtures sintéticos.
