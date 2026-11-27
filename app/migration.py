"""Explicit, backed-up migration of existing tasks to the active policy."""
import sqlite3
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select, update

from app.db import trips
from app.policy import POLICY


def migrate_policy(service):
    with service.lock, service.engine.begin() as conn:
        rows = conn.execute(select(trips).where(trips.c.policy_version == 'demo-travel-v1')).mappings().all()
        if not rows:
            return []
        if any(row['batch_state'] in ('queued', 'processing') for row in rows):
            raise RuntimeError('请等待材料处理结束后再迁移制度版本')
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        backup = service.data_dir / f'demo-before-v1.2-{stamp}-{uuid4().hex[:8]}.sqlite3'
        with sqlite3.connect(str(service.data_dir / 'demo.sqlite3')) as source:
            with sqlite3.connect(str(backup)) as target:
                source.backup(target)
        ids = [row['id'] for row in rows]
        conn.execute(update(trips).where(trips.c.id.in_(ids)).values(
            policy_version=POLICY['policy_version'], revision=trips.c.revision + 1, advice_json=[]))
        return ids
