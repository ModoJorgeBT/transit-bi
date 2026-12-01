"""T-009: contratos CSV, inmutabilidad y adquisición sintética sin red/SQL."""

import json

import pytest

from ingestion import zones
from ingestion.contracts import validate_manifest

VALID = b'LocationID,Borough,Zone,service_zone\n1,Test,Test zone,Test service\n264,Unknown,N/A,N/A\n265,N/A,Outside of NYC,N/A\n'


def test_valid_and_special_zones():
    result = zones.validate_bytes(VALID)
    assert result["rows"] == 3
    assert [r["LocationID"] for r in result["records"]] == [1, 264, 265]
    assert result["records"][2]["Zone"] == "Outside of NYC"
    assert result["catalog_version"].endswith(result["sha256"])


@pytest.mark.parametrize("content", [
    b"", b"LocationID,Borough,Zone,service_zone\n",
    VALID.replace(b"LocationID,Borough", b"Zone,Borough"),
    VALID.replace(b"LocationID,Borough", b"Extra,LocationID,Borough"),
    VALID.replace(b"1,Test,Test zone,Test service", b"1,Test"),
    VALID.replace(b"1,Test,Test zone,Test service", b"1,Test,Z,S,Extra"),
    VALID.replace(b"1,Test", b"264,Test"),
    *[VALID.replace(b"1,Test", x + b",Test") for x in (b"", b"-1", b"0", b"1.5", b"2147483648", b"NaN")],
    VALID.replace(b"Test zone", b"   "),
    VALID.replace(b"Test zone", b""),
    VALID.replace(b"Test zone", b"\xff"),
    VALID.replace(b"Test zone", b"Z" * 201),
])
def test_invalid_csv_prevents_use(content):
    with pytest.raises((ValueError, UnicodeError)):
        zones.validate_bytes(content)


def test_bom_reordered_headers_and_preserved_text():
    result = zones.validate_bytes(b'\xef\xbb\xbfZone,LocationID,service_zone,Borough\n" A, B ",1,S,B\n')
    assert result["records"][0]["Zone"] == " A, B "


def test_hash_guard(tmp_path):
    path = tmp_path / "zones.csv"
    path.write_bytes(VALID)
    assert zones.validate_file(path)["rows"] == 3
    with pytest.raises(ValueError, match="Hash"):
        zones.validate_file(path, "0" * 64)
    assert path.read_bytes() == VALID


def test_atomic_acquisition_and_repeat_preserve_original(tmp_path, monkeypatch):
    original = tmp_path / "taxi_zone_lookup.csv"
    original.write_bytes(b"original bytes")
    monkeypatch.setattr(zones, "_download", lambda: VALID)
    first = zones.acquire(tmp_path)
    second = zones.acquire(tmp_path)
    validate_manifest(first["manifest"])
    assert first["catalog_version"] == second["catalog_version"]
    assert first["manifest"]["source_file_id"] != second["manifest"]["source_file_id"]
    assert original.read_bytes() == b"original bytes"
    assert (tmp_path / first["manifest"]["file_name"]).read_bytes() == VALID
    assert len(list(tmp_path.glob("*.csv"))) == 2
    assert not list(tmp_path.glob("*.tmp"))
    json.dumps(first)


def test_invalid_download_never_published(tmp_path, monkeypatch):
    monkeypatch.setattr(zones, "_download", lambda: VALID.replace(b"1,Test", b"264,Test"))
    with pytest.raises(ValueError):
        zones.acquire(tmp_path)
    assert not list(tmp_path.iterdir())


def test_retries_are_bounded(tmp_path, monkeypatch):
    attempts = []
    def fail():
        attempts.append(1)
        raise TimeoutError("synthetic")
    monkeypatch.setattr(zones, "_download", fail)
    with pytest.raises(TimeoutError):
        zones.acquire(tmp_path)
    assert len(attempts) == 3
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("url", ["http://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv", "https://example.com/zones.csv", zones.ZONE_URL + "?x=1", None])
def test_download_rejects_nonfixed_url_before_network(url):
    with pytest.raises(ValueError):
        zones._download(url)


def test_contract_is_versioned():
    from pathlib import Path
    saved = json.loads(Path("docs/data_dictionary/contracts/zones.schema.json").read_text(encoding="utf-8"))
    assert saved == zones.zone_contract()


def test_redirect_cannot_escape_allowlist(tmp_path, monkeypatch):
    calls = []
    class Socket:
        def settimeout(self, timeout):
            assert timeout == 60
    class Connection:
        sock = Socket()
        def __init__(self, host, timeout):
            calls.append(host)
            assert timeout == 10
        def connect(self):
            pass
        def request(self, method, path, headers):
            assert method == "GET" and path == "/misc/taxi_zone_lookup.csv"
        def getresponse(self):
            return self
        status = 302
        def getheader(self, name):
            return "https://evil.example/catalog.csv"
        def close(self):
            pass
    monkeypatch.setattr(zones.http.client, "HTTPSConnection", Connection)
    with pytest.raises(ValueError, match="autorizada"):
        zones.acquire(tmp_path)
    assert calls == ["d37ci6vzurychx.cloudfront.net"]
    assert not list(tmp_path.iterdir())


def test_conflicting_content_address_never_overwritten(tmp_path, monkeypatch):
    monkeypatch.setattr(zones, "_download", lambda: VALID)
    filename = "taxi_zone_lookup." + zones.validate_bytes(VALID)["sha256"] + ".csv"
    target = tmp_path / filename
    target.write_bytes(VALID + b"2,Test,Z,S\n")
    with pytest.raises(ValueError, match="Hash"):
        zones.acquire(tmp_path)
    assert target.read_bytes() == VALID + b"2,Test,Z,S\n"
    assert not list(tmp_path.glob("*.tmp"))
