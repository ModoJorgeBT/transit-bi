# Repositorio del proyecto

Fecha: 2026-12-01. T-002; OB-008; ARQ-009, RNF-001 y SEG-001.

- Destino: [ModoJorgeBT/transit-bi](https://github.com/ModoJorgeBT/transit-bi).
- Visibilidad: **PRIVATE**, consultada mediante GitHub CLI y confirmada por el usuario para conservarla.
- Rama predeterminada: `main`.
- Remoto `origin`: `https://github.com/ModoJorgeBT/transit-bi.git`, sin credenciales en la URL.
- La carpeta local es la raíz lógica `transit-bi/`; no se necesita un repositorio anidado.

La preparación local no incluye commit, push, merge, publicación ni cambios de visibilidad o permisos en GitHub. El remoto ya estaba configurado. La plantilla [pull_request_template.md](../.github/pull_request_template.md) exige trazabilidad, validación y evidencia.

## Exclusiones y datos locales

`.gitignore` y `.dockerignore` separan archivos de código y documentación de secretos, datos y binarios: `.env`, raw/processed, Parquet, entornos, backups, volúmenes, pesos y cachés Power BI. Los marcadores y README de las carpetas de datos pueden estar versionados. `.env.example` contiene nombres/ejemplos y no credenciales reales.

La auditoría acotada de [EV-T-002](evidence/T-002/evidence.md) revisa exclusiones, archivos seguidos, URL remota, patrones de secretos y coincidencias de contraseñas locales con archivos de texto seguidos, sin emitir sus valores. Verifica hashes de originales contra las evidencias de ingesta. No equivale a certificar todo el historial remoto ni a la suite de seguridad/CI de T-079/T-080.
