from dataclasses import dataclass, field


@dataclass
class ProductBriefInput:
    product_name: str = ""
    category: str = ""
    target_market: str = ""
    unique_value_proposition: str = ""
    features: list[str] = field(default_factory=list)
    price_positioning: str = ""
    competitors: list[str] = field(default_factory=list)


class ProductBriefWorkflow:
    name = "product_brief"
    description = "产品简报生成工作流"

    async def run(self, input_data: ProductBriefInput) -> dict:
        return self._generate(input_data)

    def _generate(self, inp: ProductBriefInput) -> dict:
        product = inp.product_name or "新产品"
        category = inp.category or "未分类"
        market = inp.target_market or "大众市场"
        uvp = inp.unique_value_proposition or "待定义"
        features = inp.features or ["功能1", "功能2"]
        price = inp.price_positioning or "中等价位"
        comps = inp.competitors or []

        brief = f"""📋 产品简报 - {product}

━━ 基本信息 ━━
产品名称: {product}
品类: {category}
目标市场: {market}
价格定位: {price}

━━ 核心定位 ━━
独特价值主张 (UVP): {uvp}

━━ 核心功能 ━━
{chr(10).join(f'• {f}' for f in features)}

━━ 竞争格局 ━━
{'暂无竞品信息' if not comps else chr(10).join(f'• {c}' for c in comps)}

━━ 营销方向建议 ━━
1. 定位策略: 基于 UVP 差异化定位
2. 目标人群画像: 根据 {market} 细分
3. 渠道优先级: 线上+线下组合
4. 内容主题: 围绕核心功能展开
5. 价格沟通: 强调性价比/价值而非价格本身

━━ 下一步行动 ━━
□ 完善目标用户调研
□ 收集竞品详细分析
□ 制定内容日历
□ 设计视觉识别系统"""

        return {
            "workflow": self.name,
            "product": product,
            "brief": brief,
            "structured_data": {
                "name": product,
                "category": category,
                "market": market,
                "uvp": uvp,
                "features": features,
                "price": price,
                "competitors": comps,
            },
        }
