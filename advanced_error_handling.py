"""
================================================================================
ADVANCED ERROR HANDLING & RECOVERY SYSTEM
================================================================================
This module implements comprehensive error handling and recovery:
- Advanced error classification and analysis
- Automatic error recovery strategies
- Circuit breaker patterns with adaptive thresholds
- Error prediction and prevention
- Graceful degradation with fallback mechanisms
- Comprehensive error logging and monitoring
================================================================================
"""

import os
import sys
import time
import json
import logging
import traceback
import threading
import asyncio
from typing import Dict, List, Any, Optional, Callable, Union, Tuple
from dataclasses import dataclass, field
from collections import defaultdict, deque
from datetime import datetime, timedelta
from enum import Enum
import functools
import weakref
import signal
import psutil
import gc

class ErrorSeverity(Enum):
    """Error severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ErrorCategory(Enum):
    """Error categories"""
    SYSTEM = "system"
    NETWORK = "network"
    MEMORY = "memory"
    PROCESSING = "processing"
    DATA = "data"
    SECURITY = "security"
    PERFORMANCE = "performance"
    USER = "user"

@dataclass
class ErrorInfo:
    """Error information structure"""
    error_id: str
    timestamp: datetime
    error_type: str
    error_message: str
    severity: ErrorSeverity
    category: ErrorCategory
    component: str
    stack_trace: str
    context: Dict[str, Any] = field(default_factory=dict)
    recovery_attempted: bool = False
    recovery_successful: bool = False
    recovery_time: Optional[float] = None

@dataclass
class RecoveryStrategy:
    """Recovery strategy definition"""
    strategy_id: str
    name: str
    description: str
    applicable_errors: List[str]
    recovery_function: Callable
    success_rate: float = 0.0
    execution_time: float = 0.0
    last_used: Optional[datetime] = None

class ErrorClassifier:
    """Advanced error classification system"""
    
    def __init__(self):
        self.error_patterns = {
            # System errors
            'memory_error': {
                'patterns': ['MemoryError', 'out of memory', 'memory allocation failed'],
                'severity': ErrorSeverity.HIGH,
                'category': ErrorCategory.MEMORY
            },
            'file_not_found': {
                'patterns': ['FileNotFoundError', 'No such file or directory'],
                'severity': ErrorSeverity.MEDIUM,
                'category': ErrorCategory.SYSTEM
            },
            'permission_error': {
                'patterns': ['PermissionError', 'Access denied', 'Permission denied'],
                'severity': ErrorSeverity.MEDIUM,
                'category': ErrorCategory.SYSTEM
            },
            
            # Network errors
            'connection_error': {
                'patterns': ['ConnectionError', 'Connection refused', 'Connection timeout'],
                'severity': ErrorSeverity.MEDIUM,
                'category': ErrorCategory.NETWORK
            },
            'timeout_error': {
                'patterns': ['TimeoutError', 'timeout', 'timed out'],
                'severity': ErrorSeverity.MEDIUM,
                'category': ErrorCategory.NETWORK
            },
            
            # Processing errors
            'value_error': {
                'patterns': ['ValueError', 'invalid value', 'invalid input'],
                'severity': ErrorSeverity.MEDIUM,
                'category': ErrorCategory.PROCESSING
            },
            'type_error': {
                'patterns': ['TypeError', 'type error', 'unsupported operand'],
                'severity': ErrorSeverity.MEDIUM,
                'category': ErrorCategory.PROCESSING
            },
            'key_error': {
                'patterns': ['KeyError', 'key not found'],
                'severity': ErrorSeverity.LOW,
                'category': ErrorCategory.DATA
            },
            
            # Security errors
            'authentication_error': {
                'patterns': ['AuthenticationError', 'authentication failed', 'unauthorized'],
                'severity': ErrorSeverity.HIGH,
                'category': ErrorCategory.SECURITY
            },
            'authorization_error': {
                'patterns': ['AuthorizationError', 'access denied', 'forbidden'],
                'severity': ErrorSeverity.HIGH,
                'category': ErrorCategory.SECURITY
            },
            
            # Performance errors
            'performance_error': {
                'patterns': ['performance', 'slow', 'timeout', 'resource'],
                'severity': ErrorSeverity.MEDIUM,
                'category': ErrorCategory.PERFORMANCE
            }
        }
        
        logging.info("🔍 Error Classifier initialized")
    
    def classify_error(self, error: Exception, context: Dict[str, Any] = None) -> ErrorInfo:
        """Classify error and create ErrorInfo"""
        try:
            error_message = str(error)
            error_type = type(error).__name__
            
            # Find matching pattern
            severity = ErrorSeverity.MEDIUM
            category = ErrorCategory.SYSTEM
            
            for pattern_name, pattern_info in self.error_patterns.items():
                for pattern in pattern_info['patterns']:
                    if pattern.lower() in error_message.lower() or pattern in error_type:
                        severity = pattern_info['severity']
                        category = pattern_info['category']
                        break
                else:
                    continue
                break
            
            # Generate error ID
            error_id = self._generate_error_id(error_type, error_message)
            
            # Get stack trace
            stack_trace = traceback.format_exc()
            
            # Determine component
            component = self._determine_component(stack_trace, context)
            
            return ErrorInfo(
                error_id=error_id,
                timestamp=datetime.now(),
                error_type=error_type,
                error_message=error_message,
                severity=severity,
                category=category,
                component=component,
                stack_trace=stack_trace,
                context=context or {}
            )
            
        except Exception as e:
            logging.error(f"❌ Error classification failed: {e}")
            # Return basic error info
            return ErrorInfo(
                error_id="unknown",
                timestamp=datetime.now(),
                error_type="ClassificationError",
                error_message=str(e),
                severity=ErrorSeverity.MEDIUM,
                category=ErrorCategory.SYSTEM,
                component="ErrorClassifier",
                stack_trace=traceback.format_exc()
            )
    
    def _generate_error_id(self, error_type: str, error_message: str) -> str:
        """Generate unique error ID"""
        import hashlib
        content = f"{error_type}_{error_message}_{int(time.time())}"
        return hashlib.md5(content.encode()).hexdigest()[:16]
    
    def _determine_component(self, stack_trace: str, context: Dict[str, Any] = None) -> str:
        """Determine component from stack trace"""
        try:
            # Extract module names from stack trace
            lines = stack_trace.split('\n')
            for line in lines:
                if 'File "' in line and '.py"' in line:
                    # Extract filename
                    start = line.find('File "') + 6
                    end = line.find('.py"', start) + 4
                    if start < end:
                        filepath = line[start:end]
                        filename = os.path.basename(filepath)
                        if filename != 'advanced_error_handling.py':
                            return filename.replace('.py', '')
            
            # Fallback to context
            if context and 'component' in context:
                return context['component']
            
            return 'unknown'
            
        except Exception:
            return 'unknown'

class CircuitBreaker:
    """Advanced circuit breaker with adaptive thresholds"""
    
    def __init__(self, name: str, failure_threshold: int = 5, 
                 recovery_timeout: float = 60.0, expected_exception: type = Exception):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception
        
        # State
        self.failure_count = 0
        self.last_failure_time = None
        self.state = 'CLOSED'  # CLOSED, OPEN, HALF_OPEN
        self.success_count = 0
        
        # Adaptive thresholds
        self.adaptive_threshold = failure_threshold
        self.adaptive_timeout = recovery_timeout
        self.threshold_history = deque(maxlen=100)
        
        logging.info(f"🔒 Circuit Breaker '{name}' initialized")
    
    def call(self, func: Callable, *args, **kwargs):
        """Execute function with circuit breaker protection"""
        try:
            if self.state == 'OPEN':
                if self._should_attempt_reset():
                    self.state = 'HALF_OPEN'
                    logging.info(f"🔓 Circuit Breaker '{self.name}' moved to HALF_OPEN")
                else:
                    raise Exception(f"Circuit breaker '{self.name}' is OPEN")
            
            # Execute function
            result = func(*args, **kwargs)
            
            # Success - reset failure count
            if self.state == 'HALF_OPEN':
                self.success_count += 1
                if self.success_count >= 3:  # Require 3 successes to close
                    self.state = 'CLOSED'
                    self.failure_count = 0
                    self.success_count = 0
                    logging.info(f"🔓 Circuit Breaker '{self.name}' moved to CLOSED")
            else:
                self.failure_count = 0
            
            return result
            
        except self.expected_exception as e:
            self._handle_failure()
            raise e
        except Exception as e:
            self._handle_failure()
            raise e
    
    def _should_attempt_reset(self) -> bool:
        """Check if circuit breaker should attempt reset"""
        if self.last_failure_time is None:
            return True
        
        time_since_failure = time.time() - self.last_failure_time
        return time_since_failure >= self.adaptive_timeout
    
    def _handle_failure(self):
        """Handle failure in circuit breaker"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        # Record threshold for adaptation
        self.threshold_history.append(self.failure_count)
        
        if self.failure_count >= self.adaptive_threshold:
            self.state = 'OPEN'
            logging.warning(f"🔒 Circuit Breaker '{self.name}' moved to OPEN")
            
            # Adapt thresholds based on history
            self._adapt_thresholds()
    
    def _adapt_thresholds(self):
        """Adapt thresholds based on failure patterns"""
        try:
            if len(self.threshold_history) < 10:
                return
            
            # Calculate failure rate
            recent_failures = list(self.threshold_history)[-10:]
            avg_failures = sum(recent_failures) / len(recent_failures)
            
            # Adjust threshold based on failure rate
            if avg_failures > self.adaptive_threshold * 1.5:
                # High failure rate - increase threshold
                self.adaptive_threshold = min(self.adaptive_threshold * 1.2, 20)
                self.adaptive_timeout = min(self.adaptive_timeout * 1.5, 300)
            elif avg_failures < self.adaptive_threshold * 0.5:
                # Low failure rate - decrease threshold
                self.adaptive_threshold = max(self.adaptive_threshold * 0.8, 2)
                self.adaptive_timeout = max(self.adaptive_timeout * 0.8, 30)
            
            logging.info(f"🔧 Circuit Breaker '{self.name}' adapted: threshold={self.adaptive_threshold}, timeout={self.adaptive_timeout}")
            
        except Exception as e:
            logging.error(f"❌ Threshold adaptation error: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get circuit breaker status"""
        return {
            'name': self.name,
            'state': self.state,
            'failure_count': self.failure_count,
            'success_count': self.success_count,
            'adaptive_threshold': self.adaptive_threshold,
            'adaptive_timeout': self.adaptive_timeout,
            'last_failure_time': self.last_failure_time,
            'threshold_history': list(self.threshold_history)
        }

class ErrorRecoverySystem:
    """Advanced error recovery system"""
    
    def __init__(self):
        self.recovery_strategies = {}
        self.recovery_history = deque(maxlen=10000)
        self.success_rates = defaultdict(list)
        
        # Initialize default recovery strategies
        self._initialize_default_strategies()
        
        logging.info("🔄 Error Recovery System initialized")
    
    def _initialize_default_strategies(self):
        """Initialize default recovery strategies"""
        
        # Memory error recovery
        self.add_recovery_strategy(RecoveryStrategy(
            strategy_id="memory_cleanup",
            name="Memory Cleanup",
            description="Clean up memory and retry operation",
            applicable_errors=["MemoryError", "memory"],
            recovery_function=self._recover_memory_error
        ))
        
        # File error recovery
        self.add_recovery_strategy(RecoveryStrategy(
            strategy_id="file_retry",
            name="File Retry",
            description="Retry file operation with different path",
            applicable_errors=["FileNotFoundError", "PermissionError"],
            recovery_function=self._recover_file_error
        ))
        
        # Network error recovery
        self.add_recovery_strategy(RecoveryStrategy(
            strategy_id="network_retry",
            name="Network Retry",
            description="Retry network operation with exponential backoff",
            applicable_errors=["ConnectionError", "TimeoutError"],
            recovery_function=self._recover_network_error
        ))
        
        # Data error recovery
        self.add_recovery_strategy(RecoveryStrategy(
            strategy_id="data_validation",
            name="Data Validation",
            description="Validate and clean data before processing",
            applicable_errors=["ValueError", "TypeError", "KeyError"],
            recovery_function=self._recover_data_error
        ))
        
        # Performance error recovery
        self.add_recovery_strategy(RecoveryStrategy(
            strategy_id="performance_optimization",
            name="Performance Optimization",
            description="Optimize performance and retry operation",
            applicable_errors=["performance", "timeout"],
            recovery_function=self._recover_performance_error
        ))
    
    def add_recovery_strategy(self, strategy: RecoveryStrategy):
        """Add recovery strategy"""
        self.recovery_strategies[strategy.strategy_id] = strategy
        logging.info(f"✅ Added recovery strategy: {strategy.name}")
    
    def attempt_recovery(self, error_info: ErrorInfo, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Attempt to recover from error"""
        try:
            recovery_result = {
                'error_id': error_info.error_id,
                'recovery_attempted': False,
                'recovery_successful': False,
                'recovery_strategy': None,
                'recovery_time': 0.0,
                'recovery_message': '',
                'fallback_used': False
            }
            
            # Find applicable recovery strategies
            applicable_strategies = self._find_applicable_strategies(error_info)
            
            if not applicable_strategies:
                recovery_result['recovery_message'] = 'No applicable recovery strategies found'
                return recovery_result
            
            # Try recovery strategies in order of success rate
            sorted_strategies = sorted(applicable_strategies, 
                                     key=lambda s: s.success_rate, reverse=True)
            
            for strategy in sorted_strategies:
                try:
                    start_time = time.time()
                    
                    # Attempt recovery
                    recovery_result['recovery_attempted'] = True
                    recovery_result['recovery_strategy'] = strategy.strategy_id
                    
                    result = strategy.recovery_function(error_info, context or {})
                    
                    recovery_result['recovery_time'] = time.time() - start_time
                    
                    if result.get('success', False):
                        recovery_result['recovery_successful'] = True
                        recovery_result['recovery_message'] = result.get('message', 'Recovery successful')
                        
                        # Update strategy success rate
                        self._update_strategy_success_rate(strategy, True, recovery_result['recovery_time'])
                        
                        # Record successful recovery
                        self.recovery_history.append({
                            'timestamp': datetime.now().isoformat(),
                            'error_id': error_info.error_id,
                            'strategy_id': strategy.strategy_id,
                            'success': True,
                            'recovery_time': recovery_result['recovery_time']
                        })
                        
                        break
                    else:
                        # Recovery failed
                        self._update_strategy_success_rate(strategy, False, recovery_result['recovery_time'])
                        
                        recovery_result['recovery_message'] = result.get('message', 'Recovery failed')
                        
                        # Record failed recovery
                        self.recovery_history.append({
                            'timestamp': datetime.now().isoformat(),
                            'error_id': error_info.error_id,
                            'strategy_id': strategy.strategy_id,
                            'success': False,
                            'recovery_time': recovery_result['recovery_time']
                        })
                
                except Exception as recovery_error:
                    logging.error(f"❌ Recovery strategy '{strategy.name}' failed: {recovery_error}")
                    self._update_strategy_success_rate(strategy, False, 0.0)
            
            # If no recovery succeeded, try fallback
            if not recovery_result['recovery_successful']:
                fallback_result = self._attempt_fallback(error_info, context)
                recovery_result['fallback_used'] = fallback_result.get('success', False)
                recovery_result['recovery_message'] = fallback_result.get('message', 'All recovery attempts failed')
            
            return recovery_result
            
        except Exception as e:
            logging.error(f"❌ Recovery attempt error: {e}")
            return {
                'error_id': error_info.error_id,
                'recovery_attempted': False,
                'recovery_successful': False,
                'recovery_message': f'Recovery system error: {str(e)}'
            }
    
    def _find_applicable_strategies(self, error_info: ErrorInfo) -> List[RecoveryStrategy]:
        """Find applicable recovery strategies"""
        applicable = []
        
        for strategy in self.recovery_strategies.values():
            for error_pattern in strategy.applicable_errors:
                if (error_pattern.lower() in error_info.error_message.lower() or 
                    error_pattern in error_info.error_type):
                    applicable.append(strategy)
                    break
        
        return applicable
    
    def _update_strategy_success_rate(self, strategy: RecoveryStrategy, success: bool, execution_time: float):
        """Update strategy success rate"""
        try:
            # Update strategy metrics
            strategy.last_used = datetime.now()
            strategy.execution_time = execution_time
            
            # Update success rate
            if success:
                strategy.success_rate = min(1.0, strategy.success_rate + 0.1)
            else:
                strategy.success_rate = max(0.0, strategy.success_rate - 0.05)
            
            # Record in success rates
            self.success_rates[strategy.strategy_id].append(success)
            if len(self.success_rates[strategy.strategy_id]) > 100:
                self.success_rates[strategy.strategy_id] = self.success_rates[strategy.strategy_id][-100:]
            
        except Exception as e:
            logging.error(f"❌ Success rate update error: {e}")
    
    def _attempt_fallback(self, error_info: ErrorInfo, context: Dict[str, Any]) -> Dict[str, Any]:
        """Attempt fallback recovery"""
        try:
            fallback_result = {'success': False, 'message': 'Fallback failed'}
            
            # Basic fallback strategies
            if error_info.category == ErrorCategory.MEMORY:
                # Force garbage collection
                gc.collect()
                fallback_result = {'success': True, 'message': 'Forced garbage collection'}
            
            elif error_info.category == ErrorCategory.NETWORK:
                # Wait and retry
                time.sleep(1)
                fallback_result = {'success': True, 'message': 'Network fallback: wait and retry'}
            
            elif error_info.category == ErrorCategory.DATA:
                # Return default value
                fallback_result = {'success': True, 'message': 'Data fallback: using default value'}
            
            else:
                # Generic fallback
                fallback_result = {'success': True, 'message': 'Generic fallback: continuing with limited functionality'}
            
            return fallback_result
            
        except Exception as e:
            logging.error(f"❌ Fallback error: {e}")
            return {'success': False, 'message': f'Fallback error: {str(e)}'}
    
    # Recovery strategy implementations
    def _recover_memory_error(self, error_info: ErrorInfo, context: Dict[str, Any]) -> Dict[str, Any]:
        """Recover from memory error"""
        try:
            # Force garbage collection
            gc.collect()
            
            # Clear caches if available
            if 'cache' in context:
                context['cache'].clear()
            
            # Reduce memory usage
            if 'data' in context and isinstance(context['data'], list):
                # Reduce data size
                context['data'] = context['data'][:len(context['data'])//2]
            
            return {'success': True, 'message': 'Memory cleanup completed'}
            
        except Exception as e:
            return {'success': False, 'message': f'Memory recovery failed: {str(e)}'}
    
    def _recover_file_error(self, error_info: ErrorInfo, context: Dict[str, Any]) -> Dict[str, Any]:
        """Recover from file error"""
        try:
            filepath = context.get('filepath', '')
            
            if 'FileNotFoundError' in error_info.error_type:
                # Try alternative paths
                alternatives = [
                    os.path.join(os.path.dirname(filepath), 'backup', os.path.basename(filepath)),
                    os.path.join(os.path.dirname(filepath), '..', os.path.basename(filepath)),
                    os.path.join(os.getcwd(), os.path.basename(filepath))
                ]
                
                for alt_path in alternatives:
                    if os.path.exists(alt_path):
                        context['filepath'] = alt_path
                        return {'success': True, 'message': f'Found alternative file: {alt_path}'}
                
                return {'success': False, 'message': 'No alternative file found'}
            
            elif 'PermissionError' in error_info.error_type:
                # Try to change permissions or use different location
                temp_path = os.path.join(os.path.expanduser('~'), 'temp', os.path.basename(filepath))
                os.makedirs(os.path.dirname(temp_path), exist_ok=True)
                context['filepath'] = temp_path
                return {'success': True, 'message': f'Using temp location: {temp_path}'}
            
            return {'success': False, 'message': 'File recovery not applicable'}
            
        except Exception as e:
            return {'success': False, 'message': f'File recovery failed: {str(e)}'}
    
    def _recover_network_error(self, error_info: ErrorInfo, context: Dict[str, Any]) -> Dict[str, Any]:
        """Recover from network error"""
        try:
            # Exponential backoff
            retry_count = context.get('retry_count', 0)
            if retry_count < 3:
                wait_time = 2 ** retry_count
                time.sleep(wait_time)
                context['retry_count'] = retry_count + 1
                return {'success': True, 'message': f'Retrying after {wait_time}s (attempt {retry_count + 1})'}
            
            return {'success': False, 'message': 'Max retries exceeded'}
            
        except Exception as e:
            return {'success': False, 'message': f'Network recovery failed: {str(e)}'}
    
    def _recover_data_error(self, error_info: ErrorInfo, context: Dict[str, Any]) -> Dict[str, Any]:
        """Recover from data error"""
        try:
            data = context.get('data')
            
            if 'ValueError' in error_info.error_type:
                # Try to convert or validate data
                if isinstance(data, str):
                    # Try to convert to appropriate type
                    try:
                        if data.isdigit():
                            context['data'] = int(data)
                        elif data.replace('.', '').isdigit():
                            context['data'] = float(data)
                        else:
                            context['data'] = data.strip()
                        return {'success': True, 'message': 'Data converted successfully'}
                    except:
                        pass
            
            elif 'TypeError' in error_info.error_type:
                # Try to fix type issues
                if isinstance(data, (list, tuple)) and len(data) > 0:
                    context['data'] = data[0]  # Use first element
                    return {'success': True, 'message': 'Used first element from collection'}
            
            elif 'KeyError' in error_info.error_type:
                # Provide default value
                context['data'] = context.get('default_value', '')
                return {'success': True, 'message': 'Using default value'}
            
            return {'success': False, 'message': 'Data recovery not applicable'}
            
        except Exception as e:
            return {'success': False, 'message': f'Data recovery failed: {str(e)}'}
    
    def _recover_performance_error(self, error_info: ErrorInfo, context: Dict[str, Any]) -> Dict[str, Any]:
        """Recover from performance error"""
        try:
            # Optimize performance
            if 'data' in context and isinstance(context['data'], list):
                # Reduce data size for processing
                if len(context['data']) > 1000:
                    context['data'] = context['data'][:1000]
                    return {'success': True, 'message': 'Reduced data size for performance'}
            
            # Add timeout
            context['timeout'] = min(context.get('timeout', 30), 10)
            return {'success': True, 'message': 'Added performance timeout'}
            
        except Exception as e:
            return {'success': False, 'message': f'Performance recovery failed: {str(e)}'}

class ErrorPredictionSystem:
    """Error prediction and prevention system"""
    
    def __init__(self):
        self.error_patterns = defaultdict(list)
        self.prediction_models = {}
        self.prevention_strategies = {}
        
        logging.info("🔮 Error Prediction System initialized")
    
    def analyze_error_patterns(self, error_history: List[ErrorInfo]) -> Dict[str, Any]:
        """Analyze error patterns for prediction"""
        try:
            analysis = {
                'total_errors': len(error_history),
                'error_frequency': defaultdict(int),
                'component_failures': defaultdict(int),
                'time_patterns': defaultdict(int),
                'severity_distribution': defaultdict(int),
                'trends': {},
                'predictions': []
            }
            
            # Analyze error frequency
            for error in error_history:
                analysis['error_frequency'][error.error_type] += 1
                analysis['component_failures'][error.component] += 1
                analysis['severity_distribution'][error.severity.value] += 1
                
                # Time patterns (hour of day)
                hour = error.timestamp.hour
                analysis['time_patterns'][hour] += 1
            
            # Identify trends
            analysis['trends'] = self._identify_trends(error_history)
            
            # Generate predictions
            analysis['predictions'] = self._generate_predictions(analysis)
            
            return analysis
            
        except Exception as e:
            logging.error(f"❌ Error pattern analysis error: {e}")
            return {'error': str(e)}
    
    def _identify_trends(self, error_history: List[ErrorInfo]) -> Dict[str, Any]:
        """Identify error trends"""
        try:
            trends = {
                'increasing_errors': [],
                'decreasing_errors': [],
                'stable_errors': [],
                'critical_errors': []
            }
            
            # Group errors by type and time
            error_groups = defaultdict(list)
            for error in error_history:
                error_groups[error.error_type].append(error.timestamp)
            
            # Analyze trends for each error type
            for error_type, timestamps in error_groups.items():
                if len(timestamps) < 3:
                    continue
                
                # Sort timestamps
                timestamps.sort()
                
                # Calculate trend (simple linear regression)
                n = len(timestamps)
                x = list(range(n))
                y = [ts.timestamp() for ts in timestamps]
                
                # Calculate slope
                x_mean = sum(x) / n
                y_mean = sum(y) / n
                
                numerator = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n))
                denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
                
                if denominator != 0:
                    slope = numerator / denominator
                    
                    if slope > 3600:  # Increasing (more than 1 hour per error)
                        trends['increasing_errors'].append(error_type)
                    elif slope < -3600:  # Decreasing
                        trends['decreasing_errors'].append(error_type)
                    else:
                        trends['stable_errors'].append(error_type)
            
            # Identify critical errors
            recent_errors = [e for e in error_history if e.timestamp > datetime.now() - timedelta(hours=24)]
            critical_recent = [e for e in recent_errors if e.severity == ErrorSeverity.CRITICAL]
            
            if len(critical_recent) > 0:
                trends['critical_errors'] = [e.error_type for e in critical_recent]
            
            return trends
            
        except Exception as e:
            logging.error(f"❌ Trend identification error: {e}")
            return {}
    
    def _generate_predictions(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate error predictions"""
        try:
            predictions = []
            
            # Predict based on trends
            for error_type in analysis['trends']['increasing_errors']:
                predictions.append({
                    'type': 'trend_prediction',
                    'error_type': error_type,
                    'prediction': f'Error {error_type} is increasing',
                    'confidence': 0.7,
                    'recommendation': 'Monitor closely and implement prevention measures'
                })
            
            # Predict based on time patterns
            peak_hours = sorted(analysis['time_patterns'].items(), key=lambda x: x[1], reverse=True)[:3]
            for hour, count in peak_hours:
                predictions.append({
                    'type': 'time_prediction',
                    'hour': hour,
                    'prediction': f'High error rate expected around {hour}:00',
                    'confidence': 0.6,
                    'recommendation': 'Increase monitoring during this time'
                })
            
            # Predict based on component failures
            failing_components = sorted(analysis['component_failures'].items(), key=lambda x: x[1], reverse=True)[:3]
            for component, count in failing_components:
                predictions.append({
                    'type': 'component_prediction',
                    'component': component,
                    'prediction': f'Component {component} is failing frequently',
                    'confidence': 0.8,
                    'recommendation': 'Investigate and fix component issues'
                })
            
            return predictions
            
        except Exception as e:
            logging.error(f"❌ Prediction generation error: {e}")
            return []

class AdvancedErrorHandler:
    """Main advanced error handling system"""
    
    def __init__(self):
        self.error_classifier = ErrorClassifier()
        self.recovery_system = ErrorRecoverySystem()
        self.prediction_system = ErrorPredictionSystem()
        self.circuit_breakers = {}
        
        # Error tracking
        self.error_history = deque(maxlen=10000)
        self.error_stats = defaultdict(int)
        
        # System monitoring
        self.monitoring_active = True
        self.monitoring_thread = None
        
        # Start monitoring
        self._start_monitoring()
        
        logging.info("🛡️ Advanced Error Handler initialized")
    
    def _start_monitoring(self):
        """Start system monitoring"""
        if not self.monitoring_active:
            return
        
        self.monitoring_thread = threading.Thread(target=self._monitor_system, daemon=True)
        self.monitoring_thread.start()
    
    def _monitor_system(self):
        """Monitor system health"""
        while self.monitoring_active:
            try:
                # Monitor memory usage
                memory_percent = psutil.virtual_memory().percent
                if memory_percent > 90:
                    self._handle_system_warning('high_memory', {'memory_percent': memory_percent})
                
                # Monitor CPU usage
                cpu_percent = psutil.cpu_percent(interval=1)
                if cpu_percent > 95:
                    self._handle_system_warning('high_cpu', {'cpu_percent': cpu_percent})
                
                # Monitor disk space
                disk_usage = psutil.disk_usage('/')
                disk_percent = (disk_usage.used / disk_usage.total) * 100
                if disk_percent > 95:
                    self._handle_system_warning('low_disk_space', {'disk_percent': disk_percent})
                
                time.sleep(30)  # Monitor every 30 seconds
                
            except Exception as e:
                logging.error(f"❌ System monitoring error: {e}")
                time.sleep(60)
    
    def _handle_system_warning(self, warning_type: str, data: Dict[str, Any]):
        """Handle system warnings"""
        try:
            warning_info = ErrorInfo(
                error_id=f"warning_{int(time.time())}",
                timestamp=datetime.now(),
                error_type=warning_type,
                error_message=f"System warning: {warning_type}",
                severity=ErrorSeverity.MEDIUM,
                category=ErrorCategory.PERFORMANCE,
                component="SystemMonitor",
                stack_trace="",
                context=data
            )
            
            # Attempt recovery
            recovery_result = self.recovery_system.attempt_recovery(warning_info, data)
            
            if recovery_result['recovery_successful']:
                logging.info(f"✅ System warning handled: {warning_type}")
            else:
                logging.warning(f"⚠️ System warning not resolved: {warning_type}")
            
        except Exception as e:
            logging.error(f"❌ System warning handling error: {e}")
    
    def handle_error(self, error: Exception, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle error with full recovery system"""
        try:
            # Classify error
            error_info = self.error_classifier.classify_error(error, context)
            
            # Record error
            self.error_history.append(error_info)
            self.error_stats[error_info.error_type] += 1
            
            # Attempt recovery
            recovery_result = self.recovery_system.attempt_recovery(error_info, context)
            
            # Update error info
            error_info.recovery_attempted = recovery_result['recovery_attempted']
            error_info.recovery_successful = recovery_result['recovery_successful']
            error_info.recovery_time = recovery_result['recovery_time']
            
            # Generate comprehensive result
            result = {
                'error_info': {
                    'error_id': error_info.error_id,
                    'error_type': error_info.error_type,
                    'severity': error_info.severity.value,
                    'category': error_info.category.value,
                    'component': error_info.component,
                    'timestamp': error_info.timestamp.isoformat()
                },
                'recovery_result': recovery_result,
                'system_status': self.get_system_status(),
                'recommendations': self._generate_recommendations(error_info)
            }
            
            return result
            
        except Exception as e:
            logging.error(f"❌ Error handling failed: {e}")
            return {
                'error': str(e),
                'original_error': str(error),
                'handling_failed': True
            }
    
    def _generate_recommendations(self, error_info: ErrorInfo) -> List[str]:
        """Generate recommendations based on error"""
        recommendations = []
        
        # Severity-based recommendations
        if error_info.severity == ErrorSeverity.CRITICAL:
            recommendations.append("Immediate attention required - critical error")
            recommendations.append("Consider system restart or failover")
        
        elif error_info.severity == ErrorSeverity.HIGH:
            recommendations.append("High priority - investigate root cause")
            recommendations.append("Implement monitoring for this error type")
        
        # Category-based recommendations
        if error_info.category == ErrorCategory.MEMORY:
            recommendations.append("Review memory usage patterns")
            recommendations.append("Consider memory optimization")
        
        elif error_info.category == ErrorCategory.NETWORK:
            recommendations.append("Check network connectivity")
            recommendations.append("Implement retry mechanisms")
        
        elif error_info.category == ErrorCategory.SECURITY:
            recommendations.append("Review security policies")
            recommendations.append("Audit access permissions")
        
        # Component-based recommendations
        if error_info.component != 'unknown':
            recommendations.append(f"Focus on {error_info.component} component")
            recommendations.append(f"Review {error_info.component} implementation")
        
        return recommendations
    
    def get_circuit_breaker(self, name: str) -> CircuitBreaker:
        """Get or create circuit breaker"""
        if name not in self.circuit_breakers:
            self.circuit_breakers[name] = CircuitBreaker(name)
        return self.circuit_breakers[name]
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        try:
            # Error statistics
            recent_errors = [e for e in self.error_history if e.timestamp > datetime.now() - timedelta(hours=24)]
            
            # Circuit breaker status
            circuit_breaker_status = {}
            for name, cb in self.circuit_breakers.items():
                circuit_breaker_status[name] = cb.get_status()
            
            # Recovery statistics
            recovery_stats = {
                'total_recoveries': len(self.recovery_system.recovery_history),
                'successful_recoveries': len([r for r in self.recovery_system.recovery_history if r['success']]),
                'strategy_success_rates': {
                    strategy_id: strategy.success_rate 
                    for strategy_id, strategy in self.recovery_system.recovery_strategies.items()
                }
            }
            
            # System health
            system_health = {
                'memory_percent': psutil.virtual_memory().percent,
                'cpu_percent': psutil.cpu_percent(),
                'disk_percent': (psutil.disk_usage('/').used / psutil.disk_usage('/').total) * 100,
                'monitoring_active': self.monitoring_active
            }
            
            return {
                'error_stats': dict(self.error_stats),
                'recent_errors_count': len(recent_errors),
                'circuit_breakers': circuit_breaker_status,
                'recovery_stats': recovery_stats,
                'system_health': system_health,
                'prediction_analysis': self.prediction_system.analyze_error_patterns(list(self.error_history))
            }
            
        except Exception as e:
            logging.error(f"❌ System status error: {e}")
            return {'error': str(e)}
    
    def shutdown(self):
        """Shutdown error handling system"""
        self.monitoring_active = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)

# Global instance
error_handler = AdvancedErrorHandler()

def handle_error(error: Exception, context: Dict[str, Any] = None) -> Dict[str, Any]:
    """Handle error with advanced recovery system"""
    return error_handler.handle_error(error, context)

def get_circuit_breaker(name: str) -> CircuitBreaker:
    """Get circuit breaker for component"""
    return error_handler.get_circuit_breaker(name)

def get_error_system_status() -> Dict[str, Any]:
    """Get error handling system status"""
    return error_handler.get_system_status()

# Decorator for automatic error handling
def with_error_handling(context: Dict[str, Any] = None):
    """Decorator for automatic error handling"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                error_result = handle_error(e, context)
                if error_result.get('recovery_result', {}).get('recovery_successful', False):
                    # Retry after successful recovery
                    try:
                        return func(*args, **kwargs)
                    except Exception as retry_error:
                        logging.error(f"❌ Retry failed: {retry_error}")
                        raise retry_error
                else:
                    raise e
        return wrapper
    return decorator
