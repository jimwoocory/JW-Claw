import asyncio
import logging
import time
from typing import Any, Optional

from .capabilities import LLMCapability, SearchCapability
from .schemas.task import Task, TaskStatus, PlanStep
from .schemas.result import Result, ResultType
from .llm_client import LLMClient, MARKETING_SYSTEM_PROMPT
from .planner import STEP_TOOL_CONTRACTS
from .prompt_loader import get_prompt_loader
from .capability_contracts import CapabilityMode, capability_success_metadata
from jw_claw.tools.base import ToolResult

logger = logging.getLogger("jw_claw.executor")

class ToolExecutionError(Exception):
    pass


class Executor:
    def __init__(self, llm_client: Optional[LLMClient] = None):
        self._tool_handlers = {}
        self.llm_capability = LLMCapability(llm_client)
        self.search_capability = SearchCapability()
        self._register_builtin_tools()

    @property
    def llm(self) -> LLMClient:
        return self.llm_capability.client

    def set_llm_client(self, client: LLMClient) -> None:
        """Inject a custom LLM client (e.g. one wired to AstrBot context)."""
        self.llm_capability.set_client(client)

    def _register_builtin_tools(self):
        self._tool_handlers["llm"] = self._exec_llm
        self._tool_handlers["web_search"] = self._exec_web_search
        self._tool_handlers["analysis"] = self._exec_analysis
        self._tool_handlers["template"] = self._exec_template
        self._tool_handlers["opencli"] = self._exec_opencli
        self._tool_handlers["analyze_and_generate"] = self._exec_analyze_and_generate

    def register_tool(self, name: str, handler):
        self._tool_handlers[name] = handler

    async def execute_task(self, task: Task) -> Result:
        """
        Wave-based parallel executor.
        Each wave contains all steps whose dependencies are already resolved.
        Steps within the same wave run concurrently via asyncio.gather.
        """
        start_time = time.time()
        task.transition(TaskStatus.EXECUTING)

        try:
            results_map: dict[int, Any] = {}
            remaining = list(task.plan)

            while remaining:
                # collect steps whose deps are all satisfied
                wave = [
                    s for s in remaining
                    if not s.depends_on or all(d in results_map for d in s.depends_on)
                ]
                if not wave:
                    # circular or unresolvable deps — mark remaining as failed
                    for s in remaining:
                        s.status = TaskStatus.FAILED
                        s.error = "依赖无法满足（可能存在循环依赖）"
                    break

                for s in wave:
                    remaining.remove(s)
                    s.status = TaskStatus.EXECUTING
                    task.add_log(f"执行步骤 {s.step_id}: {s.action}")

                if len(wave) == 1:
                    # single step — no overhead
                    s = wave[0]
                    try:
                        s.result, step_details = await self._execute_step_with_details(s, results_map)
                        s.status = TaskStatus.COMPLETED
                        results_map[s.step_id] = s.result
                        self._store_step_execution_details(task, s, step_details)
                        task.add_log(f"步骤 {s.step_id} 完成")
                    except Exception as exc:
                        s.status = TaskStatus.FAILED
                        s.error = str(exc)
                        task.add_log(f"步骤 {s.step_id} 失败: {exc}")
                else:
                    # parallel wave
                    logger.info("并行执行 %d 个步骤: %s", len(wave), [s.step_id for s in wave])
                    wave_results = await asyncio.gather(
                        *[self._execute_step_with_details(s, results_map) for s in wave],
                        return_exceptions=True,
                    )
                    for s, res in zip(wave, wave_results):
                        if isinstance(res, Exception):
                            s.status = TaskStatus.FAILED
                            s.error = str(res)
                            task.add_log(f"步骤 {s.step_id} 失败: {res}")
                        else:
                            s.result, step_details = res
                            s.status = TaskStatus.COMPLETED
                            results_map[s.step_id] = s.result
                            self._store_step_execution_details(task, s, step_details)
                            task.add_log(f"步骤 {s.step_id} 完成")

            execution_time_ms = int((time.time() - start_time) * 1000)

            failed_steps = [s for s in task.plan if s.status == TaskStatus.FAILED]
            if failed_steps:
                task.transition(TaskStatus.FAILED)
                task.error = "; ".join([s.error or "未知错误" for s in failed_steps])
                result_obj = Result()
                result_obj.failure(task.error, code="EXECUTION_FAILED")
                result_obj.execution_time_ms = execution_time_ms
                result_obj.task_id = task.id
                return result_obj

            task.transition(TaskStatus.COMPLETED)
            result_obj = Result()
            result_obj.success(self._format_final_output(results_map, task))
            result_obj.execution_time_ms = execution_time_ms
            result_obj.task_id = task.id
            return result_obj

        except Exception as e:
            task.transition(TaskStatus.FAILED)
            task.error = str(e)
            result_obj = Result()
            result_obj.failure(str(e), code="EXECUTION_ERROR")
            result_obj.task_id = task.id
            return result_obj

    async def _execute_step(self, step: PlanStep, context: dict[str, Any]) -> Any:
        output, _ = await self._execute_step_with_details(step, context)
        return output

    async def _execute_step_with_details(self, step: PlanStep, context: dict[str, Any]) -> tuple[Any, dict]:
        handler = self._tool_handlers.get(step.tool)
        if not handler:
            raise ToolExecutionError(f"未知的工具: {step.tool}")
        self._validate_step_params(step)
        params = dict(step.params)
        for key, value in params.items():
            if isinstance(value, str) and value.startswith("step_"):
                ref_id = int(value.replace("step_", ""))
                params[key] = context.get(ref_id)
        if asyncio.iscoroutinefunction(handler):
            raw_result = await handler(**params)
        elif hasattr(handler, "__call__"):
            loop = asyncio.get_event_loop()
            raw_result = await loop.run_in_executor(None, lambda: handler(**params))
        else:
            raw_result = handler(**params)
        return self._coerce_tool_result(step.tool, raw_result)

    def _validate_step_params(self, step: PlanStep) -> None:
        contract = STEP_TOOL_CONTRACTS.get(step.tool, {"required": []})
        missing = [
            key for key in contract.get("required", [])
            if step.params.get(key) in (None, "")
        ]
        if missing:
            raise ToolExecutionError(f"{step.tool} 参数不完整: {', '.join(missing)}")

    def _coerce_tool_result(self, tool_name: str, result: Any) -> tuple[Any, dict]:
        if isinstance(result, ToolResult):
            if not result.success:
                raise ToolExecutionError(result.error or f"{tool_name} 执行失败")
            return result.output, {
                "tool": tool_name,
                "success": True,
                **dict(result.metadata or {}),
            }
        return result, {
            "tool": tool_name,
            "success": True,
            "status": "completed",
        }

    async def _normalize_tool_result(self, tool_name: str, result: Any) -> Any:
        output, _ = self._coerce_tool_result(tool_name, result)
        return output

    @staticmethod
    def _store_step_execution_details(task: Task, step: PlanStep, details: dict) -> None:
        metadata = dict(task.metadata or {})
        step_execution = dict(metadata.get("step_execution", {}))
        step_execution[str(step.step_id)] = {
            "tool": step.tool,
            "action": step.action,
            **details,
        }
        metadata["step_execution"] = step_execution
        task.metadata = metadata

    @staticmethod
    def _ok_tool_output(output: Any, **metadata) -> ToolResult:
        return ToolResult.ok(output, metadata=metadata)

    @staticmethod
    def _fail_tool_output(error: str, **metadata) -> ToolResult:
        return ToolResult.fail(error, metadata=metadata)

    def _format_final_output(self, results_map: dict, task: Task) -> str:
        last_key = max(results_map.keys()) if results_map else None
        if last_key and results_map[last_key]:
            return str(results_map[last_key])

        parts = []
        for step_id in sorted(results_map.keys()):
            step = next((s for s in task.plan if s.step_id == step_id), None)
            if step and results_map[step_id]:
                parts.append(str(results_map[step_id]))
        return "\n\n".join(parts) if parts else "执行完成，但无输出"

    # ── template → LLM prompt mappings ─────────────────────────────────────────
    _TEMPLATE_PROMPTS: dict[str, str] = {
        "hot_topic_marketing": (
            "请为以下热点话题生成一份完整的营销策划方案：「{topic}」\n\n"
            "要求包含：\n"
            "1. 热点切入点与品牌关联逻辑\n"
            "2. 目标受众画像分析\n"
            "3. 内容策略（主题、形式、节奏）\n"
            "4. 渠道组合（小红书/抖音/微博/知乎等）\n"
            "5. KOL/KOC 合作建议\n"
            "6. KPI 设定与效果评估方法\n\n"
            "背景数据：\n{context}"
        ),
        "competitor_strategy": (
            "请对「{topic}」进行深度竞品分析，生成应对策略报告。\n\n"
            "要求包含：\n"
            "1. 竞品核心竞争力与市场定位\n"
            "2. 产品/内容/渠道层面的优劣势对比\n"
            "3. 差异化定位建议\n"
            "4. 具体应对策略与执行计划\n"
            "5. 动态监测与预警机制\n\n"
            "收集到的信息：\n{context}"
        ),
        "news_marketing": (
            "请基于以下新闻/热点信息，为「{topic}」制定新闻营销借势方案：\n\n"
            "新闻信息：\n{context}\n\n"
            "要求包含：\n"
            "1. 品牌与新闻的关联切入点\n"
            "2. 多角度内容创作方向（至少3个角度）\n"
            "3. 发布时机与渠道组合策略\n"
            "4. 舆论风险评估与应急预案"
        ),
        "data_report": (
            "请基于以下数据信息，生成「{topic}」市场分析报告：\n\n"
            "原始数据：\n{context}\n\n"
            "要求包含：\n"
            "1. 市场规模与增长趋势\n"
            "2. 用户画像与行为洞察\n"
            "3. 竞争格局与关键玩家\n"
            "4. 可执行的决策建议"
        ),
        "full_marketing_plan": (
            "请根据以下需求和背景信息，生成一份完整的营销方案：\n\n"
            "需求：{topic}\n"
            "背景：{context}\n\n"
            "要求包含：策略总览、受众分析、渠道策略、内容规划、"
            "KOL/KOC 合作方案、KPI 体系。输出结构化、可直接执行的方案。"
        ),
        "multi_version_copy": (
            "请为「{topic}」生成三个风格不同的创意文案版本：\n\n"
            "背景信息：{context}\n\n"
            "版本A - 专业商务风格（面向 B 端决策者）\n"
            "版本B - 年轻活力风格（面向小红书/抖音年轻用户）\n"
            "版本C - 温馨情感风格（强调共鸣与生活场景）\n\n"
            "每个版本包含：正文、推荐标题、话题标签、最佳发布时间"
        ),
        "event_plan": (
            "请为「{topic}」生成一份完整的活动策划执行方案：\n\n"
            "背景：{context}\n\n"
            "要求包含：活动主题/目标、时间规划、流程设计、"
            "执行分工、嘉宾管理、媒体传播方案、应急预案"
        ),
        "pr_material": (
            "请为「{topic}」生成一套公关材料包：\n\n"
            "背景：{context}\n\n"
            "包含：新闻稿（标题+全文）、媒体沟通要点、危机应对声明模板、"
            "采访问题预设 Q&A（至少5组）"
        ),
        "analytics_report": (
            "请基于以下数据，生成一份营销效果分析报告：\n\n"
            "数据：{context}\n\n"
            "包含：KPI 完成情况、各渠道表现对比、关键洞察发现、"
            "后续优化建议（具体可执行）"
        ),
        "marketing_response": (
            "请针对以下营销需求，给出专业的分析和建议：\n\n{topic}\n\n"
            "背景信息：{context}\n\n"
            "要求：具体、可执行，结合中国市场实际情况"
        ),
    }

    _TEMPLATE_FALLBACKS: dict[str, str] = {
        "full_marketing_plan": "完整营销方案（离线回退）",
        "multi_version_copy": "创意文案生成（离线回退）",
        "event_plan": "活动策划方案（离线回退）",
        "pr_material": "公关材料生成（离线回退）",
        "analytics_report": "营销分析报告（离线回退）",
        "marketing_response": "营销建议（离线回退）",
        "hot_topic_marketing": "热点营销策划（离线回退）",
        "competitor_strategy": "竞品分析策略（离线回退）",
        "news_marketing": "新闻营销方案（离线回退）",
        "data_report": "市场分析报告（离线回退）",
    }

    async def _exec_llm(
        self,
        input: str = "",
        prompt: Optional[str] = None,
        template: Optional[str] = None,
        context_ref: Any = None,
        **kwargs,
    ) -> str:
        """Call the real LLM. If a template key is given, build the structured prompt first."""
        if template:
            return await self._render_template(template, input or prompt or "", context_ref, kwargs)

        user_text = prompt or input or ""
        if not user_text:
            return self._ok_tool_output("[LLM: 无输入]", tool="llm", status="empty_input")

        logger.debug("_exec_llm: prompt length=%d", len(user_text))
        llm_result = await self.llm_capability.chat_result(
            user_text,
            fallback=f"LLM 生成结果（离线回退）\n\n{user_text[:200]}",
        )
        text = str(llm_result.output)
        return self._ok_tool_output(text, tool="llm", **dict(llm_result.metadata or {}))

    async def _exec_web_search(self, query: str, sources: Optional[list] = None, **kwargs) -> str:
        """
        Real web search. Priority:
          1. opencli binary (if installed)
          2. Tavily / DuckDuckGo via search_web()
          3. LLM knowledge-base search
        """
        # 1. Try opencli binary directly — no recursive call into _exec_opencli
        opencli_result = await self.search_capability.run_opencli(
            f"google search {query}",
            timeout=20,
        )
        if opencli_result.success:
            logger.info("web_search via opencli OK for: %s", query)
            return self._ok_tool_output(
                opencli_result.output,
                tool="web_search",
                status="opencli_live",
                query=query,
            )

        # 2. Try real-time web search (Tavily → DuckDuckGo)
        web_result = await self.search_capability.search_web(query)
        if web_result.success:
            logger.info("web_search via search_web OK for: %s", query)
            return self._ok_tool_output(
                web_result.output,
                tool="web_search",
                status="web_live",
                query=query,
            )

        # 3. Final fallback: LLM knowledge-based response (clearly labeled)
        return await self._llm_knowledge_search(query)

    # ── combined analysis+generation prompts (1 LLM call instead of 2) ─────────
    _COMBINED_PROMPTS: dict[str, str] = {
        "hot_topic_marketing": (
            "你是专业营销策划师，专注中国汽车/新能源市场。\n\n"
            "以下是关于「{topic}」的原始调研数据：\n\n"
            "---\n{raw_data}\n---\n\n"
            "请基于以上真实数据，输出完整热点营销策划方案，包含：\n"
            "1. 核心洞察（2-3条关键趋势，引用数据）\n"
            "2. 目标受众画像（2个核心人群）\n"
            "3. 传播主张与核心口号\n"
            "4. 平台差异化内容策略（小红书/抖音/微博各1个执行方案）\n"
            "5. KOL/KOC 合作建议\n"
            "6. KPI 目标与监测方案\n\n"
            "输出结构化 Markdown，可直接提案使用。"
        ),
        "competitor_strategy": (
            "你是专业品牌战略顾问，专注中国汽车市场。\n\n"
            "以下是关于「{topic}」竞品的原始调研数据：\n\n"
            "---\n{raw_data}\n---\n\n"
            "请基于以上真实数据，输出深度竞品分析与应对策略，包含：\n"
            "1. 竞品核心竞争力与市场定位（引用数据）\n"
            "2. 竞品优劣势对比表（产品/内容/渠道三维度）\n"
            "3. 我方差异化定位建议（3条核心策略）\n"
            "4. 具体执行计划（内容/渠道/投放）\n"
            "5. 动态监测指标与预警机制\n\n"
            "输出结构化 Markdown，可直接提案使用。"
        ),
        "news_marketing": (
            "你是专业公关传播顾问。\n\n"
            "以下是关于「{topic}」的原始新闻/热点数据：\n\n"
            "---\n{raw_data}\n---\n\n"
            "请基于以上真实数据，输出新闻营销借势方案，包含：\n"
            "1. 品牌与新闻的关联切入点分析（引用数据）\n"
            "2. 多角度内容创作方向（至少3个角度，含标题示例）\n"
            "3. 发布时机与渠道组合策略\n"
            "4. 舆论风险评估与应急预案\n\n"
            "输出结构化 Markdown，可直接执行。"
        ),
        "data_report": (
            "你是专业市场分析师，专注中国汽车/新能源市场。\n\n"
            "以下是关于「{topic}」的原始市场数据：\n\n"
            "---\n{raw_data}\n---\n\n"
            "请基于以上真实数据，输出市场分析报告，包含：\n"
            "1. 核心数据摘要（关键指标高亮，引用原始数据）\n"
            "2. 市场趋势分析（增长/衰退/机会点）\n"
            "3. 竞争格局与关键玩家\n"
            "4. 可执行的决策建议（3-5条，优先级排序）\n\n"
            "输出结构化 Markdown，可直接汇报使用。"
        ),
    }

    async def _exec_analyze_and_generate(
        self,
        data_ref: Any = None,
        template: Optional[str] = None,
        topic: str = "",
        **kwargs,
    ) -> str:
        """
        Single LLM call that combines analysis + generation.
        Replaces the separate analysis→llm/template two-step chain.
        Guarantees raw data from step 1 is passed through intact.
        """
        raw_data = str(data_ref).strip() if data_ref else ""
        if not raw_data or raw_data == "None":
            raw_data = "（暂无原始数据，基于行业知识生成）"

        # Priority: YAML file → hardcoded _COMBINED_PROMPTS → generic fallback
        combined_tpl = get_prompt_loader().get_planner(template or "") or self._COMBINED_PROMPTS.get(template or "")
        if combined_tpl:
            prompt = combined_tpl.format(
                topic=(topic or "")[:200],
                raw_data=raw_data[:4000],
            )
        else:
            prompt = (
                f"你是专业营销策划师。\n\n"
                f"以下是关于「{topic}」的原始调研数据：\n\n"
                f"---\n{raw_data[:4000]}\n---\n\n"
                f"请基于以上真实数据，生成专业的营销分析与执行方案。"
            )

        logger.info("analyze_and_generate: template=%s, data_len=%d", template, len(raw_data))
        fallback_title = self._TEMPLATE_FALLBACKS.get(template or "", "营销分析结果（离线回退）")
        llm_result = await self.llm_capability.chat_result(
            prompt,
            fallback=f"{fallback_title}\n\n主题: {topic or '未指定'}\n已使用离线回退内容。",
        )
        text = str(llm_result.output)
        return self._ok_tool_output(
            text,
            tool="analyze_and_generate",
            template=template or "",
            **dict(llm_result.metadata or {}),
        )

    async def _llm_knowledge_search(self, query: str) -> str:
        """Pure LLM knowledge search — no opencli, no recursion."""
        logger.info("LLM knowledge search for: %s", query)
        llm_prompt = (
            f"请根据你的知识，为以下查询提供尽可能准确的信息（注明这是基于训练数据，非实时数据）：\n\n"
            f"查询：{query}\n\n"
            f"请提供：相关背景、关键信息点、行业动态（如适用）"
        )
        llm_result = await self.llm_capability.chat_result(
            llm_prompt,
            fallback=f"LLM 知识搜索结果（离线回退）\n\n查询: {query}",
        )
        result = str(llm_result.output)
        return self._ok_tool_output(
            f"[基于 LLM 知识库，非实时数据]\n\n{result}",
            tool="web_search",
            query=query,
            **dict(llm_result.metadata or {}),
        )

    async def _exec_analysis(self, data_ref: Any = None, **kwargs) -> str:
        """Feed actual data from previous step to LLM for real analysis."""
        data_text = str(data_ref).strip() if data_ref else ""
        if not data_text or data_text == "None":
            return self._ok_tool_output(
                "[分析: 上一步无有效数据输出]",
                tool="analysis",
                status="empty_input",
            )

        analysis_prompt = (
            "请对以下原始数据进行专业分析，提炼关键洞察和可执行建议：\n\n"
            f"{data_text[:3000]}\n\n"
            "分析要求：\n"
            "1. 识别核心趋势和规律\n"
            "2. 提炼关键数据和指标\n"
            "3. 发现潜在机会或风险\n"
            "4. 给出具体的行动建议（不少于3条）\n\n"
            "请用结构化格式输出，便于直接使用。"
        )
        logger.debug("_exec_analysis: data length=%d", len(data_text))
        llm_result = await self.llm_capability.chat_result(
            analysis_prompt,
            fallback="数据分析结果（离线回退）\n\n已生成基础分析框架。",
        )
        text = str(llm_result.output)
        return self._ok_tool_output(text, tool="analysis", **dict(llm_result.metadata or {}))

    async def _render_template(
        self,
        template_name: str,
        input_data: str,
        context_ref: Any,
        extra_kwargs: dict,
    ) -> str:
        """Build a real LLM prompt from a template key + context data.
        Priority: YAML file (via PromptLoader) → hardcoded _TEMPLATE_PROMPTS → generic fallback.
        """
        # 1. Try YAML-loaded prompt first
        template_prompt_tpl = get_prompt_loader().get_planner(template_name)
        # 2. Fall back to hardcoded dict
        if not template_prompt_tpl:
            template_prompt_tpl = self._TEMPLATE_PROMPTS.get(template_name)

        context_text = str(context_ref).strip() if context_ref else input_data or ""

        if template_prompt_tpl:
            topic = (input_data or extra_kwargs.get("prompt") or "")[:200]
            try:
                user_prompt = template_prompt_tpl.format(
                    topic=topic,
                    context=context_text[:2000] or "（暂无背景数据）",
                    **{k: v for k, v in extra_kwargs.items() if isinstance(v, str)},
                )
            except KeyError:
                user_prompt = template_prompt_tpl.format(
                    topic=topic, context=context_text[:2000] or "（暂无背景数据）"
                )
        else:
            # unknown template: just pass input + context to LLM
            user_prompt = (
                f"请处理以下营销任务（任务类型：{template_name}）：\n\n"
                f"需求：{input_data}\n"
                f"背景：{context_text[:2000] or '无'}"
            )

        logger.debug("_render_template: template=%s prompt_length=%d", template_name, len(user_prompt))
        fallback_title = self._TEMPLATE_FALLBACKS.get(template_name, f"{template_name}（离线回退）")
        fallback_body = input_data or context_text[:200] or "已生成基础结果。"
        llm_result = await self.llm_capability.chat_result(
            user_prompt,
            fallback=f"{fallback_title}\n\n{fallback_body}",
        )
        text = str(llm_result.output)
        return self._ok_tool_output(
            text,
            tool="template",
            template=template_name,
            **dict(llm_result.metadata or {}),
        )

    async def _exec_template(self, template: Optional[str] = None, **kwargs) -> str:
        """Standalone template tool: build a real LLM prompt from template key + kwargs."""
        input_data = kwargs.pop("input", "") or kwargs.pop("prompt", "") or ""
        context_ref = kwargs.pop("context_ref", None)
        return await self._render_template(template or "marketing_response", input_data, context_ref, kwargs)

    async def _exec_opencli(
        self,
        command: str,
        timeout: int = 30,
        fallback_query: Optional[str] = None,
        fallback_sources: Optional[list] = None,
        fallback_note: Optional[str] = None,
        **kwargs,
    ) -> str:
        """
        Run opencli command. If opencli is unavailable, fall back to
        LLM-based web search using fallback_query (from planner step params).
        """
        success, output = await self._run_opencli_command(command, timeout=timeout)
        if success:
            compact_output = self._compact_opencli_output(output)
            return self._ok_tool_output(
                f"OpenCLI 实时搜索结果\n命令: {command}\n\n{compact_output}",
                tool="opencli",
                status="opencli_live",
                command=command,
                timeout=timeout,
                raw_output_length=len(output or ""),
                compact_output_length=len(compact_output),
            )

        # ── Fallback chain: web search → LLM knowledge search ────────────────
        query = fallback_query or command.replace("google search ", "").strip()
        logger.info("opencli fallback → search_web for: %s", query)
        web_result = await self.search_capability.search_web(query)
        if web_result.success:
            note = fallback_note or "OpenCLI 搜索不可用，已回退到模板搜索结果"
            sources = ", ".join(fallback_sources or ["google"])
            return self._ok_tool_output(
                f"{note}\n\n搜索结果: {query}\n来源: {sources}\n\n{web_result.output}",
                tool="opencli",
                status="web_fallback",
                command=command,
                query=query,
                mode=CapabilityMode.FALLBACK.value,
                live=False,
                degraded=True,
                capability="search",
                provider="web_search",
            )
        llm_result = await self._llm_knowledge_search(query)
        note = fallback_note or "OpenCLI 搜索不可用，已回退到模板搜索结果"
        sources = ", ".join(fallback_sources or ["google"])
        llm_output = await self._normalize_tool_result("web_search", llm_result)
        return self._ok_tool_output(
            f"{note}\n\n搜索结果: {query}\n来源: {sources}\n\n{llm_output}",
            tool="opencli",
            status="llm_fallback",
            command=command,
            query=query,
            mode=CapabilityMode.FALLBACK.value,
            live=False,
            degraded=True,
            capability="search",
            provider="llm_client",
        )

    async def _run_opencli_command(self, command: str, timeout: int = 30) -> tuple[bool, str]:
        result = await self.search_capability.run_opencli(command, timeout=timeout)
        if result.success:
            return True, str(result.output)
        return False, result.error or "OpenCLI 执行失败"

    @staticmethod
    def _build_opencli_argv(command: str) -> list[str]:
        return SearchCapability.build_opencli_argv(command)

    @staticmethod
    def _compact_opencli_output(output: str, max_chars: int = 2200, max_rank_blocks: int = 5) -> str:
        text = str(output or "").strip()
        if not text:
            return text

        if "\n- rank:" in text or text.startswith("- rank:"):
            blocks = text.split("\n- rank:")
            normalized_blocks = []
            for index, block in enumerate(blocks):
                block = block.strip()
                if not block:
                    continue
                if index == 0 and block.startswith("- rank:"):
                    normalized_blocks.append(block)
                elif index == 0:
                    normalized_blocks.append(block)
                else:
                    normalized_blocks.append(f"- rank: {block}")

            selected = normalized_blocks[:max_rank_blocks]
            compact = "\n".join(selected).strip()
            remaining = len(normalized_blocks) - len(selected)
            if remaining > 0:
                compact = (
                    f"{compact}\n\n[结果已裁剪，仅保留前 {len(selected)} 条重点结果，"
                    f"其余 {remaining} 条已省略]"
                )
            return compact[:max_chars]

        if len(text) <= max_chars:
            return text

        return f"{text[:max_chars].rstrip()}\n\n[结果已裁剪，原始内容过长]"
