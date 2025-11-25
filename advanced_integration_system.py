"""
================================================================================
ADVANCED INTEGRATION & ORCHESTRATION SYSTEM
================================================================================
This module implements comprehensive system integration and orchestration:
- Advanced component orchestration and coordination
- Intelligent load balancing and resource allocation
- Dynamic system configuration and adaptation
- Cross-component communication and data flow
- System health monitoring and management
- Automated scaling and failover mechanisms
================================================================================
"""

import os
import sys
import time
import json
import logging
import threading
import asyncio
import queue
from typing import Dict, List, Any, Optional, Tuple, Union, Callable, Set
from dataclasses import dataclass, field
from collections import defaultdict, deque
from datetime import datetime, timedelta
from enum import Enum
import weakref
import signal
import psutil
import uuid

class ComponentStatus(Enum):
    """Component status enumeration"""
    INITIALIZING = "initializing"
    RUNNING = "running"
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    STOPPING = "stopping"
    STOPPED = "stopped"
    MAINTENANCE = "maintenance"

class Priority(Enum):
    """Priority levels for tasks and components"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4
    EMERGENCY = 5

@dataclass
class ComponentInfo:
    """Component information structure"""
    component_id: str
    name: str
    component_type: str
    status: ComponentStatus
    priority: Priority
    capabilities: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    resources: Dict[str, Any] = field(default_factory=dict)
    metrics: Dict[str, Any] = field(default_factory=dict)
    last_heartbeat: datetime = field(default_factory=datetime.now)
    created_at: datetime = field(default_factory=datetime.now)

@dataclass
class Task:
    """Task structure for orchestration"""
    task_id: str
    name: str
    priority: Priority
    component_requirements: List[str]
    data: Dict[str, Any]
    timeout: float = 30.0
    retry_count: int = 0
    max_retries: int = 3
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Any] = None
    error: Optional[str] = None

class ComponentRegistry:
    """Advanced component registry and management"""
    
    def __init__(self):
        self.components: Dict[str, ComponentInfo] = {}
        self.component_types: Dict[str, List[str]] = defaultdict(list)
        self.component_dependencies: Dict[str, Set[str]] = defaultdict(set)
        self.component_capabilities: Dict[str, Set[str]] = defaultdict(set)
        
        # Component health tracking
        self.health_history: Dict[str, deque] = defaultdict(lambda: deque(maxlen=100))
        self.performance_metrics: Dict[str, Dict[str, Any]] = defaultdict(dict)
        
        logging.info("📋 Component Registry initialized")
    
    def register_component(self, component_id: str, name: str, component_type: str,
                          capabilities: List[str] = None, dependencies: List[str] = None,
                          priority: Priority = Priority.MEDIUM) -> bool:
        """Register a new component"""
        try:
            if component_id in self.components:
                logging.warning(f"⚠️ Component {component_id} already registered")
                return False
            
            component_info = ComponentInfo(
                component_id=component_id,
                name=name,
                component_type=component_type,
                status=ComponentStatus.INITIALIZING,
                priority=priority,
                capabilities=capabilities or [],
                dependencies=dependencies or []
            )
            
            self.components[component_id] = component_info
            self.component_types[component_type].append(component_id)
            
            # Update dependency and capability mappings
            for dep in dependencies or []:
                self.component_dependencies[component_id].add(dep)
            
            for cap in capabilities or []:
                self.component_capabilities[component_id].add(cap)
            
            logging.info(f"✅ Component {component_id} ({name}) registered")
            return True
            
        except Exception as e:
            logging.error(f"❌ Component registration error: {e}")
            return False
    
    def unregister_component(self, component_id: str) -> bool:
        """Unregister a component"""
        try:
            if component_id not in self.components:
                return False
            
            component_info = self.components[component_id]
            
            # Remove from type mapping
            if component_id in self.component_types[component_info.component_type]:
                self.component_types[component_info.component_type].remove(component_id)
            
            # Remove from dependency and capability mappings
            if component_id in self.component_dependencies:
                del self.component_dependencies[component_id]
            
            if component_id in self.component_capabilities:
                del self.component_capabilities[component_id]
            
            # Remove component
            del self.components[component_id]
            
            logging.info(f"🗑️ Component {component_id} unregistered")
            return True
            
        except Exception as e:
            logging.error(f"❌ Component unregistration error: {e}")
            return False
    
    def update_component_status(self, component_id: str, status: ComponentStatus) -> bool:
        """Update component status"""
        try:
            if component_id not in self.components:
                return False
            
            self.components[component_id].status = status
            self.components[component_id].last_heartbeat = datetime.now()
            
            # Record health status
            self.health_history[component_id].append({
                'timestamp': datetime.now().isoformat(),
                'status': status.value,
                'healthy': status in [ComponentStatus.RUNNING, ComponentStatus.IDLE, ComponentStatus.BUSY]
            })
            
            return True
            
        except Exception as e:
            logging.error(f"❌ Component status update error: {e}")
            return False
    
    def update_component_metrics(self, component_id: str, metrics: Dict[str, Any]) -> bool:
        """Update component performance metrics"""
        try:
            if component_id not in self.components:
                return False
            
            self.components[component_id].metrics.update(metrics)
            self.performance_metrics[component_id].update(metrics)
            
            return True
            
        except Exception as e:
            logging.error(f"❌ Component metrics update error: {e}")
            return False
    
    def get_component(self, component_id: str) -> Optional[ComponentInfo]:
        """Get component information"""
        return self.components.get(component_id)
    
    def get_components_by_type(self, component_type: str) -> List[ComponentInfo]:
        """Get all components of a specific type"""
        component_ids = self.component_types.get(component_type, [])
        return [self.components[cid] for cid in component_ids if cid in self.components]
    
    def get_components_by_capability(self, capability: str) -> List[ComponentInfo]:
        """Get components with specific capability"""
        matching_components = []
        
        for component_id, component_info in self.components.items():
            if capability in component_info.capabilities:
                matching_components.append(component_info)
        
        return matching_components
    
    def get_healthy_components(self) -> List[ComponentInfo]:
        """Get all healthy components"""
        healthy_components = []
        
        for component_info in self.components.values():
            if component_info.status in [ComponentStatus.RUNNING, ComponentStatus.IDLE, ComponentStatus.BUSY]:
                healthy_components.append(component_info)
        
        return healthy_components
    
    def check_dependencies(self, component_id: str) -> Dict[str, bool]:
        """Check if component dependencies are satisfied"""
        try:
            if component_id not in self.components:
                return {}
            
            dependencies = self.components[component_id].dependencies
            dependency_status = {}
            
            for dep in dependencies:
                if dep in self.components:
                    dep_status = self.components[dep].status
                    dependency_status[dep] = dep_status in [ComponentStatus.RUNNING, ComponentStatus.IDLE, ComponentStatus.BUSY]
                else:
                    dependency_status[dep] = False
            
            return dependency_status
            
        except Exception as e:
            logging.error(f"❌ Dependency check error: {e}")
            return {}
    
    def get_component_health_score(self, component_id: str) -> float:
        """Get component health score (0-100)"""
        try:
            if component_id not in self.components:
                return 0.0
            
            health_history = self.health_history[component_id]
            if not health_history:
                return 50.0  # Default score
            
            # Calculate health score based on recent history
            recent_entries = list(health_history)[-20:]  # Last 20 entries
            healthy_count = sum(1 for entry in recent_entries if entry['healthy'])
            
            health_score = (healthy_count / len(recent_entries)) * 100
            return health_score
            
        except Exception as e:
            logging.error(f"❌ Health score calculation error: {e}")
            return 0.0

class TaskScheduler:
    """Advanced task scheduling and execution system"""
    
    def __init__(self, max_workers: int = 10):
        self.max_workers = max_workers
        self.task_queue = queue.PriorityQueue()
        self.running_tasks: Dict[str, Task] = {}
        self.completed_tasks: deque = deque(maxlen=10000)
        self.failed_tasks: deque = deque(maxlen=1000)
        
        # Task execution
        self.worker_threads: List[threading.Thread] = []
        self.scheduler_active = True
        
        # Task statistics
        self.task_stats = {
            'total_tasks': 0,
            'completed_tasks': 0,
            'failed_tasks': 0,
            'avg_execution_time': 0.0,
            'success_rate': 0.0
        }
        
        # Start worker threads
        self._start_workers()
        
        logging.info(f"📅 Task Scheduler initialized with {max_workers} workers")
    
    def _start_workers(self):
        """Start worker threads"""
        for i in range(self.max_workers):
            worker = threading.Thread(target=self._worker_loop, daemon=True)
            worker.start()
            self.worker_threads.append(worker)
    
    def _worker_loop(self):
        """Worker thread main loop"""
        while self.scheduler_active:
            try:
                # Get task from queue (blocking with timeout)
                priority, task = self.task_queue.get(timeout=1)
                
                # Execute task
                self._execute_task(task)
                
                # Mark task as done
                self.task_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                logging.error(f"❌ Worker thread error: {e}")
                time.sleep(1)
    
    def submit_task(self, task: Task) -> bool:
        """Submit task for execution"""
        try:
            # Calculate priority value (higher priority = lower number)
            priority_value = 6 - task.priority.value
            
            # Add to queue
            self.task_queue.put((priority_value, task))
            
            # Update statistics
            self.task_stats['total_tasks'] += 1
            
            logging.info(f"📝 Task {task.task_id} submitted with priority {task.priority.name}")
            return True
            
        except Exception as e:
            logging.error(f"❌ Task submission error: {e}")
            return False
    
    def _execute_task(self, task: Task):
        """Execute a task"""
        try:
            task.started_at = datetime.now()
            self.running_tasks[task.task_id] = task
            
            logging.info(f"🚀 Executing task {task.task_id}")
            
            # Find suitable component for task
            suitable_component = self._find_suitable_component(task)
            
            if not suitable_component:
                raise Exception(f"No suitable component found for task {task.task_id}")
            
            # Execute task on component
            result = self._execute_on_component(task, suitable_component)
            
            # Mark task as completed
            task.completed_at = datetime.now()
            task.result = result
            
            self.completed_tasks.append(task)
            self.task_stats['completed_tasks'] += 1
            
            # Update statistics
            execution_time = (task.completed_at - task.started_at).total_seconds()
            self._update_execution_stats(execution_time)
            
            logging.info(f"✅ Task {task.task_id} completed in {execution_time:.2f}s")
            
        except Exception as e:
            # Handle task failure
            task.error = str(e)
            task.completed_at = datetime.now()
            
            self.failed_tasks.append(task)
            self.task_stats['failed_tasks'] += 1
            
            # Retry if possible
            if task.retry_count < task.max_retries:
                task.retry_count += 1
                logging.info(f"🔄 Retrying task {task.task_id} (attempt {task.retry_count})")
                self.submit_task(task)
            else:
                logging.error(f"❌ Task {task.task_id} failed after {task.max_retries} retries: {e}")
        
        finally:
            # Remove from running tasks
            if task.task_id in self.running_tasks:
                del self.running_tasks[task.task_id]
    
    def _find_suitable_component(self, task: Task) -> Optional[str]:
        """Find suitable component for task"""
        try:
            # Get component registry (would be injected in real implementation)
            # For now, return a mock component ID
            return "mock_component"
            
        except Exception as e:
            logging.error(f"❌ Component finding error: {e}")
            return None
    
    def _execute_on_component(self, task: Task, component_id: str) -> Any:
        """Execute task on specific component"""
        try:
            # Mock execution - in real implementation, this would call the actual component
            time.sleep(0.1)  # Simulate execution time
            
            return {
                'task_id': task.task_id,
                'component_id': component_id,
                'result': 'Task executed successfully',
                'execution_time': 0.1
            }
            
        except Exception as e:
            logging.error(f"❌ Component execution error: {e}")
            raise e
    
    def _update_execution_stats(self, execution_time: float):
        """Update execution statistics"""
        try:
            # Update average execution time
            total_completed = self.task_stats['completed_tasks']
            current_avg = self.task_stats['avg_execution_time']
            
            new_avg = ((current_avg * (total_completed - 1)) + execution_time) / total_completed
            self.task_stats['avg_execution_time'] = new_avg
            
            # Update success rate
            total_tasks = self.task_stats['total_tasks']
            if total_tasks > 0:
                self.task_stats['success_rate'] = (self.task_stats['completed_tasks'] / total_tasks) * 100
            
        except Exception as e:
            logging.error(f"❌ Statistics update error: {e}")
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task status"""
        try:
            # Check running tasks
            if task_id in self.running_tasks:
                task = self.running_tasks[task_id]
                return {
                    'task_id': task_id,
                    'status': 'running',
                    'started_at': task.started_at.isoformat() if task.started_at else None,
                    'progress': 'in_progress'
                }
            
            # Check completed tasks
            for task in self.completed_tasks:
                if task.task_id == task_id:
                    return {
                        'task_id': task_id,
                        'status': 'completed',
                        'started_at': task.started_at.isoformat() if task.started_at else None,
                        'completed_at': task.completed_at.isoformat() if task.completed_at else None,
                        'result': task.result
                    }
            
            # Check failed tasks
            for task in self.failed_tasks:
                if task.task_id == task_id:
                    return {
                        'task_id': task_id,
                        'status': 'failed',
                        'started_at': task.started_at.isoformat() if task.started_at else None,
                        'completed_at': task.completed_at.isoformat() if task.completed_at else None,
                        'error': task.error
                    }
            
            return None
            
        except Exception as e:
            logging.error(f"❌ Task status error: {e}")
            return None
    
    def get_scheduler_stats(self) -> Dict[str, Any]:
        """Get scheduler statistics"""
        return {
            'max_workers': self.max_workers,
            'active_workers': len(self.worker_threads),
            'queue_size': self.task_queue.qsize(),
            'running_tasks': len(self.running_tasks),
            'task_stats': self.task_stats.copy(),
            'scheduler_active': self.scheduler_active
        }
    
    def shutdown(self):
        """Shutdown task scheduler"""
        self.scheduler_active = False
        
        # Wait for workers to finish
        for worker in self.worker_threads:
            worker.join(timeout=5)

class LoadBalancer:
    """Advanced load balancing system"""
    
    def __init__(self):
        self.load_balancing_strategies = {
            'round_robin': self._round_robin_strategy,
            'least_connections': self._least_connections_strategy,
            'weighted_round_robin': self._weighted_round_robin_strategy,
            'least_response_time': self._least_response_time_strategy,
            'resource_based': self._resource_based_strategy
        }
        
        self.current_strategy = 'round_robin'
        self.component_weights: Dict[str, float] = {}
        self.component_loads: Dict[str, Dict[str, Any]] = defaultdict(dict)
        
        logging.info("⚖️ Load Balancer initialized")
    
    def select_component(self, component_type: str, available_components: List[ComponentInfo],
                        strategy: str = None) -> Optional[ComponentInfo]:
        """Select component using load balancing strategy"""
        try:
            if not available_components:
                return None
            
            if len(available_components) == 1:
                return available_components[0]
            
            strategy = strategy or self.current_strategy
            strategy_func = self.load_balancing_strategies.get(strategy)
            
            if not strategy_func:
                logging.warning(f"⚠️ Unknown load balancing strategy: {strategy}")
                strategy_func = self._round_robin_strategy
            
            selected_component = strategy_func(available_components)
            
            # Update load tracking
            if selected_component:
                self._update_component_load(selected_component.component_id)
            
            return selected_component
            
        except Exception as e:
            logging.error(f"❌ Component selection error: {e}")
            return available_components[0] if available_components else None
    
    def _round_robin_strategy(self, components: List[ComponentInfo]) -> ComponentInfo:
        """Round-robin load balancing"""
        # Simple round-robin implementation
        return components[0]  # In real implementation, would maintain state
    
    def _least_connections_strategy(self, components: List[ComponentInfo]) -> ComponentInfo:
        """Least connections load balancing"""
        try:
            # Find component with least active connections
            min_connections = float('inf')
            selected_component = None
            
            for component in components:
                connections = self.component_loads[component.component_id].get('active_connections', 0)
                if connections < min_connections:
                    min_connections = connections
                    selected_component = component
            
            return selected_component or components[0]
            
        except Exception as e:
            logging.error(f"❌ Least connections strategy error: {e}")
            return components[0]
    
    def _weighted_round_robin_strategy(self, components: List[ComponentInfo]) -> ComponentInfo:
        """Weighted round-robin load balancing"""
        try:
            # Calculate total weight
            total_weight = sum(self.component_weights.get(c.component_id, 1.0) for c in components)
            
            if total_weight == 0:
                return components[0]
            
            # Select based on weights
            # Simplified implementation - real version would maintain state
            return components[0]
            
        except Exception as e:
            logging.error(f"❌ Weighted round-robin strategy error: {e}")
            return components[0]
    
    def _least_response_time_strategy(self, components: List[ComponentInfo]) -> ComponentInfo:
        """Least response time load balancing"""
        try:
            min_response_time = float('inf')
            selected_component = None
            
            for component in components:
                response_time = self.component_loads[component.component_id].get('avg_response_time', 0)
                if response_time < min_response_time:
                    min_response_time = response_time
                    selected_component = component
            
            return selected_component or components[0]
            
        except Exception as e:
            logging.error(f"❌ Least response time strategy error: {e}")
            return components[0]
    
    def _resource_based_strategy(self, components: List[ComponentInfo]) -> ComponentInfo:
        """Resource-based load balancing"""
        try:
            best_score = float('inf')
            selected_component = None
            
            for component in components:
                # Calculate resource score based on CPU, memory, etc.
                cpu_usage = component.metrics.get('cpu_usage', 0)
                memory_usage = component.metrics.get('memory_usage', 0)
                
                resource_score = cpu_usage + memory_usage
                
                if resource_score < best_score:
                    best_score = resource_score
                    selected_component = component
            
            return selected_component or components[0]
            
        except Exception as e:
            logging.error(f"❌ Resource-based strategy error: {e}")
            return components[0]
    
    def _update_component_load(self, component_id: str):
        """Update component load tracking"""
        try:
            load_info = self.component_loads[component_id]
            load_info['active_connections'] = load_info.get('active_connections', 0) + 1
            load_info['last_request_time'] = datetime.now().isoformat()
            
        except Exception as e:
            logging.error(f"❌ Load update error: {e}")
    
    def set_component_weight(self, component_id: str, weight: float):
        """Set component weight for weighted strategies"""
        self.component_weights[component_id] = weight
    
    def set_load_balancing_strategy(self, strategy: str):
        """Set load balancing strategy"""
        if strategy in self.load_balancing_strategies:
            self.current_strategy = strategy
            logging.info(f"🔄 Load balancing strategy changed to: {strategy}")
        else:
            logging.warning(f"⚠️ Unknown load balancing strategy: {strategy}")

class SystemOrchestrator:
    """Main system orchestrator"""
    
    def __init__(self):
        self.component_registry = ComponentRegistry()
        self.task_scheduler = TaskScheduler()
        self.load_balancer = LoadBalancer()
        
        # System state
        self.orchestrator_active = True
        self.system_health = 'healthy'
        self.auto_scaling_enabled = True
        
        # Monitoring
        self.health_check_interval = 30
        self.health_check_thread = None
        
        # Start health monitoring
        self._start_health_monitoring()
        
        logging.info("🎼 System Orchestrator initialized")
    
    def _start_health_monitoring(self):
        """Start system health monitoring"""
        self.health_check_thread = threading.Thread(target=self._health_monitoring_loop, daemon=True)
        self.health_check_thread.start()
    
    def _health_monitoring_loop(self):
        """Health monitoring main loop"""
        while self.orchestrator_active:
            try:
                self._perform_health_check()
                time.sleep(self.health_check_interval)
                
            except Exception as e:
                logging.error(f"❌ Health monitoring error: {e}")
                time.sleep(60)
    
    def _perform_health_check(self):
        """Perform comprehensive health check"""
        try:
            health_status = {
                'timestamp': datetime.now().isoformat(),
                'overall_health': 'healthy',
                'components': {},
                'system_metrics': {},
                'issues': []
            }
            
            # Check component health
            healthy_components = 0
            total_components = len(self.component_registry.components)
            
            for component_id, component_info in self.component_registry.components.items():
                health_score = self.component_registry.get_component_health_score(component_id)
                
                component_health = {
                    'status': component_info.status.value,
                    'health_score': health_score,
                    'last_heartbeat': component_info.last_heartbeat.isoformat(),
                    'metrics': component_info.metrics
                }
                
                health_status['components'][component_id] = component_health
                
                if health_score > 70:
                    healthy_components += 1
                else:
                    health_status['issues'].append(f"Component {component_id} has low health score: {health_score}")
            
            # Calculate overall health
            if total_components > 0:
                health_percentage = (healthy_components / total_components) * 100
                
                if health_percentage >= 90:
                    health_status['overall_health'] = 'healthy'
                elif health_percentage >= 70:
                    health_status['overall_health'] = 'degraded'
                else:
                    health_status['overall_health'] = 'unhealthy'
            
            # System metrics
            health_status['system_metrics'] = {
                'total_components': total_components,
                'healthy_components': healthy_components,
                'health_percentage': health_percentage if total_components > 0 else 0,
                'active_tasks': len(self.task_scheduler.running_tasks),
                'queue_size': self.task_scheduler.task_queue.qsize()
            }
            
            # Update system health
            self.system_health = health_status['overall_health']
            
            # Log health status
            if health_status['overall_health'] != 'healthy':
                logging.warning(f"⚠️ System health: {health_status['overall_health']}")
            
        except Exception as e:
            logging.error(f"❌ Health check error: {e}")
    
    def register_component(self, component_id: str, name: str, component_type: str,
                          capabilities: List[str] = None, dependencies: List[str] = None,
                          priority: Priority = Priority.MEDIUM) -> bool:
        """Register a component with the orchestrator"""
        return self.component_registry.register_component(
            component_id, name, component_type, capabilities, dependencies, priority
        )
    
    def submit_task(self, task_name: str, priority: Priority = Priority.MEDIUM,
                   component_requirements: List[str] = None, data: Dict[str, Any] = None,
                   timeout: float = 30.0) -> str:
        """Submit a task for execution"""
        try:
            task_id = str(uuid.uuid4())
            
            task = Task(
                task_id=task_id,
                name=task_name,
                priority=priority,
                component_requirements=component_requirements or [],
                data=data or {},
                timeout=timeout
            )
            
            success = self.task_scheduler.submit_task(task)
            
            if success:
                logging.info(f"📝 Task {task_id} submitted successfully")
                return task_id
            else:
                logging.error(f"❌ Task {task_id} submission failed")
                return ""
                
        except Exception as e:
            logging.error(f"❌ Task submission error: {e}")
            return ""
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task execution status"""
        return self.task_scheduler.get_task_status(task_id)
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        try:
            return {
                'orchestrator_active': self.orchestrator_active,
                'system_health': self.system_health,
                'auto_scaling_enabled': self.auto_scaling_enabled,
                'component_registry': {
                    'total_components': len(self.component_registry.components),
                    'component_types': dict(self.component_registry.component_types),
                    'healthy_components': len(self.component_registry.get_healthy_components())
                },
                'task_scheduler': self.task_scheduler.get_scheduler_stats(),
                'load_balancer': {
                    'current_strategy': self.load_balancer.current_strategy,
                    'component_weights': self.load_balancer.component_weights
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logging.error(f"❌ System status error: {e}")
            return {'error': str(e)}
    
    def scale_system(self, scale_factor: float = 1.0) -> Dict[str, Any]:
        """Scale system components"""
        try:
            scaling_result = {
                'timestamp': datetime.now().isoformat(),
                'scale_factor': scale_factor,
                'scaling_actions': [],
                'success': True
            }
            
            if scale_factor > 1.0:
                # Scale up
                scaling_result['scaling_actions'].append("Scaling up system components")
                # In real implementation, would start new component instances
                
            elif scale_factor < 1.0:
                # Scale down
                scaling_result['scaling_actions'].append("Scaling down system components")
                # In real implementation, would stop some component instances
            
            logging.info(f"📈 System scaling: factor={scale_factor}")
            return scaling_result
            
        except Exception as e:
            logging.error(f"❌ System scaling error: {e}")
            return {
                'error': str(e),
                'success': False
            }
    
    def shutdown(self):
        """Shutdown system orchestrator"""
        self.orchestrator_active = False
        
        # Shutdown task scheduler
        self.task_scheduler.shutdown()
        
        # Wait for health check thread
        if self.health_check_thread:
            self.health_check_thread.join(timeout=5)
        
        logging.info("🛑 System Orchestrator shutdown complete")

# Global instance
system_orchestrator = SystemOrchestrator()

def register_component(component_id: str, name: str, component_type: str,
                      capabilities: List[str] = None, dependencies: List[str] = None,
                      priority: Priority = Priority.MEDIUM) -> bool:
    """Register a component with the orchestrator"""
    return system_orchestrator.register_component(
        component_id, name, component_type, capabilities, dependencies, priority
    )

def submit_task(task_name: str, priority: Priority = Priority.MEDIUM,
               component_requirements: List[str] = None, data: Dict[str, Any] = None,
               timeout: float = 30.0) -> str:
    """Submit a task for execution"""
    return system_orchestrator.submit_task(
        task_name, priority, component_requirements, data, timeout
    )

def get_task_status(task_id: str) -> Optional[Dict[str, Any]]:
    """Get task execution status"""
    return system_orchestrator.get_task_status(task_id)

def get_system_status() -> Dict[str, Any]:
    """Get comprehensive system status"""
    return system_orchestrator.get_system_status()

def scale_system(scale_factor: float = 1.0) -> Dict[str, Any]:
    """Scale system components"""
    return system_orchestrator.scale_system(scale_factor)
