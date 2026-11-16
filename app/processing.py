from sqlalchemy import select, update

from app.db import documents, materials, trips
from app.pdf import parse_pdf
from app.schemas import RecognitionResult
from app.policy import POLICY


def process_batch(service, task_id, document_ids, revision):
    with service.engine.begin() as conn:
        conn.execute(update(trips).where(trips.c.id == task_id).values(batch_state='processing'))
    for index, document_id in enumerate(document_ids):
        try:
            doc = service.document(document_id, task_id)
            with service.engine.begin() as conn:
                conn.execute(update(documents).where(documents.c.id == document_id).values(processing_state='processing'))
            pages = parse_pdf(service.data_dir / doc['storage_key'])
            with service.engine.begin() as conn:
                conn.execute(update(documents).where(documents.c.id == document_id).values(parsed_pages_json=pages))
            result = RecognitionResult.model_validate(service.recognizer(task_id, document_id))
            if result.document_id != document_id:
                raise ValueError('识别返回的材料编号不匹配')
            with service.lock:
                if service.row(task_id)['revision'] != revision:
                    return
                with service.engine.begin() as conn:
                    conn.execute(materials.insert().values(document_id=document_id,
                                 raw_recognition_json=result.model_dump(), override_json={}, assignment_confirmation_json={}))
                    conn.execute(update(documents).where(documents.c.id == document_id).values(processing_state='completed'))
        except Exception as exc:
            with service.engine.begin() as conn:
                conn.execute(update(documents).where(documents.c.id == document_id).values(
                    processing_state='failed', error=str(exc)[:300]))
        with service.engine.begin() as conn:
            conn.execute(update(trips).where(trips.c.id == task_id).values(
                progress_json={'completed': index + 1, 'total': len(document_ids)}))
    reconcile(service, task_id, revision)


def reconcile(service, task_id, revision):
    context = service.view(task_id)
    keys = context['completeness']['missing_keys'] + context['completeness']['pending_keys']
    advice = []
    if keys and service.explainer:
        clauses = [c for c in POLICY['clauses'] if c['requirement_key'] in keys]
        try:
            advice = service.explainer(context, clauses)
            if not isinstance(advice, list) or any(a.get('requirement_key') not in keys for a in advice):
                raise ValueError('补齐建议未对应当前缺项')
        except Exception:
            advice = [{'requirement_key': k, 'missing_what': '补齐说明生成失败',
                       'why_needed': '当前清单仍有缺项或待确认项', 'how_to_supply': '请按清单补充对应PDF',
                       'clause_ids': []} for k in keys]
    with service.lock:
        if service.row(task_id)['revision'] == revision:
            with service.engine.begin() as conn:
                conn.execute(update(trips).where(trips.c.id == task_id).values(batch_state='completed', advice_json=advice))
    return service.view(task_id)
