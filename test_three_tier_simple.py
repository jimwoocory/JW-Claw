
#!/usr/bin/env python3
"""
简单测试三层架构任务路由器
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'openclaw_core'))

from task_router import TaskRouter, CostOptimizer, TaskTier


def main():
    print("\n" + "=" * 70)
    print("企业版 OpenClaw 三层架构测试")
    print("=" * 70 + "\n")
    
    router = TaskRouter()
    
    # 测试任务分类
    test_tasks = [
        "请帮我设计一个微服务架构",
        "整理一下今天的会议记录",
        "生成这段文本的 embedding",
        "你好，今天天气怎么样",
    ]
    
    print("📋 任务分类测试:")
    print("-" * 50)
    
    for task in test_tasks:
        classification = router.classify_task(task)
        print(f"\n任务: {task}")
        print(f"  层级: {classification.tier.value}")
        print(f"  置信度: {classification.confidence:.2f}")
    
    print("\n" + "=" * 70)
    print("模型选择和成本估算:")
    print("-" * 50)
    
    for task in test_tasks:
        model_id, tier, cost = router.get_model_for_task(task)
        print(f"\n任务: {task[:40]}...")
        print(f"  模型: {model_id}")
        print(f"  预估成本: ${cost:.6f}")
    
    # 测试成本优化器
    print("\n" + "=" * 70)
    print("成本优化器测试:")
    print("-" * 50)
    
    optimizer = CostOptimizer(router)
    optimizer.record_task(TaskTier.TOP, 2000, 0.03)
    optimizer.record_task(TaskTier.MIDDLE, 1500, 0.0045)
    optimizer.record_task(TaskTier.BOTTOM, 500, 0.00025)
    
    report = optimizer.get_usage_report()
    print(f"总任务数: {report['total_tasks']}")
    print(f"总成本: ${report['total_cost']:.4f}")
    
    print("\n" + "=" * 70)
    print("✅ 测试完成!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
