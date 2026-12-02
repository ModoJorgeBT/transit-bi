"""T-063: structural checks plus conservative prose guards; review remains necessary."""

import re
from uuid import UUID

from ai_agent.schemas import Explanation


def validate(text,package):
    if not isinstance(text,str) or len(text)>16000:
        raise ValueError('invalid_output')
    try:
        parsed=Explanation.model_validate_json(text)
    except Exception:
        raise ValueError('invalid_output') from None
    if parsed.alert_id!=UUID(package['alert_id']) or not set(parsed.evidence_refs)<=set(package['evidence_refs']):
        raise ValueError('invalid_evidence_reference')
    prose=[parsed.summary,*parsed.hypotheses,*parsed.recommended_checks,*parsed.limitations]
    zone_texts=[value.casefold() for value in package.get('zone',{}).values() if isinstance(value,str) and value.strip()]
    if any(any(char.isdigit() for char in item) or re.search(r'https?://|\b(?:causado por|se debe a|fraude confirmado|confirma que|demuestra que)\b',item,re.I) or any(zone in item.casefold() for zone in zone_texts) for item in prose):
        raise ValueError('unsupported_prose_claim')
    return parsed.model_dump(mode='json')
