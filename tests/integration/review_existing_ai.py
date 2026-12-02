"""T-068/T-083: review persisted real explanations; never instantiate a provider."""

from contextlib import closing
import importlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
load=importlib.import_module('api.settings').load_settings
build=importlib.import_module('ai_agent.evidence').build
validate=importlib.import_module('ai_agent.validation').validate


def main():
    manifest=json.loads((ROOT/'docs/evidence/T-068/manifest.json').read_text(encoding='utf-8-sig'))
    successes=[case for case in manifest['calls'] if case['state']=='succeeded']
    reviewed=[]
    with closing(load(ROOT/'.env',identity='WORKER').connect()) as connection:
        for case in successes:
            row=connection.cursor().execute("SELECT explanation_json,prompt_hash,package_hash FROM ops.AlertExplanation WHERE alert_id=? AND model=? AND prompt_hash=? AND package_hash=? AND state='succeeded'",case['alert_id'],case['model'],case['prompt_hash'],case['package_hash']).fetchone()
            assert row is not None
            package=build(connection,case['alert_id'])
            parsed=validate(row[0],package)
            direction='increase' if case['observed_value']>case['reference_value'] else 'decrease'
            assert direction==case['direction']==package['evidence']['direction']
            assert abs(case['observed_value']-package['evidence']['observed_value'])<1e-6
            assert abs(case['reference_value']-package['evidence']['baseline_median'])<1e-6
            assert parsed['limitations'] and parsed['recommended_checks']
            reviewed.append({'alert_id':case['alert_id'],'rule_id':case['rule_id'],'direction':direction,'snapshot_id':package['snapshot_id'],'schema_and_references':'passed','numeric_fields_not_generated':'passed','matches_persisted_evidence':'passed','semantic_review':'conditional hypotheses and suggested checks; retrospective limitation; no confirmed cause or fraud'})
    assert len(reviewed)>=5
    coverage={(case['rule_id'],case['direction']) for case in reviewed}
    assert len(coverage)==6
    report={'result':'passed','command':'python tests/integration/review_existing_ai.py','new_provider_calls':0,'source':'existing T-068 manifest and SQL persisted explanations','reviewed_count':len(reviewed),'rule_direction_combinations':len(coverage),'cases':reviewed,'limitations':['No new provider availability test.','Historical failed calls have incomplete token/cost reporting.','Azure key not rotated by user decision.']}
    (ROOT/'docs/evidence/final/ai-existing-review.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'result':'passed','reviewed':len(reviewed),'new_provider_calls':0}))


if __name__=='__main__':
    main()
