from __future__ import annotations

import uuid
from dataclasses import dataclass, field

from .router import RouteResult, RouteAction
from .schemas.message import Message
from .schemas.task import Task, TaskStatus, PlanStep

STEP_TOOL_CONTRACTS: dict[str, dict[str, list[str]]] = {
    "opencli": {"required": ["command"]},
    "web_search": {"required": ["query"]},
    "analyze_and_generate": {"required": ["data_ref", "template"]},
    "analysis": {"required": []},
    "llm": {"required": []},
    "template": {"required": []},
}

STEP_REFERENCE_PARAMS = {"data_ref", "context_ref"}


@dataclass
class PlanContext:
    message: Message = None
    route: RouteResult = None
    domain_config: dict = field(default_factory=dict)
    available_tools: list[str] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)


class Planner:
    AUTOMOTIVE_KEYWORDS = [
        "柳州五菱",
        "五菱",
        "上汽通用五菱",
        "柳汽东风",
        "柳汽",
        "东风柳汽",
        "东风风行",
        "比亚迪",
        "新能源汽车",
        "新车",
        "车企",
        "销量",
    ]

    PLATFORM_HINTS = ["小红书", "抖音", "微博", "知乎"]

    def __init__(self):
        self._domain_planners = {}
        self._register_builtin_planners()

    def _register_builtin_planners(self):
        self._domain_planners["marketing"] = self._plan_marketing
        self._domain_planners["general"] = self._plan_general
        self._domain_planners["support"] = self._plan_general

    def register_domain_planner(self, domain: str, planner_fn):
        self._domain_planners[domain] = planner_fn

    def plan(self, context: PlanContext) -> Task:
        task = Task(
            id=str(uuid.uuid4())[:12],
            parent_message_id=context.message.id if context.message else "",
            domain=context.route.domain if context.route else "general",
            intent=self._extract_intent(context),
            status=TaskStatus.PENDING,
        )
        task.add_log(f"开始规划任务: {task.intent}")

        domain = task.domain
        planner_fn = self._domain_planners.get(domain, self._plan_general)
        plan_steps = planner_fn(context, task)
        self._validate_plan_steps(plan_steps)
        task.plan = plan_steps
        task.metadata["plan_contract_version"] = "planner.v1"
        task.metadata["plan_tools"] = [step.tool for step in plan_steps]
        task.transition(TaskStatus.PLANNING)
        task.add_log(f"规划完成，共 {len(plan_steps)} 个步骤")
        return task

    def _extract_intent(self, context: PlanContext) -> str:
        msg = context.message
        route = context.route
        if not msg:
            return "unknown"

        if route and route.action == RouteAction.DIRECT_COMMAND:
            return f"command:{route.target}"

        content = (msg.content or "")[:100]
        cmd, arg = msg.extract_command()
        if cmd and arg:
            return f"{cmd}:{arg}"
        elif cmd:
            return f"{cmd}"
        return content

    def _plan_marketing(self, context: PlanContext, task: Task) -> list[PlanStep]:
        msg = context.message
        cmd, arg = msg.extract_command() if msg else (None, None)
        raw_text = msg.content if msg else ""
        steps = []

        marketing_commands = {
            "mtoc_hot": self._steps_hot_topic,
            "mtoc_competitor": self._steps_competitor,
            "mtoc_news": self._steps_news,
            "mtoc_data": self._steps_data_analysis,
            "mt_marketing": self._steps_marketing_plan,
            "mt_copy": self._steps_copywriting,
            "mt_event": self._steps_event_plan,
            "mt_pr": self._steps_pr_management,
            "mt_analytics": self._steps_analytics,
        }

        if cmd in marketing_commands:
            steps = marketing_commands[cmd](arg, task)
        else:
            steps = self._steps_marketing_generic(arg or raw_text, task)

        return steps

    def _steps_hot_topic(self, topic, task) -> list[PlanStep]:
        """2 steps: parallel search → analyze_and_generate (1 LLM call)."""
        topic = topic or "AI人工智能"
        return [
            self._make_step(
                step_id=1,
                action="search_hot_topics",
                tool="opencli",
                params={
                    "command": self._build_opencli_marketing_search(topic, purpose="hot"),
                    "timeout": 20,
                    "fallback_query": topic,
                    "fallback_sources": ["google", "xiaohongshu", "douyin", "weibo"],
                },
                description=f"搜索热点话题: {topic}",
            ),
            self._make_step(
                step_id=2,
                action="analyze_and_generate_plan",
                tool="analyze_and_generate",
                params={"data_ref": "step_1", "template": "hot_topic_marketing", "topic": topic},
                depends_on=[1],
                description="分析数据 + 生成热点营销方案",
            ),
        ]

    def _steps_competitor(self, brand, task) -> list[PlanStep]:
        """2 steps: parallel search → analyze_and_generate (1 LLM call)."""
        brand = brand or "竞品"
        return [
            self._make_step(
                step_id=1,
                action="collect_competitor_info",
                tool="opencli",
                params={
                    "command": self._build_opencli_marketing_search(brand, purpose="competitor"),
                    "timeout": 20,
                    "fallback_query": brand,
                    "fallback_sources": ["google", "wikipedia"],
                },
                description=f"收集竞品信息: {brand}",
            ),
            self._make_step(
                step_id=2,
                action="analyze_and_generate_strategy",
                tool="analyze_and_generate",
                params={"data_ref": "step_1", "template": "competitor_strategy", "topic": brand},
                depends_on=[1],
                description="分析数据 + 生成竞品应对策略",
            ),
        ]

    def _steps_news(self, keyword, task) -> list[PlanStep]:
        """2 steps: parallel search → analyze_and_generate (1 LLM call)."""
        keyword = keyword or "行业动态"
        return [
            self._make_step(
                step_id=1,
                action="search_news",
                tool="opencli",
                params={
                    "command": self._build_opencli_marketing_search(keyword, purpose="news"),
                    "timeout": 20,
                    "fallback_query": keyword,
                    "fallback_sources": ["google_news", "reuters"],
                },
                description=f"搜索行业新闻: {keyword}",
            ),
            self._make_step(
                step_id=2,
                action="analyze_and_generate_news",
                tool="analyze_and_generate",
                params={"data_ref": "step_1", "template": "news_marketing", "topic": keyword},
                depends_on=[1],
                description="分析数据 + 生成新闻营销方案",
            ),
        ]

    def _steps_data_analysis(self, topic, task) -> list[PlanStep]:
        """2 steps: parallel search → analyze_and_generate (1 LLM call)."""
        topic = topic or "市场数据"
        return [
            self._make_step(
                step_id=1,
                action="collect_data",
                tool="opencli",
                params={
                    "command": self._build_opencli_marketing_search(topic, purpose="data"),
                    "timeout": 20,
                    "fallback_query": topic,
                    "fallback_sources": ["google", "industry_reports"],
                },
                description=f"收集市场数据: {topic}",
            ),
            self._make_step(
                step_id=2,
                action="analyze_and_generate_report",
                tool="analyze_and_generate",
                params={"data_ref": "step_1", "template": "data_report", "topic": topic},
                depends_on=[1],
                description="分析数据 + 生成市场报告",
            ),
        ]

    def _steps_marketing_plan(self, prompt, task) -> list[PlanStep]:
        """1 step: direct full-prompt LLM call."""
        return [
            self._make_step(
                step_id=1,
                action="generate_marketing_plan",
                tool="llm",
                params={"template": "full_marketing_plan", "input": prompt or ""},
                description="生成完整营销方案",
            ),
        ]

    def _steps_copywriting(self, prompt, task) -> list[PlanStep]:
        """1 step: direct full-prompt LLM call."""
        return [
            self._make_step(
                step_id=1,
                action="generate_copies",
                tool="llm",
                params={"template": "multi_version_copy", "input": prompt or ""},
                description="生成多版本文案",
            ),
        ]

    def _steps_event_plan(self, prompt, task) -> list[PlanStep]:
        """1 step: direct full-prompt LLM call."""
        return [
            self._make_step(
                step_id=1,
                action="generate_event_plan",
                tool="llm",
                params={"template": "event_plan", "input": prompt or ""},
                description="生成活动策划案",
            ),
        ]

    def _steps_pr_management(self, prompt, task) -> list[PlanStep]:
        """1 step: direct full-prompt LLM call."""
        return [
            self._make_step(
                step_id=1,
                action="generate_pr_content",
                tool="llm",
                params={"template": "pr_material", "input": prompt or ""},
                description="生成公关材料",
            ),
        ]

    def _steps_analytics(self, prompt, task) -> list[PlanStep]:
        """1 step: direct full-prompt LLM call."""
        return [
            self._make_step(
                step_id=1,
                action="generate_analytics_report",
                tool="llm",
                params={"template": "analytics_report", "input": prompt or ""},
                description="生成分析报告",
            ),
        ]

    def _steps_marketing_generic(self, arg, task) -> list[PlanStep]:
        """1 step: direct full-prompt LLM call."""
        return [
            self._make_step(
                step_id=1,
                action="marketing_response",
                tool="llm",
                params={"template": "marketing_response", "input": arg or ""},
                description="生成营销回复",
            ),
        ]

    def _plan_general(self, context: PlanContext, task: Task) -> list[PlanStep]:
        return [
            self._make_step(
                step_id=1,
                action="process",
                tool="llm",
                params={"input": context.message.content if context.message else ""},
                description="处理通用请求",
            ),
        ]

    def _make_step(
        self,
        step_id: int,
        action: str,
        tool: str,
        params: dict | None = None,
        description: str = "",
        depends_on: list[int] | None = None,
    ) -> PlanStep:
        step = PlanStep(
            step_id=step_id,
            action=action,
            tool=tool,
            params=params or {},
            description=description,
            depends_on=depends_on or [],
        )
        self._validate_step_contract(step)
        return step

    def _validate_plan_steps(self, steps: list[PlanStep]) -> None:
        seen_ids: set[int] = set()
        all_step_ids = {step.step_id for step in steps}
        for step in steps:
            if step.step_id in seen_ids:
                raise ValueError(f"重复的 step_id: {step.step_id}")
            seen_ids.add(step.step_id)
            self._validate_step_contract(step)
            for dep in step.depends_on:
                if dep not in all_step_ids:
                    raise ValueError(f"步骤 {step.step_id} 依赖不存在的步骤: {dep}")

    def _validate_step_contract(self, step: PlanStep) -> None:
        contract = STEP_TOOL_CONTRACTS.get(step.tool, {"required": []})
        missing = [
            key for key in contract.get("required", [])
            if step.params.get(key) in (None, "")
        ]
        if missing:
            raise ValueError(f"步骤 {step.step_id} 缺少参数: {', '.join(missing)}")

        for key in STEP_REFERENCE_PARAMS:
            value = step.params.get(key)
            if isinstance(value, str) and value.startswith("step_"):
                suffix = value.replace("step_", "", 1)
                if not suffix.isdigit():
                    raise ValueError(f"步骤 {step.step_id} 的引用参数无效: {key}={value}")

    @staticmethod
    def _build_opencli_wikipedia_search(query: str) -> str:
        safe = query.strip().replace('"', '').replace("'", "")[:80]
        return f"wikipedia search {safe}"

    def _build_opencli_marketing_search(self, query: str, purpose: str) -> str:
        """
        Select the best opencli command for the given purpose.

        Verified working commands (no browser extension required):
          hot        → hackernews top --limit 5   (real-time trending topics)
          news       → google news --limit 5       (real-time RSS headlines)
          data       → wikipedia search {query}    (factual background, topic-specific)
          competitor → wikipedia search {query}    (factual background, topic-specific)

        google search requires a browser extension and is NOT used here.
        """
        safe_query = query.strip().replace('"', '').replace("'", "")[:80]
        if not safe_query:
            safe_query = "行业动态"

        if purpose == "hot":
            return "hackernews top --limit 5"

        if purpose == "news":
            return "google news --limit 5"

        # data and competitor: wikipedia gives topic-specific factual content
        return self._build_opencli_wikipedia_search(safe_query)

    def _is_automotive_query(self, query: str) -> bool:
        lowered = (query or "").lower()
        return any(keyword.lower() in lowered for keyword in self.AUTOMOTIVE_KEYWORDS)
