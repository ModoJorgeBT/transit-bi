"""T-006: no permitir datos/secretos prohibidos en candidatos a CI."""

from types import SimpleNamespace

import pytest

from infra.ci.check_repository import candidate_files, forbidden_path


@pytest.mark.parametrize("path", [
    ".env", ".env.production", "nested/.env", "data/raw/trip.csv", "data/raw/trip.parquet",
    "data/processed/summary.csv", "tests/sample.PARQUET", ".venv/Lib/example.py", ".cache/report.json",
    "powerbi/report.pbix", "powerbi/report/.pbi/cache", "volumes/transit.mdf", "private.key",
    "weights/model.gguf", "infra/terraform/state.tfstate",
])
def test_blocks_forbidden_candidates(path):
    assert forbidden_path(path)


@pytest.mark.parametrize("path", [
    ".env.example", "data/raw/README.md", "data/raw/.gitkeep", "data/processed/README.md",
    "tests/fixtures/builders.py", "requirements-dev.lock", ".github/workflows/ci.yml",
])
def test_allows_sources_documentation_and_templates(path):
    assert not forbidden_path(path)


def test_candidate_policy_checks_tracked_and_untracked_before_copy(monkeypatch, tmp_path):
    monkeypatch.setattr("infra.ci.check_repository.subprocess.run", lambda *a, **k: SimpleNamespace(stdout=b".env\0"))
    with pytest.raises(ValueError, match="prohibidos"):
        candidate_files(tmp_path, include_untracked=True)


def test_candidate_policy_rejects_escape_from_workspace(monkeypatch, tmp_path):
    monkeypatch.setattr("infra.ci.check_repository.subprocess.run", lambda *a, **k: SimpleNamespace(stdout=b"../outside.txt\0"))
    with pytest.raises(ValueError, match="no segura"):
        candidate_files(tmp_path)


def test_candidate_policy_returns_existing_safe_files(monkeypatch, tmp_path):
    (tmp_path / "source.py").write_text("value = 1\n", encoding="utf-8")
    monkeypatch.setattr("infra.ci.check_repository.subprocess.run", lambda *a, **k: SimpleNamespace(stdout=b"source.py\0source.py\0"))
    assert candidate_files(tmp_path) == ["source.py"]
