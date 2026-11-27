from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from dotenv import dotenv_values
from sqlalchemy import delete, insert, select, update
from uuid import uuid4
import secrets
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from app import agentarts
from app.db import documents, materials, packages, trips
from app.packaging import build_package
from app.processing import process_batch, reconcile
from app.schemas import DocumentPatch, RouteCheck, TransportRouteCheckRequest, TripInput
from app.route_check import normalize_location_text, resolve_route_async
from app.tasks import TaskService


def create_app(data_dir=None, recognizer=None, service_key=None, explainer=None):
    root = Path(__file__).resolve().parents[1]
    service = TaskService(Path(data_dir) if data_dir else root / 'data', recognizer or agentarts.recognize,
                          explainer if explainer is not None else (agentarts.explain if recognizer is None else None))
    key = service_key if service_key is not None else dotenv_values(root / '.env').get('AGENTARTS_TOOL_SERVICE_KEY', '')
    app = FastAPI(title='差旅材料工作台')
    app.state.service = service

    @app.middleware('http')
    async def processing_is_read_only(request: Request, call_next):
        if request.method in ('POST', 'PATCH', 'DELETE') and request.url.path.startswith('/api/v1/'):
            parts = request.url.path.split('/')
            task_id = None
            if len(parts) > 4 and parts[3] == 'tasks':
                task_id = parts[4]
            elif len(parts) > 4 and parts[3] == 'documents':
                try:
                    task_id = service.document(parts[4])['task_id']
                except HTTPException:
                    pass
            if task_id:
                try:
                    if service.row(task_id)['batch_state'] in ('queued', 'processing'):
                        return JSONResponse({'code': 'TASK_BUSY', 'message': '本批材料处理中，完成后可继续操作'}, status_code=409)
                except HTTPException:
                    pass
        return await call_next(request)

    @app.post('/api/v1/tasks', status_code=201)
    def create_task(body: TripInput):
        return service.create(body.model_dump(mode='json'))

    @app.get('/api/v1/tasks/{task_id}')
    def get_task(task_id: str):
        return service.view(task_id)

    @app.patch('/api/v1/tasks/{task_id}')
    async def patch_task(task_id: str, request: Request):
        try:
            body = TripInput.model_validate(await request.json())
        except (ValueError, ValidationError):
            return JSONResponse({'code': 'INVALID_INPUT', 'message': '请检查差旅信息'}, status_code=422)
        try:
            revision = service.update_trip(task_id, body.model_dump(mode='json'))
        except HTTPException as exc:
            code = 'TASK_BUSY' if exc.status_code == 409 else 'TASK_NOT_FOUND'
            return JSONResponse({'code': code, 'message': str(exc.detail)}, status_code=exc.status_code)
        return await run_in_threadpool(reconcile, service, task_id, revision)

    @app.post('/api/v1/tasks/{task_id}/documents', status_code=202)
    async def upload(task_id: str, background: BackgroundTasks, files: list[UploadFile] = File(...)):
        if not 1 <= len(files) <= 10:
            raise HTTPException(400, detail='每批请上传1～10份PDF')
        with service.lock:
            row = service.row(task_id)
            if row['batch_state'] in ('queued', 'processing'):
                raise HTTPException(409, detail='任务正在处理')
            if len(service.document_views(task_id)) + len(files) > 30:
                raise HTTPException(400, detail='每个任务最多30份PDF')
            with service.engine.begin() as conn:
                conn.execute(update(trips).where(trips.c.id == task_id).values(
                    revision=row['revision'] + 1, batch_state='queued', advice_json=[],
                    progress_json={'completed': 0, 'total': len(files)}))
        ids = []
        try:
            for file in files:
                document_id = uuid4().hex
                data = await file.read(10 * 1024 * 1024 + 1)
                path = Path(task_id) / (document_id + '.pdf')
                target = service.data_dir / path
                target.parent.mkdir(parents=True, exist_ok=True)
                error = None
                if len(data) > 10 * 1024 * 1024 or not data.startswith(b'%PDF-'):
                    error = '请上传10MiB以内的有效PDF'
                target.write_bytes(data)
                with service.engine.begin() as conn:
                    conn.execute(insert(documents).values(id=document_id, task_id=task_id,
                                 original_name=Path(file.filename or '材料.pdf').name, storage_key=str(path),
                                 processing_state='failed' if error else 'queued', error=error, parsed_pages_json=[]))
                if not error:
                    ids.append(document_id)
        except Exception:
            with service.engine.begin() as conn:
                conn.execute(update(trips).where(trips.c.id == task_id).values(batch_state='failed'))
            raise
        background.add_task(process_batch, service, task_id, ids, row['revision'] + 1)
        return {'document_ids': ids, 'batch_state': 'queued'}

    @app.get('/api/v1/documents/{document_id}/content')
    def preview(document_id: str, task_id: str):
        doc = service.document(document_id, task_id)
        return FileResponse(service.data_dir / doc['storage_key'], media_type='application/pdf')

    @app.delete('/api/v1/documents/{document_id}')
    def delete_document(document_id: str, task_id: str | None = None):
        if not task_id:
            return JSONResponse({'code': 'INVALID_INPUT', 'message': '请提供任务编号'}, status_code=422)
        try:
            with service.lock:
                service.document(document_id, task_id)
                row = service.row(task_id)
                if row['batch_state'] in ('queued', 'processing'):
                    return JSONResponse({'code': 'TASK_BUSY', 'message': '本批材料处理中，完成后可继续操作'}, status_code=409)
                revision = row['revision'] + 1
                with service.engine.begin() as conn:
                    conn.execute(delete(materials).where(materials.c.document_id == document_id))
                    conn.execute(delete(documents).where(documents.c.id == document_id))
                    conn.execute(update(trips).where(trips.c.id == task_id).values(
                        revision=revision, batch_state='processing', advice_json=[]))
        except HTTPException as exc:
            return JSONResponse({'code': 'DOCUMENT_NOT_FOUND', 'message': str(exc.detail)}, status_code=exc.status_code)
        return reconcile(service, task_id, revision)

    @app.patch('/api/v1/documents/{document_id}')
    async def patch_document(document_id: str, request: Request):
        try:
            body = DocumentPatch.model_validate(await request.json())
        except (ValueError, ValidationError):
            return JSONResponse({'code': 'INVALID_INPUT', 'message': '请检查任务编号、材料类型和修正字段'}, status_code=422)
        owned_revision = None
        failure = '材料修正请求已中断'
        try:
            # Snapshot only: no transaction or lock spans the map await.
            with service.lock:
                service.document(document_id, body.task_id)
                row = service.row(body.task_id)
                if row['batch_state'] in ('queued', 'processing'):
                    return JSONResponse({'code': 'TASK_BUSY', 'message': '本批材料处理中，完成后可继续操作'}, status_code=409)
                with service.engine.connect() as conn:
                    material = conn.execute(select(materials).where(materials.c.document_id == document_id)).mappings().first()
                if material is None:
                    return JSONResponse({'code': 'DOCUMENT_NOT_READY', 'message': '材料尚无识别结果，请删除后补传'}, status_code=409)
                old = next(d['recognition'] for d in service.document_views(body.task_id) if d['id'] == document_id)
                override = dict(material['override_json'] or {})
                if 'fields' in body.model_fields_set and body.fields is not None:
                    changes = dict(body.fields)
                    for name in ('origin_station', 'destination_station', 'origin_location', 'destination_location'):
                        if name in changes and normalize_location_text(changes[name]) is None:
                            changes[name] = None
                    override['fields'] = {**override.get('fields', {}), **changes}
                if 'material_type' in body.model_fields_set and body.material_type is not None:
                    override['material_type'] = body.material_type
                kind = override.get('material_type', old['material_type'])
                fields = {**old['fields'], **override.get('fields', {})}
                endpoint_names = {'rail_ticket': ('origin_station', 'destination_station'),
                                  'flight_document': ('origin_location', 'destination_location')}
                type_changed = kind != old['material_type']
                location_changed = kind in endpoint_names and any(
                    normalize_location_text(fields.get(name)) != normalize_location_text(old['fields'].get(name))
                    for name in endpoint_names[kind])
                confirmation = material['assignment_confirmation_json']
                if 'assignment_confirmation' in body.model_fields_set and body.assignment_confirmation is not None:
                    confirmation = body.assignment_confirmation.model_dump()
                if type_changed or location_changed:
                    confirmation = {}

            if type_changed or location_changed:
                if kind in endpoint_names:
                    origin_name, destination_name = endpoint_names[kind]
                    previous = RouteCheck.model_validate(old['route_check']) if old.get('route_check') is not None else None
                    check = await resolve_route_async(row['input_json'], 'rail' if kind == 'rail_ticket' else 'flight',
                                                      fields.get(origin_name), fields.get(destination_name), previous=previous)
                    override['route_check'] = check.model_dump()
                else:
                    override['route_check'] = None

            with service.lock:
                current = service.row(body.task_id)
                if current['revision'] != row['revision'] or current['batch_state'] in ('queued', 'processing'):
                    return JSONResponse({'code': 'TASK_CHANGED', 'message': '任务已变更或正在处理，请刷新后重试'}, status_code=409)
                revision = row['revision'] + 1
                with service.engine.begin() as conn:
                    conn.execute(update(materials).where(materials.c.document_id == document_id).values(
                        override_json=override, assignment_confirmation_json=confirmation))
                    conn.execute(update(trips).where(trips.c.id == body.task_id).values(
                        revision=revision, batch_state='processing', advice_json=[],
                        progress_json={k: v for k, v in current['progress_json'].items() if k != 'error'}))
                owned_revision = revision
            return await run_in_threadpool(reconcile, service, body.task_id, revision)
        except HTTPException as exc:
            return JSONResponse({'code': 'DOCUMENT_NOT_FOUND', 'message': str(exc.detail)}, status_code=exc.status_code)
        except Exception as exc:
            failure = str(exc) or type(exc).__name__
            return JSONResponse({'code': 'DOCUMENT_PATCH_FAILED', 'message': '材料修正核对失败，请刷新后重试'}, status_code=500)
        finally:
            if owned_revision is not None:
                with service.lock:
                    current = service.row(body.task_id)
                    if current['revision'] == owned_revision and current['batch_state'] == 'processing':
                        with service.engine.begin() as conn:
                            conn.execute(update(trips).where(
                                trips.c.id == body.task_id, trips.c.revision == owned_revision,
                                trips.c.batch_state == 'processing').values(
                                    batch_state='failed', progress_json={**current['progress_json'], 'error': failure}))

    @app.post('/api/v1/tasks/{task_id}/packages')
    def generate_package(task_id: str):
        with service.lock:
            row = service.row(task_id)
            if row['batch_state'] in ('queued', 'processing'):
                raise HTTPException(409, detail='任务正在处理')
            if not service.view(task_id)['completeness']['can_package']:
                raise HTTPException(409, detail='必需材料尚未齐全或存在待确认项')
            with service.engine.begin() as conn:
                conn.execute(update(trips).where(trips.c.id == task_id).values(batch_state='processing'))
        try:
            return build_package(service, task_id)
        except OSError:
            return JSONResponse({'code': 'PACKAGE_FAILED', 'message': '材料包生成失败，请检查文件后再试'}, status_code=500)
        finally:
            with service.engine.begin() as conn:
                conn.execute(update(trips).where(trips.c.id == task_id).values(batch_state=row['batch_state']))

    @app.get('/api/v1/packages/{package_id}/download')
    def download_package(package_id: str):
        with service.engine.connect() as conn:
            package = conn.execute(select(packages).where(packages.c.id == package_id)).mappings().first()
        if package is None:
            raise HTTPException(404, detail='材料包不存在')
        path = service.data_dir / package['storage_key']
        return FileResponse(path, media_type='application/zip', filename=path.name)

    @app.post('/internal/tools/transport-route-check', response_model=RouteCheck)
    async def transport_route_check(body: TransportRouteCheckRequest, request: Request):
        if not key or not secrets.compare_digest(request.headers.get('X-Service-Key', '').encode(), key.encode()):
            raise HTTPException(401, detail='Invalid service key')
        trip = service.row(body.task_id)['input_json']
        service.document(body.document_id, body.task_id)
        return await resolve_route_async(trip, body.transport_type, body.origin_text, body.destination_text)

    @app.post('/internal/tools/pdf-pages')
    def pdf_pages(body: dict, request: Request):
        if not key or not secrets.compare_digest(request.headers.get('X-Service-Key', '').encode(), key.encode()):
            raise HTTPException(401, detail='Invalid service key')
        doc = service.document(body['document_id'], body['task_id'])
        return {'page_count': len(doc['parsed_pages_json']), 'pages': doc['parsed_pages_json']}

    @app.post('/internal/tools/task-snapshot')
    def task_snapshot(body: dict, request: Request):
        if not key or not secrets.compare_digest(request.headers.get('X-Service-Key', '').encode(), key.encode()):
            raise HTTPException(401, detail='Invalid service key')
        return service.view(body['task_id'])

    return app
