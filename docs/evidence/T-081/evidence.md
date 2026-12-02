# T-081 — cierre verificado

OB-008; RNF-002, SEG-009.

Runbook actualizado y restauración real a una base nueva con COPY_ONLY/CHECKSUM, DBCC CHECKDB e inventario/snapshots idénticos.

Límites: La prueba restaura un fixture, nunca sobrescribe TransitBI; backups no se versionan.

[Pruebas, versiones, commits y hashes](validation.json). [Acta](../../acceptance.md).
