from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class DataAnalysisWorkflowInput:
    topic: str = ""
    industry: str = ""
    data_sources: list[str] = field(default_factory=list)
    analysis_period: str = ""
    key_metrics: list[str] = field(default_factory=list)
    research_objectives: list[str] = field(default_factory=list)


class DataAnalysisWorkflow:
    name = "data_collection_analysis"
    description = "数据收集与分析报告工作流"

    SYSTEM_PROMPT = """你是一位专业的市场数据分析师。
请基于给定的主题，生成全面的数据收集方案和分析报告框架。
报告要包含数据来源、分析方法、核心发现和行动建议。"""

    def __init__(self, llm_client: Optional[Any] = None):
        self._llm = llm_client

    async def run(self, input_data: DataAnalysisWorkflowInput) -> dict:
        if self._llm is not None:
            return await self._run_with_llm(input_data)
        return self._generate_template(input_data)

    async def _run_with_llm(self, inp: DataAnalysisWorkflowInput) -> dict:
        topic = inp.topic or "市场分析"
        industry = inp.industry or "行业"
        sources = inp.data_sources or ["行业报告", "政府数据", "电商平台", "社交媒体", "用户调研"]
        period = inp.analysis_period or "近12个月"
        metrics = inp.key_metrics or ["市场规模", "增长率", "竞争格局", "用户需求"]
        objectives = inp.research_objectives or ["了解市场现状", "发现增长机会"]

        user_prompt = f"""请为以下主题制定数据收集与分析方案：

研究主题：{topic}
所属行业：{industry}
数据来源：{', '.join(sources)}
分析周期：{period}
核心指标：{', '.join(metrics)}
研究目标：{', '.join(objectives)}

请输出：
1. 数据收集方案（各来源数据类型、采集方法）
2. 市场规模与增长趋势分析
3. 竞争格局分析
4. 用户需求与行为分析
5. 核心数据发现与洞察（5-8条）
6. 基于数据的营销策略建议
7. 数据局限性说明"""

        content = await self._llm.chat(user_prompt, system_message=self.SYSTEM_PROMPT)
        return {"workflow": self.name, "topic": topic, "content": content, "llm_generated": True}

    def _generate_template(self, inp: DataAnalysisWorkflowInput) -> dict:
        topic = inp.topic or "市场分析"
        industry = inp.industry or "行业"
        sources = inp.data_sources or ["行业报告", "政府统计", "电商平台数据", "社交媒体", "用户调研"]
        period = inp.analysis_period or "近12个月"
        metrics = inp.key_metrics or ["市场规模", "增长率", "用户规模", "渗透率"]

        content = f"""📊 数据收集与分析报告 - {topic}

━━ 研究概述 ━━
研究主题：{topic}
所属行业：{industry}
分析周期：{period}
数据来源：{' | '.join(sources)}

━━ 数据收集方案 ━━

一级数据（直接采集）
• 用户问卷调研（样本量 n≥500）
• 深度访谈（目标用户 10-15人）
• 焦点小组讨论（2-3组）

二级数据（公开来源）
• 行业研究报告（艾瑞、易观、CBInsights等）
• 政府统计数据（国家统计局、行业协会）
• 电商平台销售数据（京东、淘宝等）
• 社交媒体舆情数据

━━ 核心指标分析 ━━
{''.join(f"• {m}：数据收集中，待分析{chr(10)}" for m in metrics)}
━━ 市场规模与趋势 ━━
当前市场规模：待数据收集后更新
年增长率（CAGR）：预计 15-25%
市场阶段：成长期，竞争加剧
主要驱动因素：
• 政策利好
• 技术进步降低使用门槛
• 用户需求升级

━━ 竞争格局 ━━
市场集中度：CR5 约占 60-70% 市场份额
竞争态势：头部效应明显，细分赛道机会充足
新进入者威胁：中等（技术门槛适中）

━━ 核心洞察 ━━
1. {topic}市场呈现快速增长态势，增速高于行业均值
2. 用户需求从基础功能向精细化、个性化升级
3. 线上渠道成为主流获客方式，占比持续提升
4. 价格敏感度有所下降，品质和品牌影响力增强
5. 数据驱动决策成为行业共识，分析工具需求旺盛

━━ 营销策略建议 ━━
基于以上数据分析，建议：
1. 聚焦核心增长细分市场，差异化定位
2. 加大数字营销投入，提升线上获客效率
3. 建立数据驱动的营销优化体系
4. 强化品牌内容营销，提升用户教育

━━ 数据局限性 ━━
• 部分数据为估算值，实际情况可能有偏差
• 建议结合一手调研数据进行验证
• 市场动态变化快，需定期更新分析"""

        return {
            "workflow": self.name,
            "topic": topic,
            "content": content,
            "llm_generated": False,
            "metadata": {"industry": industry, "period": period, "sources": sources},
        }
