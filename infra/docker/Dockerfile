# T-013 / OB-008: exact Linux Python base, ODBC and hashed dependency lock.
FROM python:3.14.7-slim-bookworm@sha256:82bc3c539b8813ada9d68c63b40158fa002f7f33de9bf3312a3dfdc0620dff56
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl unixodbc \
    && curl -fsSLo /tmp/microsoft.deb https://packages.microsoft.com/config/debian/12/packages-microsoft-prod.deb \
    && dpkg -i /tmp/microsoft.deb && rm /tmp/microsoft.deb \
    && apt-get update && ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql18=18.6.1.1-1 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements-linux-py314.lock /app/requirements-linux-py314.lock
RUN python -m pip install --only-binary=:all: --require-hashes -r requirements-linux-py314.lock
COPY pyproject.toml README.md /app/
COPY src /app/src
COPY infra/docker/config/catalogs /app/infra/docker/config/catalogs
COPY infra/docker/config/anomaly-v1.json /app/infra/docker/config/anomaly-v1.json
COPY infra/docker/config/models.json /app/infra/docker/config/models.json
RUN python -m pip install --no-deps --no-build-isolation . \
    && useradd --uid 10001 --create-home transit
ARG TRANSIT_CODE_COMMIT=uncommitted
ENV TRANSIT_CODE_COMMIT=${TRANSIT_CODE_COMMIT}
USER 10001:10001
CMD ["python", "-c", "raise SystemExit('Select the API or worker command; phase C')"]
