"""T-086 / DAT-001/API-002: canonical month and server-built official URL."""

from datetime import date,datetime
from functools import lru_cache
import re

PATTERN=r'^[0-9]{4}-(0[1-9]|1[0-2])$'


def validate_period(value):
    if not isinstance(value,str) or not re.fullmatch(PATTERN,value):
        raise ValueError('invalid_period')
    year,month=map(int,value.split('-'))
    if not 1<=year<=9998:
        raise ValueError('invalid_period')
    date(year,month,1)
    return value


@lru_cache(maxsize=1200)
def bounds(value):
    validate_period(value)
    year,month=map(int,value.split('-'))
    return datetime(year,month,1),datetime(year+int(month==12),1 if month==12 else month+1,1)


def trip_url(period):
    return 'https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_'+validate_period(period)+'.parquet'


def quality_version(period):
    return 'quality-v1' if validate_period(period)=='2024-01' else 'quality-month-v2'
