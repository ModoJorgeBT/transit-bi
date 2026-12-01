# Reglas para agentes — Transit BI

## Contrato y alcance

- Leer `intent.md`, `spec.md` y la tarea correspondiente de `plan.md` antes de implementar. La instrucción explícita del usuario prevalece sobre estas reglas; actualizar los documentos afectados cuando cambie una decisión.
- Respetar los requisitos identificados. Una decisión arquitectónica importante se documentará en `docs/adr/`, con contexto, alternativas, decisión, consecuencias y referencias SDD.
- Esta entrega es una base de repositorio. No presentar carpetas, placeholders o pruebas simuladas como funcionalidades completas.
- Trabajar en la tarea autorizada y resolver sus dependencias. No desplegar infraestructura cloud, publicar datos, enviar notificaciones externas ni introducir servicios ajenos al alcance del MVP.

## Estructura y responsabilidades

- `src/ingestion/`: adquisición, manifiestos y carga Bronze.
- `src/transformation/`: normalización, carga dimensional, publicación y acceso al warehouse; el código compartido necesario se ubicará en submódulos con responsabilidad explícita.
- `src/data_quality/`: reglas, elegibilidad, incidencias y conciliación.
- `src/api/`: contratos HTTP, autenticación, validación y encolado; sin procesamiento pesado dentro del request.
- `src/monitoring/`: cola/worker, observabilidad, métricas y detección determinista.
- `src/ai_agent/`: paquetes de evidencia, prompts, adaptadores y explicaciones. La IA no decide ni cambia anomalías, cifras o severidad.
- `sql/staging/`, `silver/`, `warehouse/`, `views/`: definiciones por capa. Los cambios aplicables se registrarán en `sql/migrations/`, evitando fuentes divergentes del mismo objeto.
- `tests/unit/`, `integration/`, `data_quality/`: pruebas pequeñas, integración real y reglas de datos respectivamente.

## Datos y secretos

- Conservar los originales en `data/raw/` sin sobrescribirlos. Verificar hashes al moverlos o adquirirlos. No borrar filas por parecer anómalas.
- No añadir Parquet, raw, processed, credenciales, `.env`, entornos, binarios pesados, bases/backups SQL ni cachés/modelos importados de Power BI a Git. No usar `git add -f` para eludir las exclusiones.
- Si el archivo ya está seguido por Git, retirar su seguimiento conservando los bytes locales. No reescribir historial sin una instrucción específica.
- Los ejemplos y pruebas usarán datos sintéticos. Nunca registrar secretos en logs, prompts, reportes o evidencias.
- Consultas SQL parametrizadas, permisos mínimos y puertos locales. No conectar API/worker/Power BI con `sa`.

## Validación y trazabilidad

- Referenciar tarea T, objetivo OB y requisitos en cada cambio; actualizar la matriz y evidencias previstas por `plan.md` cuando se implemente trabajo.
- Ejecutar las pruebas apropiadas al comportamiento modificado. SQL Server se verificará sobre SQL Server real; un mock o SQLite no acreditan esa integración.
- Registrar comando/pasos, entrada, resultado, versiones y commit/hash del artefacto en la evidencia correspondiente. Distinguir pruebas ejecutadas, pendientes y bloqueadas.
- No instalar dependencias o iniciar servicios como efecto de un import. Fijar versiones y seguir las reglas de lease, idempotencia y publicación del contrato.
- No añadir flujos de aprobación rutinarios: continuar dentro del alcance autorizado. Si falta una decisión imprescindible o una capacidad del entorno, describir el impedimento concreto sin declarar éxito.
