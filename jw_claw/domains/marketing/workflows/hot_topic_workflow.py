from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class HotTopicWorkflowInput:
    topic: str = ""
    target_audience: str = ""
    brand_name: str = ""
    platforms: list[str] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)


class HotTopicWorkflow:
    name = "hot_topic_marketing"
    description = "热点话题营销策划工作流"

    SYSTEM_PROMPT = """你是一位专业的热点营销策划师。
请基于给定的热点话题，生成专业、有创意的营销方案。
输出格式要清晰，包含热点分析、营销策略、内容方向和执行建议。"""

    def __init__(self, llm_client: Optional[Any] = None):
        self._llm = llm_client

    async def run(self, input_data: HotTopicWorkflowInput) -> dict:
        if self._llm is not None:
            return await self._run_with_llm(input_data)
        return self._generate_template(input_data)

    async def _run_with_llm(self, inp: HotTopicWorkflowInput) -> dict:
        topic = inp.topic or "热点话题"
        audience = inp.target_audience or "目标用户"
        brand = inp.brand_name or "品牌"
        platforms = inp.platforms or ["微博", "微信", "抖音"]

        user_prompt = f"""请为以下热点话题制定完整的营销策划方案：

热点话题：{topic}
目标受众：{audience}
品牌名称：{brand}
目标平台：{', '.join(platforms)}

请输出：
1. 热点趋势分析（话题热度、受众情绪、传播特点）
2. 营销切入角度（3个不同角度）
3. 各平台内容策略
4. 核心文案方向（标题+正文框架）
5. 执行时间建议
6. 预期效果评估"""

        content = await self._llm.chat(user_prompt, system_message=self.SYSTEM_PROMPT)
        return {"workflow": self.name, "topic": topic, "content": content, "llm_generated": True}

    def _generate_template(self, inp: HotTopicWorkflowInput) -> dict:
        topic = inp.topic or "热点话题"
        audience = inp.target_audience or "目标用户"
        brand = inp.brand_name or "品牌"
        platforms = inp.platforms or ["微博", "微信", "抖音"]
        platform_str = "、".join(platforms)

        content = f"""🔥 热点营销策划方案 - {topic}

━━ 热点分析 ━━
话题：{topic}
热度评估：当前话题处于上升期，具有较高传播潜力
受众情绪：积极参与，关注度高
传播特点：图文+视频结合，适合互动型内容

━━ 营销切入角度 ━━

角度1: 专业解读
以{brand}专业视角解读{topic}趋势，
为{audience}提供深度洞察，建立权威形象。

角度2: 场景共鸣
将{topic}与{audience}日常生活场景结合，
引发情感共鸣，促进自然传播。

角度3: 互动参与
发起与{topic}相关的话题挑战或UGC活动，
激励{audience}主动参与和创作。

━━ 平台内容策略 ━━
目标平台：{platform_str}
• 微博/Twitter：话题讨论 + 话题标签运营
• 微信：深度长文 + 朋友圈H5互动
• 抖音/短视频：15-60秒创意短片

━━ 核心文案方向 ━━
标题公式：「{topic}的背后，{audience}最需要知道的是...」
正文框架：痛点引入 → 热点关联 → 品牌解决方案 → 行动号召

━━ 执行时间建议 ━━
最佳发布窗口：话题热度上升期前48小时
持续跟踪：话题生命周期内每日监测

━━ 预期效果 ━━
• 曝光量：目标 10w+
• 互动率：>3%
• 品牌关联提及：>500次"""

        return {
            "workflow": self.name,
            "topic": topic,
            "content": content,
            "llm_generated": False,
            "metadata": {"audience": audience, "platforms": platforms},
        }
