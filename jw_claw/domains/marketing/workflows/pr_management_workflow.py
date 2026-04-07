from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class PrManagementWorkflowInput:
    topic: str = ""
    brand_name: str = ""
    pr_type: str = ""
    key_messages: list[str] = field(default_factory=list)
    target_media: list[str] = field(default_factory=list)
    spokesperson: str = ""
    release_date: str = ""


class PrManagementWorkflow:
    name = "pr_management"
    description = "公关管理与新闻稿撰写工作流"

    SYSTEM_PROMPT = """你是一位资深的公关传播专家，擅长撰写新闻稿、管理媒体关系和处理危机公关。
请基于给定的公关需求，生成专业、规范的公关方案和内容。"""

    def __init__(self, llm_client: Optional[Any] = None):
        self._llm = llm_client

    async def run(self, input_data: PrManagementWorkflowInput) -> dict:
        if self._llm is not None:
            return await self._run_with_llm(input_data)
        return self._generate_template(input_data)

    async def _run_with_llm(self, inp: PrManagementWorkflowInput) -> dict:
        topic = inp.topic or "品牌公关"
        brand = inp.brand_name or "品牌"
        pr_type = inp.pr_type or "新闻发布"
        messages = inp.key_messages or ["品牌核心信息"]
        media = inp.target_media or ["财经媒体", "行业媒体", "社交媒体"]
        spokesperson = inp.spokesperson or "公司发言人"
        release_date = inp.release_date or "近期"

        user_prompt = f"""请为以下公关需求制定完整方案：

公关主题：{topic}
品牌名称：{brand}
公关类型：{pr_type}
核心信息：{', '.join(messages)}
目标媒体：{', '.join(media)}
发言人：{spokesperson}
发布时间：{release_date}

请输出：
1. 公关策略概述（传播目标、核心信息框架）
2. 新闻稿全文（标准格式，500-800字）
3. 媒体关系策略（目标媒体清单+触达方式）
4. 发言人准备指南（口径 + 问答预设）
5. 传播节奏安排
6. 效果监测指标"""

        content = await self._llm.chat(user_prompt, system_message=self.SYSTEM_PROMPT)
        return {"workflow": self.name, "topic": topic, "content": content, "llm_generated": True}

    def _generate_template(self, inp: PrManagementWorkflowInput) -> dict:
        topic = inp.topic or "品牌公关"
        brand = inp.brand_name or "品牌"
        pr_type = inp.pr_type or "新闻发布"
        messages = inp.key_messages or ["持续创新", "用户第一", "行业领导力"]
        media = inp.target_media or ["财经媒体", "行业垂直媒体", "社交媒体", "科技媒体"]
        spokesperson = inp.spokesperson or "公司高管"
        release_date = inp.release_date or "本周"

        msg_lines = "\n".join(f"• {m}" for m in messages)
        media_lines = "\n".join(f"  - {m}" for m in media)

        content = f"""📢 公关管理方案 - {topic}

━━ 公关策略概述 ━━
公关主题：{topic}
公关类型：{pr_type}
品牌名称：{brand}
核心信息：
{msg_lines}

传播目标：
• 提升品牌认知度与美誉度
• 建立{brand}在行业内的权威形象
• 精准触达目标受众群体

━━ 新闻稿（参考版本） ━━

【新闻稿】

[城市，日期] — {brand}今日宣布，{topic}。

{brand}相关负责人表示：「{messages[0] if messages else '我们致力于为用户创造价值'}，这是{brand}一贯的坚持与承诺。」

核心亮点：
• {messages[0] if len(messages) > 0 else '创新突破'}
• {messages[1] if len(messages) > 1 else '持续投入'}
• {messages[2] if len(messages) > 2 else '用户价值'}

关于{brand}：
{brand}是行业领先企业，致力于[填写品牌使命]。

媒体联系：
公关部门 | pr@{brand.lower().replace(' ', '')}.com

━━ 媒体关系策略 ━━
目标媒体矩阵：
{media_lines}

触达方式：
• 一线媒体：一对一独家沟通
• 垂直媒体：新闻稿发布 + 专项采访
• 社交媒体：官方账号发布 + KOL转发

━━ 发言人准备指南 ━━
发言人：{spokesperson}

核心口径：
Q：请介绍{topic}的背景和意义？
A：[基于核心信息{messages[0] if messages else ''}展开，强调用户价值和行业意义]

Q：{brand}的未来计划是什么？
A：[结合战略方向，展现信心和规划]

Q：如何看待竞争格局？
A：[聚焦自身优势，不评价竞品]

━━ 传播节奏 ━━
{release_date}前3天：媒体预热沟通，独家信息预告
发布当天：新闻稿群发 + 官方渠道同步发布
发布后48小时：跟进媒体报道，补充信息支持
发布后1周：媒体报道汇总，传播效果复盘

━━ 效果监测指标 ━━
• 媒体报道数量：目标 50+ 篇
• 预计触达人次：100w+
• 核心信息传递率：>80%
• 品牌情感倾向：正面 >90%"""

        return {
            "workflow": self.name,
            "topic": topic,
            "brand": brand,
            "pr_type": pr_type,
            "content": content,
            "llm_generated": False,
            "metadata": {"spokesperson": spokesperson, "media": media, "release_date": release_date},
        }
