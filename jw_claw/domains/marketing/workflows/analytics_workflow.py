from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class AnalyticsWorkflowInput:
    analysis_topic: str = ""
    data_period: str = ""
    campaign_name: str = ""
    kpi_list: list[str] = field(default_factory=list)
    channels: list[str] = field(default_factory=list)
    baseline_data: dict = field(default_factory=dict)
    report_type: str = ""


class AnalyticsWorkflow:
    name = "data_analytics"
    description = "营销数据分析与效果评估工作流"

    SYSTEM_PROMPT = """你是一位专业的营销数据分析师，擅长KPI体系设计、效果评估和ROI分析。
请基于给定的分析需求，生成专业的数据分析报告和优化建议。"""

    def __init__(self, llm_client: Optional[Any] = None):
        self._llm = llm_client

    async def run(self, input_data: AnalyticsWorkflowInput) -> dict:
        if self._llm is not None:
            return await self._run_with_llm(input_data)
        return self._generate_template(input_data)

    async def _run_with_llm(self, inp: AnalyticsWorkflowInput) -> dict:
        topic = inp.analysis_topic or "营销效果分析"
        period = inp.data_period or "近30天"
        campaign = inp.campaign_name or "营销活动"
        kpis = inp.kpi_list or ["曝光量", "点击率", "转化率", "ROI"]
        channels = inp.channels or ["社交媒体", "搜索广告", "内容营销"]
        report_type = inp.report_type or "综合效果报告"

        user_prompt = f"""请制定以下营销分析方案并生成分析框架：

分析主题：{topic}
活动名称：{campaign}
分析周期：{period}
核心KPI：{', '.join(kpis)}
营销渠道：{', '.join(channels)}
报告类型：{report_type}

请输出：
1. KPI体系设计（指标定义、计算公式、目标值）
2. 各渠道效果分析框架
3. 数据分析方法论
4. ROI计算模型
5. 优化建议方向（基于常见数据模式）
6. A/B测试建议
7. 下阶段营销建议"""

        content = await self._llm.chat(user_prompt, system_message=self.SYSTEM_PROMPT)
        return {"workflow": self.name, "topic": topic, "content": content, "llm_generated": True}

    def _generate_template(self, inp: AnalyticsWorkflowInput) -> dict:
        topic = inp.analysis_topic or "营销效果分析"
        period = inp.data_period or "近30天"
        campaign = inp.campaign_name or "营销活动"
        kpis = inp.kpi_list or ["曝光量", "点击率（CTR）", "转化率（CVR）", "获客成本（CAC）", "ROI"]
        channels = inp.channels or ["社交媒体广告", "搜索引擎营销", "内容营销", "KOL合作"]
        report_type = inp.report_type or "月度效果报告"

        kpi_lines = "\n".join(f"• {k}：[数据待填写]" for k in kpis)
        channel_lines = "\n".join(f"  {i+1}. {c}" for i, c in enumerate(channels))

        content = f"""📊 营销数据分析报告 - {topic}

━━ 报告概述 ━━
分析主题：{topic}
活动名称：{campaign}
分析周期：{period}
报告类型：{report_type}

━━ KPI体系设计 ━━

核心指标（North Star Metrics）：
{kpi_lines}

指标计算方法：
• 曝光量：广告平台后台展现次数汇总
• CTR（点击率）= 点击量 ÷ 曝光量 × 100%
• CVR（转化率）= 转化量 ÷ 点击量 × 100%
• CAC（获客成本）= 总花费 ÷ 新客户数
• ROI = （营收 - 投入）÷ 投入 × 100%
• LTV（用户生命周期价值）= 客单价 × 复购频次 × 留存周期

━━ 各渠道效果分析 ━━
分析渠道：
{channel_lines}

各渠道对比维度：
┌─────────────┬──────────┬──────────┬──────────┬──────────┐
│ 渠道         │ 曝光量    │ CTR      │ CVR      │ ROI      │
├─────────────┼──────────┼──────────┼──────────┼──────────┤
│ 社交媒体     │ 待填写    │ 待填写   │ 待填写   │ 待填写   │
│ 搜索广告     │ 待填写    │ 待填写   │ 待填写   │ 待填写   │
│ 内容营销     │ 待填写    │ 待填写   │ 待填写   │ 待填写   │
│ KOL合作      │ 待填写    │ 待填写   │ 待填写   │ 待填写   │
└─────────────┴──────────┴──────────┴──────────┴──────────┘

━━ ROI计算模型 ━━
总投入 = 媒体购买费 + 制作费 + 人力成本 + 其他
总产出 = 直接销售额 + 品牌价值增量（需量化）
ROI = (总产出 - 总投入) / 总投入 × 100%

行业参考基准：
• 社交媒体广告 ROI 基准：1.5-3x
• 搜索广告 ROI 基准：2-5x
• 内容营销 ROI 基准：3-6x（长期）

━━ 数据洞察与优化建议 ━━
1. 高效渠道加大投入：ROI>2x的渠道优先增加预算
2. 低效渠道优化或砍掉：CTR<0.5%的广告组暂停并测试新素材
3. 转化漏斗优化：重点分析点击到转化的流失节点
4. 人群定向精细化：基于转化数据优化受众策略
5. 内容策略迭代：A/B测试高点击素材特征并放大

━━ A/B测试建议 ━━
本期建议测试维度：
• 广告素材风格（产品直述 vs 场景故事）
• 落地页版本（简版 vs 详细版）
• CTA文案（「立即购买」vs「免费体验」）

━━ 下阶段建议 ━━
基于本期数据，建议下阶段：
1. 重点提升转化率，通过落地页优化降低跳出率
2. 增加高价值受众的再营销投入
3. 建立完善的数据追踪体系（UTM参数统一管理）
4. 月度数据复盘机制，每月1次深度分析"""

        return {
            "workflow": self.name,
            "topic": topic,
            "campaign": campaign,
            "content": content,
            "llm_generated": False,
            "metadata": {"period": period, "kpis": kpis, "channels": channels},
        }
