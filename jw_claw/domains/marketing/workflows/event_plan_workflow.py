from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class EventPlanWorkflowInput:
    event_name: str = ""
    event_type: str = ""
    scale: str = ""
    location: str = ""
    date: str = ""
    budget_range: str = ""
    objectives: list[str] = field(default_factory=list)
    target_audience: str = ""


class EventPlanWorkflow:
    name = "event_planner"
    description = "活动策划方案工作流"

    SYSTEM_PROMPT = """你是一位专业的活动策划师，擅长策划各类品牌活动、发布会、路演和行业峰会。
请基于给定的活动需求，生成详尽、可执行的活动策划方案。"""

    def __init__(self, llm_client: Optional[Any] = None):
        self._llm = llm_client

    async def run(self, input_data: EventPlanWorkflowInput) -> dict:
        if self._llm is not None:
            return await self._run_with_llm(input_data)
        return self._generate_template(input_data)

    async def _run_with_llm(self, inp: EventPlanWorkflowInput) -> dict:
        name = inp.event_name or "品牌活动"
        etype = inp.event_type or "发布会"
        scale = inp.scale or "中型"
        location = inp.location or "待定"
        date = inp.date or "待定"
        budget = inp.budget_range or "待定"
        objectives = inp.objectives or ["提升品牌知名度", "促进销售转化"]
        audience = inp.target_audience or "目标受众"

        user_prompt = f"""请为以下活动制定详细策划方案：

活动名称：{name}
活动类型：{etype}
活动规模：{scale}
举办地点：{location}
活动日期：{date}
预算范围：{budget}
活动目标：{', '.join(objectives)}
目标受众：{audience}

请输出：
1. 活动概述与核心亮点设计
2. 活动流程（时间线 + 各环节设计）
3. 场地与布置方案
4. 嘉宾邀请策略
5. 媒体传播计划（活动前、中、后）
6. 预算分配建议
7. 执行时间表（倒排计划）
8. 风险预案"""

        content = await self._llm.chat(user_prompt, system_message=self.SYSTEM_PROMPT)
        return {"workflow": self.name, "event_name": name, "content": content, "llm_generated": True}

    def _generate_template(self, inp: EventPlanWorkflowInput) -> dict:
        name = inp.event_name or "品牌活动"
        etype = inp.event_type or "发布会"
        scale = inp.scale or "中型（200人）"
        location = inp.location or "城市核心商务区"
        date = inp.date or "待定"
        budget = inp.budget_range or "50-100万"
        objectives = inp.objectives or ["品牌曝光", "用户触达", "产品推广"]
        audience = inp.target_audience or "目标客户群体"

        obj_lines = "\n".join(f"• {o}" for o in objectives)

        content = f"""🎉 活动策划方案 - {name}

━━ 活动概述 ━━
活动名称：{name}
活动类型：{etype}
活动规模：{scale}
举办地点：{location}
活动日期：{date}
预算范围：{budget}
活动目标：
{obj_lines}
目标受众：{audience}

━━ 核心亮点设计 ━━
1. 沉浸式体验区 — 让{audience}深度感受品牌价值
2. 互动装置 — 促进参与者主动传播
3. 亮点发布环节 — 制造话题焦点
4. 专属纪念品 — 增强活动记忆点

━━ 活动流程安排 ━━

活动前（T-30min）：签到、媒体采访、交流茶歇
09:00-09:30  开幕仪式 + 领导致辞
09:30-10:30  核心内容发布/主题演讲
10:30-11:00  嘉宾圆桌对话
11:00-11:30  互动体验区开放
11:30-12:00  媒体采访 + 自由交流
12:00+       答谢午宴（可选）

━━ 场地与布置方案 ━━
主舞台：品牌视觉VI贯穿，LED大屏背景
签到区：易拉宝 + 品牌装置打卡点
体验区：产品/服务互动体验空间
休息区：轻食茶歇 + 洽谈座区

━━ 媒体传播计划 ━━
活动前（T-14天）：预热物料发布，媒体邀约
活动前（T-3天）：倒计时预热，期待感营造
活动当天：实时直播，全程内容记录
活动后（T+1天）：精华内容二次传播

━━ 预算分配建议 ━━
• 场地租赁：30%
• 物料制作：20%
• 媒体传播：25%
• 嘉宾接待：15%
• 其他备用：10%

━━ 倒排执行计划 ━━
T-30天：确认场地、嘉宾邀请、媒体邀约启动
T-21天：物料设计稿确认，供应商签约
T-14天：预热传播启动
T-7天：彩排方案确认，人员分工
T-3天：场地布置开始，最终彩排
T+0：活动执行
T+3天：媒体报道汇总，效果复盘

━━ 风险预案 ━━
• 嘉宾缺席：准备备用演讲嘉宾
• 设备故障：备用设备就位，技术人员待命
• 舆情危机：公关预案，快速响应机制
• 天气影响（户外活动）：室内备选方案"""

        return {
            "workflow": self.name,
            "event_name": name,
            "event_type": etype,
            "content": content,
            "llm_generated": False,
            "metadata": {"scale": scale, "location": location, "budget": budget},
        }
