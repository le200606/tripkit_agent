import json
from pathlib import Path

POLICY = json.loads((Path(__file__).resolve().parents[1] / 'policies/demo-travel-v1.2.json').read_text(encoding='utf-8'))


def build_requirements(trip):
    return [dict(key=c['requirement_key'], label=c['title'], required=c['required'],
                 clause_ids=[c['clause_id']], min_count=c['min_count'])
            for c in POLICY['clauses']
            if all(k == 'always' or trip[k] == v for k, v in c['condition'].items())]
