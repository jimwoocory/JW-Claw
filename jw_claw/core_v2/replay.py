from __future__ import annotations

import json
import logging
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from .schemas.task import Task
from .schemas.result import Result

logger = logging.getLogger("jw_claw.replay")


@dataclass
class ReplayCase:
    case_id: str = ""
    name: str = ""
    description: str = ""
    input_message: dict = field(default_factory=dict)
    expected_route: dict | None = None
    expected_domain: str = ""
    expected_output_contains: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "case_id": self.case_id,
            "name": self.name,
            "description": self.description,
            "input_message": deepcopy(self.input_message),
            "expected_route": deepcopy(self.expected_route),
            "expected_domain": self.expected_domain,
            "expected_output_contains": list(self.expected_output_contains),
            "metadata": deepcopy(self.metadata),
            "created_at": self.created_at.isoformat(),
        }


@dataclass
class ReplayResult:
    case: ReplayCase
    success: bool = False
    actual_result: Result | None = None
    actual_task: Task | None = None
    execution_time_ms: int = 0
    checks: list[dict] = field(default_factory=list)
    error: str = ""
    step_trace: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "case_id": self.case.case_id,
            "name": self.case.name,
            "success": self.success,
            "execution_time_ms": self.execution_time_ms,
            "checks": deepcopy(self.checks),
            "error": self.error,
            "actual_result_type": self.actual_result.result_type.value if self.actual_result else None,
            "actual_domain": self.actual_task.domain if self.actual_task else None,
            "actual_status": self.actual_task.status.value if self.actual_task else None,
            "step_trace": deepcopy(self.step_trace),
        }


REPLAY_CASES_DIR = Path(__file__).parent.parent.parent / "tests" / "replay_cases"


class ReplayManager:
    def __init__(self, engine=None, cases_dir: Path | None = None):
        self.engine = engine
        self.cases_dir = cases_dir or REPLAY_CASES_DIR
        self.cases_dir.mkdir(parents=True, exist_ok=True)
        self._cases: dict[str, ReplayCase] = {}
        self._load_cases()

    def _load_cases(self):
        if not self.cases_dir.exists():
            return
        for file_path in self.cases_dir.glob("*.json"):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                case = ReplayCase(
                    case_id=data.get("case_id", file_path.stem),
                    name=data.get("name", ""),
                    description=data.get("description", ""),
                    input_message=data.get("input_message", {}),
                    expected_route=data.get("expected_route"),
                    expected_domain=data.get("expected_domain", ""),
                    expected_output_contains=data.get("expected_output_contains", []),
                    metadata=data.get("metadata", {}),
                )
                self._cases[case.case_id] = case
            except Exception as e:
                logger.warning(f"加载回放用例失败 {file_path}: {e}")

    def register_case(self, case: ReplayCase):
        stored_case = ReplayCase(
            case_id=case.case_id,
            name=case.name,
            description=case.description,
            input_message=deepcopy(case.input_message),
            expected_route=deepcopy(case.expected_route),
            expected_domain=case.expected_domain,
            expected_output_contains=list(case.expected_output_contains),
            metadata=deepcopy(case.metadata),
            created_at=case.created_at,
        )
        self._cases[case.case_id] = stored_case
        self._save_case(stored_case)

    def save_case_from_execution(self, name: str, raw_input: Any, result: Result, task: Task | None = None):
        import uuid
        case = ReplayCase(
            case_id=str(uuid.uuid4())[:12],
            name=name,
            input_message={"raw": str(raw_input)[:500]},
            expected_domain=task.domain if task else "",
            expected_output_contains=[result.content[:100]] if result.content else [],
        )
        self.register_case(case)
        return case

    async def run_case(self, case_id: str) -> ReplayResult:
        import time
        case = self._cases.get(case_id)
        if not case:
            return ReplayResult(case=ReplayCase(case_id=case_id), error=f"用例不存在: {case_id}")

        if not self.engine:
            return ReplayResult(case=case, error="未设置 Engine 实例")

        start_time = time.time()
        checks = []

        try:
            raw_input = self._build_engine_input(case.input_message)
            result = await self.engine.process(raw_input)
            elapsed_ms = int((time.time() - start_time) * 1000)

            task = None
            if result.task_id:
                task = self.engine.task_store.get(result.task_id)

            if case.expected_domain:
                actual_domain = task.domain if task else ""
                passed = actual_domain == case.expected_domain
                checks.append({
                    "check": "domain_match",
                    "expected": case.expected_domain,
                    "actual": actual_domain,
                    "passed": passed,
                })

            if case.expected_output_contains:
                content = result.content or ""
                for expected in case.expected_output_contains:
                    found = expected in content
                    checks.append({
                        "check": "output_contains",
                        "expected": expected,
                        "found": found,
                        "passed": found,
                    })

            if case.expected_route:
                route_action = result.metadata.get("route", "")
                passed = route_action == case.expected_route.get("action", "")
                checks.append({
                    "check": "route_match",
                    "expected": case.expected_route.get("action"),
                    "actual": route_action,
                    "passed": passed,
                })

            all_passed = all(c.get("passed", False) for c in checks) if checks else result.is_ok()

            return ReplayResult(
                case=case,
                success=all_passed,
                actual_result=result,
                actual_task=task,
                execution_time_ms=elapsed_ms,
                checks=checks,
                step_trace=self._build_step_trace(task),
            )

        except Exception as e:
            return ReplayResult(
                case=case,
                success=False,
                execution_time_ms=int((time.time() - start_time) * 1000),
                error=str(e),
            )

    async def run_all(self) -> list[ReplayResult]:
        results = []
        for case_id in self._cases:
            result = await self.run_case(case_id)
            results.append(result)
        return results

    def list_cases(self) -> list[dict]:
        return [c.to_dict() for c in self._cases.values()]

    @staticmethod
    def _build_engine_input(input_message: dict) -> Any:
        if not isinstance(input_message, dict):
            return {"content": str(input_message)}

        if "raw" in input_message:
            raw = input_message.get("raw")
            if isinstance(raw, dict):
                return raw
            return {"content": str(raw)}

        if any(key in input_message for key in ("content", "message", "text")):
            return input_message

        return {"content": str(input_message)}

    def _save_case(self, case: ReplayCase):
        try:
            file_path = self.cases_dir / f"{case.case_id}.json"
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(case.to_dict(), f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"保存回放用例失败: {e}")

    @staticmethod
    def _build_step_trace(task: Task | None) -> list[dict]:
        if not task:
            return []

        metadata = dict(getattr(task, "metadata", {}) or {})
        step_execution = metadata.get("step_execution", {})
        trace: list[dict] = []
        for step in getattr(task, "plan", []):
            details = step_execution.get(str(step.step_id), {}) if isinstance(step_execution, dict) else {}
            trace.append(
                {
                    "step_id": step.step_id,
                    "action": step.action,
                    "tool": step.tool,
                    "status": step.status.value,
                    "error": step.error or "",
                    "result_preview": str(step.result or "")[:200],
                    "execution": deepcopy(details) if isinstance(details, dict) else {},
                }
            )
        return trace
