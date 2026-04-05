
"""
三层架构任务路由器

基于用户设想的企业版 OpenClaw 三层架构：
- 顶层：GPT 5.4 / Claude / Gemini - 高价值复杂任务
- 中层：Kimi / MiniMax / GLM - 日常主力对话
- 底层：Gemma / Qwen3 - 本地零成本任务
"""

import asyncio
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable, Tuple
from enum import Enum


class TaskTier(Enum):
    """任务层级"""
    TOP = "top"
    MIDDLE = "middle"
    BOTTOM = "bottom"


@dataclass
class TaskClassification:
    """任务分类结果"""
    tier: TaskTier
    confidence: float
    reasoning: str
    keywords: List[str] = field(default_factory=list)


@dataclass
class ModelConfig:
    """模型配置"""
    tier: TaskTier
    model_ids: List[str]
    cost_per_token: float = 0.0
    max_tokens: int = 128000
    capabilities: List[str] = field(default_factory=list)


class TaskRouter:
    """
    三层架构任务路由器
    
    智能判断任务复杂度，分配到合适的层级模型
    """

    def __init__(self):
        self.model_configs: Dict[TaskTier, ModelConfig] = {}
        self._init_default_configs()
        self._init_classification_rules()

    def _init_default_configs(self):
        """初始化默认模型配置"""
        
        self.model_configs[TaskTier.TOP] = ModelConfig(
            tier=TaskTier.TOP,
            model_ids=[
                "aihubmix/claude-opus-4-6",
                "aihubmix/gpt-5",
                "aihubmix/gemini-3-pro-preview",
            ],
            cost_per_token=0.000015,
            max_tokens=128000,
            capabilities=[
                "system_architecture",
                "roadmap_planning",
                "complex_reasoning",
                "long_context",
                "high_business_value"
            ]
        )
        
        self.model_configs[TaskTier.MIDDLE] = ModelConfig(
            tier=TaskTier.MIDDLE,
            model_ids=[
                "aihubmix/kimi-k2-0711-preview",
                "aihubmix/DeepSeek-V3",
                "nvidia/moonshotai/kimi-k2.5",
            ],
            cost_per_token=0.000003,
            max_tokens=128000,
            capabilities=[
                "daily_conversation",
                "data_collection",
                "medium_complexity",
                "document_analysis"
            ]
        )
        
        self.model_configs[TaskTier.BOTTOM] = ModelConfig(
            tier=TaskTier.BOTTOM,
            model_ids=[
                "aihubmix/Qwen3-235B-A22B-Instruct-2507",
                "nvidia/microsoft/phi-3-mini-128k-instruct",
                "nvidia/mistralai/mistral-7b-instruct-v0.3",
            ],
            cost_per_token=0.0000005,
            max_tokens=128000,
            capabilities=[
                "heartbeat",
                "embedding",
                "code_review",
                "tagging",
                "simple_classification",
                "high_frequency"
            ]
        )

    def _init_classification_rules(self):
        """初始化分类规则"""
        
        self.top_keywords = [
            "架构", "设计", "roadmap", "规划", "战略", 
            "复杂", "推理", "高价值", "商业", "创新",
            "system", "architecture", "design", "complex",
            "推理", "判断", "方向", "决策"
        ]
        
        self.bottom_keywords = [
            "heartbeat", "保活", "embedding", "向量化",
            "代码审查", "打标", "分类", "简单", "重复",
            "后勤", "小活", "高频", "判断", "检查",
            "tag", "classify", "simple", "repeat", "check"
        ]
        
        self.top_patterns = [
            r"如何设计.*架构",
            r".*的.*规划",
            r"战略.*",
            r"请分析.*复杂",
            r".*的创新方案",
        ]
        
        self.bottom_patterns = [
            r"检查.*代码",
            r"给.*打标",
            r"生成.*embedding",
            r"heartbeat",
            r"简单.*判断",
        ]

    def classify_task(self, task_description: str):
        task_lower = task_description.lower()
        score_top = 0.0
        score_middle = 0.0
        score_bottom = 0.0
        matched_keywords = []
        
        for keyword in self.top_keywords:
            if keyword.lower() in task_lower:
                score_top += 0.15
                matched_keywords.append(keyword)
        
        for pattern in self.top_patterns:
            if re.search(pattern, task_description, re.IGNORECASE):
                score_top += 0.2
        
        for keyword in self.bottom_keywords:
            if keyword.lower() in task_lower:
                score_bottom += 0.15
                matched_keywords.append(keyword)
        
        for pattern in self.bottom_patterns:
            if re.search(pattern, task_description, re.IGNORECASE):
                score_bottom += 0.2
        
        task_length = len(task_description)
        if task_length > 500:
            score_top += 0.1
        elif task_length < 100 and score_bottom > 0:
            score_bottom += 0.1
        
        if score_top == 0 and score_bottom == 0:
            score_middle = 0.5
        
        scores = {
            TaskTier.TOP: score_top,
            TaskTier.MIDDLE: score_middle,
            TaskTier.BOTTOM: score_bottom
        }
        
        best_tier = max(scores, key=scores.get)
        confidence = scores[best_tier]
        
        reasoning = self._generate_reasoning(best_tier, scores, matched_keywords)
        
        return TaskClassification(
            tier=best_tier,
            confidence=confidence,
            reasoning=reasoning,
            keywords=matched_keywords
        )

    def _generate_reasoning(self, tier: TaskTier, scores: Dict, keywords: List[str]):
        base_reasons = {
            TaskTier.TOP: [
                "检测到架构设计、战略规划等高价值关键词",
                "任务描述较长，可能涉及复杂推理",
                "匹配到复杂任务模式"
            ],
            TaskTier.MIDDLE: [
                "日常对话任务，适合中层模型处理",
                "未检测到明显的顶层或底层特征",
                "中等复杂度任务"
            ],
            TaskTier.BOTTOM: [
                "检测到简单分类、打标、embedding等关键词",
                "任务描述简短明确",
                "适合本地模型高效处理"
            ]
        }
        
        reason_parts = []
        if keywords:
            reason_parts.append("匹配关键词: " + ", ".join(keywords[:3]))
        
        reason_parts.extend(base_reasons[tier][:2])
        
        score_info = "分数: 顶层={:.2f}, 中层={:.2f}, 底层={:.2f}".format(
            scores[TaskTier.TOP], scores[TaskTier.MIDDLE], scores[TaskTier.BOTTOM]
        )
        reason_parts.append(score_info)
        
        return "\n".join(reason_parts)

    def get_model_for_task(self, task_description: str):
        classification = self.classify_task(task_description)
        config = self.model_configs[classification.tier]
        
        model_id = config.model_ids[0]
        
        estimated_cost = config.cost_per_token * 1000
        
        return model_id, classification.tier, estimated_cost

    def get_all_tier_info(self):
        info = {}
        for tier, config in self.model_configs.items():
            info[tier.value] = {
                "models": config.model_ids,
                "cost_per_token": config.cost_per_token,
                "capabilities": config.capabilities
            }
        return info


class CostOptimizer:
    """
    成本优化器
    
    跟踪使用情况，优化成本分配
    """
    
    def __init__(self, router: TaskRouter):
        self.router = router
        self.usage_stats: Dict[TaskTier, int] = {
            TaskTier.TOP: 0,
            TaskTier.MIDDLE: 0,
            TaskTier.BOTTOM: 0
        }
        self.total_cost = 0.0
        self.task_history: List[Dict] = []

    def record_task(self, tier: TaskTier, tokens_used: int, actual_cost: float):
        self.usage_stats[tier] += 1
        self.total_cost += actual_cost
        self.task_history.append({
            "tier": tier.value,
            "tokens": tokens_used,
            "cost": actual_cost
        })

    def get_usage_report(self):
        total_tasks = sum(self.usage_stats.values())
        tier_distribution = {}
        
        for tier, count in self.usage_stats.items():
            percentage = (count / total_tasks * 100) if total_tasks > 0 else 0
            tier_distribution[tier.value] = {
                "count": count,
                "percentage": percentage
            }
        
        return {
            "total_tasks": total_tasks,
            "total_cost": self.total_cost,
            "tier_distribution": tier_distribution,
            "average_cost_per_task": self.total_cost / total_tasks if total_tasks > 0 else 0
        }

    def suggest_optimization(self):
        suggestions = []
        report = self.get_usage_report()
        
        top_percentage = report["tier_distribution"].get("top", {}).get("percentage", 0)
        if top_percentage > 40:
            suggestions.append("顶层模型使用比例过高，考虑将一些任务下移到中层")
        
        bottom_percentage = report["tier_distribution"].get("bottom", {}).get("percentage", 0)
        if bottom_percentage < 20:
            suggestions.append("可以考虑将更多简单任务下移到底层模型")
        
        return suggestions


__all__ = [
    "TaskTier",
    "TaskClassification",
    "ModelConfig",
    "TaskRouter",
    "CostOptimizer",
]
