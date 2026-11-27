from threading import RLock
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select, update

from app.db import documents, materials, open_database, trips
from app.policy import POLICY, build_requirements
from app.matching import evaluate_materials, check_completeness


class TaskService:
    def __init__(self, data_dir, recognizer, explainer=None):
        self.data_dir = data_dir
        self.engine = open_database(data_dir)
        self.lock = RLock()
        self.recognizer = recognizer
        self.explainer = explainer

    def document(self, document_id, task_id=None):
        with self.engine.connect() as conn:
            row = conn.execute(select(documents).where(documents.c.id == document_id)).mappings().first()
        if row is None or (task_id is not None and row['task_id'] != task_id):
            raise HTTPException(404, detail='任务中未找到该文件')
        return dict(row)

    def document_views(self, task_id):
        with self.engine.connect() as conn:
            rows = conn.execute(select(documents, materials.c.raw_recognition_json,
                                      materials.c.override_json, materials.c.assignment_confirmation_json).outerjoin(
                materials, documents.c.id == materials.c.document_id).where(documents.c.task_id == task_id)).mappings().all()
        views = []
        for r in rows:
            raw, override = r['raw_recognition_json'], r['override_json'] or {}
            effective = None if raw is None else {**raw, 'fields': {**raw['fields'], **override.get('fields', {})},
                                                  'material_type': override.get('material_type', raw['material_type'])}
            if effective is not None:
                effective['route_check'] = (
                    override['route_check'] if 'route_check' in override else raw.get('route_check')
                ) if effective['material_type'] in ('rail_ticket', 'flight_document') else None
            views.append(dict(id=r['id'], original_name=r['original_name'], processing_state=r['processing_state'],
                              error=r['error'], recognition=effective, raw_recognition=raw, override_json=override,
                              assignment_confirmation=r['assignment_confirmation_json'] or {}))
        return views

    def create(self, trip):
        task_id = uuid4().hex
        with self.engine.begin() as conn:
            conn.execute(trips.insert().values(id=task_id, input_json=trip,
                         policy_version=POLICY['policy_version'], revision=0, batch_state='idle',
                         progress_json={'completed': 0, 'total': 0}, advice_json=[]))
        return self.view(task_id)

    def row(self, task_id):
        with self.engine.connect() as conn:
            row = conn.execute(select(trips).where(trips.c.id == task_id)).mappings().first()
        if row is None:
            raise HTTPException(404, detail='任务不存在')
        return dict(row)

    def update_trip(self, task_id, trip):
        with self.lock:
            row = self.row(task_id)
            if row['batch_state'] in ('queued', 'processing'):
                raise HTTPException(409, detail='本批材料处理中，完成后可继续操作')
            revision = row['revision'] + 1
            with self.engine.begin() as conn:
                conn.execute(update(trips).where(trips.c.id == task_id).values(
                    input_json=trip, revision=revision, batch_state='processing', advice_json=[]))
                conn.execute(update(materials).where(materials.c.document_id.in_(
                    select(documents.c.id).where(documents.c.task_id == task_id))).values(assignment_confirmation_json={}))
            return revision

    def view(self, task_id):
        row = self.row(task_id)
        requirements = build_requirements(row['input_json'])
        docs = self.document_views(task_id)
        recognized = [{**d['recognition'], 'assignment_confirmation': d['assignment_confirmation']}
                      for d in docs if d['recognition']]
        matches, hints_by_document_id = evaluate_materials(row['input_json'], requirements, recognized)
        for doc in docs:
            doc['mismatch_hints'] = hints_by_document_id.get(doc['id'], [])
        completeness = check_completeness(requirements, matches)
        for match in matches:
            if match['requirement_key'] in ('conference_notice', 'training_notice') and match['state'] == 'satisfied':
                fields = next(d['recognition']['fields'] for d in docs if d['id'] == match['document_id'])
                if fields.get('activity_title') != row['input_json']['activity_title']:
                    completeness['warnings'].append('通知名称与差旅活动名称不同，请核对；不影响材料齐套。')
        for match in matches:
            if match['requirement_key'] == 'lodging_detail' and match['state'] == 'satisfied':
                fields = next(d['recognition']['fields'] for d in docs if d['id'] == match['document_id'])
                if fields['stay_start'] > row['input_json']['start_date'] or fields['stay_end'] < row['input_json']['end_date']:
                    completeness['warnings'].append('住宿期间少于差旅期间，请核对；材料归属已明确，不影响打包。')
                break
        return dict(id=task_id, trip=row['input_json'], policy_version=row['policy_version'],
                    revision=row['revision'], batch_state=row['batch_state'], progress=row['progress_json'],
                    documents=docs, requirements=requirements, matches=matches, advice=row['advice_json'],
                    completeness=completeness)
