"""T-058: duration uses positive seconds, converted to minutes before comparison."""
from monitoring.anomalies.reference import evaluate_bucket


def evaluate(observed,references,config):
    return evaluate_bucket(observed,references,'duration_hourly',config)
