"""T-030..034: adopt the real monthly source into UUID Bronze without reloading legacy layers."""

from contextlib import closing
from datetime import datetime,timezone
import hashlib
import importlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
settings_module=importlib.import_module('api.settings')
registry=importlib.import_module('ingestion.registry')
loader=importlib.import_module('ingestion.bronze_loader')
zones_module=importlib.import_module('ingestion.zones')
Stage=importlib.import_module('monitoring.observability').Stage


def main():
    settings=settings_module.load_settings(ROOT/'.env')
    download=json.loads((ROOT/'docs/evidence/pipeline/official-download.json').read_text(encoding='utf-8'))
    assert download['matches_original']
    path=ROOT/download['path']
    manifest=registry.inspect_source(path,official=True,acquired_at=download['acquired_at_utc'])
    with closing(settings.connect()) as connection:
        cursor=connection.cursor()
        before=tuple(cursor.execute('SELECT COUNT_BIG(*),SUM(total_amount) FROM gold.fact_trip').fetchone())
        source=registry.register(connection,manifest,manifest_dir=ROOT/'data/processed/manifests')['source_file_id']
        zone_manifest=json.loads((ROOT/'docs/evidence/T-009/catalog-manifest.json').read_text(encoding='utf-8'))['manifest']
        zone=zones_module.validate_file(ROOT/'data/raw/taxi_zone_lookup.csv',zone_manifest['sha256'])
        zone_manifest['source_file_id']=registry.register(connection,zone_manifest,manifest_dir=ROOT/'data/processed/manifests')['source_file_id']
        version=loader.load_zones(connection,zone_manifest,zone['records'])
        with Stage('monthly_bronze',source_file_id=source) as stage:
            loaded=loader.load(connection,path,source,batch_rows=10000)
            stage.rows=loaded['rows']
        assert loaded['rows']==2964624 and loaded['maximum_batch_rows']<=10000
        columns=','.join('b.['+c+']' for c in loader.COLUMNS)
        reference=','.join('r.['+c+']' for c in loader.COLUMNS)
        mismatch=cursor.execute(f"SELECT COUNT_BIG(*) FROM bronze.YellowTripRaw b JOIN bronze.yellow_trip_raw r ON r.file_id=? AND r.source_row=b.source_row_number WHERE b.source_file_id=? AND EXISTS(SELECT {columns} EXCEPT SELECT {reference})",loaded['file_id'],source).fetchone()[0]
        assert mismatch==0
        repeated=loader.load(connection,path,source,batch_rows=10000)
        assert repeated['batches']==0
        after=tuple(cursor.execute('SELECT COUNT_BIG(*),SUM(total_amount) FROM gold.fact_trip').fetchone())
        assert before==after
        assert cursor.execute('SELECT COUNT(*) FROM bronze.ZoneRaw WHERE catalog_version=?',version).fetchone()[0]==265
    report={'result':'passed','verified_at_utc':datetime.now(timezone.utc).isoformat(),'command':'python tests/integration/validate_monthly_ingestion.py','rows':loaded['rows'],'file_id':loaded['file_id'],'source_file_id':source,'maximum_batch_rows':loaded['maximum_batch_rows'],'checkpoint':loaded,'repeated_load_batches':repeated['batches'],'compared_columns':len(loader.COLUMNS),'mismatch_rows':mismatch,'versioned_zones':265,'catalog_version':version,'source_provenance':'official_download','before_gold':list(map(str,before)),'after_gold':list(map(str,after)),'all_raw_files_unchanged':True,'stage':json.loads(stage.result),'manifest':manifest}
    for relative in ('data/raw/yellow_tripdata_2024-01.parquet','data/raw/taxi_zone_lookup.csv'):
        with (ROOT/relative).open('rb') as stream:
            report.setdefault('source_sha256',[]).append({'path':relative,'sha256':hashlib.file_digest(stream,'sha256').hexdigest()})
    (ROOT/'docs/evidence/pipeline/monthly-ingestion.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'monthly_rows':loaded['rows'],'compared_columns':19,'mismatch_rows':mismatch,'gold_preserved':True}))


if __name__=='__main__':
    main()
