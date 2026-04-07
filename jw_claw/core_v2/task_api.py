from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .async_tasks import AsyncTaskService
from .dashboard_api import DashboardAPIService
from .engine import HarnessEngine
from .schemas.result import Result


@dataclass
class TaskSubmission:
    mode: str
    task_id: str = ""
    job_id: str = ""
    status: str = ""
    result: Result | None = None


class TaskAPIService:
    def __init__(
        self,
        engine: HarnessEngine,
        async_tasks: AsyncTaskService,
        dashboard: DashboardAPIService,
    ):
        self.engine = engine
        self.async_tasks = async_tasks
        self.dashboard = dashboard

    async def submit_sync(self, raw_event: dict[str, Any]) -> TaskSubmission:
        result = await self.engine.process(raw_event)
        return TaskSubmission(
            mode="sync",
            task_id=result.task_id or "",
            status=result.result_type.value,
            result=result,
        )

    async def submit_async(self, raw_event: dict[str, Any], metadata: dict | None = None) -> TaskSubmission:
        job = self.async_tasks.submit(raw_event, metadata=metadata)
        await self.async_tasks.start_worker()
        return TaskSubmission(
            mode="async",
            job_id=job.job_id,
            status=job.status.value,
        )
