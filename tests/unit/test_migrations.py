"""T-011: deterministic canonical includes, inventory and safe migration interface."""

import importlib.util
from pathlib import Path

import pytest


def module():
    spec = importlib.util.spec_from_file_location("migration_runner", "infra/docker/migrate.py")
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def test_render_is_deterministic_and_references_canonical_sql():
    runner = module()
    first = runner.render()
    assert first == runner.render()
    assert [x["version"] for x in first] == list(range(1, 18))
    location = runner.ROOT / ".cache/flyway/sql"
    assert "CREATE OR ALTER PROCEDURE silver.usp_build" in (location / "V005__silver.sql").read_text(encoding="utf-8")
    assert "CREATE OR ALTER PROCEDURE gold.usp_build" in (location / "V006__dimensional_core.sql").read_text(encoding="utf-8")
    for path in location.glob("*.sql"):
        text = path.read_text(encoding="utf-8")
        assert "-- @" not in text and "USE TransitBI;" not in text
        assert "DROP DATABASE" not in text.upper()


@pytest.mark.parametrize("command", ["clean", "repair", "baseline", "undo", "migrate;clean"])
def test_destructive_commands_refused_before_credentials_or_docker(command):
    with pytest.raises(ValueError):
        module().flyway(command)


@pytest.mark.parametrize("name", ["TransitBI;DROP", "../master", "x]", "a b", ""])
def test_database_names_are_not_sql(name):
    with pytest.raises(ValueError):
        module().identifier(name)


def test_generated_files_cannot_escape_cache():
    with pytest.raises(ValueError):
        module().render(output=module().ROOT / "docs/migrations-must-not-write")


def test_deployment_does_not_bake_secrets_or_start_future_services():
    text = Path("docker-compose.yml").read_text(encoding="utf-8-sig")
    assert text.count("profiles: [application]") == 2
    assert "condition: service_completed_successfully" in text
    assert "FLYWAY_BASELINE_ON_MIGRATE" in text
    assert "COPY .env" not in Path("infra/docker/Dockerfile").read_text(encoding="utf-8")
