"""T-070..076: HTML BI equivalent, immutable snapshot, parameter-only SQL."""

from datetime import date
from uuid import UUID
from typing import Literal

from fastapi import Depends

from api.routes.data import router,connection
from api.schemas import StrictBody


class DashboardResult(StrictBody):
    snapshot:dict
    metrics:dict
    zones:list[dict]
    daily:list[dict]
    hourly:list[dict]
    heatmap:list[dict]
    origins:list[dict]
    destinations:list[dict]
    routes:list[dict]
    payments:list[dict]
    quality_file:dict
    analysis:dict|None
    alerts:list[dict]
    alert_counts:dict
    alert_filters_exclude:list[str]
    limitations:list[str]


@router.get('/bi/dashboard',response_model=DashboardResult)
def dashboard(snapshot_id:UUID,date_from:date|None=None,date_to:date|None=None,pickup_location_id:int|None=None,dropoff_location_id:int|None=None,analysis_id:UUID|None=None,severity:Literal['high','medium']|None=None,rule_id:Literal['demand_hourly','amount_hourly','duration_hourly']|None=None,explanation_status:Literal['pending','pending_budget','succeeded','failed','skipped_disabled']|None=None,connection=Depends(connection)):
    from transformation.warehouse.dashboard import dashboard as read_dashboard
    return read_dashboard(snapshot_id,date_from,date_to,pickup_location_id,dropoff_location_id,analysis_id,severity,rule_id,explanation_status,connection=connection)
