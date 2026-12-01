# T-013: own image from immutable upstream, no credentials/data included.
FROM flyway/flyway:13.13.0@sha256:53b3979ee3928ffab3019aadac89704dc939d54489e02dc3a600d86a4afb110c
COPY sql /flyway/sql
ENV FLYWAY_CLEAN_DISABLED=true FLYWAY_BASELINE_ON_MIGRATE=false
