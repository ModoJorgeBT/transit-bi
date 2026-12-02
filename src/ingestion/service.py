"""Worker ingestion dispatch uses the same source/quality/publication modules."""

from pathlib import Path
import uuid

from ingestion.bronze_loader import load, load_zones
from ingestion.contracts import MANIFEST_VERSION, VERSION
from ingestion.downloader import download
from ingestion.local_source import resolve_local
from ingestion.registry import inspect_source, register
from transformation.service import read_catalogs, transform
from ingestion.zones import validate_file
from monitoring.observability import Stage
from ingestion.periods import validate_period,quality_version


def execute(settings, parameters, *, job_context=None):
    period=validate_period(parameters.get('period','2024-01'))
    official = parameters.get("source_mode","local") == "official"
    identifiers={'job_id':job_context[0]} if job_context else {}
    with Stage('acquisition',**identifiers) as stage:
        acquired = download(settings.raw_dir,period=period,limit=settings.download_max_bytes) if official else None
        path = acquired["path"] if acquired else resolve_local(settings.raw_dir,parameters["local_filename"])
        manifest = inspect_source(path,period=period,official=official,acquired_at=acquired["acquired_at_utc"] if acquired else None)
        stage.rows = manifest['expected_rows']
    from contextlib import closing
    with closing(settings.connect()) as connection:
        connection.cursor().execute("DECLARE @r INT; EXEC @r=sys.sp_getapplock @Resource='TransitBI_data_job',@LockMode='Exclusive',@LockOwner='Session',@LockTimeout=15000; IF @r<0 THROW 50201,'data_job_lock',1;")
        connection.commit()
        zone_path = Path(settings.raw_dir)/"taxi_zone_lookup.csv"
        if zone_path.exists():
            zone = validate_file(zone_path)
            zone_manifest = {"manifest_version":MANIFEST_VERSION,"data_contract_version":VERSION,"spec_version":"5.0.0","source_file_id":str(uuid.uuid4()),"source_type":"taxi_zones","service":"yellow","period":"2024-01","file_name":zone_path.name,"source_mode":"local","provenance":"local_unverified","source_url":None,"bytes":zone["bytes"],"sha256":zone["sha256"],"acquired_at_utc":manifest["acquired_at_utc"],"expected_rows":zone["rows"],"physical_schema":[{"name":n,"arrow_type":"int32" if n=='LocationID' else 'string',"nullable":False} for n in ('LocationID','Borough','Zone','service_zone')]}
            if period!='2024-01':
                zone_manifest.update(period=period,manifest_version='source-manifest-v2',spec_version='5.2.0')
            zone_manifest["source_file_id"] = register(connection,zone_manifest)["source_file_id"]
            catalog_version = load_zones(connection,zone_manifest,zone["records"])
        else:
            raise ValueError("zone_catalog_missing")
        registration = register(connection,manifest,manifest_dir=settings.processed_dir/"manifests")
        source_id = registration["source_file_id"]
        with Stage('bronze',source_file_id=source_id,**identifiers) as stage:
            bronze = load(connection,path,source_id,batch_rows=settings.batch_rows)
            stage.rows = bronze['rows']
        zones = {r[0]:{"LocationID":r[0],"Borough":r[1],"Zone":r[2],"service_zone":r[3]} for r in connection.cursor().execute("SELECT LocationID,Borough,Zone,service_zone FROM bronze.taxi_zone_raw")}
        catalog_dir = settings.catalog_dir
        # Docker copies this explicit non-secret configuration with the application.
        with Stage('silver_gold',source_file_id=source_id,**identifiers) as stage:
            result = transform(connection,path,source_id,bronze["file_id"],zones,read_catalogs(catalog_dir),catalog_version=catalog_version,quality_version=quality_version(period),batch_rows=settings.batch_rows,job_context=job_context,commit=settings.code_commit)
            stage.rows = result.get('received',manifest['expected_rows'])
            stage.identifiers['run_id']=result['run_id']
            return result
