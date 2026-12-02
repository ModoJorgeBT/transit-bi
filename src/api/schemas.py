"""T-027: strict bodies; JSON UUID strings are parsed explicitly, never coerced integers."""

from typing import Annotated,Literal
from uuid import UUID
import re

from pydantic import AfterValidator,BaseModel,ConfigDict,Field,field_validator,model_validator
from ingestion.periods import PATTERN,validate_period

Period=Annotated[str,Field(pattern=PATTERN),AfterValidator(validate_period)]


class StrictBody(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)


class Ingestion(StrictBody):
    model_config=ConfigDict(extra='forbid',strict=True,json_schema_extra={'examples':[{'service':'yellow','period':'2024-01','source_mode':'local','local_filename':'yellow_tripdata_2024-01.parquet'}]})
    service: Literal['yellow']
    period: Period
    source_mode: Literal['local','official']
    local_filename: str|None=None

    @model_validator(mode='after')
    def valid_source(self):
        if self.source_mode=='local' and (self.local_filename is None or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*\.parquet',self.local_filename)):
            raise ValueError('Invalid local basename')
        if self.source_mode=='official' and self.local_filename is not None:
            raise ValueError('Official mode does not accept a filename')
        return self


class Analysis(StrictBody):
    model_config=ConfigDict(extra='forbid',strict=True,json_schema_extra={'examples':[{'snapshot_id':'11111111-1111-4111-8111-111111111111','ruleset_version':'anomaly-v1'}]})
    snapshot_id: UUID
    ruleset_version: Literal['anomaly-v1']

    @field_validator('snapshot_id',mode='before')
    @classmethod
    def uuid_from_json(cls,value):
        if isinstance(value,str):
            return UUID(value)
        if isinstance(value,UUID):
            return value
        raise ValueError('Invalid UUID')


class ErrorDetail(StrictBody):
    code:str
    message:str
    details:list[dict]


class PeriodPage(StrictBody):
    items:list[dict]
    next_cursor:str|None


class ExplanationRequest(StrictBody):
    prompt_version:Literal['v1']
    model_config_id:Literal['azure-foundry-gpt-4-1-mini-v1']


class ErrorResponse(StrictBody):
    error:ErrorDetail
    request_id:str


class Enqueued(StrictBody):
    job_id:str
    run_id:str|None
    analysis_id:str|None
    status:Literal['queued','running','retry_wait','succeeded','failed']
    reused:bool


class JobResult(StrictBody):
    job_id:str
    job_type:str
    state:str
    phase:str
    attempts:int
    created_at_utc:str
    started_at_utc:str|None
    finished_at_utc:str|None
    error_code:str|None
    run_id:str|None
    analysis_id:str|None


class RunResult(StrictBody):
    run_id:str
    source_file_id:str
    job_id:str|None
    state:str
    transformation_version:str
    quality_version:str
    code_commit:str
    received_rows:int
    silver_rows:int
    accepted_rows:int
    rejected_rows:int
    observed_rows:int
    gold_trip_rows:int
    started_at_utc:str
    finished_at_utc:str|None
    file_name:str
    sha256:str
    service:str
    period:str
    provenance:str
    bytes:int
    contract_version:str
    snapshot_id:str|None
    is_active:bool|None
    published_at_utc:str|None


class QualityRule(StrictBody):
    rule_id:str
    severity:str
    affected_rows:int


class QualityResult(StrictBody):
    run_id:str
    received_rows:int
    accepted_rows:int
    rejected_rows:int
    observed_rows:int
    rejection_rate:float|None
    reconciled:bool
    rules:list[QualityRule]


class AnalysisState(StrictBody):
    analysis_id:str
    state:str
    rules_version:str


class PublicationResult(StrictBody):
    snapshot_id:str
    run_id:str
    published_at_utc:str
    catalog_version:str
    transformation_version:str
    quality_version:str
    analysis:AnalysisState|None


class MetricValues(StrictBody):
    registered_rows:int
    accepted_trips:int
    rejected_rows:int
    observed_rows:int
    quality_issue_rate:float|None
    amount_eligible_trips:int
    total_amount_usd:float|None
    average_amount_usd:float|None
    average_distance_miles:float|None
    average_duration_minutes:float|None
    amount_per_mile_usd:float|None
    card_tips_usd:float|None
    card_tip_rate:float|None


class MetricsResult(StrictBody):
    snapshot_id:str
    filters:dict[str,str|int|None]
    units:dict[str,str]
    metrics:MetricValues
    denominators:dict[str,int|float|None]


class AnalysisResult(StrictBody):
    analysis_id:str
    snapshot_id:str
    job_id:str|None
    state:str
    rules_version:str
    config_hash:str
    configuration:dict
    started_at_utc:str
    finished_at_utc:str|None
    unknown_zone_trips:int|None
    summary:dict
    analysis_mode:Literal['retrospective']


class AlertSummary(StrictBody):
    alert_id:str
    analysis_id:str
    rule_id:str
    bucket_start_local:str
    pickup_zone_key:int
    severity:Literal['medium','high']
    created_at_utc:str
    explanation_state:str


class AlertPage(StrictBody):
    items:list[AlertSummary]
    next_cursor:str|None


class AlertDetail(AlertSummary):
    snapshot_id:str
    ruleset_version:str
    bucket_end_local:str
    location_id:int
    metric:str
    unit:str
    observed_value:float
    baseline_median:float
    baseline_mad:float
    robust_score:float|None
    absolute_deviation:float
    relative_deviation:float|None
    observed_support:int
    reference_support:int
    reference_bucket_count:int
    thresholds:dict
    direction:Literal['increase','decrease']
    attention_level:Literal['N1']
    analysis_mode:Literal['retrospective']
    reference_bucket_dates:list[str]
    reference_values:list[float]
    eligible_population:dict
    evidence:dict
    decision_reason:str
    explanation:dict|None
