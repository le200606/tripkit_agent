"""P1.2 synchronous golden-meeting package generation from confirmed facts."""

from datetime import datetime, timezone
from pathlib import Path
import re
import shutil
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

from fastapi import HTTPException
from sqlalchemy import insert

from app.db import packages
from app.schemas import PackageResult


def safe_name(value):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', str(value)).strip('. ') or '材料'


def export_path(key, fields, material_type):
    if key in ('outbound_transport', 'return_transport'):
        direction = '往程' if key == 'outbound_transport' else '返程'
        origin, destination, ticket = (('origin_location', 'destination_location', '飞机票')
                                     if material_type == 'flight_document' else ('origin_station', 'destination_station', '高铁票'))
        return Path('01_交通') / safe_name(
            f"{direction}_{fields['travel_date']}_{fields[origin]}-{fields[destination]}_{ticket}.pdf")
    if key == 'lodging_invoice':
        return Path('02_住宿') / safe_name(f"住宿发票_{fields['merchant_name']}.pdf")
    if key == 'lodging_detail':
        return Path('02_住宿') / safe_name(
            f"住宿明细_{fields['stay_start']}_{fields['stay_end']}_{fields['hotel_name']}.pdf")
    if key == 'local_transport':
        return Path('01_交通') / safe_name(f"市内交通_{fields['service_date']}_{fields['merchant_name']}.pdf")
    notice = '培训通知' if key == 'training_notice' else '会议通知'
    return Path('03_会议活动') / safe_name(f"{notice}_{fields['activity_title']}.pdf")


def build_package(service, task_id: str) -> PackageResult:
    task = service.view(task_id)
    if not task['completeness']['can_package']:
        raise HTTPException(409, detail='必需材料尚未齐全或存在待确认项')
    package_id = uuid4().hex
    trip = task['trip']
    trip_label = {'business': '一般公务', 'training': '培训', 'conference': '会议'}[trip['trip_type']]
    root_name = safe_name(f"{trip['start_date'][:7]}_{trip['destination_city']}_{trip_label}差旅材料")
    folder = service.data_dir / 'packages' / package_id
    package_root = folder / root_name
    package_root.mkdir(parents=True)
    docs = {d['id']: d for d in task['documents']}
    rows = []
    for requirement in task['requirements']:
        if not requirement['required'] and requirement['key'] != 'lodging_detail':
            continue
        match = next((m for m in task['matches'] if m['requirement_key'] == requirement['key'] and m['state'] == 'satisfied'), None)
        if match is None:
            continue
        doc = docs[match['document_id']]
        relative = export_path(requirement['key'], doc['recognition']['fields'], doc['recognition']['material_type'])
        target = package_root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        original = service.document(doc['id'], task_id)
        shutil.copyfile(service.data_dir / original['storage_key'], target)
        rows.append(f"| {requirement['label']} | {doc['original_name']} | {relative.as_posix()} |")
    listing = (f"# 报销材料清单\n\n出差人：{trip['traveler_name']}\n\n"
               f"行程：{trip['origin_city']} → {trip['destination_city']}\n\n"
               f"日期：{trip['start_date']} — {trip['end_date']}\n\n"
               f"制度版本：{task['policy_version']}\n\n"
               "| 材料项 | 原文件名 | 整理后路径 |\n|---|---|---|\n" + '\n'.join(rows) + '\n')
    (package_root / '报销材料清单.md').write_text(listing, encoding='utf-8')
    archive = folder / (root_name + '.zip')
    with ZipFile(archive, 'w', compression=ZIP_DEFLATED) as zipped:
        for path in sorted(package_root.rglob('*')):
            if path.is_file():
                zipped.write(path, path.relative_to(folder).as_posix())
    with service.engine.begin() as conn:
        conn.execute(insert(packages).values(id=package_id, task_id=task_id,
                     storage_key=str(archive.relative_to(service.data_dir)),
                     created_at=datetime.now(timezone.utc).isoformat()))
    return PackageResult(package_id=package_id, download_url=f'/api/v1/packages/{package_id}/download')
