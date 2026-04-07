from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Any

from .memory_store import MemoryEntry, MemoryStore
from .queryable_store import MemoryQuery, QueryableStore, TaskQuery
from .task_store import TaskStore


@dataclass
class OperationalTaskItem:
    task_id: str
    status: str
    domain: str
    intent: str
    category: str
    execution_mode: str
    followup: str = ""
    error: str = ""
    latest_log: str = ""


@dataclass
class OperationalMemoryItem:
    memory_id: str
    content: str
    importance: float
    tags: list[str] = field(default_factory=list)
    status: str = ""
    followup: str = ""


@dataclass
class TaskSummarySnapshot:
    title: str
    items: list[OperationalTaskItem] = field(default_factory=list)
    category_counts: dict[str, int] = field(default_factory=dict)
    priority_lines: list[str] = field(default_factory=list)
    next_step_hint: str = ""


@dataclass
class ContextMemorySnapshot:
    title: str
    items: list[OperationalTaskItem] = field(default_factory=list)
    deep_dive_hint: str = ""


@dataclass
class MemorySummarySnapshot:
    title: str
    items: list[OperationalMemoryItem] = field(default_factory=list)
    priority_lines: list[str] = field(default_factory=list)
    category_counts: dict[str, int] = field(default_factory=dict)
    status_counts: dict[str, int] = field(default_factory=dict)
    recommended_action: str = ""


@dataclass
class MemorySearchSnapshot:
    title: str
    items: list[OperationalMemoryItem] = field(default_factory=list)
    extension_hint: str = ""


@dataclass
class ProjectDashboardSnapshot:
    title: str
    matched_labels: list[str] = field(default_factory=list)
    label_counts: dict[str, int] = field(default_factory=dict)
    domain_counts: dict[str, int] = field(default_factory=dict)
    execution_counts: dict[str, int] = field(default_factory=dict)
    search_focuses: list[str] = field(default_factory=list)
    customer_focus: dict[str, int] = field(default_factory=dict)
    platform_focus: dict[str, int] = field(default_factory=dict)
    memory_status_counts: dict[str, int] = field(default_factory=dict)
    next_actions: dict[str, str] = field(default_factory=dict)
    recent_tasks: list[OperationalTaskItem] = field(default_factory=list)
    highlight_memories: list[OperationalMemoryItem] = field(default_factory=list)
    recommended_commands: list[str] = field(default_factory=list)


class OperationalQueryService:
    PLATFORM_KEYWORDS = {
        "小红书": ["小红书"],
        "抖音": ["抖音"],
        "微博": ["微博"],
        "知乎": ["知乎"],
        "视频号": ["视频号"],
        "B站": ["b站", "哔哩哔哩"],
    }

    def __init__(
        self,
        task_store: TaskStore,
        memory_store: MemoryStore,
        project_keywords: dict[str, list[str]],
    ):
        self.task_store = task_store
        self.memory_store = memory_store
        self.query_store = QueryableStore(task_store=task_store, memory_store=memory_store)
        self.project_keywords = project_keywords

    def get_task_summary_snapshot(self, limit: int = 10) -> TaskSummarySnapshot:
        tasks = self.query_store.query_tasks(TaskQuery(limit=limit))
        items = [self._build_task_item(task) for task in tasks]
        category_counts = Counter(item.category for item in items)
        return TaskSummarySnapshot(
            title="JW-Claw 任务列表",
            items=items,
            category_counts=dict(category_counts),
            priority_lines=self._build_priority_task_summary(tasks),
            next_step_hint="/oc2_project_context <客户> | /oc2_memory_search <关键词>",
        )

    def get_context_memory_snapshot(
        self,
        limit: int = 10,
        query: str | None = None,
    ) -> ContextMemorySnapshot:
        tasks = self.query_store.query_tasks(TaskQuery(limit=limit, text=query))
        title = "JW-Claw 上下文记忆"
        if query:
            title = f"{title} - 搜索: {query}"
        return ContextMemorySnapshot(
            title=title,
            items=[self._build_task_item(task) for task in tasks],
            deep_dive_hint=f"/oc2_memory_search {query or '新能源汽车'}",
        )

    def get_memory_summary_snapshot(self, limit: int = 20) -> MemorySummarySnapshot:
        memories = self.query_store.query_memories(MemoryQuery(limit=limit))
        items = [self._build_memory_item(memory) for memory in memories]
        category_counts = Counter()
        for memory in memories:
            for tag in getattr(memory, "tags", []) or ["未分类"]:
                category_counts[tag] += 1
        return MemorySummarySnapshot(
            title="JW-Claw 持久记忆",
            items=items,
            priority_lines=self._build_priority_memory_summary(memories),
            category_counts=dict(category_counts),
            status_counts=self.query_store.get_memory_status_counts(MemoryQuery(limit=limit)),
            recommended_action="/oc2_memory_search 柳州五菱 | /oc2_memory_search 小红书",
        )

    def search_memory_snapshot(self, query: str, limit: int = 10) -> MemorySearchSnapshot:
        results = self.query_store.query_memories(MemoryQuery(limit=limit, text=query))
        return MemorySearchSnapshot(
            title=f"JW-Claw 持久记忆搜索 - {query}",
            items=[self._build_memory_item(memory) for memory in results],
            extension_hint=f"/oc2_project_context {query} | /oc2_tasks",
        )

    def get_project_dashboard_snapshot(
        self,
        limit: int = 10,
        query: str | None = None,
    ) -> ProjectDashboardSnapshot:
        tasks = self.query_store.query_tasks(TaskQuery(limit=limit, text=query))
        memories = self.query_store.query_memories(MemoryQuery(limit=limit, text=query))
        corpus: list[str] = []
        corpus.extend(task.intent for task in tasks if task.intent)
        corpus.extend(memory.content for memory in memories if memory.content)

        title = "JW-Claw 客户项目上下文面板"
        if query:
            title = f"{title} - {query}"

        matched_labels = self.collect_keyword_labels(corpus)
        label_counts = self.collect_keyword_counts(corpus)
        domain_counts = Counter(task.domain for task in tasks)
        execution_counts = Counter(self.summarize_task_execution_mode(task) for task in tasks)
        customer_focus = self.collect_search_label_counts(tasks, labels=["柳州五菱", "柳汽东风"])
        platform_focus = self.collect_platform_focus_counts(tasks)

        recommended_commands = (
            [f"/oc2_memory_search {query}", "/oc2_tasks"]
            if query
            else ["/oc2_project_context 柳州五菱", "/oc2_memory_search 小红书"]
        )

        return ProjectDashboardSnapshot(
            title=title,
            matched_labels=matched_labels,
            label_counts=dict(label_counts),
            domain_counts=dict(domain_counts),
            execution_counts=dict(execution_counts),
            search_focuses=self.collect_opencli_search_focuses(tasks),
            customer_focus=dict(customer_focus),
            platform_focus=dict(platform_focus),
            memory_status_counts=self.query_store.get_memory_status_counts(MemoryQuery(limit=limit)),
            next_actions=self.build_next_action_suggestions(
                customer_focus=customer_focus,
                platform_focus=platform_focus,
                execution_counts=execution_counts,
            ),
            recent_tasks=[self._build_task_item(task) for task in tasks[:3]],
            highlight_memories=[self._build_memory_item(memory) for memory in memories[:3]],
            recommended_commands=recommended_commands,
        )

    def categorize_task(self, task: Any) -> str:
        intent = (task.intent or "").lower()
        mode = self.summarize_task_execution_mode(task)

        if mode == "opencli_fallback":
            return "技术回退"
        if any(keyword in intent for keyword in ["mt_copy", "mt_marketing", "mt_event", "mt_pr"]):
            return "内容生产"
        if any(keyword in intent for keyword in ["mtoc_news", "mtoc_hot", "mtoc_data", "mtoc_competitor"]):
            return "客户洞察"
        if any(keyword in intent for keyword in ["analytics", "分析", "报告", "data"]):
            return "分析复盘"
        return "通用执行"

    def infer_task_followup_focus(self, task: Any) -> str:
        command_text = " ".join(
            str(step.params.get("command", "")) for step in task.plan if step.tool == "opencli"
        ).lower()
        for label in ["小红书", "抖音", "微博", "知乎"]:
            if label.lower() in command_text:
                return label
        for label in ["柳州五菱", "柳汽东风", "新能源汽车"]:
            if label.lower() in command_text or label.lower() in (task.intent or "").lower():
                return label
        return "重点平台与客户关键词"

    def build_task_followup(self, task: Any) -> str:
        category = self.categorize_task(task)
        if category == "技术回退":
            return "检查 OpenCLI / Browser Bridge"
        if category == "客户洞察":
            return f"继续跟进 {self.infer_task_followup_focus(task)}"
        if category == "内容生产":
            return "补充多版本内容和发布角度"
        if category == "分析复盘":
            return "整理结论并补充关键指标"
        return ""

    def build_memory_followup(self, memory: MemoryEntry) -> str:
        content = (memory.content or "").lower()
        tags = {tag.lower() for tag in getattr(memory, "tags", [])}

        for label in ["小红书", "抖音", "微博", "知乎"]:
            if label.lower() in content:
                return f"继续跟进 {label} 平台反馈和高互动样本"

        if any(tag in tags for tag in ["柳州五菱", "柳汽东风", "新能源汽车"]) or any(
            keyword in content for keyword in ["柳州五菱", "柳汽东风", "新能源汽车"]
        ):
            for label in ["柳州五菱", "柳汽东风", "新能源汽车"]:
                if label.lower() in content or label.lower() in tags:
                    return f"围绕 {label} 补充最新客户情报和内容线索"
            return "补充客户项目最新情报"

        if any(tag in tags for tag in ["平台热点", "营销策划"]) or any(
            keyword in content for keyword in ["小红书", "抖音", "微博", "知乎"]
        ):
            return "继续跟进重点平台反馈和高互动样本"
        return "结合当前项目继续补充可复用洞察"

    def has_task_memory(self, task_id: str) -> bool:
        for memory in self.memory_store.list_memories(limit=200):
            if str(getattr(memory, "metadata", {}).get("from_task_id", "")) == task_id:
                return True
        return False

    def build_task_memory_content(self, task: Any, category: str, execution_mode: str) -> str:
        parts = [task.intent[:80]]
        if category:
            parts.append(f"分类: {category}")
        if execution_mode and execution_mode != "standard":
            parts.append(f"执行: {execution_mode}")
        if task.logs:
            latest_log = str(task.logs[-1]).strip()
            if latest_log:
                parts.append(f"最近进展: {latest_log[:80]}")
        if task.result:
            result_text = str(task.result).strip()
            if result_text:
                parts.append(f"结果摘要: {result_text[:100]}")
        return " | ".join(parts)

    @staticmethod
    def calculate_task_memory_importance(category: str, execution_mode: str) -> float:
        if execution_mode == "opencli_live":
            return 0.9
        if category == "客户洞察":
            return 0.85
        if category == "分析复盘":
            return 0.75
        return 0.7

    @staticmethod
    def summarize_task_execution_mode(task: Any) -> str:
        step_execution = getattr(task, "metadata", {}).get("step_execution", {})
        if isinstance(step_execution, dict):
            for details in step_execution.values():
                if not isinstance(details, dict):
                    continue
                tool = details.get("tool")
                status = details.get("status")
                if tool == "opencli" and status == "opencli_live":
                    return "opencli_live"
                if tool == "opencli" and status in {"web_fallback", "llm_fallback"}:
                    return "opencli_fallback"

        opencli_steps = [step for step in task.plan if step.tool == "opencli"]
        if not opencli_steps:
            return "standard"

        for step in opencli_steps:
            step_result = str(step.result or "")
            if "OpenCLI 实时搜索结果" in step_result:
                return "opencli_live"
            if "已回退到模板搜索结果" in step_result:
                return "opencli_fallback"
        return "opencli_planned"

    def collect_keyword_labels(self, texts: list[str]) -> list[str]:
        labels: list[str] = []
        joined = "\n".join(texts)
        for label, keywords in self.project_keywords.items():
            if any(keyword.lower() in joined.lower() for keyword in keywords):
                labels.append(label)
        return labels

    def collect_keyword_counts(self, texts: list[str]) -> Counter:
        counts: Counter = Counter()
        lowered_texts = [text.lower() for text in texts]
        for label, keywords in self.project_keywords.items():
            for text in lowered_texts:
                if any(keyword.lower() in text for keyword in keywords):
                    counts[label] += 1
        return counts

    def collect_opencli_search_focuses(self, tasks: list[Any]) -> list[str]:
        focuses: list[str] = []
        for command in self.extract_opencli_commands(tasks):
            focus = command
            if focus.startswith("google search "):
                focus = focus[len("google search "):]
            if focus not in focuses:
                focuses.append(focus[:80])
        return focuses

    def collect_search_label_counts(self, tasks: list[Any], labels: list[str]) -> Counter:
        command_text = "\n".join(self.extract_opencli_commands(tasks)).lower()
        counts: Counter = Counter()
        for label in labels:
            keywords = self.project_keywords.get(label, [])
            hits = sum(1 for keyword in keywords if keyword.lower() in command_text)
            if hits:
                counts[label] = hits
        return counts

    def collect_platform_focus_counts(self, tasks: list[Any]) -> Counter:
        command_text = "\n".join(self.extract_opencli_commands(tasks)).lower()
        counts: Counter = Counter()
        for label, keywords in self.PLATFORM_KEYWORDS.items():
            hits = sum(1 for keyword in keywords if keyword.lower() in command_text)
            if hits:
                counts[label] = hits
        return counts

    @staticmethod
    def extract_opencli_commands(tasks: list[Any]) -> list[str]:
        commands: list[str] = []
        for task in tasks:
            for step in task.plan:
                if step.tool != "opencli":
                    continue
                command = str(step.params.get("command", "")).strip()
                if command:
                    commands.append(command)
        return commands

    @staticmethod
    def build_next_action_suggestions(
        customer_focus: Counter,
        platform_focus: Counter,
        execution_counts: Counter,
    ) -> dict[str, str]:
        suggestions: dict[str, str] = {}
        if customer_focus:
            top_customer, _ = customer_focus.most_common(1)[0]
            if platform_focus:
                top_platforms = "、".join(label for label, _ in platform_focus.most_common(2))
                suggestions["insight"] = f"继续跟进 {top_customer} 在 {top_platforms} 的最新传播动向"
            else:
                suggestions["insight"] = f"继续补充 {top_customer} 的平台舆情与内容线索"

        if execution_counts.get("opencli_fallback"):
            suggestions["ops"] = "检查 OpenCLI 或 Browser Bridge 状态，优先恢复实时搜索"

        if "小红书" in platform_focus and "抖音" in platform_focus:
            suggestions["content"] = "对比小红书种草内容与抖音短视频话题，提炼统一传播主题"
        elif platform_focus:
            top_platform, _ = platform_focus.most_common(1)[0]
            suggestions["content"] = f"围绕 {top_platform} 补一轮高互动内容样本和竞品案例"

        if not suggestions and execution_counts.get("opencli_live"):
            suggestions["content"] = "继续扩展实时搜索关键词，补充竞品和媒体视角"
        return suggestions

    def _build_task_item(self, task: Any) -> OperationalTaskItem:
        return OperationalTaskItem(
            task_id=task.id,
            status=task.status.value,
            domain=task.domain,
            intent=task.intent,
            category=self.categorize_task(task),
            execution_mode=self.summarize_task_execution_mode(task),
            followup=self.build_task_followup(task),
            error=(task.error or "")[:100],
            latest_log=(str(task.logs[-1])[:100] if task.logs else ""),
        )

    def _build_memory_item(self, memory: MemoryEntry) -> OperationalMemoryItem:
        return OperationalMemoryItem(
            memory_id=memory.id,
            content=memory.content,
            importance=memory.importance,
            tags=list(memory.tags),
            status=self.memory_store.get_memory_status(memory),
            followup=self.build_memory_followup(memory),
        )

    def _build_priority_task_summary(self, tasks: list[Any]) -> list[str]:
        fallback_tasks = [task for task in tasks if self.categorize_task(task) == "技术回退"]
        insight_tasks = [task for task in tasks if self.categorize_task(task) == "客户洞察"]
        lines: list[str] = []
        if fallback_tasks:
            task = fallback_tasks[0]
            lines.append(
                f"技术回退待处理: {task.intent[:50]} | 建议: 检查 OpenCLI / Browser Bridge 连接"
            )
        if insight_tasks:
            task = insight_tasks[0]
            focus = self.infer_task_followup_focus(task)
            lines.append(f"高价值客户洞察: {task.intent[:50]} | 建议: 继续跟进 {focus}")
        return lines

    def _build_priority_memory_summary(self, memories: list[MemoryEntry]) -> list[str]:
        lines: list[str] = []
        customer_memory = next(
            (
                memory for memory in memories
                if any(tag in getattr(memory, "tags", []) for tag in ["柳州五菱", "柳汽东风", "新能源汽车"])
            ),
            None,
        )
        if customer_memory:
            lines.append(
                f"客户项目优先: {customer_memory.content[:40]} | 建议: {self.build_memory_followup(customer_memory)}"
            )

        platform_memory = next(
            (
                memory for memory in memories
                if any(tag in getattr(memory, "tags", []) for tag in ["平台热点", "营销策划"])
            ),
            None,
        )
        if platform_memory and platform_memory is not customer_memory:
            lines.append(
                f"平台热点优先: {platform_memory.content[:40]} | 建议: {self.build_memory_followup(platform_memory)}"
            )
        return lines
