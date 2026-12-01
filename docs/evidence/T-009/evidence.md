# T-009 — Catálogo geográfico

OB-002/OB-003; DAT-001, DAT-007, DAT-009, DW-003, SEG-005.

Se descargó el CSV desde la URL oficial fijada por spec.md. Sus **12 331 bytes y
265 zonas** coinciden por SHA-256 con el adjunto original. El archivo original
no se reemplazó; la nueva copia se conserva con nombre por hash en `data/raw/`,
fuera de Git. [catalog-manifest.json](catalog-manifest.json) registra URL,
fecha real de adquisición UTC, UUID, filas, bytes, hash y esquema de lectura.
La adquisición se ejecutó desde `.venv/Scripts/python.exe`, añadiendo `src` a
`sys.path` e invocando `ingestion.zones.acquire('data/raw')`; su resultado se
guardó en ese manifiesto. El módulo permite repetirla explícitamente con
`python -m ingestion.zones data/raw` después de instalar el paquete actualizado.
El Parquet continúa con procedencia `local_unverified`: esta comparación solo
acredita el CSV.

`src/ingestion/zones.py` valida todo el catálogo antes de publicarlo: encabezados
exactos y únicos, ID entero positivo INT32 y único, campos de texto no vacíos,
al menos una fila y UTF-8 con BOM opcional. Orden de columnas indiferente;
textos y bytes se conservan. 264 y 265 son claves válidas del catálogo.
El descriptor del manifiesto representa los tipos de lectura CSV, no un
esquema físico nativo de Arrow.

Descarga HTTPS restringida a la URL oficial, redirects sujetos a la misma
lista permitida, conexión 10 s, lectura 60 s, tres intentos como máximo y
publicación atómica mediante enlace duro del temporal, sin sobrescribir.
Un destino existente debe coincidir por hash. El módulo no carga SQL ni ejecuta
el comando destructivo `dw.py zones` del paquete original.

El contrato versionado está en `docs/data_dictionary/contracts/zones.schema.json`;
su generador único es `zone_contract()` y una prueba comprueba su igualdad.
El manifiesto real se valida contra el contrato T-008. Registrar versiones en
Bronze/ops y conectarlo al worker permanece en T-016/T-032/T-033; no limita
el criterio de adquisición y validación T-009.

Pruebas sintéticas, comandos, versiones, hashes y resultado reproducible se
registran en [validation.json](validation.json). Verificador común:
`python docs/evidence/T-009/verify_catalogs.py`. La descarga es explícita y
separada; el verificador usa la copia oficial adquirida y no necesita red/SQL.

CI real del código final: [run 46757680093](https://github.com/ModoJorgeBT/transit-bi/actions/runs/46757680093),
commit `2ca0a919ac71bc48b5033012710fd31ca0c7e50a`, 186 pruebas aprobadas,
lint, build y escaneo de secretos/control positivo aprobados. Registro:
[github-run.json](github-run.json), [resumen de artefactos](github-artifact-summary.json).
Este commit de código es la referencia de CI; el registro documental posterior
conserva ese resultado sin atribuirle nuevas pruebas funcionales.
