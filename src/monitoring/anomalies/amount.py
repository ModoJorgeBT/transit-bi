"""T-057: amount populations use only eligible nonnegative totals."""
from monitoring.anomalies.reference import evaluate_bucket


def evaluate(observed,references,config):
    return evaluate_bucket(observed,references,'amount_hourly',config)
