from dataclasses import dataclass, field


@dataclass
class CampaignScriptInput:
    campaign_name: str = ""
    campaign_type: str = ""
    objective: str = ""
    target_audience: str = ""
    duration: str = ""
    budget_range: str = ""
    channels: list[str] = field(default_factory=list)
    key_messages: list[str] = field(default_factory=list)
    kpi_targets: dict = field(default_factory=dict)


class CampaignScriptWorkflow:
    name = "campaign_script"
    description = "营销活动策划脚本生成工作流"

    PHASE_TEMPLATES = {
        "launch": "新品上市活动策划模板",
        "promotion": "促销推广活动策划模板",
        "branding": "品牌建设活动策划模板",
        "seasonal": "季节性营销活动策划模板",
    }

    async def run(self, input_data: CampaignScriptInput) -> dict:
        return self._generate(input_data)

    def _generate(self, inp: CampaignScriptInput) -> dict:
        name = inp.campaign_name or "营销活动"
        ctype = inp.campaign_type or "promotion"
        obj = inp.objective or "提升品牌知名度"
        audience = inp.target_audience or "目标消费者"
        duration = inp.duration or "4周"
        budget = inp.budget_range or "待定"
        channels = inp.channels or ["社交媒体", "KOL合作", "线下活动"]
        messages = inp.key_messages or ["核心信息1", "核心信息2"]
        kpis = inp.kpi_targets or {}
        message_lines = chr(10).join(f"{i + 1}. {message}" for i, message in enumerate(messages))
        channel_lines = chr(10).join(f"▸ {channel}" for channel in channels)
        kpi_lines = chr(10).join(f"• {key}: {value}" for key, value in kpis.items())
        if not kpi_lines:
            kpi_lines = "• 曝光量\n• 互动率\n• 转化量\n• ROI"

        lead_weeks = duration[:1] if duration[:1] else "1"
        duration_digits = "".join(filter(str.isdigit, duration))
        duration_weeks = int(duration_digits) if duration_digits else 2
        burst_start = int(lead_weeks) + 1 if lead_weeks.isdigit() else 2
        burst_end = min(3, duration_weeks or 2)

        script = f"""🎬 营销活动策划 - {name}

━━ 活动概览 ━━
活动名称: {name}
活动类型: {ctype}
核心目标: {obj}
目标受众: {audience}
活动周期: {duration}
预算范围: {budget}

━━ 核心信息 ━━
{message_lines}

━━ 渠道策略 ━━
{channel_lines}

━━ 阶段规划 ━━

第一阶段: 预热期（前 {lead_weeks} 周）
• 内部动员与培训
• 预告物料准备
• 种子用户触达
• KOL 提前沟通

第二阶段: 爆发期（第 {burst_start}-{burst_end} 周）
• 全渠道同步上线
• KOL 内容集中发布
• 用户互动激励
• 实时数据监控

第三阶段: 持续期（后续周）
• UGC 内容二次传播
• 效果复盘与优化
• 长尾流量转化

━━ KPI 体系 ━━
{kpi_lines}

━━ 风险预案 ━━
• 舆情监测与快速响应机制
• 备选素材库
• 预算弹性分配方案"""

        return {
            "workflow": self.name,
            "campaign_name": name,
            "campaign_type": ctype,
            "script": script,
            "phases": ["预热期", "爆发期", "持续期"],
            "channels": channels,
            "kpis": kpis or {
                "曝光量": "目标值待定",
                "互动率": ">3%",
                "转化量": "目标值待定",
                "ROI": ">1.5",
            },
        }
