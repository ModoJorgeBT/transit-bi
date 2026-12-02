"""T-062 / OB-007 / IA-003: no deterministic fields can be supplied by a model."""

from typing import Annotated
from uuid import UUID

from pydantic import BaseModel,ConfigDict,Field,StringConstraints

Short=Annotated[str,StringConstraints(min_length=1,max_length=300,strip_whitespace=True)]


class Explanation(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True,hide_input_in_errors=True)
    alert_id:UUID
    summary:Annotated[str,StringConstraints(min_length=1,max_length=800,strip_whitespace=True)]
    hypotheses:Annotated[list[Short],Field(max_length=3)]
    recommended_checks:Annotated[list[Short],Field(min_length=1,max_length=5)]
    limitations:Annotated[list[Short],Field(min_length=1,max_length=5)]
    evidence_refs:Annotated[list[str],Field(min_length=1,max_length=30)]
