"""T-023/T-024/T-031/T-035..039: contracts, precision and all quality boundaries."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json

import pytest
from pydantic import ValidationError

from api.settings import Settings
from data_quality.pipeline import evaluate
from ingestion.downloader import stream_to, download
from monitoring.observability import event, Stage
from transformation.canonical import canonicalize, decimal_value, integer_value
from transformation.service import read_catalogs
from tests.fixtures.builders import yellow_trip


CATALOGS = read_catalogs("infra/docker/config/catalogs")
ZONES = {1:{"Borough":"Test","Zone":"Test","service_zone":"Test"},264:{"Borough":"Unknown","Zone":"N/A","service_zone":"N/A"}}


@pytest.mark.parametrize("value", [None,float('nan'),float('inf'),float('-inf'),1e40])
def test_nonrepresentable_decimals(value):
    assert decimal_value(value) is None


def test_sql_decimal_half_and_code_bounds():
    assert decimal_value(1.23445) == Decimal('1.2345')
    assert decimal_value(-1.23445) == Decimal('-1.2345')
    assert integer_value(2.0,32) == 2
    for value in (2.5,float('nan'),float('inf'),2**31,True):
        assert integer_value(value,32) is None


def test_local_seconds_count_boundaries():
    row = yellow_trip(tpep_pickup_datetime=datetime(2024,1,1,0,0,0,900000),tpep_dropoff_datetime=datetime(2024,1,1,0,0,1,100000))
    assert canonicalize(row)['duration_seconds'] == 1
    row['tpep_pickup_datetime'] = datetime(2024,1,1,tzinfo=timezone.utc)
    assert canonicalize(row)['pickup_at'] is None


def test_arrow_nanoseconds_without_pandas_keep_exact_hash_and_round_storage():
    import pyarrow as pa
    from ingestion.bronze_loader import rows_from_batch
    from data_quality.duplicates import record_hash
    ticks=1704067200123456500
    batch=pa.record_batch([pa.array([ticks,ticks+1],type=pa.timestamp('ns'))],names=['tpep_pickup_datetime'])
    rows=rows_from_batch(batch)
    assert record_hash(rows[0])!=record_hash(rows[1])
    assert canonicalize(rows[0])['pickup_at']==datetime(2024,1,1,0,0,0,123457)
    assert canonicalize(rows[1])['pickup_at']==datetime(2024,1,1,0,0,0,123457)


@pytest.mark.parametrize("changes,expected", [
    ({'tpep_pickup_datetime':None},'DQ-001'),
    ({'tpep_dropoff_datetime':datetime(2024,1,15,8)},'DQ-002'),
    ({'tpep_pickup_datetime':datetime(2023,12,31)},'DQ-003'),
    ({'tpep_dropoff_datetime':datetime(2024,1,16,8,0,1)},'DQ-004'),
    ({'trip_distance':None},'DQ-005'),({'trip_distance':-0.000001},'DQ-005'),
    ({'trip_distance':0},'DQ-006'),({'trip_distance':201},'DQ-006'),
    ({'total_amount':float('nan')},'DQ-007'),({'fare_amount':-0.000001},'DQ-008'),
    ({'PULocationID':99999},'DQ-009'),({'VendorID':6},'DQ-010'),
    ({'VendorID':2.5},'DQ-010'),({'passenger_count':7},'DQ-011'),
    ({'total_amount':Decimal('1000')},'DQ-013'),
])
def test_quality_causes(changes,expected):
    row,issues = evaluate(yellow_trip(**changes),ZONES,CATALOGS)
    assert expected in {i['rule_id'] for i in issues}
    assert len(issues) == len({i['rule_id'] for i in issues})
    assert row['has_quality_issue']


def test_boundary_cross_month_unknown_zone_and_multiple_causes():
    source = yellow_trip(PULocationID=264,DOLocationID=1,tpep_pickup_datetime=datetime(2024,1,31,23),tpep_dropoff_datetime=datetime(2024,2,1),trip_distance=0,passenger_count=6)
    row,issues = evaluate(source,ZONES,CATALOGS,duplicate=True)
    assert row['is_eligible'] and row['pickup_zone_key'] == 264
    assert 'DQ-012' in {x['rule_id'] for x in issues}
    source['tpep_dropoff_datetime'] = source['tpep_pickup_datetime']+timedelta(seconds=86400)
    assert evaluate(source,ZONES,CATALOGS)[0]['is_eligible']
    source['tpep_dropoff_datetime'] += timedelta(seconds=1)
    assert not evaluate(source,ZONES,CATALOGS)[0]['is_eligible']


def test_missing_optional_not_imputed():
    source = yellow_trip()
    del source['Airport_fee']
    row,issues = evaluate(source,ZONES,CATALOGS)
    assert row['airport_fee'] is None
    assert not row['amount_check_available']
    assert not any(x['rule_id']=='DQ-013' for x in issues)


@pytest.mark.parametrize("arguments", [{'password':''},{'password':'synthetic','server':'evil.example,1433'},{'password':'synthetic','user':'sa'},{'password':'synthetic','batch_rows':50001},{'password':'synthetic','download_max_bytes':0}])
def test_invalid_settings(arguments):
    with pytest.raises(ValidationError):
        Settings(**arguments)


def test_secret_redaction_and_stage_memory(capsys):
    line = event(event='ok',job_id='Bearer synthetic-sensitive',password='synthetic-sensitive',connection_string='PWD=synthetic-sensitive')
    assert 'synthetic-sensitive' not in line
    with Stage('unit',run_id='synthetic') as stage:
        stage.payload = bytearray(4096)
        stage.rows = 1
    parsed = json.loads(capsys.readouterr().out)
    assert parsed['rows']==1 and parsed['peak_memory_bytes']>0


def test_memory_sampling_concurrent_stages():
    from concurrent.futures import ThreadPoolExecutor
    from monitoring.observability import resident_bytes
    with ThreadPoolExecutor(max_workers=4) as pool:
        assert all(value>0 for value in pool.map(lambda _:resident_bytes(),range(100)))


@pytest.mark.parametrize("url", ['http://d37ci6vzurychx.cloudfront.net/x','https://evil.example/x','https://d37ci6vzurychx.cloudfront.net:444/x','https://user@d37ci6vzurychx.cloudfront.net/x'])
def test_download_security_before_network(url):
    import io
    with pytest.raises(ValueError):
        stream_to(io.BytesIO(),url)


def test_download_failure_does_not_publish(tmp_path,monkeypatch):
    import ingestion.downloader as module
    attempts=[]
    def fail(stream,**kwargs):
        attempts.append(1)
        stream.write(b'partial')
        raise OSError('synthetic interruption')
    monkeypatch.setattr(module,'stream_to',fail)
    with pytest.raises(OSError):
        download(tmp_path)
    assert not list(tmp_path.iterdir())
    assert len(attempts)==3


def test_download_success_validates_and_keeps_original(tmp_path,monkeypatch):
    import hashlib
    import pyarrow as pa
    import pyarrow.parquet as pq
    import ingestion.downloader as module
    source=tmp_path/'source.parquet'
    pq.write_table(pa.Table.from_pylist([yellow_trip()]),source)
    content=source.read_bytes()
    def response(stream,**kwargs):
        stream.write(content)
        return len(content)
    monkeypatch.setattr(module,'stream_to',response)
    first=module.download(tmp_path)
    second=module.download(tmp_path)
    assert first['path']==second['path']
    assert first['sha256']==hashlib.sha256(content).hexdigest()
    assert source.read_bytes()==content
    assert not list(tmp_path.glob('*.tmp'))


def test_redirect_and_stream_limit_are_checked(tmp_path,monkeypatch):
    import ingestion.downloader as module
    mode=['redirect']
    class Socket:
        def settimeout(self,value):
            assert value==60
    class Connection:
        sock=Socket()
        def __init__(self,host,timeout):
            assert host==module.HOST and timeout==10
        def connect(self):
            pass
        def request(self,*args):
            pass
        def getresponse(self):
            self.status=302 if mode[0]=='redirect' else 200
            return self
        def getheader(self,name):
            return 'https://evil.example/redirect'
        def read(self,size):
            return b'123456'
        def close(self):
            pass
    monkeypatch.setattr(module.http.client,'HTTPSConnection',Connection)
    with pytest.raises(ValueError,match='allowlist'):
        module.download(tmp_path)
    mode[0]='large'
    with pytest.raises(ValueError,match='size_exceeded'):
        module.download(tmp_path,limit=5)
    assert not list(tmp_path.iterdir())
