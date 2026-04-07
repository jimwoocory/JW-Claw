from __future__ import annotations

from collections import Counter
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any

from .async_tasks import AsyncTaskService
from .queryable_store import QueryableStore, TaskQuery
from .replay import ReplayManager, ReplayResult


@dataclass
class ReplayCaseItem:
    case_id: str
    name: str
    expected_domain: str = ""
    expected_route_action: str = ""
    expected_output_contains: list[str] = field(default_factory=list)


@dataclass
class ReplayCaseCatalogSnapshot:
    total_cases: int = 0
    domain_counts: dict[str, int] = field(default_factory=dict)
    items: list[ReplayCaseItem] = field(default_factory=list)


@dataclass
class ReplayExecutionSnapshot:
    case_id: str
    success: bool = False
    actual_domain: str = ""
    actual_status: str = ""
    route_action: str = ""
    task_id: str = ""
    checks_passed: int = 0
    checks_failed: int = 0
    execution_time_ms: int = 0
    error: str = ""
    step_execution: dict[str, dict[str, Any]] = field(default_factory=dict)
    step_trace: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class InspectionOverviewSnapshot:
    replay_total_cases: int = 0
    replay_domain_counts: dict[str, int] = field(default_factory=dict)
    recent_task_total: int = 0
    recent_task_domain_counts: dict[str, int] = field(default_factory=dict)
    recent_task_status_counts: dict[str, int] = field(default_factory=dict)
    recent_async_total: int = 0
    recent_async_status_counts: dict[str, int] = field(default_factory=dict)
    recent_async_failure_counts: dict[str, int] = field(default_factory=dict)
    recent_async_history: list[dict[str, str]] = field(default_factory=list)


class InspectionReplayService:
    """Structured inspection/replay facade over replay and recent persisted tasks."""

    def __init__(
        self,
        replay_manager: ReplayManager,
        query_store: QueryableStore,
        async_tasks: AsyncTaskService | None = None,
    ):
        self.replay_manager = replay_manager
        self.query_store = query_store
        self.async_tasks = async_tasks

    def get_replay_case_catalog(self) -> ReplayCaseCatalogSnapshot:
        cases = self.replay_manager.list_cases()
        items = [
            ReplayCaseItem(
                case_id=case.get("case_id", ""),
                name=case.get("name", ""),
                expected_domain=case.get("expected_domain", ""),
                expected_route_action=(case.get("expected_route") or {}).get("action", ""),
                expected_output_contains=list(case.get("expected_output_contains", [])),
            )
            for case in cases
        ]
        domain_counts = Counter(item.expected_domain or "unspecified" for item in items)
        return ReplayCaseCatalogSnapshot(
            total_cases=len(items),
            domain_counts=dict(domain_counts),
            items=items,
        )

    async def run_case_snapshot(self, case_id: str) -> ReplayExecutionSnapshot:
        result = await self.replay_manager.run_case(case_id)
        return self._build_execution_snapshot(result)

    async def run_all_snapshot(self) -> list[ReplayExecutionSnapshot]:
        results = await self.replay_manager.run_all()
        return [self._build_execution_snapshot(result) for result in results]

    def get_inspection_overview(self, task_limit: int = 20) -> InspectionOverviewSnapshot:
        catalog = self.get_replay_case_catalog()
        tasks = self.query_store.query_tasks(TaskQuery(limit=task_limit))
        async_jobs = self.async_tasks.list_jobs(limit=task_limit) if self.async_tasks else []
        return InspectionOverviewSnapshot(
            replay_total_cases=catalog.total_cases,
            replay_domain_counts=dict(catalog.domain_counts),
            recent_task_total=len(tasks),
            recent_task_domain_counts=dict(Counter(task.domain for task in tasks)),
            recent_task_status_counts=dict(Counter(task.status.value for task in tasks)),
            recent_async_total=len(async_jobs),
            recent_async_status_counts=dict(Counter(job.status.value for job in async_jobs)),
            recent_async_failure_counts=dict(Counter(job.failure_kind or "none" for job in async_jobs if job.failure_kind)),
            recent_async_history=self._build_async_history(async_jobs, limit=task_limit),
        )

    @staticmethod
    def _build_execution_snapshot(result: ReplayResult) -> ReplayExecutionSnapshot:
        checks_passed = sum(1 for check in result.checks if check.get("passed"))
        checks_failed = sum(1 for check in result.checks if not check.get("passed"))
        task = result.actual_task
        metadata = getattr(task, "metadata", {}) if task else {}
        route_action = ""
        if result.actual_result:
            route_action = str(result.actual_result.metadata.get("route", ""))
        return ReplayExecutionSnapshot(
            case_id=result.case.case_id,
            success=result.success,
            actual_domain=(task.domain if task else ""),
            actual_status=(task.status.value if task else ""),
            route_action=route_action,
            task_id=(task.id if task else ""),
            checks_passed=checks_passed,
            checks_failed=checks_failed,
            execution_time_ms=result.execution_time_ms,
            error=result.error,
            step_execution=dict(metadata.get("step_execution", {}))
            if isinstance(metadata.get("step_execution", {}), dict)
            else {},
            step_trace=deepcopy(result.step_trace),
        )

    @staticmethod
    def _build_async_history(async_jobs: list, limit: int = 20) -> list[dict[str, str]]:
        history: list[dict[str, str]] = []
        for job in async_jobs:
            for entry in job.history:
                history.append(
                    {
                        "job_id": job.job_id,
                        "at": str(entry.get("at", "")),
                        "from_status": str(entry.get("from_status", "")),
                        "to_status": str(entry.get("to_status", "")),
                        "reason": str(entry.get("reason", "")),
                        "error": str(entry.get("error", "")),
                    }
                )
        history.sort(key=lambda item: item.get("at", ""), reverse=True)
        return history[:limit]
