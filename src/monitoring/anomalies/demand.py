"""T-056: demand includes observed zero and requires median reference >=20."""
from monitoring.anomalies.reference import evaluate_bucket


def evaluate(observed,references,config):
    return evaluate_bucket(observed,references,'demand_hourly',config)
