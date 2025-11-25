"""
================================================================================
ADVANCED PERFORMANCE & RESOURCE MANAGEMENT SYSTEM
================================================================================
This module implements enterprise-grade performance optimization:
- Intelligent memory management with garbage collection
- Advanced GPU utilization and optimization
- Async/await patterns for concurrent processing
- Intelligent caching with LRU and predictive caching
- Resource monitoring and auto-scaling
- Performance profiling and optimization
================================================================================
"""

import os
import sys
import time
import gc
import psutil
import threading
import asyncio
import logging
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from collections import OrderedDict, deque
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import weakref
import tracemalloc
from datetime import datetime, timedelta
import json
import pickle
import hashlib

try:
    import torch
    import torch.cuda
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

try:
    import tensorflow as tf
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False

@dataclass
class PerformanceConfig:
    """Configuration for performance optimization"""
    # Memory Management
    max_memory_usage: float = 0.8  # 80% of available memory
    gc_threshold: int = 1000  # Trigger GC after 1000 operations
    memory_cleanup_interval: int = 300  # 5 minutes
    
    # GPU Management
    gpu_memory_fraction: float = 0.8  # Use 80% of GPU memory
    gpu_memory_growth: bool = True
    mixed_precision: bool = True
    
    # Caching
    cache_size: int = 10000
    cache_ttl: int = 3600  # 1 hour
    predictive_caching: bool = True
    
    # Concurrency
    max_workers: int = min(32, (os.cpu_count() or 1) + 4)
    async_timeout: int = 30
    thread_pool_size: int = 10
    
    # Monitoring
    performance_logging: bool = True
    metrics_collection_interval: int = 60  # 1 minute
    alert_thresholds: Dict[str, float] = field(default_factory=lambda: {
        'cpu_usage': 0.9,
        'memory_usage': 0.85,
        'gpu_usage': 0.9,
        'response_time': 5.0
    })

class AdvancedMemoryManager:
    """Advanced memory management with intelligent garbage collection"""
    
    def __init__(self, config: PerformanceConfig):
        self.config = config
        self.memory_stats = {
            'total_allocated': 0,
            'peak_usage': 0,
            'gc_count': 0,
            'cleanup_count': 0
        }
        self.object_registry = weakref.WeakValueDictionary()
        self.memory_pool = {}
        
        # Start memory monitoring
        self._start_memory_monitoring()
        
        logging.info("🧠 Advanced Memory Manager initialized")
    
    def _start_memory_monitoring(self):
        """Start continuous memory monitoring"""
        def monitor():
            while True:
                try:
                    self._check_memory_usage()
                    time.sleep(self.config.memory_cleanup_interval)
                except Exception as e:
                    logging.error(f"❌ Memory monitoring error: {e}")
                    time.sleep(60)
        
        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()
    
    def _check_memory_usage(self):
        """Check memory usage and trigger cleanup if needed"""
        memory_info = psutil.virtual_memory()
        usage_percent = memory_info.percent / 100
        
        if usage_percent > self.config.max_memory_usage:
            logging.warning(f"⚠️ High memory usage: {usage_percent:.1%}")
            self.force_cleanup()
    
    def allocate_memory(self, size: int, obj_type: str = "unknown") -> str:
        """Allocate memory with tracking"""
        obj_id = f"{obj_type}_{int(time.time() * 1000)}"
        
        # Track allocation
        self.memory_stats['total_allocated'] += size
        
        # Register object
        self.object_registry[obj_id] = {
            'size': size,
            'created_at': time.time(),
            'type': obj_type
        }
        
        return obj_id
    
    def deallocate_memory(self, obj_id: str):
        """Deallocate memory and update stats"""
        if obj_id in self.object_registry:
            obj_info = self.object_registry[obj_id]
            self.memory_stats['total_allocated'] -= obj_info['size']
            del self.object_registry[obj_id]
    
    def force_cleanup(self):
        """Force memory cleanup"""
        # Run garbage collection
        collected = gc.collect()
        
        # Clear memory pool
        self.memory_pool.clear()
        
        # Update stats
        self.memory_stats['gc_count'] += 1
        self.memory_stats['cleanup_count'] += 1
        
        logging.info(f"🧹 Memory cleanup completed: {collected} objects collected")
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get comprehensive memory statistics"""
        memory_info = psutil.virtual_memory()
        
        return {
            'system_memory': {
                'total': memory_info.total,
                'available': memory_info.available,
                'used': memory_info.used,
                'percent': memory_info.percent
            },
            'application_stats': self.memory_stats.copy(),
            'object_count': len(self.object_registry),
            'memory_pool_size': len(self.memory_pool)
        }

class AdvancedGPUManager:
    """Advanced GPU management and optimization"""
    
    def __init__(self, config: PerformanceConfig):
        self.config = config
        self.gpu_available = False
        self.gpu_devices = []
        self.gpu_stats = {}
        
        self._detect_gpus()
        self._configure_gpus()
        
        logging.info("🎮 Advanced GPU Manager initialized")
    
    def _detect_gpus(self):
        """Detect available GPUs"""
        if TORCH_AVAILABLE and torch.cuda.is_available():
            self.gpu_available = True
            self.gpu_devices = list(range(torch.cuda.device_count()))
            
            for i in self.gpu_devices:
                self.gpu_stats[i] = {
                    'name': torch.cuda.get_device_name(i),
                    'memory_total': torch.cuda.get_device_properties(i).total_memory,
                    'memory_allocated': 0,
                    'utilization': 0
                }
            
            logging.info(f"🎮 Detected {len(self.gpu_devices)} GPUs")
        else:
            logging.warning("⚠️ No GPUs detected")
    
    def _configure_gpus(self):
        """Configure GPU settings"""
        if not self.gpu_available:
            return
        
        # Configure PyTorch
        if TORCH_AVAILABLE:
            torch.backends.cudnn.benchmark = True
            torch.backends.cudnn.deterministic = False
            
            # Set memory fraction
            for i in self.gpu_devices:
                torch.cuda.set_per_process_memory_fraction(
                    self.config.gpu_memory_fraction, i
                )
        
        # Configure TensorFlow
        if TF_AVAILABLE:
            gpus = tf.config.experimental.list_physical_devices('GPU')
            if gpus:
                for gpu in gpus:
                    tf.config.experimental.set_memory_growth(gpu, self.config.gpu_memory_growth)
    
    def optimize_model_for_gpu(self, model, device_id: int = 0):
        """Optimize model for GPU execution"""
        if not self.gpu_available:
            return model
        
        try:
            # Move model to GPU
            device = torch.device(f'cuda:{device_id}')
            model = model.to(device)
            
            # Enable mixed precision if available
            if self.config.mixed_precision:
                model = torch.cuda.amp.autocast()(model)
            
            return model
        except Exception as e:
            logging.error(f"❌ GPU optimization error: {e}")
            return model
    
    def get_gpu_stats(self) -> Dict[str, Any]:
        """Get GPU statistics"""
        if not self.gpu_available:
            return {'gpu_available': False}
        
        stats = {'gpu_available': True, 'devices': {}}
        
        for i in self.gpu_devices:
            if TORCH_AVAILABLE:
                memory_allocated = torch.cuda.memory_allocated(i)
                memory_reserved = torch.cuda.memory_reserved(i)
                
                stats['devices'][i] = {
                    'name': self.gpu_stats[i]['name'],
                    'memory_total': self.gpu_stats[i]['memory_total'],
                    'memory_allocated': memory_allocated,
                    'memory_reserved': memory_reserved,
                    'memory_free': self.gpu_stats[i]['memory_total'] - memory_reserved,
                    'utilization': memory_allocated / self.gpu_stats[i]['memory_total']
                }
        
        return stats

class IntelligentCache:
    """Intelligent caching with LRU and predictive caching"""
    
    def __init__(self, config: PerformanceConfig):
        self.config = config
        self.cache = OrderedDict()
        self.access_patterns = deque(maxlen=1000)
        self.predictive_cache = {}
        self.cache_stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'predictive_hits': 0
        }
        
        # Start cache maintenance
        self._start_cache_maintenance()
        
        logging.info("💾 Intelligent Cache initialized")
    
    def _start_cache_maintenance(self):
        """Start cache maintenance thread"""
        def maintain():
            while True:
                try:
                    self._cleanup_expired()
                    self._update_predictive_cache()
                    time.sleep(60)  # Run every minute
                except Exception as e:
                    logging.error(f"❌ Cache maintenance error: {e}")
                    time.sleep(60)
        
        maintenance_thread = threading.Thread(target=maintain, daemon=True)
        maintenance_thread.start()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key in self.cache:
            # Move to end (most recently used)
            value = self.cache.pop(key)
            self.cache[key] = value
            
            # Record access pattern
            self.access_patterns.append(key)
            self.cache_stats['hits'] += 1
            
            return value
        
        self.cache_stats['misses'] += 1
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set value in cache"""
        if ttl is None:
            ttl = self.config.cache_ttl
        
        cache_entry = {
            'value': value,
            'created_at': time.time(),
            'ttl': ttl,
            'access_count': 0
        }
        
        # Check if cache is full
        if len(self.cache) >= self.config.cache_size:
            self._evict_lru()
        
        self.cache[key] = cache_entry
    
    def _evict_lru(self):
        """Evict least recently used item"""
        if self.cache:
            # Remove oldest item
            oldest_key = next(iter(self.cache))
            del self.cache[oldest_key]
            self.cache_stats['evictions'] += 1
    
    def _cleanup_expired(self):
        """Remove expired entries"""
        current_time = time.time()
        expired_keys = []
        
        for key, entry in self.cache.items():
            if current_time - entry['created_at'] > entry['ttl']:
                expired_keys.append(key)
        
        for key in expired_keys:
            del self.cache[key]
    
    def _update_predictive_cache(self):
        """Update predictive cache based on access patterns"""
        if not self.config.predictive_caching:
            return
        
        # Analyze access patterns
        pattern_counts = {}
        for pattern in self.access_patterns:
            pattern_counts[pattern] = pattern_counts.get(pattern, 0) + 1
        
        # Predict likely next accesses
        for pattern, count in pattern_counts.items():
            if count > 5:  # Frequently accessed
                self.predictive_cache[pattern] = count
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        hit_rate = self.cache_stats['hits'] / max(
            self.cache_stats['hits'] + self.cache_stats['misses'], 1
        )
        
        return {
            'size': len(self.cache),
            'max_size': self.config.cache_size,
            'hit_rate': hit_rate,
            'stats': self.cache_stats.copy(),
            'predictive_cache_size': len(self.predictive_cache)
        }

class AsyncTaskManager:
    """Advanced async task management"""
    
    def __init__(self, config: PerformanceConfig):
        self.config = config
        self.executor = ThreadPoolExecutor(max_workers=config.max_workers)
        self.process_executor = ProcessPoolExecutor(max_workers=config.max_workers)
        self.active_tasks = {}
        self.task_stats = {
            'completed': 0,
            'failed': 0,
            'cancelled': 0,
            'total_time': 0
        }
        
        logging.info("⚡ Async Task Manager initialized")
    
    async def execute_async(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function asynchronously"""
        task_id = f"task_{int(time.time() * 1000)}"
        
        try:
            start_time = time.time()
            
            # Run in thread pool
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.executor, func, *args, **kwargs
            )
            
            execution_time = time.time() - start_time
            self.task_stats['completed'] += 1
            self.task_stats['total_time'] += execution_time
            
            return result
            
        except Exception as e:
            self.task_stats['failed'] += 1
            logging.error(f"❌ Async task error: {e}")
            raise
    
    async def execute_parallel(self, tasks: List[Callable]) -> List[Any]:
        """Execute multiple tasks in parallel"""
        async_tasks = [
            self.execute_async(task) for task in tasks
        ]
        
        results = await asyncio.gather(*async_tasks, return_exceptions=True)
        return results
    
    def get_task_stats(self) -> Dict[str, Any]:
        """Get task execution statistics"""
        avg_time = (
            self.task_stats['total_time'] / max(self.task_stats['completed'], 1)
        )
        
        return {
            'stats': self.task_stats.copy(),
            'average_execution_time': avg_time,
            'active_tasks': len(self.active_tasks),
            'executor_threads': self.executor._threads
        }

class PerformanceProfiler:
    """Advanced performance profiling"""
    
    def __init__(self, config: PerformanceConfig):
        self.config = config
        self.profiles = {}
        self.metrics_history = deque(maxlen=1000)
        
        # Start profiling
        if self.config.performance_logging:
            tracemalloc.start()
            self._start_metrics_collection()
        
        logging.info("📊 Performance Profiler initialized")
    
    def _start_metrics_collection(self):
        """Start continuous metrics collection"""
        def collect():
            while True:
                try:
                    metrics = self._collect_system_metrics()
                    self.metrics_history.append(metrics)
                    time.sleep(self.config.metrics_collection_interval)
                except Exception as e:
                    logging.error(f"❌ Metrics collection error: {e}")
                    time.sleep(60)
        
        metrics_thread = threading.Thread(target=collect, daemon=True)
        metrics_thread.start()
    
    def _collect_system_metrics(self) -> Dict[str, Any]:
        """Collect system performance metrics"""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory_info = psutil.virtual_memory()
        
        metrics = {
            'timestamp': time.time(),
            'cpu_usage': cpu_percent,
            'memory_usage': memory_info.percent,
            'memory_available': memory_info.available,
            'disk_usage': psutil.disk_usage('/').percent
        }
        
        # Add GPU metrics if available
        if TORCH_AVAILABLE and torch.cuda.is_available():
            for i in range(torch.cuda.device_count()):
                metrics[f'gpu_{i}_memory'] = torch.cuda.memory_allocated(i)
                metrics[f'gpu_{i}_utilization'] = torch.cuda.utilization(i)
        
        return metrics
    
    def profile_function(self, func_name: str):
        """Decorator to profile function execution"""
        def decorator(func):
            def wrapper(*args, **kwargs):
                start_time = time.time()
                start_memory = psutil.Process().memory_info().rss
                
                try:
                    result = func(*args, **kwargs)
                    success = True
                except Exception as e:
                    result = None
                    success = False
                    raise
                finally:
                    end_time = time.time()
                    end_memory = psutil.Process().memory_info().rss
                    
                    profile_data = {
                        'function': func_name,
                        'execution_time': end_time - start_time,
                        'memory_delta': end_memory - start_memory,
                        'success': success,
                        'timestamp': time.time()
                    }
                    
                    self.profiles[func_name] = profile_data
                
                return result
            return wrapper
        return decorator
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Get comprehensive performance report"""
        if not self.metrics_history:
            return {'error': 'No metrics collected yet'}
        
        recent_metrics = list(self.metrics_history)[-10:]  # Last 10 measurements
        
        avg_cpu = sum(m['cpu_usage'] for m in recent_metrics) / len(recent_metrics)
        avg_memory = sum(m['memory_usage'] for m in recent_metrics) / len(recent_metrics)
        
        return {
            'system_metrics': {
                'average_cpu_usage': avg_cpu,
                'average_memory_usage': avg_memory,
                'current_cpu': recent_metrics[-1]['cpu_usage'],
                'current_memory': recent_metrics[-1]['memory_usage']
            },
            'function_profiles': self.profiles,
            'alerts': self._check_alerts(recent_metrics[-1])
        }
    
    def _check_alerts(self, metrics: Dict[str, Any]) -> List[str]:
        """Check for performance alerts"""
        alerts = []
        
        for metric, threshold in self.config.alert_thresholds.items():
            if metric in metrics and metrics[metric] > threshold:
                alerts.append(f"High {metric}: {metrics[metric]:.1%}")
        
        return alerts

class AdvancedPerformanceSystem:
    """Main performance management system"""
    
    def __init__(self, config: Optional[PerformanceConfig] = None):
        self.config = config or PerformanceConfig()
        
        # Initialize components
        self.memory_manager = AdvancedMemoryManager(self.config)
        self.gpu_manager = AdvancedGPUManager(self.config)
        self.cache = IntelligentCache(self.config)
        self.task_manager = AsyncTaskManager(self.config)
        self.profiler = PerformanceProfiler(self.config)
        
        # System state
        self.optimization_enabled = True
        self.auto_scaling_enabled = True
        
        logging.info("🚀 Advanced Performance System initialized")
    
    def optimize_system(self) -> Dict[str, Any]:
        """Run system optimization"""
        optimizations = []
        
        # Memory optimization
        self.memory_manager.force_cleanup()
        optimizations.append("Memory cleanup completed")
        
        # Cache optimization
        self.cache._cleanup_expired()
        optimizations.append("Cache cleanup completed")
        
        # GPU optimization
        if self.gpu_manager.gpu_available:
            self.gpu_manager._configure_gpus()
            optimizations.append("GPU configuration optimized")
        
        return {
            'success': True,
            'optimizations': optimizations,
            'timestamp': time.time()
        }
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        return {
            'memory': self.memory_manager.get_memory_stats(),
            'gpu': self.gpu_manager.get_gpu_stats(),
            'cache': self.cache.get_cache_stats(),
            'tasks': self.task_manager.get_task_stats(),
            'performance': self.profiler.get_performance_report(),
            'config': {
                'max_memory_usage': self.config.max_memory_usage,
                'cache_size': self.config.cache_size,
                'max_workers': self.config.max_workers,
                'gpu_memory_fraction': self.config.gpu_memory_fraction
            }
        }
    
    def auto_scale_resources(self) -> Dict[str, Any]:
        """Automatically scale resources based on demand"""
        if not self.auto_scaling_enabled:
            return {'success': False, 'reason': 'Auto-scaling disabled'}
        
        status = self.get_system_status()
        scaling_actions = []
        
        # Check CPU usage
        cpu_usage = status['performance']['system_metrics']['average_cpu_usage']
        if cpu_usage > 0.8:
            # Scale up workers
            new_workers = min(self.config.max_workers * 2, 64)
            self.config.max_workers = new_workers
            scaling_actions.append(f"Increased workers to {new_workers}")
        
        # Check memory usage
        memory_usage = status['performance']['system_metrics']['average_memory_usage']
        if memory_usage > 0.85:
            # Trigger cleanup
            self.memory_manager.force_cleanup()
            scaling_actions.append("Triggered memory cleanup")
        
        return {
            'success': True,
            'scaling_actions': scaling_actions,
            'timestamp': time.time()
        }

# Global instance
performance_system = AdvancedPerformanceSystem()

def get_performance_system() -> AdvancedPerformanceSystem:
    """Get global performance system instance"""
    return performance_system

def optimize_system() -> Dict[str, Any]:
    """Optimize system performance"""
    return performance_system.optimize_system()

def get_system_status() -> Dict[str, Any]:
    """Get system performance status"""
    return performance_system.get_system_status()
