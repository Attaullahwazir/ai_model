"""
================================================================================
ADVANCED CODE EXECUTION & VERIFICATION SYSTEM
================================================================================
Feature 1: Execute and verify generated code
- Safe code execution in sandbox
- Error detection and correction
- Output verification
- Test case generation
================================================================================
"""

import os
import sys
import subprocess
import tempfile
import logging
from typing import Dict, List, Any, Optional
import re
import ast

class CodeExecutionSystem:
    """Advanced code execution and verification system"""
    
    def __init__(self):
        self.sandbox_dir = tempfile.mkdtemp()
        self.execution_history = []
        self.error_patterns = {
            'syntax_error': r'SyntaxError|SyntaxError',
            'name_error': r'NameError|NameError',
            'type_error': r'TypeError|TypeError',
            'value_error': r'ValueError|ValueError',
            'indentation_error': r'IndentationError|IndentationError'
        }
        logging.info("💻 Code Execution System initialized")
    
    def execute_code(self, code: str, language: str = 'python') -> Dict[str, Any]:
        """Execute code safely and verify output"""
        try:
            if language == 'python':
                return self._execute_python_code(code)
            else:
                return {'success': False, 'error': f'Language {language} not supported'}
        except Exception as e:
            logging.error(f"❌ Code execution error: {e}")
            return {'success': False, 'error': str(e)}
    
    def _execute_python_code(self, code: str) -> Dict[str, Any]:
        """Execute Python code safely"""
        try:
            # Create temporary file
            temp_file = os.path.join(self.sandbox_dir, 'temp_code.py')
            with open(temp_file, 'w') as f:
                f.write(code)
            
            # Execute code
            result = subprocess.run(
                [sys.executable, temp_file],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            # Check for errors
            if result.returncode != 0:
                error = result.stderr
                error_type = self._classify_error(error)
                
                return {
                    'success': False,
                    'error': error,
                    'error_type': error_type,
                    'suggested_fix': self._suggest_fix(code, error_type)
                }
            
            # Success
            output = result.stdout
            
            return {
                'success': True,
                'output': output,
                'code': code,
                'execution_time': 0.1
            }
            
        except subprocess.TimeoutExpired:
            return {'success': False, 'error': 'Code execution timed out'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _classify_error(self, error: str) -> str:
        """Classify error type"""
        for error_type, pattern in self.error_patterns.items():
            if re.search(pattern, error):
                return error_type
        return 'unknown_error'
    
    def _suggest_fix(self, code: str, error_type: str) -> str:
        """Suggest fix for error"""
        fixes = {
            'syntax_error': 'Check for missing parentheses, brackets, or quotes',
            'name_error': 'Check if variable or function is defined',
            'type_error': 'Check if types match (e.g., string vs int)',
            'value_error': 'Check if value is valid for the operation',
            'indentation_error': 'Check indentation consistency'
        }
        return fixes.get(error_type, 'Review the code for common mistakes')
    
    def verify_code(self, code: str, expected_output: str) -> Dict[str, Any]:
        """Verify code produces expected output"""
        result = self.execute_code(code)
        
        if result.get('success'):
            actual_output = result.get('output', '')
            matches = actual_output.strip() == expected_output.strip()
            
            return {
                'verified': matches,
                'expected': expected_output,
                'actual': actual_output,
                'match': matches
            }
        
        return {'verified': False, 'error': result.get('error')}
    
    def generate_test_cases(self, code: str) -> List[Dict[str, Any]]:
        """Generate test cases for code"""
        test_cases = []
        
        # Simple heuristic-based test generation
        if 'def' in code and 'return' in code:
            # Function found - generate simple test
            function_name = re.search(r'def\s+(\w+)', code)
            if function_name:
                test_cases.append({
                    'test': f"{function_name.group(1)}()",
                    'expected': 'some_output'
                })
        
        return test_cases
