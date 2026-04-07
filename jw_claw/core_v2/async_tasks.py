from __future__ import annotations

import asyncio
import json
import logging
import uuid
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

from .capability_contracts import CapabilityFailureKind
from .notifications import Notification, NotificationCenter
from .schemas.result import Result

logger = logging.getLogger("jw_claw.async_tasks")

DEFAULT_ASYNC_TASK_STORE_PATH = Path(__file__).parent.parent.parent / "logs" / "async_tasks"


class AsyncJobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class AsyncJob:
    job_id: str
    raw_event: dict
    status: AsyncJobStatus = AsyncJobStatus.QUEUED
    metadata: dict = field(default_factory=dict)
    task_id: str = ""
    result_type: str = ""
    result_content: str = ""
    error: str = ""
    failure_kind: str = ""
    suggested_action: str = ""
    attempts: int = 0
    history: list[dict[str, str]] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    started_at: datetime | None = None
    completed_at: datetime | None = None

    def to_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "raw_event": deepcopy(self.raw_event),
            "status": self.status.value,
            "metadata": deepcopy(self.metadata),
            "task_id": self.task_id,
            "result_type": self.result_type,
            "result_content": self.result_content,
            "error": self.error,
            "failure_kind": self.failure_kind,
            "suggested_action": self.suggested_action,
            "attempts": self.attempts,
            "history": deepcopy(self.history),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }


class AsyncTaskStore:
    def __init__(self, store_path: Path | None = None):
        self._store_path = store_path or DEFAULT_ASYNC_TASK_STORE_PATH
        self._store_path.mkdir(parents=True, exist_ok=True)
        self._jobs: dict[str, AsyncJob] = {}
        self.load_persisted()

    def store(self, job: AsyncJob) -> None:
        stored = self._copy_job(job)
        self._jobs[job.job_id] = stored
        self._persist(stored)

    def update(self, job: AsyncJob) -> None:
        self.store(job)

    def get(self, job_id: str) -> AsyncJob | None:
        job = self._jobs.get(job_id)
        return self._copy_job(job) if job else None

    def list_all(self, limit: int = 50, status: AsyncJobStatus | None = None) -> list[AsyncJob]:
        jobs = list(self._jobs.values())
        if status:
            jobs = [job for job in jobs if job.status == status]
        jobs.sort(key=lambda job: job.created_at, reverse=True)
        return [self._copy_job(job) for job in jobs[:limit]]

    def count(self, status: AsyncJobStatus | None = None) -> int:
        if status is None:
            return len(self._jobs)
        return sum(1 for job in self._jobs.values() if job.status == status)

    def load_persisted(self) -> int:
        count = 0
        for file_path in self._store_path.glob("*.json"):
            try:
                data = json.loads(file_path.read_text(encoding="utf-8"))
                job = AsyncJob(
                    job_id=data["job_id"],
                    raw_event=data.get("raw_event", {}),
                    status=AsyncJobStatus(data.get("status", AsyncJobStatus.QUEUED.value)),
                    metadata=data.get("metadata", {}),
                    task_id=data.get("task_id", ""),
                    result_type=data.get("result_type", ""),
                    result_content=data.get("result_content", ""),
                    error=data.get("error", ""),
                    failure_kind=data.get("failure_kind", ""),
                    suggested_action=data.get("suggested_action", ""),
                    attempts=int(data.get("attempts", 0)),
                    history=data.get("history", []),
                    created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else datetime.now(),
                    started_at=datetime.fromisoformat(data["started_at"]) if data.get("started_at") else None,
                    completed_at=datetime.fromisoformat(data["completed_at"]) if data.get("completed_at") else None,
                )
                if job.job_id not in self._jobs:
                    self._jobs[job.job_id] = job
                    count += 1
            except Exception as exc:
                logger.warning("加载异步任务失败 %s: %s", file_path, exc)
        return count

    def _persist(self, job: AsyncJob) -> None:
        try:
            file_path = self._store_path / f"{job.job_id}.json"
            file_path.write_text(
                json.dumps(job.to_dict(), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except Exception as exc:
            logger.warning("异步任务持久化失败 %s: %s", job.job_id, exc)

    @staticmethod
    def _copy_job(job: AsyncJob | None) -> AsyncJob | None:
        if job is None:
            return None
        return AsyncJob(
            job_id=job.job_id,
            raw_event=deepcopy(job.raw_event),
            status=job.status,
            metadata=deepcopy(job.metadata),
            task_id=job.task_id,
            result_type=job.result_type,
            result_content=job.result_content,
            error=job.error,
            failure_kind=job.failure_kind,
            suggested_action=job.suggested_action,
            attempts=job.attempts,
            history=deepcopy(job.history),
            created_at=job.created_at,
            started_at=job.started_at,
            completed_at=job.completed_at,
        )


class AsyncTaskService:
    def __init__(self, engine, store: AsyncTaskStore | None = None, notifications: NotificationCenter | None = None):
        self.engine = engine
        self.store = store or AsyncTaskStore()
        self.notifications = notifications or NotificationCenter()
        self._queue: asyncio.Queue[str] | None = None
        self._queued_job_ids: list[str] = []
        self._worker_task: asyncio.Task | None = None

    def submit(self, raw_event: dict, metadata: dict | None = None) -> AsyncJob:
        event_payload = deepcopy(raw_event)
        job = AsyncJob(
            job_id=str(uuid.uuid4())[:12],
            raw_event=event_payload,
            status=AsyncJobStatus.QUEUED,
            metadata=deepcopy(metadata or {}),
        )
        job.metadata["async_job_id"] = job.job_id
        event_payload_metadata = event_payload.setdefault("metadata", {})
        if isinstance(event_payload_metadata, dict):
            event_payload_metadata["async_job_id"] = job.job_id
        job.raw_event = event_payload
        self.store.store(job)
        self._append_history(job, to_status=AsyncJobStatus.QUEUED, reason="submitted")
        self.store.update(job)
        self._notify("async_submitted", f"异步任务已提交: {job.job_id}", metadata={"job_id": job.job_id})
        self._queued_job_ids.append(job.job_id)
        if self._queue is not None:
            self._queue.put_nowait(job.job_id)
        return self.store.get(job.job_id)

    def get_job(self, job_id: str) -> AsyncJob | None:
        return self.store.get(job_id)

    def list_jobs(self, limit: int = 50, status: AsyncJobStatus | None = None) -> list[AsyncJob]:
        return self.store.list_all(limit=limit, status=status)

    def get_status(self) -> dict[str, int]:
        return {
            "jobs_total": self.store.count(),
            "jobs_queued": self.store.count(AsyncJobStatus.QUEUED),
            "jobs_running": self.store.count(AsyncJobStatus.RUNNING),
            "jobs_completed": self.store.count(AsyncJobStatus.COMPLETED),
            "jobs_failed": self.store.count(AsyncJobStatus.FAILED),
        }

    def cancel_job(self, job_id: str) -> AsyncJob:
        job = self.store.get(job_id)
        if not job:
            raise KeyError(f"异步任务不存在: {job_id}")
        if job.status == AsyncJobStatus.RUNNING:
            raise RuntimeError("运行中的异步任务暂不支持取消")
        previous_status = job.status
        job.status = AsyncJobStatus.CANCELLED
        job.completed_at = datetime.now()
        job.suggested_action = "如需继续执行，请使用 /oc2_async_resume <job_id>"
        self._append_history(job, from_status=previous_status, to_status=AsyncJobStatus.CANCELLED, reason="cancelled")
        self.store.update(job)
        self._notify("async_cancelled", f"异步任务已取消: {job.job_id}", metadata={"job_id": job.job_id})
        return self.store.get(job_id)

    def retry_job(self, job_id: str) -> AsyncJob:
        job = self.store.get(job_id)
        if not job:
            raise KeyError(f"异步任务不存在: {job_id}")
        if job.status not in {AsyncJobStatus.FAILED, AsyncJobStatus.CANCELLED}:
            raise RuntimeError("只有失败或已取消的异步任务可以重试")
        return self._requeue_job(job, resumed_from=job.status.value)

    def resume_job(self, job_id: str) -> AsyncJob:
        job = self.store.get(job_id)
        if not job:
            raise KeyError(f"异步任务不存在: {job_id}")
        if job.status != AsyncJobStatus.CANCELLED:
            raise RuntimeError("只有已取消的异步任务可以恢复")
        return self._requeue_job(job, resumed_from="cancelled")

    async def run_job(self, job_id: str) -> AsyncJob:
        job = self.store.get(job_id)
        if not job:
            raise KeyError(f"异步任务不存在: {job_id}")
        if job.status == AsyncJobStatus.CANCELLED:
            return job

        previous_status = job.status
        job.status = AsyncJobStatus.RUNNING
        job.started_at = datetime.now()
        job.attempts += 1
        self._append_history(
            job,
            from_status=previous_status,
            to_status=AsyncJobStatus.RUNNING,
            reason="started",
        )
        self.store.update(job)

        tracked_task = {"task": None}

        def capture_task(task, message, route_result):
            if message.metadata.get("async_job_id") == job_id:
                tracked_task["task"] = task
                job.task_id = task.id
                self._sync_job_progress(job, task)
                self.store.update(job)

        hook_enabled = hasattr(self.engine, "on_task_created") and hasattr(self.engine, "remove_task_created_handler")
        if hook_enabled:
            self.engine.on_task_created(capture_task)

        try:
            process_task = asyncio.create_task(self.engine.process(job.raw_event))
            while not process_task.done():
                if tracked_task["task"] is not None:
                    self._sync_job_progress(job, tracked_task["task"])
                    self.store.update(job)
                await asyncio.sleep(0.05)

            result: Result = await process_task
            job.status = AsyncJobStatus.COMPLETED if result.is_ok() else AsyncJobStatus.FAILED
            job.task_id = result.task_id or ""
            job.result_type = result.result_type.value
            job.result_content = result.content or ""
            job.error = result.error_message or ""
            job.failure_kind = self._classify_failure(job.error, job.result_type).value if job.error else ""
            job.suggested_action = self._suggest_action(job.failure_kind, job.status)
            job.completed_at = datetime.now()
            if tracked_task["task"] is not None:
                self._sync_job_progress(job, tracked_task["task"])
            if job.task_id and hasattr(self.engine, "task_store"):
                persisted_task = self.engine.task_store.get(job.task_id)
                if persisted_task is not None:
                    self._sync_job_progress(job, persisted_task)
            job.metadata = deepcopy(job.metadata)
            job.metadata["task_status"] = job.status.value
            if job.metadata.get("total_steps"):
                job.metadata["completed_steps"] = job.metadata["total_steps"]
            if job.status == AsyncJobStatus.COMPLETED:
                job.metadata["current_step"] = ""
            self._append_history(
                job,
                from_status=AsyncJobStatus.RUNNING,
                to_status=job.status,
                reason="completed" if job.status == AsyncJobStatus.COMPLETED else "result_failed",
                error=job.error,
            )
            self.store.update(job)
            self._notify(
                "async_completed" if job.status == AsyncJobStatus.COMPLETED else "async_failed",
                f"异步任务{ '完成' if job.status == AsyncJobStatus.COMPLETED else '失败' }: {job.job_id}",
                body=job.error or job.result_content[:120],
                metadata={"job_id": job.job_id, "failure_kind": job.failure_kind},
            )
            return self.store.get(job.job_id)
        except Exception as exc:
            job.status = AsyncJobStatus.FAILED
            job.error = str(exc)
            job.failure_kind = self._classify_failure(job.error, "").value
            job.suggested_action = self._suggest_action(job.failure_kind, job.status)
            job.completed_at = datetime.now()
            self._append_history(
                job,
                from_status=AsyncJobStatus.RUNNING,
                to_status=AsyncJobStatus.FAILED,
                reason="exception",
                error=job.error,
            )
            self.store.update(job)
            self._notify(
                "async_failed",
                f"异步任务失败: {job.job_id}",
                body=job.error,
                metadata={"job_id": job.job_id, "failure_kind": job.failure_kind},
            )
            return self.store.get(job.job_id)
        finally:
            if hook_enabled:
                self.engine.remove_task_created_handler(capture_task)

    async def start_worker(self) -> None:
        if self._worker_task and not self._worker_task.done():
            return
        if self._queue is None:
            self._queue = asyncio.Queue()
        while self._queued_job_ids:
            self._queue.put_nowait(self._queued_job_ids.pop(0))
        self._worker_task = asyncio.create_task(self._worker_loop())

    async def stop_worker(self) -> None:
        if self._worker_task and not self._worker_task.done():
            self._worker_task.cancel()
            try:
                await self._worker_task
            except asyncio.CancelledError:
                pass
        self._worker_task = None

    async def _worker_loop(self) -> None:
        while True:
            if self._queue is None:
                return
            job_id = await self._queue.get()
            try:
                await self.run_job(job_id)
            finally:
                self._queue.task_done()

    def _requeue_job(self, job: AsyncJob, resumed_from: str) -> AsyncJob:
        previous_status = job.status
        job.status = AsyncJobStatus.QUEUED
        job.error = ""
        job.failure_kind = ""
        job.suggested_action = ""
        job.result_type = ""
        job.result_content = ""
        job.started_at = None
        job.completed_at = None
        job.metadata = deepcopy(job.metadata)
        job.metadata["resumed_from"] = resumed_from
        job.metadata["last_requeued_at"] = datetime.now().isoformat()
        self._append_history(
            job,
            from_status=previous_status,
            to_status=AsyncJobStatus.QUEUED,
            reason="requeued",
        )
        self.store.update(job)
        self._notify("async_requeued", f"异步任务已重新入队: {job.job_id}", metadata={"job_id": job.job_id})
        self._queued_job_ids.append(job.job_id)
        if self._queue is not None:
            self._queue.put_nowait(job.job_id)
        return self.store.get(job.job_id)

    @staticmethod
    def _sync_job_progress(job: AsyncJob, task) -> None:
        plan = list(getattr(task, "plan", []) or [])
        total_steps = len(plan)
        completed_steps = sum(1 for step in plan if getattr(step, "status", None).value == "completed")
        executing_steps = [step for step in plan if getattr(step, "status", None).value == "executing"]
        pending_steps = [step for step in plan if getattr(step, "status", None).value == "pending"]
        current_step = ""
        if executing_steps:
            current = executing_steps[0]
            current_step = f"{current.step_id}:{current.action}"
        elif pending_steps:
            current = pending_steps[0]
            current_step = f"{current.step_id}:{current.action}"

        job.metadata = deepcopy(job.metadata)
        job.metadata["task_status"] = getattr(getattr(task, "status", None), "value", "")
        job.metadata["total_steps"] = total_steps
        job.metadata["completed_steps"] = completed_steps
        job.metadata["current_step"] = current_step

    @staticmethod
    def _append_history(
        job: AsyncJob,
        to_status: AsyncJobStatus,
        from_status: AsyncJobStatus | None = None,
        reason: str = "",
        error: str = "",
    ) -> None:
        history = list(job.history or [])
        history.append(
            {
                "at": datetime.now().isoformat(),
                "from_status": from_status.value if from_status else "",
                "to_status": to_status.value,
                "reason": reason,
                "error": error,
            }
        )
        job.history = history

    @staticmethod
    def _classify_failure(error: str, result_type: str) -> CapabilityFailureKind:
        text = (error or "").lower()
        if not text and result_type != "error":
            return CapabilityFailureKind.UNAVAILABLE
        if "timeout" in text or "timed out" in text or "超时" in text:
            return CapabilityFailureKind.TIMEOUT
        if "未安装" in text or "missing" in text or "not found" in text or "不存在" in text:
            return CapabilityFailureKind.MISSING
        if "not connected" in text or "unavailable" in text or "未启用" in text:
            return CapabilityFailureKind.UNAVAILABLE
        if "empty" in text or "无结果" in text or "空结果" in text:
            return CapabilityFailureKind.EMPTY
        return CapabilityFailureKind.ERROR

    @staticmethod
    def _suggest_action(failure_kind: str, status: AsyncJobStatus) -> str:
        if status == AsyncJobStatus.COMPLETED:
            return "可通过 /oc2_async_detail <job_id> 查看完整执行详情"
        if status == AsyncJobStatus.CANCELLED:
            return "如需继续执行，请使用 /oc2_async_resume <job_id>"
        if failure_kind == CapabilityFailureKind.TIMEOUT.value:
            return "建议缩小查询范围后重试，或稍后使用 /oc2_async_retry <job_id>"
        if failure_kind == CapabilityFailureKind.MISSING.value:
            return "建议检查依赖或环境配置后，再使用 /oc2_async_retry <job_id>"
        if failure_kind == CapabilityFailureKind.UNAVAILABLE.value:
            return "建议检查 Harness、Browser Bridge 或外部服务状态后重试"
        if failure_kind == CapabilityFailureKind.EMPTY.value:
            return "建议调整关键词或平台后重新提交任务"
        return "建议查看错误详情并在修复后使用 /oc2_async_retry <job_id>"

    def _notify(self, kind: str, title: str, body: str = "", metadata: dict | None = None) -> None:
        self.notifications.publish(
            Notification(
                notification_id=str(uuid.uuid4())[:12],
                kind=kind,
                title=title,
                body=body,
                metadata=metadata or {},
            )
        )
