
#!/usr/bin/env python3
"""
测试三层架构任务路由器
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'openclaw_core'))

from task_router import TaskRouter, CostOptimizer, TaskTier


def test_task_classification():
    """测试任务分类功能"""
    print("=" * 70)
    print("测试 1: 任务分类功能")
    print("=" * 70)
    
    router = TaskRouter()
    
    test_tasks = [
        # 顶层任务
        ("请帮我设计一个微服务架构，包含用户服务、订单服务和支付服务", TaskTier.TOP),
        ("我们公司未来3年的技术 roadmap 应该如何规划？", TaskTier.TOP),
        ("分析一下这个复杂的商业问题，给出创新解决方案", TaskTier.TOP),
        
        # 中层任务
        ("帮我整理一下今天的会议记录", TaskTier.MIDDLE),
        ("搜索一下关于AI最新进展的资料", TaskTier.MIDDLE),
        ("分析一下这个文档的主要内容", TaskTier.MIDDLE),
        
        # 底层任务
        ("生成这段文本的 embedding 向量", TaskTier.BOTTOM),
        ("检查一下这段代码有没有语法错误", TaskTier.BOTTOM),
        ("给这些数据打个标签", TaskTier.BOTTOM),
        ("heartbeat 保活检查", TaskTier.BOTTOM),
        
        # 模糊任务（应该分到中层）
        ("你好，今天天气怎么样？", TaskTier.MIDDLE),
        ("帮我写个简单的 Python 脚本", TaskTier.MIDDLE),
    ]
    
    correct_count = 0
    total_count = len(test_tasks)
    
    for task, expected_tier in test_tasks:
        classification = router.classify_task(task)
        is_correct = classification.tier == expected_tier
        if is_correct:
            correct_count += 1
        
        status = "✅" if is_correct else "❌"
        print(f"\n{status} 任务: {task[:60]}...")
        print(f"   预期: {expected_tier.value}, 实际: {classification.tier.value}")
        print(f"   置信度: {classification.confidence:.2f}")
        print(f"   推理: {classification.reasoning[:100]}...")
    
    accuracy = correct_count / total_count * 100
    print(f"\n{'=' * 70}")
    print(f"分类准确率: {correct_count}/{total_count} ({accuracy:.1f}%)")
    print(f"{'=' * 70}\n")
    
    return accuracy &gt;= 80


def test_model_selection():
    """测试模型选择功能"""
    print("=" * 70)
    print("测试 2: 模型选择和成本估算")
    print("=" * 70)
    
    router = TaskRouter()
    
    test_tasks = [
        "设计一个可扩展的系统架构",
        "整理一下这些资料",
        "生成 embedding",
    ]
    
    for task in test_tasks:
        model_id, tier, estimated_cost = router.get_model_for_task(task)
        print(f"\n📋 任务: {task[:50]}...")
        print(f"   层级: {tier.value}")
        print(f"   模型: {model_id}")
        print(f"   预估成本(1000 tokens): ${estimated_cost:.6f}")
    
    print("\n" + "=" * 70 + "\n")


def test_cost_optimizer():
    """测试成本优化器"""
    print("=" * 70)
    print("测试 3: 成本优化器")
    print("=" * 70)
    
    router = TaskRouter()
    optimizer = CostOptimizer(router)
    
    # 模拟一些任务
    test_scenarios = [
        ("设计架构", TaskTier.TOP, 2000, 0.03),
        ("整理资料", TaskTier.MIDDLE, 1500, 0.0045),
        ("生成embedding", TaskTier.BOTTOM, 500, 0.00025),
        ("日常对话", TaskTier.MIDDLE, 800, 0.0024),
        ("代码审查", TaskTier.BOTTOM, 1000, 0.0005),
    ]
    
    for task_name, tier, tokens, cost in test_scenarios:
        optimizer.record_task(tier, tokens, cost)
        print(f"📝 记录任务: {task_name} - 层级: {tier.value}, Tokens: {tokens}, 成本: ${cost:.4f}")
    
    # 获取使用报告
    report = optimizer.get_usage_report()
    print(f"\n📊 使用报告:")
    print(f"   总任务数: {report['total_tasks']}")
    print(f"   总成本: ${report['total_cost']:.4f}")
    print(f"   平均每任务成本: ${report['average_cost_per_task']:.4f}")
    print(f"\n   层级分布:")
    for tier, data in report['tier_distribution'].items():
        print(f"     {tier}: {data['count']} 任务 ({data['percentage']:.1f}%)")
    
    # 优化建议
    suggestions = optimizer.suggest_optimization()
    if suggestions:
        print(f"\n💡 优化建议:")
        for suggestion in suggestions:
            print(f"   {suggestion}")
    
    print("\n" + "=" * 70 + "\n")


def test_tier_info():
    """测试层级信息获取"""
    print("=" * 70)
    print("测试 4: 层级配置信息")
    print("=" * 70)
    
    router = TaskRouter()
    tier_info = router.get_all_tier_info()
    
    for tier_name, info in tier_info.items():
        tier_display = {
            "top": "🔝 顶层",
            "middle": "📊 中层",
            "bottom": "🏭 底层"
        }.get(tier_name, tier_name)
        
        print(f"\n{tier_display} ({tier_name}):")
        print(f"   模型: {', '.join(info['models'][:2])}...")
        print(f"   每 Token 成本: ${info['cost_per_token']:.8f}")
        print(f"   能力: {', '.join(info['capabilities'])}")
    
    print("\n" + "=" * 70 + "\n")


def main():
    """主测试函数"""
    print("\n" + "🚀" * 25)
    print("🚀  企业版 OpenClaw 三层架构测试套件  🚀")
    print("🚀" * 25 + "\n")
    
    results = []
    
    # 测试 1: 任务分类
    try:
        results.append(("任务分类", test_task_classification()))
    except Exception as e:
        print(f"❌ 任务分类测试失败: {e}")
        results.append(("任务分类", False))
    
    # 测试 2: 模型选择
    try:
        test_model_selection()
        results.append(("模型选择", True))
    except Exception as e:
        print(f"❌ 模型选择测试失败: {e}")
        results.append(("模型选择", False))
    
    # 测试 3: 成本优化器
    try:
        test_cost_optimizer()
        results.append(("成本优化器", True))
    except Exception as e:
        print(f"❌ 成本优化器测试失败: {e}")
        results.append(("成本优化器", False))
    
    # 测试 4: 层级信息
    try:
        test_tier_info()
        results.append(("层级信息", True))
    except Exception as e:
        print(f"❌ 层级信息测试失败: {e}")
        results.append(("层级信息", False))
    
    # 总结
    print("📋" * 20)
    print("📋  测试总结  📋")
    print("📋" * 20)
    
    for test_name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"   {test_name}: {status}")
    
    all_passed = all(passed for _, passed in results)
    print(f"\n{'🎉 所有测试通过！' if all_passed else '⚠️ 部分测试失败'}")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
