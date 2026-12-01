# Infraestructura Docker

El archivo activo de servicios está en `../../docker-compose.yml`. Esta carpeta contendrá Dockerfiles, configuración técnica versionada y recursos de construcción conforme se implementen T-013 y T-022. Los secretos permanecerán en variables de entorno o mecanismos locales excluidos de Git.

El Compose base define SQL Server; `migrate`, `api` y `worker` aún están pendientes. La imagen quedó fijada por digest y el motor está disponible en `127.0.0.1,14330`. El núcleo Bronze/Silver/Gold ya está construido; cargas y transformaciones usan `transit_app`, sin permisos administrativos ni DELETE directo sobre hechos. Los helpers de inicialización aplican DDL/permisos con bootstrap y no muestran credenciales. Ver `../../docs/environment/README.md` y `../../docs/evidence/gold/README.md` para resultados y pendientes de la plataforma.
