# Guion de exposición — Transit BI

Duración sugerida: 12–15 minutos. No mostrar .env, tokens, claves ni consola con secretos.

## Apertura — 1 minuto
Presentar el problema: convertir registros de taxi en información consistente y trazable. Aclarar enero de 2024 y demanda observada, no demanda total no atendida.

## Arquitectura y calidad — 2 minutos
Recorrer fuente → Bronze → Silver → Gold → API/worker → visualización. Explicar file_id/source_row, hashes y conservación de originales. Mostrar 2,964,624 = 2,963,720 + 904; diferenciar observaciones multicausa de filas distintas.

## Dashboard estratégico — 3 minutos
Abrir http://127.0.0.1:8000/ en navegador o Simple Browser de VS Code; conectar fuera de la proyección con el token reader. Mostrar KPIs y explicar importe elegible frente al firmado. Filtrar un día y ambas zonas; revisar hora, orígenes, destinos, rutas y propinas tarjeta. No llamar importes utilidad.

## Dashboard operativo e IA — 3 minutos
Volver al mes y mostrar matriz día/hora/calidad por archivo. Explicar 1,793 alertas y estados no evaluables. Elegir Explicación válida; abrir una fila y distinguir datos deterministas, hipótesis, comprobaciones y limitaciones. El texto se lee de SQL y no genera una llamada pagada.

## Evidencias y cierre — 3 minutos
Mostrar prueba DAX nativa de 17 medidas, 330 unitarias, CI SQL verde, restore/checksum y reinicio sin pérdida. Explicar que HTML es la entrega visual autorizada y que el PBIP nativo no se presenta como finalizado. Registrar el riesgo de clave no rotada como aceptado, no remediado. Cerrar con las ocho preguntas y sus limitaciones en docs/demo.md.

## Respuestas ante preguntas
- ¿Rentabilidad? No: solo importes registrados; faltan costos.
- ¿Tiempo real? No: análisis retrospectivo de un mes histórico.
- ¿La IA detecta anomalías? No: interpreta evidencia ya calculada.
- ¿Todos los viajes son elegibles para todos los KPI? No: cada indicador tiene su población.
- ¿Se puede reproducir? Sí: locks/digests/migraciones, runbook y evidencias con hashes; CI usa fixtures, no el Parquet mensual.
- ¿Se entregó un PBIP completo? No; HTML fue autorizado como principal, con modelo y DAX conservados.
