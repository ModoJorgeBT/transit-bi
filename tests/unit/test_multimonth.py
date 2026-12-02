"""T-086: arbitrary months, leap/century/year boundaries and schema isolation."""

from datetime import datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from api.schemas import Ingestion
from data_quality.pipeline import evaluate
from ingestion.contracts import validate_manifest
from ingestion.periods import bounds,trip_url,validate_period
from ingestion.registry import inspect_source
from tests.fixtures.builders import yellow_trip
from transformation.service import read_catalogs


@pytest.mark.parametrize('period', ['2024-00','2024-13','2024-2','2024-02-01','../2024-01','0000-01','9999-12',None,202402])
def test_invalid_period(period):
    with pytest.raises(ValueError):
        validate_period(period)


@pytest.mark.parametrize('period,days,end', [('2024-02',29,'2024-03-01'),('2023-02',28,'2023-03-01'),('2100-02',28,'2100-03-01'),('2000-02',29,'2000-03-01'),('2032-04',30,'2032-05-01'),('2032-12',31,'2033-01-01')])
def test_calendar_bounds_and_api_contract(period,days,end):
    first,last=bounds(period)
    assert (last-first).days==days and last.date().isoformat()==end
    assert Ingestion(service='yellow',period=period,source_mode='official').period==period
    assert trip_url(period).endswith('yellow_tripdata_'+period+'.parquet')


@pytest.mark.parametrize('period,pickup,dropoff',[('2024-02',datetime(2024,2,29,23,55),datetime(2024,3,1,0,5)),('2032-12',datetime(2032,12,31,23,55),datetime(2033,1,1,0,5)),('2023-02',datetime(2023,2,28,8),datetime(2023,2,28,8,10))])
def test_silver_uses_registered_month(period,pickup,dropoff):
    catalogs=read_catalogs('infra/docker/config/catalogs')
    source=yellow_trip(tpep_pickup_datetime=pickup,tpep_dropoff_datetime=dropoff,PULocationID=1,DOLocationID=1)
    row,issues=evaluate(source,{1:{}},catalogs,period=period)
    assert row['is_eligible'] and not any(i['rule_id']=='DQ-003' for i in issues)
    assert not evaluate(source,{1:{}},catalogs,period='2024-01')[0]['is_eligible']
    first,last=bounds(period)
    outside=source|{'tpep_pickup_datetime':last,'tpep_dropoff_datetime':last.replace(hour=1)}
    assert any(i['rule_id']=='DQ-003' for i in evaluate(outside,{1:{}},catalogs,period=period)[1])


def test_generic_manifest_original_preserved_and_url_matches_month(tmp_path):
    path=tmp_path/'yellow_tripdata_2032-04.parquet'
    pq.write_table(pa.Table.from_pylist([yellow_trip()]),path)
    original=path.read_bytes()
    manifest=inspect_source(path,period='2032-04',official=True)
    assert manifest['period']=='2032-04' and manifest['manifest_version']=='source-manifest-v2'
    assert manifest['source_url']==trip_url('2032-04') and path.read_bytes()==original
    with pytest.raises(ValueError):
        validate_manifest(manifest|{'source_url':trip_url('2032-05')})
    with pytest.raises(ValueError,match='filename_period'):
        inspect_source(path,period='2032-05')


def test_previous_schema_artifacts_not_overwritten():
    assert '"const": "2024-01"' in Path('docs/data_dictionary/contracts/source-manifest.schema.json').read_text()
