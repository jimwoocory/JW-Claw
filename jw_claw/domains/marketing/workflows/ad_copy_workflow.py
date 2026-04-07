from dataclasses import dataclass, field


@dataclass
class AdCopyWorkflowInput:
    product_name: str = ""
    target_audience: str = ""
    platform: str = ""
    brand_tone: str = ""
    key_selling_points: list[str] = field(default_factory=list)
    competitors: list[str] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)


class AdCopyWorkflow:
    name = "ad_copy"
    description = "创意文案生成工作流"

    TEMPLATES = {
        "social_media": """✍️ 社交媒体文案 - {product_name}

📱 平台: {platform}
👥 目标受众: {target_audience}
🎯 品牌调性: {brand_tone}

━━━ 版本 A: 专业商务风 ━━━
{version_a}

━━━ 版本 B: 年轻活力风 ━━━
{version_b}

━━━ 版本 C: 温馨亲切风 ━━━
{version_c}

💡 配套建议:
• 标题选项: {titles}
• 话题标签: {hashtags}
• 最佳发布时间: {best_time}
• 视觉风格建议: {visual_style}""",

        "official_release": """📢 正式发布文案 - {product_name}

【产品名称】{product_name}

{lead_paragraph}

核心亮点:
{highlights}

详细信息:
{details}

了解更多: {cta}""",
    }

    async def run(self, input_data: AdCopyWorkflowInput) -> dict:
        return self._generate(input_data)

    def _generate(self, inp: AdCopyWorkflowInput) -> dict:
        product = inp.product_name or "新产品"
        audience = inp.target_audience or "目标用户"
        platform = inp.platform or "社交媒体"
        tone = inp.brand_tone or "专业友好"
        points = inp.key_selling_points or ["创新技术", "卓越品质"]

        version_a = f"""基于{product}的核心优势，为{audience}打造的专业级文案。

突出{points[0] if points else '产品价值'}，以数据驱动的方式呈现，
配合权威背书和用户证言，建立品牌信任感。"""

        version_b = f"""让{product}与{audience}产生共鸣！

用轻松活泼的语言，结合热点元素和生活场景，
让产品自然融入用户的日常对话中。"""

        version_c = f"""{product}，懂你所需。

从用户真实痛点出发，以温暖真诚的语气讲述产品故事，
让每一次阅读都成为一次有温度的沟通。"""

        template = self.TEMPLATES["social_media"]
        content = template.format(
            product_name=product,
            target_audience=audience,
            platform=platform,
            brand_tone=tone,
            version_a=version_a,
            version_b=version_b,
            version_c=version_c,
            titles=f"「{product}重新定义{audience}体验」| 「为什么{audience}都选择{product}」",
            hashtags=f"#{product.replace(' ', '')} #创新 #品质生活",
            best_time="工作日 10:00-12:00 或 20:00-22:00",
            visual_style="简洁现代，主色调建议使用品牌色，搭配高质量产品图",
        )

        return {
            "workflow": self.name,
            "product": product,
            "platform": platform,
            "content": content,
            "versions": {"A": version_a, "B": version_b, "C": version_c},
            "metadata": {
                "tone": tone,
                "selling_points": points,
                "word_count_estimate": len(content),
            },
        }
