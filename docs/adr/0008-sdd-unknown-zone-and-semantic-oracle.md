# ADR-0008 — Zona técnica desconocida y oráculo semántico

- Fecha: 2026-12-01.
- Estado: aceptada expresamente por el usuario: “Aprobar ambas propuestas”.
- Tarea: T-001; OB-003, OB-004, OB-006 y OB-008.
- Requisitos: SDD-003, SDD-005, DW-008/DW-014, AN-002, API-020, DQ-005 y PR-015.
- Contrato resultante: spec.md 5.0.0. Se mantienen IDs y el alcance de negocio de intent.md.

## Contexto y alternativas

Gold utiliza -1 para claves de zona NULL o sin correspondencia; AN-002 y API-020 todavía referían a 0. Se podría añadir otra clave, migrar Gold o unificar el contrato con el núcleo ya autorizado. PR-015 contiene un viaje sintético aceptado con distancia NULL, mientras Silver rechaza esa distancia. Se podría cambiar Silver o aclarar el nivel de prueba.

## Decisión

Usar -1 como zona técnica desconocida en todos los contratos aplicables: se puede consultar su cobertura, pero se excluye de las evaluaciones del detector. Los LocationID que existen en el CSV mantienen sus claves originales, incluso si sus etiquetas describen desconocidos. No se crean nuevas filas ni se reclasifican datos reales en esta tarea.

PR-015 es un fixture aislado del modelo semántico, inyectado directamente en un modelo/tabla de prueba sintético para verificar denominadores y NULL; no atraviesa Bronze/Silver ni demuestra elegibilidad del pipeline. DQ-005 sigue rechazando distancia NULL. Los fixtures end-to-end respetarán las reglas Silver; se informarán separadamente.

## Consecuencias

Se alinea documentación de API/detector con Gold. El cambio de población contractual del detector incrementa la versión mayor; no cambia código de detección todavía inexistente ni hechos existentes. El oráculo conserva sus cuatro tuplas/resultados y deja de implicar una aceptación de distancia NULL por Silver. Se elimina la contradicción sin modificar las políticas de calidad aprobadas.
