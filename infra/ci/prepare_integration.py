"""T-080: ephemeral CI-only SQL bootstrap; refuses an existing local .env."""

from pathlib import Path
import secrets
import subprocess
import sys
import time

from dotenv import dotenv_values

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'infra/docker'))


def main():
    path=ROOT/'.env'
    if path.exists():
        raise ValueError('CI setup refuses to overwrite .env')
    values=dotenv_values(ROOT/'.env.example')
    values.update({'ACCEPT_EULA':'Y','SQL_USER':'transit_worker','SQL_DATABASE':'TransitBI','SQLSERVER_PORT':'14330','SQL_SERVER':'127.0.0.1,14330','SQL_DRIVER':'ODBC Driver 18 for SQL Server','SQL_TRUST_CERT':'yes'})
    for key in values:
        if 'PASSWORD' in key or key.endswith('_TOKEN'):
            values[key]='CI!'+secrets.token_urlsafe(32)+'aA1'
    values['SQL_PASSWORD']=values['SQLSERVER_WORKER_PASSWORD']
    path.write_text('\n'.join(key+'='+str(value or '') for key,value in values.items())+'\n',encoding='utf-8')
    subprocess.run(['docker','compose','up','-d','sqlserver'],cwd=ROOT,check=True,capture_output=True)
    from sql_support import connect_database
    for _ in range(90):
        try:
            with connect_database('master',bootstrap=True) as connection:
                connection.cursor().execute('SELECT 1').fetchone()
            break
        except Exception:
            time.sleep(2)
    else:
        raise RuntimeError('CI SQL Server did not start')
    print('Ephemeral SQL Server ready; generated credentials remain only in ignored .env')


if __name__=='__main__':
    main()
