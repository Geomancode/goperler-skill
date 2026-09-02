from __future__ import annotations

import secrets
import shutil
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .config import Settings
from .models import BeadJobRequest, JobRecord
from .pipeline import run_pipeline


class JobService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.settings.data_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def _directory(self, job_id: str) -> Path:
        if len(job_id) != 32 or any(character not in "0123456789abcdef" for character in job_id):
            raise KeyError(job_id)
        return self.settings.data_dir / job_id

    def _record_path(self, job_id: str) -> Path:
        return self._directory(job_id) / "job.json"

    def _save(self, record: JobRecord) -> None:
        record.updated_at = datetime.now(timezone.utc)
        path = self._record_path(record.id)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(".tmp")
        temporary.write_text(record.model_dump_json(indent=2), encoding="utf-8")
        temporary.replace(path)

    def get(self, job_id: str) -> JobRecord:
        path = self._record_path(job_id)
        if not path.is_file():
            raise KeyError(job_id)
        return JobRecord.model_validate_json(path.read_text(encoding="utf-8"))

    def create(self, request: BeadJobRequest, background_tasks=None) -> JobRecord:
        self.cleanup_expired()
        record = JobRecord(
            id=uuid.uuid4().hex,
            status="queued",
            request=request,
            download_token=secrets.token_urlsafe(32),
        )
        self._save(record)
        if self.settings.synchronous:
            self._execute(record.id)
        elif background_tasks is not None:
            background_tasks.add_task(self._execute, record.id)
        else:
            thread = threading.Thread(target=self._execute, args=(record.id,), daemon=True)
            thread.start()
        return self.get(record.id)

    def _execute(self, job_id: str) -> None:
        with self._lock:
            record = self.get(job_id)
            record.status = "running"
            self._save(record)
            try:
                if record.request is None:
                    raise RuntimeError("Job source request was already discarded.")
                record.result = run_pipeline(self._directory(job_id), record.request, self.settings)
                record.status = "succeeded"
            except Exception as exc:
                record.status = "failed"
                record.error = str(exc)[:4000]
            finally:
                # A data URL can contain the complete private source photograph. It is
                # needed only while the job runs and must never remain in job metadata.
                record.request = None
                shutil.rmtree(self._directory(job_id) / "source", ignore_errors=True)
            self._save(record)

    def delete(self, job_id: str) -> None:
        directory = self._directory(job_id)
        if not directory.is_dir():
            raise KeyError(job_id)
        shutil.rmtree(directory)

    def cleanup_expired(self) -> None:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=self.settings.retention_hours)
        for path in self.settings.data_dir.iterdir():
            record_path = path / "job.json"
            if not record_path.is_file():
                continue
            try:
                record = JobRecord.model_validate_json(record_path.read_text(encoding="utf-8"))
            except Exception:
                continue
            if record.updated_at < cutoff:
                shutil.rmtree(path, ignore_errors=True)
