"""Minimal P0.2 client for the observed AgentArts SSE response contract."""

import json
import uuid
from pathlib import Path

import httpx
from dotenv import dotenv_values


ROOT = Path(__file__).resolve().parents[1]


def parse_recognition(event_stream: str) -> dict:
    """Read RecognitionResult from the actual summary_response event."""
    for line in event_stream.splitlines():
        if not line.startswith("data:"):
            continue
        event = json.loads(line[len("data:"):].strip())
        if event.get("event") == "error":
            raise RuntimeError(event["data"].get("message", "AgentArts call failed"))
        if event.get('event') == 'plugin_end' and event.get('content', {}).get('errCode'):
            raise RuntimeError(event['content']['errMessage']['answer'])
        if event.get("event") == "summary_response":
            return json.loads(event["content"])
    raise ValueError("AgentArts did not return a summary_response")


def recognize(task_id: str, document_id: str) -> dict:
    return invoke({'operation': 'recognize_material', 'task_id': task_id, 'document_id': document_id})


def explain(context: dict, clauses: list) -> list:
    """Keep the explainer interface; policy text now comes from the bound KB."""
    result = invoke({'operation': 'explain_gaps', 'task_id': context['id'],
                     'task': context, 'policy_version': context['policy_version'],
                     'instruction': f"从已绑定的知识库检索{context['policy_version']}同版本且适用当前缺项的制度条款，"
                     '结合当前missing/pending_keys生成缺什么/为什么/怎么补。不要调用识别Workflow。'
                     '只输出JSON对象：items数组，每项含requirement_key,missing_what,why_needed,how_to_supply,clause_ids。'})
    return result['items']


def invoke(payload: dict) -> dict:
    config = dotenv_values(ROOT / ".env")
    response = httpx.post(
        config["AGENTARTS_API_URL"],
        headers={
            "Authorization": "Bearer " + config["AGENTARTS_API_KEY"],
            "Content-Type": "application/json",
            "x-hw-agentarts-session-id": "p02-" + uuid.uuid4().hex,
        },
        json={"query": json.dumps(payload, ensure_ascii=False)},
        timeout=60,
    )
    response.raise_for_status()
    return parse_recognition(response.text)
