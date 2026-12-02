"""T-081: COPY_ONLY/CHECKSUM backup and restore into a new isolated database."""

from contextlib import closing
import importlib
import json
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'infra/docker'))
connect=importlib.import_module('sql_support').connect_database


def main():
    source=json.loads((ROOT/'.cache/api-database.json').read_text())['database']
    assert source.startswith('TransitBI_api_')
    target='TransitBI_restore_'+uuid4().hex[:10]
    backup='/var/opt/mssql/backup/'+target+'.bak'
    subprocess.run(['docker','exec','transit-bi-sqlserver-1','mkdir','-p','/var/opt/mssql/backup'],check=True,capture_output=True)
    def inventory(database):
        with closing(connect(database,bootstrap=True)) as connection:
            cursor=connection.cursor()
            counts={table:cursor.execute('SELECT COUNT_BIG(*) FROM '+table).fetchone()[0] for table in ('ops.SourceFile','ops.Job','ops.IngestionRun','ops.Publication','bronze.yellow_trip_raw','silver.yellow_trip','gold.fact_trip','gold.FactTripSnapshot','gold.FactQualityRow')}
            snapshots=[str(row[0]) for row in cursor.execute('SELECT snapshot_id FROM ops.Publication ORDER BY snapshot_id')]
            return {'counts':counts,'snapshot_ids':snapshots}
    before=inventory(source)
    with closing(connect('master',bootstrap=True)) as connection:
        cursor=connection.cursor()
        assert cursor.execute('SELECT DB_ID(?)',target).fetchone()[0] is None
        cursor.execute(f'BACKUP DATABASE [{source}] TO DISK=? WITH COPY_ONLY,CHECKSUM',backup)
        while cursor.nextset():
            pass
        files=cursor.execute('RESTORE FILELISTONLY FROM DISK=?',backup).fetchall()
        moves=[]
        parameters=[backup]
        for index,row in enumerate(files):
            moves.append('MOVE ? TO ?')
            parameters.extend([row[0],'/var/opt/mssql/data/'+target+'_'+str(index)+('.ldf' if row[2]=='L' else '.mdf')])
        cursor.execute(f'RESTORE DATABASE [{target}] FROM DISK=? WITH '+','.join(moves)+',CHECKSUM,RECOVERY',*parameters)
        while cursor.nextset():
            pass
    after=inventory(target)
    assert before==after
    with closing(connect(target,bootstrap=True)) as connection:
        cursor=connection.cursor().execute('DBCC CHECKDB WITH NO_INFOMSGS')
        if cursor.description:
            assert not cursor.fetchall()
    report={'result':'passed','command':'python tests/integration/test_restore.py','source_database':source,'restored_database':target,'copy_only':True,'checksum':True,'replace_used':False,'checkdb':'passed','before':before,'after':after,'original_month_modified':False,'backup_location':'SQL named volume /var/opt/mssql/backup; not Git'}
    out=ROOT/'docs/evidence/final'
    out.mkdir(exist_ok=True)
    (out/'restore.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'restore':'passed','database':target,'inventory_equal':True}))


if __name__=='__main__':
    main()
