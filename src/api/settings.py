"""T-023: explicitly loaded, typed local development settings."""

import os
import re
from pathlib import Path

from dotenv import dotenv_values
from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator
import pyodbc


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid",hide_input_in_errors=True)
    server: str = "127.0.0.1,14330"
    database: str = "TransitBI"
    user: str = "transit_worker"
    password: SecretStr = Field(min_length=1)
    catalog_dir: Path = Path("infra/docker/config/catalogs")
    code_commit: str = "uncommitted"
    reader_token: SecretStr = SecretStr('')
    operator_token: SecretStr = SecretStr('')
    anomaly_config: Path = Path('infra/docker/config/anomaly-v1.json')
    raw_dir: Path = Path("data/raw")
    processed_dir: Path = Path("data/processed")
    download_max_bytes: int = Field(default=1073741824, gt=0)
    api_max_body_bytes: int = Field(default=65536, gt=0)
    batch_rows: int = Field(default=10000, ge=1, le=50000)
    chat_enabled: bool = False  # T-087 / CHAT-004: independent from alert explanations.

    @field_validator("server")
    @classmethod
    def local_server(cls, value):
        if not re.fullmatch(r"(?:127\.0\.0\.1|localhost|sqlserver),[0-9]{1,5}",value) or not 1<=int(value.split(',')[1])<=65535:
            raise ValueError("Only local development SQL endpoints allowed")
        return value

    @field_validator("user","database")
    @classmethod
    def safe_name(cls, value):
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,100}",value) or value.lower() == 'sa':
            raise ValueError("Invalid application SQL identity")
        return value

    def connect(self, *, autocommit=False):
        if self.user.lower() == "sa":
            raise ValueError("Application cannot use sa")
        def quote(value):
            return "{"+str(value).replace("}","}}")+"}"
        values = {"DRIVER":"ODBC Driver 18 for SQL Server", "SERVER":self.server, "DATABASE":self.database, "UID":self.user, "PWD":self.password.get_secret_value()}
        return pyodbc.connect(";".join(k+"="+quote(v) for k,v in values.items())+";Encrypt=yes;TrustServerCertificate=yes;MARS_Connection=yes", autocommit=autocommit, timeout=15)


def load_settings(env_file=None, *, identity="WORKER", database=None):
    values = (dotenv_values(env_file) if env_file else {}) | dict(os.environ)
    return Settings(server=values.get("SQL_SERVER","127.0.0.1,14330"), database=database or values.get("SQL_DATABASE","TransitBI"),
                    user=values.get("SQL_USER") if not env_file else values.get(f"SQLSERVER_{identity}_USER",f"transit_{identity.lower()}"),
                    password=values.get("SQL_PASSWORD","") if not env_file else values.get(f"SQLSERVER_{identity}_PASSWORD",""),
                    code_commit=values.get('TRANSIT_CODE_COMMIT','uncommitted'),
                    reader_token=values.get('API_READER_TOKEN',''),operator_token=values.get('API_OPERATOR_TOKEN',''),
                    chat_enabled=values.get('AI_CHAT_ENABLED','false'),
                    raw_dir=values.get("DATA_RAW_DIR","data/raw"), processed_dir=values.get("DATA_PROCESSED_DIR","data/processed"),
                    batch_rows=values.get("INGESTION_BATCH_ROWS",10000), download_max_bytes=values.get("DOWNLOAD_MAX_BYTES",1073741824), api_max_body_bytes=values.get("API_MAX_BODY_BYTES",65536))
