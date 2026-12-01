# Fase B — cierre T-011 a T-022

Implementación verificada en commit `f64a72a8bd4a3fd5390fae6039019176dd2c68df`.
La incorporación posterior de este registro solo conserva las evidencias.

- [Integración SQL real](integration.json): 51 controles, once migraciones,
  checksums, restricciones, calendario, permisos y contrato de alertas.
- [Adopción local](adoption.json): instalación vacía, migración del warehouse,
  ODBC Linux, Compose y conservación de datos/permisos tras reinicio.
- [GitHub Actions](https://github.com/ModoJorgeBT/transit-bi/actions/runs/46763011658):
  199 unitarias, lint, build y escaneo de secretos/control positivo aprobados.
  [Resultado completo](github-run.json), [resumen de artefactos](github-artifact-summary.json).

SQL e integración Linux se ejecutaron localmente sobre SQL Server 2022 real;
GitHub no usa la base ni las credenciales locales. Los hashes y comandos
específicos constan en cada `T-011` a `T-022/validation.json`.

Se mantienen 2964624 filas Bronze/Silver, 2963720 Gold, 265 zonas originales y
SELECT de Power BI. Los originales mantienen sus hashes. API/worker están
declarados para fase C; detector, IA, publicación histórica y prueba integral
de backup/restauración conservan sus tareas posteriores.
