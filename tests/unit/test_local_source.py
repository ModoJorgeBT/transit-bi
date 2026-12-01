"""T-030: local path confinement, without network or real source writes."""

import pytest

from ingestion.local_source import resolve_local


def test_local_file_preserved(tmp_path):
    source = tmp_path / "synthetic.parquet"
    source.write_bytes(b"synthetic")
    assert resolve_local(tmp_path, source.name) == source
    assert source.read_bytes() == b"synthetic"


@pytest.mark.parametrize("name", ["../x.parquet", "/x.parquet", "C:\\x.parquet", "a/b.parquet", "a\\b.parquet", "x.csv", "x.parquet:stream", "", None])
def test_reject_unsafe_names(tmp_path, name):
    with pytest.raises(ValueError):
        resolve_local(tmp_path, name)


def test_missing_source(tmp_path):
    with pytest.raises(FileNotFoundError):
        resolve_local(tmp_path, "missing.parquet")


def test_link_outside_input(tmp_path, monkeypatch):
    root = tmp_path / "input"
    root.mkdir()
    outside = tmp_path / "outside.parquet"
    outside.write_bytes(b"synthetic")
    try:
        (root / "link.parquet").symlink_to(outside)
    except OSError:
        # Exercise the resolved-path guard even on Windows without symlink rights.
        from pathlib import Path
        original = Path.resolve
        def resolved(path, *args, **kwargs):
            if path == root / "link.parquet":
                return outside
            return original(path, *args, **kwargs)
        monkeypatch.setattr(Path, "resolve", resolved)
    with pytest.raises(ValueError):
        resolve_local(root, "link.parquet")
