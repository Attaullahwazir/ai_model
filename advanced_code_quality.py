"""
================================================================================
ADVANCED CODE QUALITY & OPTIMIZATION SYSTEM
================================================================================
This module implements comprehensive code quality and optimization:
- Advanced code analysis and metrics
- Automatic code optimization
- Performance profiling and optimization
- Code quality monitoring
- Refactoring suggestions
- Best practices enforcement
================================================================================
"""

import os
import sys
import ast
import time
import json
import logging
import inspect
import threading
from typing import Dict, List, Any, Optional, Tuple, Union, Callable
from dataclasses import dataclass, field
from collections import defaultdict, deque
from datetime import datetime
import re
import subprocess
import tempfile
import linecache

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    import memory_profiler
    MEMORY_PROFILER_AVAILABLE = True
except ImportError:
    MEMORY_PROFILER_AVAILABLE = False

@dataclass
class CodeMetric:
    """Code metric structure"""
    metric_name: str
    value: float
    threshold: float
    severity: str  # low, medium, high, critical
    description: str
    suggestions: List[str] = field(default_factory=list)

@dataclass
class OptimizationSuggestion:
    """Code optimization suggestion"""
    suggestion_id: str
    type: str  # performance, readability, maintainability, security
    priority: int  # 1-10
    description: str
    current_code: str
    suggested_code: str
    expected_improvement: str
    confidence: float  # 0-1

class CodeAnalyzer:
    """Advanced code analysis system"""
    
    def __init__(self):
        self.analysis_cache = {}
        self.metric_thresholds = {
            'cyclomatic_complexity': {'low': 5, 'medium': 10, 'high': 20, 'critical': 30},
            'function_length': {'low': 20, 'medium': 50, 'high': 100, 'critical': 200},
            'class_length': {'low': 100, 'medium': 300, 'high': 500, 'critical': 1000},
            'parameter_count': {'low': 3, 'medium': 5, 'high': 7, 'critical': 10},
            'nesting_depth': {'low': 3, 'medium': 5, 'high': 7, 'critical': 10},
            'duplicate_lines': {'low': 5, 'medium': 10, 'high': 20, 'critical': 50}
        }
        
        logging.info("🔍 Code Analyzer initialized")
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Analyze code file for quality metrics"""
        try:
            # Check cache
            cache_key = f"{file_path}_{os.path.getmtime(file_path)}"
            if cache_key in self.analysis_cache:
                return self.analysis_cache[cache_key]
            
            # Read file
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read()
            
            # Parse AST
            try:
                tree = ast.parse(source_code)
            except SyntaxError as e:
                return {
                    'error': f'Syntax error: {str(e)}',
                    'file_path': file_path,
                    'analysis_failed': True
                }
            
            # Perform analysis
            analysis_result = {
                'file_path': file_path,
                'file_size': len(source_code),
                'line_count': len(source_code.splitlines()),
                'timestamp': datetime.now().isoformat(),
                'metrics': {},
                'issues': [],
                'suggestions': [],
                'complexity_score': 0.0,
                'quality_score': 0.0
            }
            
            # Analyze functions
            function_metrics = self._analyze_functions(tree)
            analysis_result['metrics']['functions'] = function_metrics
            
            # Analyze classes
            class_metrics = self._analyze_classes(tree)
            analysis_result['metrics']['classes'] = class_metrics
            
            # Analyze complexity
            complexity_metrics = self._analyze_complexity(tree)
            analysis_result['metrics']['complexity'] = complexity_metrics
            
            # Analyze code style
            style_metrics = self._analyze_code_style(source_code)
            analysis_result['metrics']['style'] = style_metrics
            
            # Analyze imports
            import_metrics = self._analyze_imports(tree)
            analysis_result['metrics']['imports'] = import_metrics
            
            # Generate issues and suggestions
            analysis_result['issues'] = self._generate_issues(analysis_result['metrics'])
            analysis_result['suggestions'] = self._generate_suggestions(analysis_result['metrics'])
            
            # Calculate scores
            analysis_result['complexity_score'] = self._calculate_complexity_score(analysis_result['metrics'])
            analysis_result['quality_score'] = self._calculate_quality_score(analysis_result['metrics'])
            
            # Cache result
            self.analysis_cache[cache_key] = analysis_result
            
            return analysis_result
            
        except Exception as e:
            logging.error(f"❌ Code analysis error: {e}")
            return {
                'error': str(e),
                'file_path': file_path,
                'analysis_failed': True
            }
    
    def _analyze_functions(self, tree: ast.AST) -> Dict[str, Any]:
        """Analyze function metrics"""
        functions = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                func_info = {
                    'name': node.name,
                    'line_number': node.lineno,
                    'parameters': len(node.args.args),
                    'lines': self._count_function_lines(node),
                    'complexity': self._calculate_cyclomatic_complexity(node),
                    'nesting_depth': self._calculate_nesting_depth(node),
                    'docstring': ast.get_docstring(node),
                    'decorators': [d.id if isinstance(d, ast.Name) else str(d) for d in node.decorator_list]
                }
                functions.append(func_info)
        
        return {
            'count': len(functions),
            'functions': functions,
            'avg_parameters': sum(f['parameters'] for f in functions) / len(functions) if functions else 0,
            'avg_lines': sum(f['lines'] for f in functions) / len(functions) if functions else 0,
            'avg_complexity': sum(f['complexity'] for f in functions) / len(functions) if functions else 0
        }
    
    def _analyze_classes(self, tree: ast.AST) -> Dict[str, Any]:
        """Analyze class metrics"""
        classes = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
                
                class_info = {
                    'name': node.name,
                    'line_number': node.lineno,
                    'methods': len(methods),
                    'lines': self._count_class_lines(node),
                    'inheritance': [base.id if isinstance(base, ast.Name) else str(base) for base in node.bases],
                    'docstring': ast.get_docstring(node)
                }
                classes.append(class_info)
        
        return {
            'count': len(classes),
            'classes': classes,
            'avg_methods': sum(c['methods'] for c in classes) / len(classes) if classes else 0,
            'avg_lines': sum(c['lines'] for c in classes) / len(classes) if classes else 0
        }
    
    def _analyze_complexity(self, tree: ast.AST) -> Dict[str, Any]:
        """Analyze code complexity"""
        complexity_nodes = [
            ast.If, ast.While, ast.For, ast.AsyncFor, ast.AsyncWith,
            ast.With, ast.Try, ast.ExceptHandler, ast.Assert,
            ast.BoolOp, ast.ListComp, ast.SetComp, ast.DictComp,
            ast.GeneratorExp, ast.Lambda
        ]
        
        complexity_count = 0
        for node in ast.walk(tree):
            if any(isinstance(node, comp_type) for comp_type in complexity_nodes):
                complexity_count += 1
        
        return {
            'cyclomatic_complexity': complexity_count,
            'total_nodes': len(list(ast.walk(tree))),
            'complexity_ratio': complexity_count / max(len(list(ast.walk(tree))), 1)
        }
    
    def _analyze_code_style(self, source_code: str) -> Dict[str, Any]:
        """Analyze code style issues"""
        lines = source_code.splitlines()
        style_issues = []
        
        # Check line length
        long_lines = [i+1 for i, line in enumerate(lines) if len(line) > 120]
        if long_lines:
            style_issues.append({
                'type': 'line_length',
                'count': len(long_lines),
                'lines': long_lines[:10],  # Show first 10
                'description': 'Lines longer than 120 characters'
            })
        
        # Check trailing whitespace
        trailing_whitespace = [i+1 for i, line in enumerate(lines) if line.rstrip() != line]
        if trailing_whitespace:
            style_issues.append({
                'type': 'trailing_whitespace',
                'count': len(trailing_whitespace),
                'lines': trailing_whitespace[:10],
                'description': 'Lines with trailing whitespace'
            })
        
        # Check indentation consistency
        indentation_issues = self._check_indentation(lines)
        if indentation_issues:
            style_issues.append(indentation_issues)
        
        return {
            'issues': style_issues,
            'total_issues': sum(issue['count'] for issue in style_issues)
        }
    
    def _analyze_imports(self, tree: ast.AST) -> Dict[str, Any]:
        """Analyze import statements"""
        imports = []
        unused_imports = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({
                        'type': 'import',
                        'module': alias.name,
                        'alias': alias.asname,
                        'line': node.lineno
                    })
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    imports.append({
                        'type': 'from_import',
                        'module': node.module,
                        'name': alias.name,
                        'alias': alias.asname,
                        'line': node.lineno
                    })
        
        return {
            'imports': imports,
            'count': len(imports),
            'unused_imports': unused_imports  # Would need more complex analysis
        }
    
    def _count_function_lines(self, node: ast.FunctionDef) -> int:
        """Count lines in function"""
        if not node.body:
            return 1
        
        start_line = node.lineno
        end_line = max(n.lineno for n in ast.walk(node) if hasattr(n, 'lineno'))
        return end_line - start_line + 1
    
    def _count_class_lines(self, node: ast.ClassDef) -> int:
        """Count lines in class"""
        if not node.body:
            return 1
        
        start_line = node.lineno
        end_line = max(n.lineno for n in ast.walk(node) if hasattr(n, 'lineno'))
        return end_line - start_line + 1
    
    def _calculate_cyclomatic_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity for function"""
        complexity = 1  # Base complexity
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                complexity += 1
            elif isinstance(child, ast.ExceptHandler):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        
        return complexity
    
    def _calculate_nesting_depth(self, node: ast.FunctionDef) -> int:
        """Calculate maximum nesting depth"""
        max_depth = 0
        
        def check_depth(n, depth):
            nonlocal max_depth
            max_depth = max(max_depth, depth)
            
            for child in ast.iter_child_nodes(n):
                if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor, ast.With, ast.Try)):
                    check_depth(child, depth + 1)
                else:
                    check_depth(child, depth)
        
        check_depth(node, 0)
        return max_depth
    
    def _check_indentation(self, lines: List[str]) -> Optional[Dict[str, Any]]:
        """Check indentation consistency"""
        issues = []
        
        for i, line in enumerate(lines):
            if line.strip():  # Non-empty line
                # Check for mixed tabs and spaces
                if '\t' in line and ' ' in line[:len(line) - len(line.lstrip())]:
                    issues.append(i + 1)
        
        if issues:
            return {
                'type': 'indentation',
                'count': len(issues),
                'lines': issues[:10],
                'description': 'Mixed tabs and spaces in indentation'
            }
        
        return None
    
    def _generate_issues(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate issues from metrics"""
        issues = []
        
        # Function issues
        if 'functions' in metrics:
            func_metrics = metrics['functions']
            
            # High complexity functions
            for func in func_metrics['functions']:
                if func['complexity'] > self.metric_thresholds['cyclomatic_complexity']['high']:
                    issues.append({
                        'type': 'high_complexity',
                        'severity': 'high',
                        'function': func['name'],
                        'line': func['line_number'],
                        'value': func['complexity'],
                        'threshold': self.metric_thresholds['cyclomatic_complexity']['high'],
                        'description': f"Function '{func['name']}' has high cyclomatic complexity"
                    })
            
            # Long functions
            for func in func_metrics['functions']:
                if func['lines'] > self.metric_thresholds['function_length']['high']:
                    issues.append({
                        'type': 'long_function',
                        'severity': 'medium',
                        'function': func['name'],
                        'line': func['line_number'],
                        'value': func['lines'],
                        'threshold': self.metric_thresholds['function_length']['high'],
                        'description': f"Function '{func['name']}' is too long"
                    })
            
            # Too many parameters
            for func in func_metrics['functions']:
                if func['parameters'] > self.metric_thresholds['parameter_count']['high']:
                    issues.append({
                        'type': 'too_many_parameters',
                        'severity': 'medium',
                        'function': func['name'],
                        'line': func['line_number'],
                        'value': func['parameters'],
                        'threshold': self.metric_thresholds['parameter_count']['high'],
                        'description': f"Function '{func['name']}' has too many parameters"
                    })
        
        # Style issues
        if 'style' in metrics and metrics['style']['issues']:
            for issue in metrics['style']['issues']:
                issues.append({
                    'type': issue['type'],
                    'severity': 'low',
                    'description': issue['description'],
                    'count': issue['count']
                })
        
        return issues
    
    def _generate_suggestions(self, metrics: Dict[str, Any]) -> List[OptimizationSuggestion]:
        """Generate optimization suggestions"""
        suggestions = []
        
        # Function optimization suggestions
        if 'functions' in metrics:
            for func in metrics['functions']['functions']:
                # High complexity suggestion
                if func['complexity'] > self.metric_thresholds['cyclomatic_complexity']['medium']:
                    suggestions.append(OptimizationSuggestion(
                        suggestion_id=f"reduce_complexity_{func['name']}",
                        type="maintainability",
                        priority=8,
                        description=f"Reduce complexity of function '{func['name']}'",
                        current_code=f"Function with complexity {func['complexity']}",
                        suggested_code="Break into smaller functions",
                        expected_improvement="Improved readability and maintainability",
                        confidence=0.8
                    ))
                
                # Long function suggestion
                if func['lines'] > self.metric_thresholds['function_length']['medium']:
                    suggestions.append(OptimizationSuggestion(
                        suggestion_id=f"split_function_{func['name']}",
                        type="readability",
                        priority=6,
                        description=f"Split long function '{func['name']}'",
                        current_code=f"Function with {func['lines']} lines",
                        suggested_code="Break into smaller, focused functions",
                        expected_improvement="Improved readability and testability",
                        confidence=0.7
                    ))
        
        return suggestions
    
    def _calculate_complexity_score(self, metrics: Dict[str, Any]) -> float:
        """Calculate overall complexity score (0-100, lower is better)"""
        try:
            score = 100.0
            
            # Reduce score based on complexity metrics
            if 'complexity' in metrics:
                complexity = metrics['complexity']['cyclomatic_complexity']
                if complexity > 20:
                    score -= 30
                elif complexity > 10:
                    score -= 20
                elif complexity > 5:
                    score -= 10
            
            # Reduce score based on function metrics
            if 'functions' in metrics:
                avg_complexity = metrics['functions']['avg_complexity']
                if avg_complexity > 10:
                    score -= 25
                elif avg_complexity > 5:
                    score -= 15
                
                avg_lines = metrics['functions']['avg_lines']
                if avg_lines > 50:
                    score -= 20
                elif avg_lines > 20:
                    score -= 10
            
            return max(0.0, score)
            
        except Exception as e:
            logging.error(f"❌ Complexity score calculation error: {e}")
            return 50.0
    
    def _calculate_quality_score(self, metrics: Dict[str, Any]) -> float:
        """Calculate overall quality score (0-100, higher is better)"""
        try:
            score = 100.0
            
            # Reduce score based on issues
            if 'style' in metrics:
                total_issues = metrics['style']['total_issues']
                score -= min(total_issues * 2, 30)  # Max 30 point reduction
            
            # Reduce score based on complexity
            complexity_score = self._calculate_complexity_score(metrics)
            score = (score + complexity_score) / 2
            
            return max(0.0, min(100.0, score))
            
        except Exception as e:
            logging.error(f"❌ Quality score calculation error: {e}")
            return 50.0

class PerformanceProfiler:
    """Advanced performance profiling system"""
    
    def __init__(self):
        self.profiling_active = False
        self.profile_data = {}
        self.performance_history = deque(maxlen=1000)
        
        logging.info("⚡ Performance Profiler initialized")
    
    def start_profiling(self, function_name: str):
        """Start profiling a function"""
        if not self.profiling_active:
            return
        
        self.profile_data[function_name] = {
            'start_time': time.time(),
            'start_memory': self._get_memory_usage(),
            'call_count': 0,
            'total_time': 0.0,
            'total_memory': 0.0,
            'min_time': float('inf'),
            'max_time': 0.0
        }
    
    def end_profiling(self, function_name: str):
        """End profiling a function"""
        if not self.profiling_active or function_name not in self.profiling_data:
            return
        
        end_time = time.time()
        end_memory = self._get_memory_usage()
        
        profile_info = self.profile_data[function_name]
        execution_time = end_time - profile_info['start_time']
        memory_delta = end_memory - profile_info['start_memory']
        
        # Update statistics
        profile_info['call_count'] += 1
        profile_info['total_time'] += execution_time
        profile_info['total_memory'] += memory_delta
        profile_info['min_time'] = min(profile_info['min_time'], execution_time)
        profile_info['max_time'] = max(profile_info['max_time'], execution_time)
        
        # Record performance data
        self.performance_history.append({
            'function': function_name,
            'timestamp': datetime.now().isoformat(),
            'execution_time': execution_time,
            'memory_delta': memory_delta,
            'call_count': profile_info['call_count']
        })
    
    def _get_memory_usage(self) -> float:
        """Get current memory usage"""
        try:
            if PSUTIL_AVAILABLE:
                process = psutil.Process()
                return process.memory_info().rss / 1024 / 1024  # MB
            else:
                return 0.0
        except Exception:
            return 0.0
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Get comprehensive performance report"""
        try:
            report = {
                'profiling_active': self.profiling_active,
                'functions': {},
                'summary': {
                    'total_functions': len(self.profile_data),
                    'total_calls': sum(p['call_count'] for p in self.profile_data.values()),
                    'total_time': sum(p['total_time'] for p in self.profile_data.values()),
                    'avg_time_per_call': 0.0
                },
                'performance_history': list(self.performance_history)[-100:]  # Last 100 entries
            }
            
            # Calculate function statistics
            for func_name, profile_info in self.profile_data.items():
                if profile_info['call_count'] > 0:
                    avg_time = profile_info['total_time'] / profile_info['call_count']
                    avg_memory = profile_info['total_memory'] / profile_info['call_count']
                    
                    report['functions'][func_name] = {
                        'call_count': profile_info['call_count'],
                        'total_time': profile_info['total_time'],
                        'avg_time': avg_time,
                        'min_time': profile_info['min_time'],
                        'max_time': profile_info['max_time'],
                        'total_memory': profile_info['total_memory'],
                        'avg_memory': avg_memory
                    }
            
            # Calculate summary
            if report['summary']['total_calls'] > 0:
                report['summary']['avg_time_per_call'] = report['summary']['total_time'] / report['summary']['total_calls']
            
            return report
            
        except Exception as e:
            logging.error(f"❌ Performance report error: {e}")
            return {'error': str(e)}
    
    def identify_bottlenecks(self) -> List[Dict[str, Any]]:
        """Identify performance bottlenecks"""
        try:
            bottlenecks = []
            
            for func_name, profile_info in self.profile_data.items():
                if profile_info['call_count'] > 0:
                    avg_time = profile_info['total_time'] / profile_info['call_count']
                    
                    # Identify slow functions
                    if avg_time > 1.0:  # More than 1 second
                        bottlenecks.append({
                            'function': func_name,
                            'type': 'slow_execution',
                            'avg_time': avg_time,
                            'call_count': profile_info['call_count'],
                            'severity': 'high' if avg_time > 5.0 else 'medium',
                            'description': f"Function '{func_name}' takes {avg_time:.2f}s on average"
                        })
                    
                    # Identify memory-intensive functions
                    if profile_info['total_memory'] > 100:  # More than 100MB
                        bottlenecks.append({
                            'function': func_name,
                            'type': 'high_memory',
                            'total_memory': profile_info['total_memory'],
                            'call_count': profile_info['call_count'],
                            'severity': 'high' if profile_info['total_memory'] > 500 else 'medium',
                            'description': f"Function '{func_name}' uses {profile_info['total_memory']:.2f}MB total"
                        })
            
            # Sort by severity and impact
            bottlenecks.sort(key=lambda x: (x['severity'] == 'high', x.get('avg_time', 0) + x.get('total_memory', 0)), reverse=True)
            
            return bottlenecks
            
        except Exception as e:
            logging.error(f"❌ Bottleneck identification error: {e}")
            return []

class CodeOptimizer:
    """Advanced code optimization system"""
    
    def __init__(self):
        self.optimization_rules = {}
        self.optimization_history = deque(maxlen=1000)
        
        # Initialize optimization rules
        self._initialize_optimization_rules()
        
        logging.info("🔧 Code Optimizer initialized")
    
    def _initialize_optimization_rules(self):
        """Initialize code optimization rules"""
        
        # Performance optimizations
        self.optimization_rules['list_comprehension'] = {
            'pattern': r'for\s+\w+\s+in\s+\w+:\s*\n\s*\w+\.append\(',
            'replacement': 'list comprehension',
            'type': 'performance',
            'priority': 7
        }
        
        self.optimization_rules['string_concat'] = {
            'pattern': r'(\w+)\s*\+\s*(\w+)\s*\+\s*(\w+)',
            'replacement': 'join() method',
            'type': 'performance',
            'priority': 6
        }
        
        # Readability optimizations
        self.optimization_rules['long_condition'] = {
            'pattern': r'if\s+.*{10,}.*:',
            'replacement': 'extract to variable',
            'type': 'readability',
            'priority': 5
        }
        
        # Security optimizations
        self.optimization_rules['eval_usage'] = {
            'pattern': r'eval\s*\(',
            'replacement': 'safer alternative',
            'type': 'security',
            'priority': 9
        }
    
    def optimize_code(self, source_code: str, file_path: str = None) -> Dict[str, Any]:
        """Optimize code based on rules and analysis"""
        try:
            optimization_result = {
                'file_path': file_path,
                'original_code': source_code,
                'optimized_code': source_code,
                'optimizations_applied': [],
                'performance_improvements': [],
                'readability_improvements': [],
                'security_improvements': [],
                'optimization_score': 0.0,
                'timestamp': datetime.now().isoformat()
            }
            
            optimized_code = source_code
            optimizations_applied = []
            
            # Apply optimization rules
            for rule_name, rule in self.optimization_rules.items():
                if self._apply_optimization_rule(rule_name, rule, optimized_code):
                    optimizations_applied.append({
                        'rule': rule_name,
                        'type': rule['type'],
                        'priority': rule['priority'],
                        'description': rule['replacement']
                    })
            
            # Apply AST-based optimizations
            ast_optimizations = self._apply_ast_optimizations(optimized_code)
            optimizations_applied.extend(ast_optimizations)
            
            # Update result
            optimization_result['optimized_code'] = optimized_code
            optimization_result['optimizations_applied'] = optimizations_applied
            
            # Categorize improvements
            for opt in optimizations_applied:
                if opt['type'] == 'performance':
                    optimization_result['performance_improvements'].append(opt)
                elif opt['type'] == 'readability':
                    optimization_result['readability_improvements'].append(opt)
                elif opt['type'] == 'security':
                    optimization_result['security_improvements'].append(opt)
            
            # Calculate optimization score
            optimization_result['optimization_score'] = self._calculate_optimization_score(optimizations_applied)
            
            # Record optimization
            self.optimization_history.append({
                'timestamp': datetime.now().isoformat(),
                'file_path': file_path,
                'optimizations_count': len(optimizations_applied),
                'score': optimization_result['optimization_score']
            })
            
            return optimization_result
            
        except Exception as e:
            logging.error(f"❌ Code optimization error: {e}")
            return {
                'error': str(e),
                'file_path': file_path,
                'optimization_failed': True
            }
    
    def _apply_optimization_rule(self, rule_name: str, rule: Dict[str, Any], code: str) -> bool:
        """Apply specific optimization rule"""
        try:
            pattern = rule['pattern']
            
            if rule_name == 'list_comprehension':
                # Convert append loops to list comprehensions
                return self._optimize_list_comprehension(code)
            elif rule_name == 'string_concat':
                # Optimize string concatenation
                return self._optimize_string_concatenation(code)
            elif rule_name == 'eval_usage':
                # Replace eval with safer alternatives
                return self._optimize_eval_usage(code)
            
            return False
            
        except Exception as e:
            logging.error(f"❌ Optimization rule application error: {e}")
            return False
    
    def _optimize_list_comprehension(self, code: str) -> bool:
        """Optimize list comprehension patterns"""
        # This is a simplified example - real implementation would be more complex
        return False
    
    def _optimize_string_concatenation(self, code: str) -> bool:
        """Optimize string concatenation"""
        # This is a simplified example - real implementation would be more complex
        return False
    
    def _optimize_eval_usage(self, code: str) -> bool:
        """Optimize eval usage"""
        # This is a simplified example - real implementation would be more complex
        return False
    
    def _apply_ast_optimizations(self, code: str) -> List[Dict[str, Any]]:
        """Apply AST-based optimizations"""
        try:
            optimizations = []
            
            # Parse code
            tree = ast.parse(code)
            
            # Find optimization opportunities
            for node in ast.walk(tree):
                if isinstance(node, ast.For):
                    # Check for list comprehension opportunities
                    if self._can_convert_to_list_comprehension(node):
                        optimizations.append({
                            'rule': 'ast_list_comprehension',
                            'type': 'performance',
                            'priority': 7,
                            'description': 'Convert for loop to list comprehension',
                            'line': node.lineno
                        })
                
                elif isinstance(node, ast.Call):
                    # Check for inefficient function calls
                    if isinstance(node.func, ast.Name) and node.func.id == 'eval':
                        optimizations.append({
                            'rule': 'ast_eval_replacement',
                            'type': 'security',
                            'priority': 9,
                            'description': 'Replace eval with safer alternative',
                            'line': node.lineno
                        })
            
            return optimizations
            
        except Exception as e:
            logging.error(f"❌ AST optimization error: {e}")
            return []
    
    def _can_convert_to_list_comprehension(self, node: ast.For) -> bool:
        """Check if for loop can be converted to list comprehension"""
        # Simplified check - real implementation would be more complex
        return False
    
    def _calculate_optimization_score(self, optimizations: List[Dict[str, Any]]) -> float:
        """Calculate optimization score"""
        try:
            if not optimizations:
                return 0.0
            
            # Weight by priority and type
            total_score = 0.0
            for opt in optimizations:
                base_score = opt['priority']
                
                # Weight by type
                if opt['type'] == 'performance':
                    base_score *= 1.2
                elif opt['type'] == 'security':
                    base_score *= 1.5
                elif opt['type'] == 'readability':
                    base_score *= 1.0
                
                total_score += base_score
            
            # Normalize to 0-100
            max_possible_score = len(optimizations) * 10 * 1.5  # Max priority * max type weight
            normalized_score = (total_score / max_possible_score) * 100
            
            return min(100.0, normalized_score)
            
        except Exception as e:
            logging.error(f"❌ Optimization score calculation error: {e}")
            return 0.0

class AdvancedCodeQualitySystem:
    """Main advanced code quality and optimization system"""
    
    def __init__(self):
        self.code_analyzer = CodeAnalyzer()
        self.performance_profiler = PerformanceProfiler()
        self.code_optimizer = CodeOptimizer()
        
        # Quality tracking
        self.quality_history = deque(maxlen=1000)
        self.quality_thresholds = {
            'quality_score': 70.0,
            'complexity_score': 60.0,
            'performance_score': 80.0
        }
        
        logging.info("🏆 Advanced Code Quality System initialized")
    
    def analyze_project(self, project_path: str) -> Dict[str, Any]:
        """Analyze entire project for code quality"""
        try:
            project_analysis = {
                'project_path': project_path,
                'timestamp': datetime.now().isoformat(),
                'files_analyzed': 0,
                'total_issues': 0,
                'total_suggestions': 0,
                'project_metrics': {
                    'avg_quality_score': 0.0,
                    'avg_complexity_score': 0.0,
                    'total_lines': 0,
                    'total_functions': 0,
                    'total_classes': 0
                },
                'file_analyses': [],
                'project_issues': [],
                'project_suggestions': [],
                'quality_report': {}
            }
            
            # Find Python files
            python_files = self._find_python_files(project_path)
            
            quality_scores = []
            complexity_scores = []
            all_issues = []
            all_suggestions = []
            
            # Analyze each file
            for file_path in python_files:
                try:
                    file_analysis = self.code_analyzer.analyze_file(file_path)
                    
                    if not file_analysis.get('analysis_failed', False):
                        project_analysis['file_analyses'].append(file_analysis)
                        project_analysis['files_analyzed'] += 1
                        
                        # Collect metrics
                        quality_scores.append(file_analysis.get('quality_score', 0))
                        complexity_scores.append(file_analysis.get('complexity_score', 0))
                        
                        # Collect issues and suggestions
                        all_issues.extend(file_analysis.get('issues', []))
                        all_suggestions.extend(file_analysis.get('suggestions', []))
                        
                        # Update project metrics
                        project_analysis['project_metrics']['total_lines'] += file_analysis.get('line_count', 0)
                        project_analysis['project_metrics']['total_functions'] += file_analysis.get('metrics', {}).get('functions', {}).get('count', 0)
                        project_analysis['project_metrics']['total_classes'] += file_analysis.get('metrics', {}).get('classes', {}).get('count', 0)
                
                except Exception as e:
                    logging.error(f"❌ File analysis error for {file_path}: {e}")
            
            # Calculate project-level metrics
            if quality_scores:
                project_analysis['project_metrics']['avg_quality_score'] = sum(quality_scores) / len(quality_scores)
                project_analysis['project_metrics']['avg_complexity_score'] = sum(complexity_scores) / len(complexity_scores)
            
            project_analysis['total_issues'] = len(all_issues)
            project_analysis['total_suggestions'] = len(all_suggestions)
            project_analysis['project_issues'] = all_issues
            project_analysis['project_suggestions'] = all_suggestions
            
            # Generate quality report
            project_analysis['quality_report'] = self._generate_quality_report(project_analysis)
            
            # Record analysis
            self.quality_history.append({
                'timestamp': datetime.now().isoformat(),
                'project_path': project_path,
                'files_analyzed': project_analysis['files_analyzed'],
                'avg_quality_score': project_analysis['project_metrics']['avg_quality_score'],
                'total_issues': project_analysis['total_issues']
            })
            
            return project_analysis
            
        except Exception as e:
            logging.error(f"❌ Project analysis error: {e}")
            return {
                'error': str(e),
                'project_path': project_path,
                'analysis_failed': True
            }
    
    def _find_python_files(self, project_path: str) -> List[str]:
        """Find all Python files in project"""
        python_files = []
        
        try:
            for root, dirs, files in os.walk(project_path):
                # Skip certain directories
                dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', '.pytest_cache', 'node_modules']]
                
                for file in files:
                    if file.endswith('.py'):
                        python_files.append(os.path.join(root, file))
        
        except Exception as e:
            logging.error(f"❌ Python file discovery error: {e}")
        
        return python_files
    
    def _generate_quality_report(self, project_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive quality report"""
        try:
            report = {
                'overall_grade': 'F',
                'quality_summary': {},
                'recommendations': [],
                'priority_actions': []
            }
            
            # Calculate overall grade
            avg_quality = project_analysis['project_metrics']['avg_quality_score']
            if avg_quality >= 90:
                report['overall_grade'] = 'A'
            elif avg_quality >= 80:
                report['overall_grade'] = 'B'
            elif avg_quality >= 70:
                report['overall_grade'] = 'C'
            elif avg_quality >= 60:
                report['overall_grade'] = 'D'
            else:
                report['overall_grade'] = 'F'
            
            # Quality summary
            report['quality_summary'] = {
                'files_analyzed': project_analysis['files_analyzed'],
                'total_lines': project_analysis['project_metrics']['total_lines'],
                'avg_quality_score': avg_quality,
                'total_issues': project_analysis['total_issues'],
                'total_suggestions': project_analysis['total_suggestions']
            }
            
            # Generate recommendations
            if avg_quality < 70:
                report['recommendations'].append("Overall code quality needs improvement")
            
            if project_analysis['total_issues'] > 50:
                report['recommendations'].append("High number of issues detected - prioritize fixes")
            
            # Priority actions based on issues
            critical_issues = [i for i in project_analysis['project_issues'] if i.get('severity') == 'critical']
            if critical_issues:
                report['priority_actions'].append(f"Fix {len(critical_issues)} critical issues")
            
            high_issues = [i for i in project_analysis['project_issues'] if i.get('severity') == 'high']
            if high_issues:
                report['priority_actions'].append(f"Address {len(high_issues)} high-priority issues")
            
            return report
            
        except Exception as e:
            logging.error(f"❌ Quality report generation error: {e}")
            return {'error': str(e)}
    
    def optimize_project(self, project_path: str) -> Dict[str, Any]:
        """Optimize entire project"""
        try:
            optimization_result = {
                'project_path': project_path,
                'timestamp': datetime.now().isoformat(),
                'files_optimized': 0,
                'total_optimizations': 0,
                'performance_improvements': 0,
                'readability_improvements': 0,
                'security_improvements': 0,
                'optimization_details': []
            }
            
            # Find Python files
            python_files = self._find_python_files(project_path)
            
            # Optimize each file
            for file_path in python_files:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        source_code = f.read()
                    
                    file_optimization = self.code_optimizer.optimize_code(source_code, file_path)
                    
                    if not file_optimization.get('optimization_failed', False):
                        optimization_result['files_optimized'] += 1
                        optimization_result['total_optimizations'] += len(file_optimization.get('optimizations_applied', []))
                        
                        # Count improvements by type
                        optimization_result['performance_improvements'] += len(file_optimization.get('performance_improvements', []))
                        optimization_result['readability_improvements'] += len(file_optimization.get('readability_improvements', []))
                        optimization_result['security_improvements'] += len(file_optimization.get('security_improvements', []))
                        
                        optimization_result['optimization_details'].append({
                            'file_path': file_path,
                            'optimizations_applied': len(file_optimization.get('optimizations_applied', [])),
                            'optimization_score': file_optimization.get('optimization_score', 0)
                        })
                
                except Exception as e:
                    logging.error(f"❌ File optimization error for {file_path}: {e}")
            
            return optimization_result
            
        except Exception as e:
            logging.error(f"❌ Project optimization error: {e}")
            return {
                'error': str(e),
                'project_path': project_path,
                'optimization_failed': True
            }
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get code quality system status"""
        try:
            return {
                'analyzer_status': {
                    'cache_size': len(self.code_analyzer.analysis_cache),
                    'metric_thresholds': self.code_analyzer.metric_thresholds
                },
                'profiler_status': {
                    'profiling_active': self.performance_profiler.profiling_active,
                    'profiled_functions': len(self.performance_profiler.profile_data),
                    'performance_history': len(self.performance_profiler.performance_history)
                },
                'optimizer_status': {
                    'optimization_rules': len(self.code_optimizer.optimization_rules),
                    'optimization_history': len(self.code_optimizer.optimization_history)
                },
                'quality_history': {
                    'total_analyses': len(self.quality_history),
                    'recent_analyses': list(self.quality_history)[-10:] if self.quality_history else []
                }
            }
            
        except Exception as e:
            logging.error(f"❌ System status error: {e}")
            return {'error': str(e)}

# Global instance
code_quality_system = AdvancedCodeQualitySystem()

def analyze_code_quality(file_path: str) -> Dict[str, Any]:
    """Analyze code quality for a file"""
    return code_quality_system.code_analyzer.analyze_file(file_path)

def analyze_project_quality(project_path: str) -> Dict[str, Any]:
    """Analyze code quality for entire project"""
    return code_quality_system.analyze_project(project_path)

def optimize_code(source_code: str, file_path: str = None) -> Dict[str, Any]:
    """Optimize code"""
    return code_quality_system.code_optimizer.optimize_code(source_code, file_path)

def optimize_project(project_path: str) -> Dict[str, Any]:
    """Optimize entire project"""
    return code_quality_system.optimize_project(project_path)

def get_code_quality_status() -> Dict[str, Any]:
    """Get code quality system status"""
    return code_quality_system.get_system_status()

# Decorator for performance profiling
def profile_performance(func):
    """Decorator for performance profiling"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        function_name = f"{func.__module__}.{func.__name__}"
        
        # Start profiling
        code_quality_system.performance_profiler.start_profiling(function_name)
        
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            # End profiling
            code_quality_system.performance_profiler.end_profiling(function_name)
    
    return wrapper
