"""T-026: generate missing independent local tokens; never print token values."""

from pathlib import Path
import re
import secrets

from dotenv import dotenv_values

ROOT=Path(__file__).resolve().parents[2]


def main():
    path=ROOT/'.env'
    values=dotenv_values(path)
    text=path.read_text(encoding='utf-8')
    for key in ('API_READER_TOKEN','API_OPERATOR_TOKEN'):
        if not values.get(key):
            replacement=key+'='+secrets.token_urlsafe(36)
            if re.search('^'+key+'=.*$',text,flags=re.M):
                text=re.sub('^'+key+'=.*$',replacement,text,flags=re.M)
            else:
                text+='\n'+replacement+'\n'
    path.write_text(text,encoding='utf-8')
    values=dotenv_values(path)
    if values['API_READER_TOKEN']==values['API_OPERATOR_TOKEN']:
        raise ValueError('Reader and operator tokens must differ')
    print('Independent API tokens configured only in .env; values not displayed')


if __name__=='__main__':
    main()
