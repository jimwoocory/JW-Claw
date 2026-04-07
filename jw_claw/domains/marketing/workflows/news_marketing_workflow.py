from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class NewsMarketingWorkflowInput:
    keyword: str = ""
    brand_name: str = ""
    target_audience: str = ""
    news_angle: str = ""
    platforms: list[str] = field(default_factory=list)


class NewsMarketingWorkflow:
    name = "news_marketing"
    description = "基于新闻热点的营销方案工作流"

    SYSTEM_PROMPT = """你是一位专业的新闻营销策划师，擅长将新闻热点转化为品牌营销机会。
请基于给定的新闻关键词，生成专业的新闻营销方案和内容策略。"""

    def __init__(self, llm_client: Optional[Any] = None):
        self._llm = llm_client

    async def run(self, input_data: NewsMarketingWorkflowInput) -> dict:
        if self._llm is not None:
            return await self._run_with_llm(input_data)
        return self._generate_template(input_data)

    async def _run_with_llm(self, inp: NewsMarketingWorkflowInput) -> dict:
        keyword = inp.keyword or "行业新闻"
        brand = inp.brand_name or "品牌"
        audience = inp.target_audience or "目标用户"
        angle = inp.news_angle or "行业洞察"
        platforms = inp.platforms or ["微信公众号", "微博", "行业媒体"]

        user_prompt = f"""请基于以下新闻关键词制定营销方案：

新闻关键词：{keyword}
品牌名称：{brand}
目标受众：{audience}
切入角度：{angle}
目标平台：{', '.join(platforms)}

请输出：
1. 新闻热点解读（当前舆论环境与受众关注点）
2. 品牌借势策略（如何将新闻与品牌价值关联）
3. 内容方案（每个平台的具体内容创意）
4. 核心文案（3条不同风格的标题+摘要）
5. 发布节奏建议
6. 风险预警（舆情风险点及规避建议）"""

        content = await self._llm.chat(user_prompt, system_message=self.SYSTEM_PROMPT)
        return {"workflow": self.name, "keyword": keyword, "content": content, "llm_generated": True}

    def _generate_template(self, inp: NewsMarketingWorkflowInput) -> dict:
        keyword = inp.keyword or "行业新闻"
        brand = inp.brand_name or "品牌"
        audience = inp.target_audience or "目标用户"
        platforms = inp.platforms or ["微信公众号", "微博", "行业媒体"]
        platform_str = "、".join(platforms)

        content = f"""📰 新闻营销方案 - {keyword}

━━ 新闻热点解读 ━━
关键词：{keyword}
舆论环境：该话题当前受到广泛关注，媒体报道密集
受众关注点：行业影响、政策解读、实际应用场景
传播特点：权威媒体引导，社交平台扩散

━━ 品牌借势策略 ━━

切入策略1: 专业解读型
以{brand}专业视角解读{keyword}对行业的影响，
为{audience}提供权威观点，建立思想领导力。

切入策略2: 应用场景型
展示{keyword}背景下{brand}的实际解决方案，
通过具体案例证明品牌价值。

切入策略3: 用户关怀型
从{audience}视角出发，解读{keyword}对他们的影响，
提供实用建议和应对方案。

━━ 各平台内容方案 ━━
发布平台：{platform_str}

微信公众号：深度分析文章，3000字左右
• 标题：「{keyword}时代，{audience}如何把握新机遇」

微博：观点性短内容 + 话题标签
• 内容：核心观点提炼，配置话题标签

行业媒体：专业白皮书或洞察报告

━━ 核心文案方向 ━━

版本A（权威型）：
「深度解读：{keyword}背后的趋势与机遇」

版本B（实用型）：
「{keyword}来了，{audience}需要做好这5件事」

版本C（情感型）：
「{keyword}改变了什么？{brand}与你一起面对新挑战」

━━ 发布节奏 ━━
T+0：第一时间发布核心观点（微博/朋友圈）
T+24h：深度分析文章（公众号）
T+72h：数据报告或专题内容（行业媒体）

━━ 风险预警 ━━
• 避免立场偏颇，保持客观中立
• 不过度蹭热点，确保内容与品牌调性匹配
• 实时监控舆论走向，准备应急预案"""

        return {
            "workflow": self.name,
            "keyword": keyword,
            "content": content,
            "llm_generated": False,
            "metadata": {"brand": brand, "audience": audience, "platforms": platforms},
        }
