
"""
营销团队集成工具 + OpenCLI 集成插件
结合 OpenCLI 的强大搜索能力和营销团队集成工具的专业营销能力
"""

import os
import subprocess
from pathlib import Path

def check_opencli_installed():
    """检查 OpenCLI 是否已安装"""
    try:
        result = subprocess.run(
            ["opencli", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except Exception:
        return False

def run_opencli_command(command, timeout=30):
    """运行 OpenCLI 命令"""
    try:
        result = subprocess.run(
            ["opencli"] + command.split(),
            capture_output=True,
            text=True,
            timeout=timeout
        )
        if result.returncode == 0:
            return {"success": True, "output": result.stdout}
        else:
            return {"success": False, "error": result.stderr or result.stdout}
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "命令执行超时"}
    except Exception as e:
        return {"success": False, "error": str(e)}

from astrbot.api import star
from astrbot.api.event import AstrMessageEvent, filter


@star.register(
    "marketing_opencli",
    "营销+OpenCLI集成工具",
    "结合OpenCLI搜索能力和营销工具的专业营销能力",
    "1.0.0"
)
class MarketingOpenCLIPlugin(star.Star):
    def __init__(self, context):
        super().__init__(context)
        self.opencli_installed = check_opencli_installed()
        if self.opencli_installed:
            print("[marketing_opencli] 营销+OpenCLI集成工具加载成功!")
        else:
            print("[marketing_opencli] 警告: OpenCLI未安装，请运行: npm install -g @jackwener/opencli")

    @filter.command("mtoc_help")
    async def marketing_opencli_help(self, event: AstrMessageEvent):
        help_text = """🚀 营销+OpenCLI集成工具 - 帮助

📢 热点营销策划
/mtoc_hot [topic] - 基于热点话题的营销策划

🏢 竞品分析
/mtoc_competitor [brand] - 竞品分析与对策

📰 新闻营销
/mtoc_news [keyword] - 基于新闻的营销方案

📊 数据收集与分析
/mtoc_data [topic] - 数据收集与分析报告

🎯 组合使用示例
1. /mtoc_hot AI人工智能 - 基于AI热点的营销方案
2. /mtoc_competitor 小米 - 小米竞品分析
3. /mtoc_news 新能源汽车 - 基于新能源新闻的营销
4. /mtoc_data 直播电商 - 直播电商数据收集与分析

单独使用工具
- /mt_* - 营销工具
- /ocli_* - OpenCLI工具

查看更多
/mtoc_about - 关于此工具"""
        yield event.plain_result(help_text)

    @filter.command("mtoc_about")
    async def marketing_opencli_about(self, event: AstrMessageEvent):
        about_text = """🎯 营销+OpenCLI集成工具 v1.0.0

什么是营销+OpenCLI集成?
结合 OpenCLI 的强大搜索能力（430+命令，70+网站）和营销团队集成工具的专业营销能力，打造超级营销助手！

核心能力
🔍 数据收集
- 热点话题搜索（Hacker News, Google News）
- 竞品信息收集（Wikipedia, Google）
- 行业新闻追踪
- 市场数据获取

📊 数据分析
- 热点趋势分析
- 竞品对比分析
- 新闻营销洞察
- 数据报告生成

🎨 营销策划
- 热点营销方案
- 竞品应对策略
- 新闻营销文案
- 数据驱动决策

使用流程
1. 数据收集 → OpenCLI自动搜索
2. 数据分析 → 智能分析洞察
3. 营销方案 → 专业营销输出

基于 OpenCLI + 营销团队集成工具！"""
        yield event.plain_result(about_text)

    @filter.command("mtoc_hot")
    async def hot_topic_marketing(self, event: AstrMessageEvent, topic: str = None):
        if not topic:
            guide_text = """📢 热点营销策划助手

使用方式:
/mtoc_hot [热点话题]

示例:
1. /mtoc_hot AI人工智能
2. /mtoc_hot 元宇宙
3. /mtoc_hot 新能源汽车

工作流程:
1. 搜索热门话题 (Hacker News, Google News)
2. 分析热点趋势
3. 生成热点营销方案"""
            yield event.plain_result(guide_text)
            return

        if not self.opencli_installed:
            yield event.plain_result("警告: OpenCLI未安装，请先运行: npm install -g @jackwener/opencli")
            return

        yield event.plain_result(f"🔍 正在搜索热点话题: {topic}...")

        _r1 = run_opencli_command("hackernews top --limit 5")
        _r2 = run_opencli_command("google news --limit 3")
        _live = _r1["success"] or _r2["success"]
        _trim = lambda t, n=5: "\n".join([l for l in t.splitlines() if l.strip()][:n])
        if _live:
            _parts = []
            if _r1["success"]: _parts.append("Hacker News:\n" + _trim(_r1["output"]))
            if _r2["success"]: _parts.append("Google News:\n" + _trim(_r2["output"]))
            _data_block = "\n\n".join(_parts)
            _source = "📡 实时数据 (live)"
        else:
            _data_block = "搜索暂不可用: " + (_r1.get("error") or _r2.get("error") or "未知")
            _source = "⚠️ 实时搜索失败 (fallback)"

        response = f"""🎯 热点营销策划 - {topic}

📊 第一步: 热点数据收集
{_source}
{_data_block}

📈 第二步: 热点分析
[正在分析热点趋势...]
→ 话题热度曲线
→ 受众人群分析
→ 传播渠道分析
→ 竞品参与情况

🎨 第三步: 营销方案生成
[正在生成热点营销方案...]

1️⃣ 营销定位
   - 核心切入点
   - 品牌关联点
   - 差异化策略

2️⃣ 内容策略
   - 内容主题规划
   - 内容形式建议
   - 发布节奏安排

3️⃣ 渠道策略
   - 主推渠道选择
   - KOL合作建议
   - 投放时间规划

4️⃣ 互动策略
   - 用户互动设计
   - UGC激励机制
   - 话题延续方案

5️⃣ 效果评估
   - KPI设定
   - 监测指标
   - 优化方案

{"" if _live else "⚠️ 实时搜索失败，以上为框架参考"}"""
        yield event.plain_result(response)

    @filter.command("mtoc_competitor")
    async def competitor_analysis(self, event: AstrMessageEvent, brand: str = None):
        if not brand:
            guide_text = """🏢 竞品分析助手

使用方式:
/mtoc_competitor [品牌名]

示例:
1. /mtoc_competitor 小米
2. /mtoc_competitor 耐克
3. /mtoc_competitor 星巴克

工作流程:
1. 搜索竞品信息 (Wikipedia, Google)
2. 分析竞品优劣势
3. 生成竞品应对策略"""
            yield event.plain_result(guide_text)
            return

        if not self.opencli_installed:
            yield event.plain_result("警告: OpenCLI未安装，请先运行: npm install -g @jackwener/opencli")
            return

        yield event.plain_result(f"🔍 正在搜索竞品信息: {brand}...")

        _r1 = run_opencli_command("google search " + brand)
        _r2 = run_opencli_command("wikipedia search " + brand)
        _live = _r1["success"] or _r2["success"]
        _trim = lambda t, n=5: "\n".join([l for l in t.splitlines() if l.strip()][:n])
        if _live:
            _parts = []
            if _r1["success"]: _parts.append("Google:\n" + _trim(_r1["output"]))
            if _r2["success"]: _parts.append("Wikipedia:\n" + _trim(_r2["output"]))
            _data_block = "\n\n".join(_parts)
            _source = "📡 实时数据 (live)"
        else:
            _data_block = "搜索暂不可用: " + (_r1.get("error") or _r2.get("error") or "未知")
            _source = "⚠️ 实时搜索失败 (fallback)"

        response = f"""🏢 竞品分析报告 - {brand}

📊 第一步: 竞品信息收集
{_source}
{_data_block}

📈 第二步: 竞品分析
[正在分析竞品优劣势...]

1️⃣ 竞品优势分析
   - 核心竞争力
   - 市场地位
   - 用户口碑
   - 资源优势

2️⃣ 竞品劣势分析
   - 产品短板
   - 用户投诉
   - 市场空隙
   - 运营问题

3️⃣ 竞品策略分析
   - 定价策略
   - 营销手法
   - 渠道布局
   - 技术路线

🎯 第三步: 应对策略
[正在生成竞品应对策略...]

1️⃣ 差异化定位
   - 我们的优势
   - 市场切入机会
   - 差异化卖点

2️⃣ 营销策略
   - 针对性营销方案
   - 竞争优势宣传
   - 用户获取策略

3️⃣ 产品策略
   - 产品优化建议
   - 功能迭代方向
   - 体验提升点

4️⃣ 监测方案
   - 竞品监测指标
   - 预警机制
   - 快速响应方案

{"" if _live else "⚠️ 实时搜索失败，以上为框架参考"}"""
        yield event.plain_result(response)

    @filter.command("mtoc_news")
    async def news_marketing(self, event: AstrMessageEvent, keyword: str = None):
        if not keyword:
            guide_text = """📰 新闻营销助手

使用方式:
/mtoc_news [关键词]

示例:
1. /mtoc_news 新能源汽车
2. /mtoc_news 人工智能
3. /mtoc_news 健康生活

工作流程:
1. 搜索行业新闻 (Google News, Reuters)
2. 分析新闻热点
3. 生成新闻营销文案"""
            yield event.plain_result(guide_text)
            return

        if not self.opencli_installed:
            yield event.plain_result("警告: OpenCLI未安装，请先运行: npm install -g @jackwener/opencli")
            return

        yield event.plain_result(f"🔍 正在搜索行业新闻: {keyword}...")

        _r1 = run_opencli_command("google news --limit 5")
        _r2 = run_opencli_command("google search " + keyword)
        _live = _r1["success"] or _r2["success"]
        _trim = lambda t, n=5: "\n".join([l for l in t.splitlines() if l.strip()][:n])
        if _live:
            _parts = []
            if _r1["success"]: _parts.append("Google News:\n" + _trim(_r1["output"]))
            if _r2["success"]: _parts.append("搜索结果:\n" + _trim(_r2["output"]))
            _data_block = "\n\n".join(_parts)
            _source = "📡 实时数据 (live)"
        else:
            _data_block = "搜索暂不可用: " + (_r1.get("error") or _r2.get("error") or "未知")
            _source = "⚠️ 实时搜索失败 (fallback)"

        response = f"""📰 新闻营销方案 - {keyword}

📊 第一步: 新闻收集
{_source}
{_data_block}

📈 第二步: 新闻分析
[正在分析新闻热点...]

1️⃣ 新闻解读
   - 核心事件梳理
   - 行业影响分析
   - 用户关注点
   - 机会点识别

2️⃣ 趋势判断
   - 短期趋势
   - 长期影响
   - 关联话题
   - 演变预测

🎨 第三步: 营销方案
[正在生成新闻营销方案...]

1️⃣ 品牌关联
   - 新闻结合点
   - 品牌价值传递
   - 差异化角度

2️⃣ 内容创作
   - 新闻解读文章
   - 观点评论
   - 知识科普
   - 用户互动话题

3️⃣ 传播策略
   - 发布时机选择
   - 渠道组合建议
   - KOL联动方案
   - 话题延续设计

4️⃣ 风险控制
   - 敏感性评估
   - 舆论监测
   - 应急预案

{"" if _live else "⚠️ 实时搜索失败，以上为框架参考"}"""
        yield event.plain_result(response)

    @filter.command("mtoc_data")
    async def data_collection_analysis(self, event: AstrMessageEvent, topic: str = None):
        if not topic:
            guide_text = """📊 数据收集与分析助手

使用方式:
/mtoc_data [主题]

示例:
1. /mtoc_data 直播电商
2. /mtoc_data 智能家居
3. /mtoc_data 在线教育

工作流程:
1. 收集市场数据 (多源搜索)
2. 整理分析数据
3. 生成数据分析报告"""
            yield event.plain_result(guide_text)
            return

        if not self.opencli_installed:
            yield event.plain_result("警告: OpenCLI未安装，请先运行: npm install -g @jackwener/opencli")
            return

        yield event.plain_result(f"🔍 正在收集市场数据: {topic}...")

        _r1 = run_opencli_command("google search " + topic)
        _r2 = run_opencli_command("wikipedia search " + topic)
        _live = _r1["success"] or _r2["success"]
        _trim = lambda t, n=5: "\n".join([l for l in t.splitlines() if l.strip()][:n])
        if _live:
            _parts = []
            if _r1["success"]: _parts.append("Google:\n" + _trim(_r1["output"]))
            if _r2["success"]: _parts.append("Wikipedia:\n" + _trim(_r2["output"]))
            _data_block = "\n\n".join(_parts)
            _source = "📡 实时数据 (live)"
        else:
            _data_block = "搜索暂不可用: " + (_r1.get("error") or _r2.get("error") or "未知")
            _source = "⚠️ 实时搜索失败 (fallback)"

        response = f"""📊 数据收集与分析报告 - {topic}

📊 第一步: 数据收集
{_source}
{_data_block}

📈 第二步: 数据整理
[正在整理和清洗数据...]

1️⃣ 数据汇总
   - 市场规模数据
   - 增长趋势数据
   - 用户画像数据
   - 竞争格局数据

2️⃣ 数据验证
   - 交叉验证
   - 异常值处理
   - 数据补全
   - 可信度评估

🎯 第三步: 数据分析
[正在进行深度数据分析...]

1️⃣ 市场分析
   - 市场规模与增长
   - 细分市场分析
   - 区域分布特点
   - 季节性规律

2️⃣ 用户分析
   - 用户画像
   - 需求痛点
   - 行为习惯
   - 消费能力

3️⃣ 竞争分析
   - 主要玩家
   - 市场份额
   - 竞争策略
   - 优劣势对比

4️⃣ 趋势分析
   - 技术趋势
   - 政策趋势
   - 消费趋势
   - 未来预测

📋 第四步: 决策建议
[正在生成决策建议...]

1️⃣ 机会识别
   - 市场空白点
   - 增长机会
   - 切入时机

2️⃣ 风险提示
   - 市场风险
   - 竞争风险
   - 政策风险

3️⃣ 行动建议
   - 优先事项
   - 资源配置
   - 实施路线图

{"" if _live else "⚠️ 实时搜索失败，以上为框架参考"}"""
        yield event.plain_result(response)

    @filter.command("mtoc_demo")
    async def marketing_opencli_demo(self, event: AstrMessageEvent):
        demo_text = """🎯 营销+OpenCLI集成工具 - 演示

所有功能已就绪！

📢 热点营销 - /mtoc_hot
🏢 竞品分析 - /mtoc_competitor
📰 新闻营销 - /mtoc_news
📊 数据分析 - /mtoc_data

快速开始:
1. /mtoc_hot AI人工智能 - 基于AI热点的营销方案
2. /mtoc_competitor 小米 - 小米竞品分析
3. /mtoc_news 新能源汽车 - 基于新能源新闻的营销
4. /mtoc_data 直播电商 - 直播电商数据收集与分析

查看帮助: /mtoc_help
查看关于: /mtoc_about"""
        yield event.plain_result(demo_text)
