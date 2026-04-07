from __future__ import annotations

from dataclasses import dataclass, field

from .async_tasks import AsyncJobStatus, AsyncTaskService
from .notifications import NotificationCenter
from .scheduled_tasks import ScheduleStatus, ScheduledTaskService
from .inspection_replay import (
    InspectionOverviewSnapshot,
    InspectionReplayService,
    ReplayCaseCatalogSnapshot,
)
from .operational_queries import (
    ContextMemorySnapshot,
    MemorySummarySnapshot,
    OperationalQueryService,
    ProjectDashboardSnapshot,
    TaskSummarySnapshot,
)


@dataclass
class DashboardOverviewSnapshot:
    task_summary: TaskSummarySnapshot
    memory_summary: MemorySummarySnapshot
    project_dashboard: ProjectDashboardSnapshot
    inspection_overview: InspectionOverviewSnapshot
    async_summary: "AsyncJobSummarySnapshot"
    schedule_summary: "ScheduleSummarySnapshot"
    notification_summary: "NotificationSummarySnapshot"


@dataclass
class AsyncJobItem:
    job_id: str
    status: str
    task_id: str = ""
    result_type: str = ""
    attempts: int = 0
    error: str = ""
    result_preview: str = ""
    task_status: str = ""
    current_step: str = ""
    completed_steps: int = 0
    total_steps: int = 0
    failure_kind: str = ""
    suggested_action: str = ""


@dataclass
class AsyncJobSummarySnapshot:
    title: str
    items: list[AsyncJobItem] = field(default_factory=list)
    status_counts: dict[str, int] = field(default_factory=dict)
    next_step_hint: str = ""


@dataclass
class AsyncJobDetailSnapshot:
    title: str
    job: AsyncJobItem | None = None
    metadata: dict[str, str] = field(default_factory=dict)
    raw_event_preview: str = ""
    history: list[dict[str, str]] = field(default_factory=list)
    next_step_hint: str = ""


@dataclass
class DashboardWorkspaceSnapshot:
    task_summary: TaskSummarySnapshot
    context_memory: ContextMemorySnapshot
    project_dashboard: ProjectDashboardSnapshot
    memory_summary: MemorySummarySnapshot
    inspection_overview: InspectionOverviewSnapshot
    replay_catalog: ReplayCaseCatalogSnapshot
    async_summary: AsyncJobSummarySnapshot
    schedule_summary: "ScheduleSummarySnapshot"
    notification_summary: "NotificationSummarySnapshot"
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class ScheduleItem:
    schedule_id: str
    command_name: str
    prompt: str = ""
    interval_minutes: int = 0
    status: str = ""
    run_count: int = 0


@dataclass
class ScheduleSummarySnapshot:
    title: str
    items: list[ScheduleItem] = field(default_factory=list)
    status_counts: dict[str, int] = field(default_factory=dict)


@dataclass
class NotificationItem:
    notification_id: str
    kind: str
    title: str
    body: str = ""


@dataclass
class NotificationSummarySnapshot:
    title: str
    items: list[NotificationItem] = field(default_factory=list)


class DashboardAPIService:
    """Unified structured dashboard facade over operational and inspection snapshots."""

    def __init__(
        self,
        operational_queries: OperationalQueryService,
        inspection_replay: InspectionReplayService,
        async_tasks: AsyncTaskService | None = None,
        schedules: ScheduledTaskService | None = None,
        notifications: NotificationCenter | None = None,
    ):
        self.operational_queries = operational_queries
        self.inspection_replay = inspection_replay
        self.async_tasks = async_tasks
        self.schedules = schedules
        self.notifications = notifications

    def get_overview_snapshot(self, task_limit: int = 10, memory_limit: int = 10) -> DashboardOverviewSnapshot:
        return DashboardOverviewSnapshot(
            task_summary=self.operational_queries.get_task_summary_snapshot(limit=task_limit),
            memory_summary=self.operational_queries.get_memory_summary_snapshot(limit=memory_limit),
            project_dashboard=self.operational_queries.get_project_dashboard_snapshot(limit=task_limit),
            inspection_overview=self.inspection_replay.get_inspection_overview(task_limit=task_limit),
            async_summary=self.get_async_job_summary_snapshot(limit=task_limit),
            schedule_summary=self.get_schedule_summary_snapshot(limit=task_limit),
            notification_summary=self.get_notification_summary_snapshot(limit=task_limit),
        )

    def get_workspace_snapshot(
        self,
        query: str | None = None,
        task_limit: int = 10,
        memory_limit: int = 10,
    ) -> DashboardWorkspaceSnapshot:
        return DashboardWorkspaceSnapshot(
            task_summary=self.operational_queries.get_task_summary_snapshot(limit=task_limit),
            context_memory=self.operational_queries.get_context_memory_snapshot(limit=task_limit, query=query),
            project_dashboard=self.operational_queries.get_project_dashboard_snapshot(limit=task_limit, query=query),
            memory_summary=self.operational_queries.get_memory_summary_snapshot(limit=memory_limit),
            inspection_overview=self.inspection_replay.get_inspection_overview(task_limit=task_limit),
            replay_catalog=self.inspection_replay.get_replay_case_catalog(),
            async_summary=self.get_async_job_summary_snapshot(limit=task_limit),
            schedule_summary=self.get_schedule_summary_snapshot(limit=task_limit),
            notification_summary=self.get_notification_summary_snapshot(limit=task_limit),
            metadata={
                "query": query or "",
                "task_limit": str(task_limit),
                "memory_limit": str(memory_limit),
                "dashboard_contract_version": "dashboard.v1",
            },
        )

    def get_async_job_summary_snapshot(
        self,
        limit: int = 10,
        status: AsyncJobStatus | None = None,
    ) -> AsyncJobSummarySnapshot:
        if not self.async_tasks:
            return AsyncJobSummarySnapshot(
                title="JW-Claw 异步任务",
                next_step_hint="异步任务服务未接入",
            )

        status_counts = self.async_tasks.get_status()
        jobs = self.async_tasks.list_jobs(limit=limit, status=status)
        items = [
            AsyncJobItem(
                job_id=job.job_id,
                status=job.status.value,
                task_id=job.task_id,
                result_type=job.result_type,
                attempts=job.attempts,
                error=job.error,
                result_preview=job.result_content[:120],
                task_status=str(job.metadata.get("task_status", "")),
                current_step=str(job.metadata.get("current_step", "")),
                completed_steps=int(job.metadata.get("completed_steps", 0)),
                total_steps=int(job.metadata.get("total_steps", 0)),
                failure_kind=job.failure_kind,
                suggested_action=job.suggested_action,
            )
            for job in jobs
        ]
        return AsyncJobSummarySnapshot(
            title="JW-Claw 异步任务",
            items=items,
            status_counts={
                "queued": status_counts["jobs_queued"],
                "running": status_counts["jobs_running"],
                "completed": status_counts["jobs_completed"],
                "failed": status_counts["jobs_failed"],
            },
            next_step_hint="提交异步任务后，可通过 dashboard/bridge 观察执行状态",
        )

    def get_schedule_summary_snapshot(self, limit: int = 10) -> ScheduleSummarySnapshot:
        if not self.schedules:
            return ScheduleSummarySnapshot(title="JW-Claw 计划任务")
        items = self.schedules.list_schedules(limit=limit)
        return ScheduleSummarySnapshot(
            title="JW-Claw 计划任务",
            items=[
                ScheduleItem(
                    schedule_id=item.schedule_id,
                    command_name=item.command_name,
                    prompt=item.prompt,
                    interval_minutes=item.interval_minutes,
                    status=item.status.value,
                    run_count=item.run_count,
                )
                for item in items
            ],
            status_counts={
                "active": len([item for item in items if item.status == ScheduleStatus.ACTIVE]),
                "paused": len([item for item in items if item.status == ScheduleStatus.PAUSED]),
            },
        )

    def get_notification_summary_snapshot(self, limit: int = 10) -> NotificationSummarySnapshot:
        if not self.notifications:
            return NotificationSummarySnapshot(title="JW-Claw 通知回执")
        items = self.notifications.list_recent(limit=limit)
        return NotificationSummarySnapshot(
            title="JW-Claw 通知回执",
            items=[
                NotificationItem(
                    notification_id=item.notification_id,
                    kind=item.kind,
                    title=item.title,
                    body=item.body,
                )
                for item in items
            ],
        )

    def get_async_job_detail_snapshot(self, job_id: str) -> AsyncJobDetailSnapshot:
        if not self.async_tasks:
            return AsyncJobDetailSnapshot(
                title=f"JW-Claw 异步任务详情 - {job_id}",
                next_step_hint="异步任务服务未接入",
            )

        job = self.async_tasks.get_job(job_id)
        if not job:
            return AsyncJobDetailSnapshot(
                title=f"JW-Claw 异步任务详情 - {job_id}",
                next_step_hint="未找到对应异步任务",
            )

        item = AsyncJobItem(
            job_id=job.job_id,
            status=job.status.value,
            task_id=job.task_id,
            result_type=job.result_type,
            attempts=job.attempts,
            error=job.error,
            result_preview=job.result_content[:120],
            task_status=str(job.metadata.get("task_status", "")),
            current_step=str(job.metadata.get("current_step", "")),
            completed_steps=int(job.metadata.get("completed_steps", 0)),
            total_steps=int(job.metadata.get("total_steps", 0)),
            failure_kind=job.failure_kind,
            suggested_action=job.suggested_action,
        )
        return AsyncJobDetailSnapshot(
            title=f"JW-Claw 异步任务详情 - {job_id}",
            job=item,
            metadata={
                key: str(value)
                for key, value in job.metadata.items()
                if key not in {"async_job_id"}
            },
            raw_event_preview=str(job.raw_event)[:240],
            history=[
                {
                    "at": str(entry.get("at", "")),
                    "from_status": str(entry.get("from_status", "")),
                    "to_status": str(entry.get("to_status", "")),
                    "reason": str(entry.get("reason", "")),
                    "error": str(entry.get("error", "")),
                }
                for entry in job.history
            ],
            next_step_hint="失败任务可使用 retry，取消任务可使用 resume",
        )
