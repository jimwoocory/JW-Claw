
"""
启动优化模块 - 并行预加载，借鉴 Claude Code 的设计

基于 Claude Code 的 Parallel Prefetch 设计
"""

import threading
from concurrent.futures import ThreadPoolExecutor
from functools import wraps


class PrefetchTask:
    """预加载任务"""
    def __init__(self, name, func):
        self.name = name
        self.func = func
        self.future = None
        self.result = None
        self.error = None
        self.started = False
        self.completed = False


class StartupOptimizer:
    """
    启动优化器

    基于 Claude Code 的 Parallel Prefetch 设计

    启动时并行预加载多个服务，而不是串行加载
    """

    def __init__(self, max_workers=4):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.tasks = {}
        self._lock = threading.Lock()

    def prefetch(self, name, func, *args, **kwargs):
        """
        添加预加载任务（立即开始执行）

        基于 Claude Code 的设计：
        startMdmRawRead()
        startKeychainPrefetch()

        示例:
            optimizer = StartupOptimizer()

            # 立即开始预加载，不阻塞
            optimizer.prefetch("ragflow", init_ragflow)
            optimizer.prefetch("memory", init_memory_lancedb)
            optimizer.prefetch("astrbot", init_astrbot)

            # 后续可以获取结果
            ragflow_result = optimizer.get_result("ragflow")
        """
        task = PrefetchTask(name=name, func=func)

        def wrapper():
            try:
                result = func(*args, **kwargs)
                task.result = result
                task.completed = True
                return result
            except Exception as e:
                task.error = e
                task.completed = True
                raise

        with self._lock:
            self.tasks[name] = task
            task.started = True
            task.future = self.executor.submit(wrapper)

        return task

    def get_result(self, name, timeout=None):
        """
        获取预加载任务的结果

        如果任务还没完成，会等待完成
        """
        with self._lock:
            task = self.tasks.get(name)
            if not task:
                raise ValueError(f"Prefetch task '{name}' not found")

        if task.error:
            raise task.error

        if task.future:
            return task.future.result(timeout=timeout)

        return task.result

    def wait_all(self, timeout=None):
        """
        等待所有预加载任务完成
        """
        futures = []
        with self._lock:
            for task in self.tasks.values():
                if task.future:
                    futures.append(task.future)

        for future in futures:
            future.result(timeout=timeout)

    def get_status(self):
        """
        获取所有预加载任务的状态
        """
        status = {}
        with self._lock:
            for name, task in self.tasks.items():
                status[name] = {
                    "started": task.started,
                    "completed": task.completed,
                    "has_error": task.error is not None,
                }
        return status

    def shutdown(self, wait=True):
        """
        关闭优化器
        """
        self.executor.shutdown(wait=wait)


# 全局优化器实例
_global_optimizer = None


def get_optimizer():
    """
    获取全局启动优化器实例
    """
    global _global_optimizer
    if _global_optimizer is None:
        _global_optimizer = StartupOptimizer()
    return _global_optimizer


def prefetch(name, func, *args, **kwargs):
    """
    便捷函数：使用全局优化器预加载

    示例:
        from openclaw_core import prefetch

        prefetch("ragflow", init_ragflow)
        prefetch("memory", init_memory_lancedb)
    """
    return get_optimizer().prefetch(name, func, *args, **kwargs)


def async_prefetch(func):
    """
    装饰器：标记函数为预加载函数

    示例:
        @async_prefetch
        def init_ragflow():
            # 初始化 RAGFlow
            pass

        # 启动时调用
        init_ragflow.prefetch()
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    def prefetch_now(*args, **kwargs):
        return prefetch(func.__name__, func, *args, **kwargs)

    wrapper.prefetch = prefetch_now
    return wrapper

