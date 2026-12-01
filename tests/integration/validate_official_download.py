"""T-031: explicit, real official acquisition; no network at import."""

import hashlib
import importlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
download=importlib.import_module('ingestion.downloader').download


def main():
    result=download(ROOT/'data/raw')
    with (ROOT/'data/raw/yellow_tripdata_2024-01.parquet').open('rb') as stream:
        local=hashlib.file_digest(stream,'sha256').hexdigest()
    result.update({'original_local_sha256':local,'matches_original':result['sha256']==local,'path':result['path'].relative_to(ROOT).as_posix(),'result':'passed','command':'python tests/integration/validate_official_download.py'})
    assert result['matches_original']
    (ROOT/'docs/evidence/pipeline/official-download.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'official_acquisition':'passed','bytes':result['bytes'],'matches_original':True}))


if __name__=='__main__':
    main()
