from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class CompetitorWorkflowInput:
    brand: str = ""
    our_brand: str = ""
    industry: str = ""
    analysis_dimensions: list[str] = field(default_factory=list)
    target_market: str = ""


class CompetitorWorkflow:
    name = "competitor_analysis"
    description = "竞品分析与对策工作流"

    SYSTEM_PROMPT = """你是一位专业的市场竞争分析师。
请基于给定的竞品品牌，生成全面、深入的竞品分析报告和应对策略。
分析要客观专业，策略要具体可执行。"""

    def __init__(self, llm_client: Optional[Any] = None):
        self._llm = llm_client

    async def run(self, input_data: CompetitorWorkflowInput) -> dict:
        if self._llm is not None:
            return await self._run_with_llm(input_data)
        return self._generate_template(input_data)

    async def _run_with_llm(self, inp: CompetitorWorkflowInput) -> dict:
        brand = inp.brand or "竞品品牌"
        our_brand = inp.our_brand or "我方品牌"
        industry = inp.industry or "行业"
        dimensions = inp.analysis_dimensions or ["产品", "定价", "营销", "渠道", "用户口碑"]
        target_market = inp.target_market or "目标市场"

        user_prompt = f"""请对以下竞品进行深度分析并提供应对策略：

竞品名称：{brand}
我方品牌：{our_brand}
所属行业：{industry}
目标市场：{target_market}
分析维度：{', '.join(dimensions)}

请输出：
1. 竞品概况（品牌定位、核心优势、市场份额）
2. 多维度竞品分析（{', '.join(dimensions)}）
3. SWOT对比分析（{brand} vs {our_brand}）
4. 竞品营销策略解析
5. 我方差异化竞争策略（3-5条具体建议）
6. 短期和长期应对行动计划"""

        content = await self._llm.chat(user_prompt, system_message=self.SYSTEM_PROMPT)
        return {"workflow": self.name, "brand": brand, "content": content, "llm_generated": True}

    def _generate_template(self, inp: CompetitorWorkflowInput) -> dict:
        brand = inp.brand or "竞品品牌"
        our_brand = inp.our_brand or "我方品牌"
        industry = inp.industry or "行业"
        dimensions = inp.analysis_dimensions or ["产品功能", "定价策略", "营销推广", "渠道布局", "用户口碑"]

        content = f"""🏢 竞品分析报告 - {brand}

━━ 竞品概况 ━━
品牌名称：{brand}
所属行业：{industry}
市场定位：中高端市场，注重品质与品牌溢价
核心优势：品牌认知度高，产品线完善，渠道覆盖广泛

━━ 多维度分析 ━━

📦 产品层面
• 产品矩阵完整，覆盖主流价格带
• 核心产品竞争力强，具备较高技术壁垒
• 更新迭代速度较快，持续保持市场新鲜感

💰 定价策略
• 采用中高端定价，维护品牌溢价空间
• 促销活动频率适中，避免价格战陷阱
• 会员体系完善，提升用户粘性与复购率

📣 营销推广
• 多平台全渠道营销布局
• KOL/KOC矩阵覆盖广泛
• 内容营销为主，广告投放为辅

━━ SWOT对比 ({brand} vs {our_brand}) ━━

{brand} 优势（S）：品牌知名度、产品线丰富、渠道成熟
{brand} 劣势（W）：价格较高、创新响应慢、本土化不足
{brand} 机会（O）：市场扩张、新兴渠道
{brand} 威胁（T）：竞争加剧、用户需求变化

━━ 差异化竞争策略 ━━

策略1: 细分市场突破
聚焦{brand}忽视的细分人群，打造针对性产品和服务，
建立差异化品牌认知。

策略2: 价值创新
在{brand}薄弱的产品维度（如服务体验、本土化）发力，
提供更高性价比或更优体验。

策略3: 渠道创新
开拓{brand}尚未充分布局的新兴渠道，
抢占增量市场先机。

策略4: 内容差异化
建立与{brand}风格迥异的品牌内容调性，
吸引寻求差异化的消费者。

━━ 行动计划 ━━
短期（1-3个月）：深化细分市场，强化差异化卖点传播
长期（6-12个月）：建立竞争壁垒，拓展品牌影响力"""

        return {
            "workflow": self.name,
            "brand": brand,
            "our_brand": our_brand,
            "content": content,
            "llm_generated": False,
            "metadata": {"industry": industry, "dimensions": dimensions},
        }
