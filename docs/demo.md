# Demostración — ocho preguntas de negocio

Contrato 5.1.0; dashboard HTML principal autorizado. Snapshot: `D0C49243-CB28-4253-867D-8F69161C1BDB`. AnalysisId: `AA515BD9-82F0-4CBA-9994-F557A81508E4`.

Abrir http://127.0.0.1:8000/ en navegador o Simple Browser de VS Code. Conectar con el token reader desde .env, sin mostrarlo durante la exposición.

## 1. Volumen por día/hora
Visual: Estratégico: tendencia diaria y distribución horaria. Filtros: Mes completo.

2,963,720 viajes aceptados. Mayor día: 20240127 (110,473); mayor hora agregada: 18:00 (212,739).

Límite: Viajes registrados, no demanda no atendida; enero no demuestra estacionalidad anual.

## 2. Zonas y rutas
Visual: Estratégico: rankings de origen, destino y rutas. Filtros: Ambas zonas y fecha.

Primer origen: JFK Airport (145,181); primer destino: Upper East Side North (142,039); primera ruta: Upper East Side South → Upper East Side North (21,883).

Límite: No se dispone de trayectoria GPS ni de rutas recorridas reales.

## 3. Distancia y duración
Visual: Estratégico: tarjetas, filtros y datos de agregación. Filtros: Ejemplo: enero 15, origen 161, destino 230.

Media mensual: 3.65 millas y 15.60 minutos.

Límite: Razón de sumas/conteos elegibles; no velocidad ni duración de turnos.

## 4. Importes registrados
Visual: Estratégico: importe elegible, promedio y por milla. Filtros: Mes y selección de zonas.

USD 80,304,521.64 elegibles; USD 27.42 por viaje con importe y USD 7.32 por milla. Total firmado conservado: USD 79411248.8500.

Límite: Importe elegible y firmado tienen poblaciones distintas; no representan utilidad.

## 5. Pagos y propinas
Visual: Estratégico: distribución de pagos y nota de propinas. Filtros: Fecha y zonas.

Método predominante: Tarjeta (2,318,928). Propinas tarjeta USD 9,668,448.37; tasa sobre tarifa base 22.47%.

Límite: No incluye propinas en efectivo; participaciones usan el universo seleccionado.

## 6. Variaciones atípicas
Visual: Operativo: alertas por regla/severidad y matriz día/hora. Filtros: Cambiar regla y severidad.

1,793 alertas; 65,485 evaluaciones normales y 513,042 no evaluables.

Límite: Tres detectores: demanda, importe y duración. No hay detector independiente de distancia.

## 7. Calidad y efectos
Visual: Operativo: salud de archivo y causas por regla. Filtros: Archivo completo, separado de filtros.

2,964,624 recibidos = 2,963,720 aceptados + 904 rechazados; 869,209 filas distintas observadas (29.32%).

Límite: Una fila puede tener varias causas; no sumar las causas como filas distintas.

## 8. Alertas y comprobaciones
Visual: Operativo: estado Explicación válida y detalle. Filtros: Explicación válida; abrir una fila.

Siete explicaciones reales existentes cubren las tres reglas en alza/caída. Se muestran hipótesis, comprobaciones y limitaciones junto a evidencia inmutable.

Límite: Los demás estados/plantillas se distinguen. Consultar no genera llamadas nuevas; las hipótesis no confirman causas.

## Recorrido breve
1. Mostrar el total de viajes y distinguir importe elegible del firmado.
2. Filtrar un día y ambas zonas; volver al mes completo.
3. Cambiar a Operativo y explicar la conciliación/calidad por archivo.
4. Elegir Explicación válida y abrir una alerta; leer hipótesis como posibilidades.
5. Cerrar con el CI, backup restaurado, límites y riesgo de credencial aceptado.
