import asyncio
import logging
import time
import uuid
from typing import Any

from .adapters.message_adapter import MessageAdapter
from .router import Router, RouteAction
from .planner import Planner, PlanContext
from .reviewer import ReviewPipeline, ReviewStage
from .executor import Executor
from .formatter import Formatter
from .profile_resolver import ProfileResolver
from .task_store import TaskStore
from .schemas.message import Message
from .schemas.task import TaskStatus
from .schemas.result import Result, ResultType

logger = logging.getLogger("jw_claw.engine")


class HarnessEngine:
    def __init__(self):
        self.adapter = MessageAdapter()
        self.router = Router()
        self.planner = Planner()
        self.executor = Executor()
        self.formatter = Formatter()
        self.reviewer = ReviewPipeline()
        self.profile_resolver = ProfileResolver()
        self.task_store = TaskStore()

        self._middleware_before: list = []
        self._middleware_after: list = []
        self._error_handlers: list = []
        self._task_created_handlers: list = []

        logger.info("JW-Claw Harness Engine v1.0 初始化完成")

    def set_llm_client(self, client) -> None:
        """Inject an LLMClient into the executor (e.g. one wired to AstrBot provider)."""
        self.executor.set_llm_client(client)

    def use_middleware(self, fn, position="before"):
        if position == "before":
            self._middleware_before.append(fn)
        else:
            self._middleware_after.append(fn)

    def on_error(self, handler_fn):
        self._error_handlers.append(handler_fn)

    def on_task_created(self, handler_fn):
        self._task_created_handlers.append(handler_fn)

    def remove_task_created_handler(self, handler_fn):
        if handler_fn in self._task_created_handlers:
            self._task_created_handlers.remove(handler_fn)

    async def process(self, raw_event: Any) -> Result:
        start_time = time.time()
        request_id = str(uuid.uuid4())[:12]

        try:
            message = self.adapter.adapt(raw_event)
            message.metadata["request_id"] = request_id

            for middleware in self._middleware_before:
                result = middleware(message)
                if isinstance(result, Result):
                    return result

            route_result = self.router.route(message)

            if route_result.action == RouteAction.BLOCK:
                result = Result()
                result.blocked(route_result.metadata.get("reason", "被路由规则拦截"))
                return result

            if route_result.action == RouteAction.CHAT and not message.is_command():
                return await self._handle_chat(message, route_result)

            plan_context = PlanContext(
                message=message,
                route=route_result,
                domain_config=self.profile_resolver.resolve(route_result.domain),
                available_tools=list(self.executor._tool_handlers.keys()),
            )

            task = self.planner.plan(plan_context)
            self.task_store.store(task)
            for handler in list(self._task_created_handlers):
                try:
                    handler(task, message, route_result)
                except Exception:
                    pass

            review_result, _ = self.reviewer.review(
                task,
                message,
                stage=ReviewStage.PRE_EXECUTION,
            )
            if review_result.result_type == ResultType.BLOCKED:
                return review_result

            execution_result = await self.executor.execute_task(task)
            execution_result.task_id = task.id

            task.transition(TaskStatus.REVIEWING)
            final_review, _ = self.reviewer.review(
                task,
                message,
                stage=ReviewStage.POST_EXECUTION,
            )
            if final_review.result_type == ResultType.BLOCKED:
                return final_review

            combined_review_notes = []
            for note in review_result.review_notes + final_review.review_notes:
                if note not in combined_review_notes:
                    combined_review_notes.append(note)
            if combined_review_notes:
                execution_result.review_notes.extend(combined_review_notes)

            formatted = self.formatter.format(execution_result, message)
            formatted.execution_time_ms = int((time.time() - start_time) * 1000)
            formatted.metadata["request_id"] = request_id
            formatted.metadata["domain"] = task.domain
            formatted.metadata["route"] = route_result.action.value

            for middleware in self._middleware_after:
                middleware(formatted, message, task)

            self.task_store.update(task)
            logger.info(f"[{request_id}] 处理完成: domain={task.domain}, status={task.status.value}, "
                        f"time={formatted.execution_time_ms}ms")
            return formatted

        except Exception as e:
            logger.error(f"[{request_id}] Engine 错误: {e}", exc_info=True)
            result = Result()
            result.failure(str(e), code="ENGINE_ERROR")

            for handler in self._error_handlers:
                try:
                    handler(e, result)
                except Exception:
                    pass

            return result

    async def process_batch(self, events: list[Any]) -> list[Result]:
        tasks = [self.process(event) for event in events]
        return await asyncio.gather(*tasks)

    async def _handle_chat(self, message: Message, route) -> Result:
        result = Result()
        content = f"""🤖 JW-Claw Harness Engine

你好！我是基于 Harness 架构的 AI 助手。

当前可用能力:
📢 **营销工具** - /mtoc_help 或 /mt_help 查看营销相关命令
🔧 **核心功能** - /oc_core 查看系统功能
📋 **帮助** - 输入任意命令查看详情

你的消息: {message.content[:100]}"""
        result.success(content)
        result.metadata["handler"] = "chat_fallback"
        return result

    def get_status(self) -> dict:
        return {
            "engine_version": "1.0.0",
            "adapter": "MessageAdapter",
            "router_rules_count": len(self.router.rules) + len(self.router._custom_rules),
            "domains_planned": list(self.planner._domain_planners.keys()),
            "tools_registered": list(self.executor._tool_handlers.keys()),
            "reviewers": [r.name for r in self.reviewer.reviewers],
            "tasks_total": self.task_store.count(),
            "tasks_active": self.task_store.count_active(),
        }

    def get_route_debug(self, raw_event: Any) -> dict:
        message = self.adapter.adapt(raw_event)
        route = self.router.route(message)
        return {
            "message": message.to_dict(),
            "route": route.to_dict(),
            "is_command": message.is_command(),
            "command_extract": message.extract_command() if message.is_command() else None,
        }
