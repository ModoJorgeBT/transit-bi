# Proyecto Power BI

## Conexión de lectura preparada

- Servidor SQL Server en Power BI Desktop: `tcp:127.0.0.1,14330` (TCP explícito; puerto separado por coma).
- Base: `TransitBI`.
- Autenticación: SQL Server / Base de datos.
- Usuario: `transit_powerbi`.
- Contraseña local: variable `SQLSERVER_POWERBI_PASSWORD` en `.env`, excluida de Git.
- Modo previsto: Importar.

La cuenta tiene SELECT sobre el hecho, las seis dimensiones, las tres vistas Gold y `audit.v_reconciliation`. Se comprobó conexión SQL y visibilidad de 2 963 720 hechos, sin sysadmin, db_owner, permisos DML, creación de tablas ni ejecución del constructor ETL. Evidencia sin secretos: `docs/environment/powerbi-connection.json`. Posteriormente el usuario confirmó que Power BI Desktop abre el Navegador y muestra las tablas usando `tcp:127.0.0.1,14330`; confirmación registrada en [powerbi-tcp-diagnostic.json](../docs/environment/powerbi-tcp-diagnostic.json). La conexión nativa está confirmada; importación, modelo, relaciones y refresh siguen pendientes.

Ante el error Named Pipes Provider 40 se verificaron el socket TCP y una conexión con System.Data.SqlClient, transit_powerbi y TransitBI. Ambas pruebas funcionaron en este equipo; el usuario confirmó después la conexión Desktop con la dirección TCP explícita. La prueba SqlClient confía en el certificado autofirmado del laboratorio; no documenta por sí sola las opciones de cifrado seleccionadas en Desktop. La dirección con prefijo tcp fuerza el protocolo indicado por [Microsoft](https://learn.microsoft.com/en-us/troubleshoot/sql/database-engine/connect/network-related-or-instance-specific-error-occurred-while-establishing-connection).

## Estado del descriptor

`transit-bi.pbip` reserva el descriptor del proyecto; su lista de artefactos está vacía. Aún no existe reporte ni modelo cargable, ni se ha probado apertura en Power BI Desktop.

En T-069/T-070 se creará o guardará el proyecto real desde Desktop, completando el descriptor con la referencia al reporte y las carpetas de definiciones de reporte/modelo que genere la aplicación. No introducir referencias a carpetas inexistentes para aparentar una entrega completa.

- `model/`: documentación/exportación del modelo, relaciones y consultas; coordinar con las definiciones nativas generadas por Desktop.
- `measures/`: medidas DAX en texto para revisar BI-004 a BI-011.
- Los parámetros SnapshotId/AnalysisId y el acceso solo lectura deberán respetar `spec.md`.
- Las cachés `.pbi`, datos importados y `.pbix` pesados quedan excluidos de Git. Versionar las definiciones de texto y medidas.

Referencias: [proyectos PBIP](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview), [esquema del descriptor](https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json).
