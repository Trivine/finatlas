"""
Performance monitoring and optimization utilities
"""
import time
import functools
from typing import Callable, Any, Dict
from collections import defaultdict
import asyncio


class PerformanceMonitor:
    """Monitor and track performance metrics"""
    
    def __init__(self):
        self.metrics = defaultdict(list)
        self.call_counts = defaultdict(int)
        self.total_times = defaultdict(float)
    
    def track(self, operation_name: str):
        """Decorator to track function performance"""
        def decorator(func: Callable) -> Callable:
            if asyncio.iscoroutinefunction(func):
                @functools.wraps(func)
                async def async_wrapper(*args, **kwargs):
                    start = time.time()
                    try:
                        result = await func(*args, **kwargs)
                        return result
                    finally:
                        elapsed = time.time() - start
                        self.metrics[operation_name].append(elapsed)
                        self.call_counts[operation_name] += 1
                        self.total_times[operation_name] += elapsed
                return async_wrapper
            else:
                @functools.wraps(func)
                def sync_wrapper(*args, **kwargs):
                    start = time.time()
                    try:
                        result = func(*args, **kwargs)
                        return result
                    finally:
                        elapsed = time.time() - start
                        self.metrics[operation_name].append(elapsed)
                        self.call_counts[operation_name] += 1
                        self.total_times[operation_name] += elapsed
                return sync_wrapper
        return decorator
    
    def get_stats(self, operation_name: str) -> Dict[str, Any]:
        """Get statistics for an operation"""
        if operation_name not in self.metrics:
            return {
                "calls": 0,
                "total_time": 0,
                "average_time": 0,
                "min_time": 0,
                "max_time": 0
            }
        
        times = self.metrics[operation_name]
        return {
            "calls": self.call_counts[operation_name],
            "total_time": self.total_times[operation_name],
            "average_time": sum(times) / len(times) if times else 0,
            "min_time": min(times) if times else 0,
            "max_time": max(times) if times else 0,
            "recent_avg": sum(times[-10:]) / len(times[-10:]) if len(times) >= 10 else sum(times) / len(times) if times else 0
        }
    
    def get_all_stats(self) -> Dict[str, Dict[str, Any]]:
        """Get statistics for all operations"""
        return {
            operation: self.get_stats(operation)
            for operation in self.metrics.keys()
        }
    
    def reset(self, operation_name: str = None):
        """Reset statistics"""
        if operation_name:
            self.metrics.pop(operation_name, None)
            self.call_counts.pop(operation_name, None)
            self.total_times.pop(operation_name, None)
        else:
            self.metrics.clear()
            self.call_counts.clear()
            self.total_times.clear()


# Global performance monitor instance
performance_monitor = PerformanceMonitor()
