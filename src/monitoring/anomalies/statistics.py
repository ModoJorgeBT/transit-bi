"""T-055: exact rational gates; the robust score alone uses double precision."""

from fractions import Fraction


def median(values):
    ordered=sorted(Fraction(v) for v in values)
    if not ordered:
        raise ValueError('Empty reference')
    middle=len(ordered)//2
    return ordered[middle] if len(ordered)%2 else (ordered[middle-1]+ordered[middle])/2


def assess(observed,references,rule,config):
    center=median(references)
    mad=median([abs(Fraction(value)-center) for value in references])
    difference=Fraction(observed)-center
    absolute=abs(difference)
    relative=absolute/abs(center) if center else None
    score=0.67448975*float(difference/mad) if mad else None
    anomalous=absolute>=Fraction(str(rule['absolute_threshold'])) and (relative is None or relative>=Fraction(str(rule['relative_threshold']))) and (score is None or abs(score)>=config['score_threshold'])
    severity=('high' if (score is not None and abs(score)>=config['high_score_threshold']) or (relative is not None and relative>=Fraction(str(config['high_relative_threshold']))) else 'medium') if anomalous else None
    return {'state':'anomalous' if anomalous else 'normal','observed_value':Fraction(observed),'median':center,'mad':mad,'score':score,'absolute_deviation':absolute,'relative_deviation':relative,'direction':'increase' if difference>0 else 'decrease' if difference<0 else None,'severity':severity,'reason':'thresholds_met' if anomalous else 'within_thresholds'}
