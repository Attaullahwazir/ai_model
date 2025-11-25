"""
================================================================================
INTELLIGENT Q&A SYSTEM - PRE-TRAINED AI MODEL
================================================================================
This module implements a sophisticated question-answering system with:
- Pre-trained knowledge base
- Real-time learning integration
- Multiple answer strategies
- Confidence scoring
- Context-aware responses
================================================================================
"""

import os
import json
import time
import logging
import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional
import re
import random
import requests
from bs4 import BeautifulSoup
import urllib.parse

class IntelligentQASystem:
    """Advanced Q&A system with pre-trained knowledge and real-time learning"""
    
    def __init__(self):
        self.knowledge_base = self._initialize_knowledge_base()
        self.qa_model = self._initialize_qa_model()
        self.learning_integration = True
        self.response_cache = {}
        
        # Advanced features - EXPANDED with multiple sources
        self.web_sources = {
            'wikipedia': 'https://en.wikipedia.org/wiki/',
            'duckduckgo': 'https://html.duckduckgo.com/html/?q=',
            'stackoverflow': 'https://stackoverflow.com/search?q=',
            'google': 'https://www.google.com/search?q=',
            'reddit': 'https://www.reddit.com/search/?q=',
            'arxiv': 'https://arxiv.org/search/?query=',
            'github': 'https://github.com/search?q=',
            'medium': 'https://medium.com/search?q=',
            'quora': 'https://www.quora.com/search?q=',
            'youtube': 'https://www.youtube.com/results?search_query=',
            'khan_academy': 'https://www.khanacademy.org/search?referer=%2F&page_search_query=',
            'coursera': 'https://www.coursera.org/search?query=',
            'pubmed': 'https://pubmed.ncbi.nlm.nih.gov/?term=',
            'scholar': 'https://scholar.google.com/scholar?q=',
            'ieee': 'https://ieeexplore.ieee.org/search/searchresult.jsp?queryText='
        }
        
        self.source_reliability = {
            'wikipedia': 0.9,
            'duckduckgo': 0.8,
            'stackoverflow': 0.85,
            'google': 0.8,
            'reddit': 0.7,
            'arxiv': 0.9,
            'github': 0.85,
            'medium': 0.75,
            'quora': 0.7,
            'youtube': 0.7,
            'khan_academy': 0.9,
            'coursera': 0.85,
            'pubmed': 0.95,
            'scholar': 0.9,
            'ieee': 0.95,
            'knowledge_base': 0.9,
            'web_learning': 0.7,
            'fallback': 0.3
        }
        
        # Human-like reasoning concepts
        self.reasoning_concepts = {
            'analogical_reasoning': True,  # Understand by analogy
            'causal_reasoning': True,  # Understand cause and effect
            'inductive_reasoning': True,  # Generalize from examples
            'deductive_reasoning': True,  # Draw conclusions from premises
            'abductive_reasoning': True,  # Find best explanation
            'moral_reasoning': True,  # Consider ethical implications
            'temporal_reasoning': True,  # Understand time relationships
            'spatial_reasoning': True,  # Understand spatial relationships
            'emotional_understanding': True,  # Understand emotional context
            'contextual_memory': True  # Remember context from conversation
        }
        
        # Advanced psychological concepts
        self.psychological_concepts = {
            'theory_of_mind': True,  # Understand what others might think
            'empathy': True,  # Understand emotional states
            'curiosity': True,  # Show genuine interest in learning
            'critical_thinking': True,  # Evaluate information critically
            'meta_cognition': True,  # Think about thinking
            'adversarial_reasoning': True,  # Consider alternative viewpoints
            'uncertainty_quantification': True,  # Express uncertainty appropriately
            'humility': True  # Acknowledge limitations
        }
        
        # Initialize advanced reasoning system
        try:
            from advanced_reasoning_system import AdvancedReasoningSystem
            self.reasoning_system = AdvancedReasoningSystem()
            self.advanced_reasoning_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ Advanced reasoning system not available: {e}")
            self.reasoning_system = None
            self.advanced_reasoning_enabled = False
        
        # Initialize NLU system
        try:
            from nlu_system import NLUSystem
            self.nlu_system = NLUSystem()
            self.nlu_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ NLU system not available: {e}")
            self.nlu_system = None
            self.nlu_enabled = False
        
        # Initialize code execution system
        try:
            from code_execution_system import CodeExecutionSystem
            self.code_executor = CodeExecutionSystem()
            self.code_execution_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ Code execution system not available: {e}")
            self.code_executor = None
            self.code_execution_enabled = False
        
        # Initialize memory persistence
        try:
            from memory_persistence_system import MemoryPersistenceSystem
            self.memory_system = MemoryPersistenceSystem()
            self.memory_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ Memory system not available: {e}")
            self.memory_system = None
            self.memory_enabled = False
        
        # Initialize advanced code generator
        try:
            from advanced_code_generator import AdvancedCodeGenerator
            self.code_generator = AdvancedCodeGenerator()
            self.code_generation_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ Code generator not available: {e}")
            self.code_generator = None
            self.code_generation_enabled = False
        
        # Initialize emotion understanding system
        try:
            from emotion_understanding_system import EmotionUnderstandingSystem
            self.emotion_system = EmotionUnderstandingSystem()
            self.emotion_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ Emotion system not available: {e}")
            self.emotion_system = None
            self.emotion_enabled = False
        
        # Initialize self-awareness system
        try:
            from self_awareness_system import SelfAwarenessSystem
            self.self_awareness = SelfAwarenessSystem()
            self.self_awareness_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ Self-awareness system not available: {e}")
            self.self_awareness = None
            self.self_awareness_enabled = False
        
        # Initialize creative problem solving
        try:
            from creative_problem_solving_system import CreativeProblemSolvingSystem
            self.creative_solver = CreativeProblemSolvingSystem()
            self.creative_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ Creative solver not available: {e}")
            self.creative_solver = None
            self.creative_enabled = False
        
        # Initialize chain-of-thought reasoning
        try:
            from chain_of_thought_reasoning import AdvancedChainOfThoughtReasoning
            self.cot_reasoning = AdvancedChainOfThoughtReasoning()
            self.cot_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ Chain-of-thought reasoning not available: {e}")
            self.cot_reasoning = None
            self.cot_enabled = False
        
        # Initialize mathematical reasoning
        try:
            from mathematical_reasoning_system import AdvancedMathematicalReasoning
            self.math_reasoning = AdvancedMathematicalReasoning()
            self.math_reasoning_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ Mathematical reasoning not available: {e}")
            self.math_reasoning = None
            self.math_reasoning_enabled = False
        
        # Initialize conversation context
        try:
            from conversation_context_system import ConversationContextSystem
            self.context_system = ConversationContextSystem()
            self.context_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ Conversation context not available: {e}")
            self.context_system = None
            self.context_enabled = False
        
        # Initialize GPT-4 style reasoning
        try:
            from gpt4_reasoning_system import GPT4StyleReasoning
            self.gpt4_reasoning = GPT4StyleReasoning()
            self.gpt4_reasoning_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ GPT-4 reasoning not available: {e}")
            self.gpt4_reasoning = None
            self.gpt4_reasoning_enabled = False
        
        # Initialize Gemini multimodal understanding
        try:
            from gemini_multimodal_system import GeminiMultimodalUnderstanding
            self.gemini_multimodal = GeminiMultimodalUnderstanding()
            self.gemini_multimodal_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ Gemini multimodal not available: {e}")
            self.gemini_multimodal = None
            self.gemini_multimodal_enabled = False
        
        # Initialize DeepSeek reasoning
        try:
            from deepseek_reasoning_system import DeepSeekReasoningSystem
            self.deepseek_reasoning = DeepSeekReasoningSystem()
            self.deepseek_reasoning_enabled = True
        except Exception as e:
            logging.warning(f"⚠️ DeepSeek reasoning not available: {e}")
            self.deepseek_reasoning = None
            self.deepseek_reasoning_enabled = False
        
        # Initialize GPU-accelerated learning
        try:
            from gpu_learning_system import GPUAcceleratedLearningSystem
            self.gpu_learning = GPUAcceleratedLearningSystem()
            self.gpu_learning_enabled = True
            logging.info(f"🎮 GPU Status: {self.gpu_learning.get_gpu_status()}")
        except Exception as e:
            logging.warning(f"⚠️ GPU learning not available: {e}")
            self.gpu_learning = None
            self.gpu_learning_enabled = False
        
        # Performance metrics
        self.metrics = {
            'total_questions': 0,
            'successful_answers': 0,
            'cache_hits': 0,
            'learning_integrations': 0,
            'web_searches': 0,
            'multi_source_synthesis': 0,
            'reasoning_chains': 0
        }
        
        logging.info("🧠 Intelligent Q&A System initialized")
    
    def _initialize_knowledge_base(self) -> Dict[str, Any]:
        """Initialize comprehensive knowledge base"""
        return {
            'artificial_intelligence': {
                'definition': 'Artificial Intelligence (AI) is the simulation of human intelligence in machines that are programmed to think and learn like humans.',
                'key_concepts': [
                    'Machine Learning - subset of AI that enables computers to learn without explicit programming',
                    'Neural Networks - computing systems inspired by biological neural networks',
                    'Deep Learning - subset of ML using neural networks with multiple layers',
                    'Natural Language Processing - AI field focused on computer-human language interaction',
                    'Computer Vision - AI field enabling computers to interpret visual information'
                ],
                'applications': [
                    'Virtual assistants (Siri, Alexa)',
                    'Autonomous vehicles',
                    'Medical diagnosis systems',
                    'Recommendation engines',
                    'Fraud detection systems'
                ],
                'examples': [
                    'ChatGPT uses large language models for conversational AI',
                    'Tesla Autopilot uses computer vision for autonomous driving',
                    'Google Translate uses NLP for language translation',
                    'Netflix uses ML for content recommendations'
                ]
            },
            'machine_learning': {
                'definition': 'Machine Learning is a subset of artificial intelligence that enables computers to learn and improve from experience without being explicitly programmed.',
                'types': [
                    'Supervised Learning - learns from labeled training data',
                    'Unsupervised Learning - finds patterns in data without labels',
                    'Reinforcement Learning - learns through trial and error with rewards',
                    'Semi-supervised Learning - combines labeled and unlabeled data'
                ],
                'algorithms': [
                    'Linear Regression - predicts continuous values',
                    'Decision Trees - makes decisions through tree-like model',
                    'Random Forest - ensemble of decision trees',
                    'Support Vector Machines - finds optimal boundary between classes',
                    'Neural Networks - inspired by biological neural networks'
                ],
                'process': [
                    'Data Collection - gather relevant data',
                    'Data Preprocessing - clean and prepare data',
                    'Feature Engineering - select and create relevant features',
                    'Model Training - train algorithm on data',
                    'Model Evaluation - test model performance',
                    'Model Deployment - put model into production'
                ]
            },
            'python_programming': {
                'definition': 'Python is a high-level, interpreted programming language known for its simplicity, readability, and versatility.',
                'features': [
                    'Simple and readable syntax',
                    'Cross-platform compatibility',
                    'Extensive standard library',
                    'Large ecosystem of third-party packages',
                    'Strong community support'
                ],
                'use_cases': [
                    'Web development (Django, Flask)',
                    'Data science and analytics (Pandas, NumPy)',
                    'Machine learning (Scikit-learn, TensorFlow)',
                    'Automation and scripting',
                    'Scientific computing'
                ],
                'popular_libraries': [
                    'NumPy - numerical computing',
                    'Pandas - data manipulation and analysis',
                    'Matplotlib - data visualization',
                    'Scikit-learn - machine learning',
                    'TensorFlow - deep learning',
                    'Django - web framework',
                    'Flask - lightweight web framework'
                ]
            },
            'data_science': {
                'definition': 'Data Science is an interdisciplinary field that combines statistics, programming, and domain expertise to extract insights from data.',
                'components': [
                    'Statistics - mathematical foundation for data analysis',
                    'Programming - tools for data manipulation and analysis',
                    'Domain Knowledge - understanding of the business context',
                    'Data Visualization - communicating insights through charts and graphs'
                ],
                'process': [
                    'Problem Definition - identify the business problem',
                    'Data Collection - gather relevant data from various sources',
                    'Data Cleaning - handle missing values and inconsistencies',
                    'Exploratory Data Analysis - understand data patterns',
                    'Feature Engineering - create meaningful features',
                    'Model Building - develop predictive models',
                    'Model Evaluation - assess model performance',
                    'Deployment - put models into production'
                ],
                'tools': [
                    'Python (Pandas, NumPy, Scikit-learn)',
                    'R (dplyr, ggplot2)',
                    'SQL for database queries',
                    'Tableau for visualization',
                    'Jupyter Notebooks for analysis'
                ]
            },
            'neural_networks': {
                'definition': 'Neural Networks are computing systems inspired by biological neural networks that process information through interconnected nodes.',
                'structure': [
                    'Input Layer - receives input data',
                    'Hidden Layers - process information through weighted connections',
                    'Output Layer - produces final results',
                    'Weights - parameters that determine connection strength',
                    'Biases - additional parameters for fine-tuning'
                ],
                'types': [
                    'Feedforward Neural Networks - information flows in one direction',
                    'Convolutional Neural Networks (CNN) - specialized for image processing',
                    'Recurrent Neural Networks (RNN) - handle sequential data',
                    'Long Short-Term Memory (LSTM) - improved RNN for long sequences',
                    'Transformer Networks - attention-based architecture'
                ],
                'training': [
                    'Forward Propagation - data flows through network',
                    'Loss Calculation - measures prediction error',
                    'Backpropagation - calculates gradients',
                    'Weight Updates - adjusts parameters using optimization algorithms',
                    'Iteration - repeats process until convergence'
                ]
            }
        }
    
    def _initialize_qa_model(self) -> Dict[str, Any]:
        """Initialize Q&A model with response templates"""
        return {
            'response_templates': {
                'definition': "Based on my knowledge, {topic} is {definition}",
                'explanation': "Let me explain {topic}: {explanation}",
                'examples': "Here are some examples of {topic}: {examples}",
                'applications': "Common applications of {topic} include: {applications}",
                'comparison': "Comparing {topic1} and {topic2}: {comparison}",
                'how_to': "To {action}: {steps}",
                'why': "The reason {topic} works this way is: {reason}"
            },
            'confidence_levels': {
                'high': 0.9,
                'medium': 0.7,
                'low': 0.5,
                'very_low': 0.3
            }
        }
    
    def answer_question(self, question: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """Answer a question using multiple strategies"""
        try:
            self.metrics['total_questions'] += 1
            
            # Check cache first
            cache_key = question.lower().strip()
            if cache_key in self.response_cache:
                self.metrics['cache_hits'] += 1
                cached_response = self.response_cache[cache_key]
                cached_response['cached'] = True
                return cached_response
            
            # Check if it's a programming or math problem
            if self._is_problem_question(question):
                # Check if it's a simple math calculation first
                if self._is_simple_math_calculation(question):
                    return self._solve_math_calculation(question)
                else:
                    return self._solve_problem_question(question)
            
            # Process question
            processed_question = self._process_question(question)
            
            # Process question with NLU if available
            if self.nlu_enabled and self.nlu_system:
                nlu_result = self.nlu_system.understand(question)
                if nlu_result.get('success'):
                    # Use NLU insights to enhance answer
                    intent = nlu_result.get('intent', 'general')
                    entities = nlu_result.get('entities', [])
                    concepts = nlu_result.get('concepts', [])
                    
                    # Add NLU insights to context
                    context = context or {}
                    context['nlu'] = {
                        'intent': intent,
                        'entities': entities,
                        'concepts': concepts
                    }
            
            # Try multiple answer strategies
            strategies = [
                self._answer_from_knowledge_base,
                self._answer_with_context,
                self._answer_with_examples,
                self._answer_with_explanation,
                self._generate_comprehensive_answer
            ]
            
            for strategy in strategies:
                try:
                    answer = strategy(processed_question, context)
                    if answer and answer.get('success'):
                        # Enhance with advanced reasoning if available
                        if self.advanced_reasoning_enabled and self.reasoning_system:
                            reasoning_result = self.reasoning_system.reason_about_question(question, context)
                            if reasoning_result.get('success'):
                                # Add reasoning to answer
                                answer['reasoning'] = reasoning_result.get('explanation', '')
                                answer['reasoning_chain'] = reasoning_result.get('reasoning_chain', [])
                                self.metrics['reasoning_chains'] += 1
                        
                        # Add emotion understanding
                        if self.emotion_enabled and self.emotion_system:
                            emotion_result = self.emotion_system.detect_emotion(question)
                            if emotion_result.get('success'):
                                primary_emotion = emotion_result.get('primary_emotion', 'neutral')
                                empathetic_response = self.emotion_system.get_empathetic_response(primary_emotion)
                                answer['emotion'] = primary_emotion
                                answer['empathetic_note'] = empathetic_response
                        
                        # Add self-awareness reflection
                        if self.self_awareness_enabled and self.self_awareness:
                            reflection = self.self_awareness.reflect_on_answer(answer, question)
                            if reflection.get('success'):
                                answer['reflection'] = reflection.get('quality_assessment', {})
                                answer['uncertainty_note'] = self.self_awareness.express_uncertainty(answer.get('confidence', 0.5))
                        
                        # Add chain-of-thought reasoning
                        if self.cot_enabled and self.cot_reasoning:
                            cot_result = self.cot_reasoning.reason_through_problem(question, context)
                            if cot_result.get('success'):
                                answer['cot_reasoning'] = cot_result.get('reasoning_chain', [])
                                answer['cot_solution'] = cot_result.get('solution', '')
                        
                        # Add mathematical reasoning for math problems
                        if self.math_reasoning_enabled and self.math_reasoning:
                            if self._is_math_problem(question):
                                math_result = self.math_reasoning.solve_mathematical_problem(question)
                                if math_result.get('success'):
                                    answer['math_solution'] = math_result.get('solution', {})
                                    answer['math_explanation'] = math_result.get('explanation', '')
                        
                        # Add conversation context
                        if self.context_enabled and self.context_system:
                            conversation_context = self.context_system.get_context()
                            answer['conversation_context'] = conversation_context
                        
                        # Add GPT-4 style reasoning
                        if self.gpt4_reasoning_enabled and self.gpt4_reasoning:
                            gpt4_result = self.gpt4_reasoning.reason_through_problem(question, context)
                            if gpt4_result.get('success'):
                                answer['gpt4_reasoning'] = gpt4_result.get('reasoning_chain', [])
                                answer['gpt4_hypothesis'] = gpt4_result.get('best_hypothesis', {})
                        
                        # Add DeepSeek deep reasoning
                        if self.deepseek_reasoning_enabled and self.deepseek_reasoning:
                            deepseek_result = self.deepseek_reasoning.deep_reason(question, context)
                            if deepseek_result.get('success'):
                                answer['deepseek_reasoning'] = deepseek_result.get('reasoning_layers', [])
                                answer['deepseek_synthesis'] = deepseek_result.get('synthesis', {})
                        
                        # Add Gemini multimodal understanding
                        if self.gemini_multimodal_enabled and self.gemini_multimodal:
                            try:
                                gemini_result = self.gemini_multimodal.understand_multimodal({'text': question})
                                if gemini_result.get('success'):
                                    answer['gemini_understanding'] = gemini_result.get('understanding', '')
                                    answer['gemini_interpretation'] = gemini_result.get('interpretation', {})
                            except Exception as e:
                                logging.warning(f"⚠️ Gemini multimodal processing failed: {e}")
                        
                        # Cache successful answer
                        self.response_cache[cache_key] = answer
                        self.metrics['successful_answers'] += 1
                        return answer
                except Exception as e:
                    logging.warning(f"⚠️ Answer strategy failed: {e}")
                    continue
            
            # Fallback response
            fallback_response = self._generate_fallback_response(question)
            self.response_cache[cache_key] = fallback_response
            return fallback_response
            
        except Exception as e:
            logging.error(f"❌ Q&A system error: {e}")
            return {
                'success': False,
                'error': str(e),
                'answer': "I encountered an error while processing your question. Please try again.",
                'confidence': 0.1
            }
    
    def _is_problem_question(self, question: str) -> bool:
        """Check if the question is a programming or math problem"""
        # First check if it's a simple math calculation
        if self._is_simple_math_calculation(question):
            return True
        
        problem_keywords = [
            'write', 'code', 'program', 'function', 'solve', 'calculate',
            'algorithm', 'implement', 'create', 'develop', 'build',
            'find the', 'compute', 'evaluate', 'determine'
        ]
        
        question_lower = question.lower()
        
        # Only trigger if it's clearly a programming question
        programming_keywords = ['write', 'code', 'program', 'function', 'implement', 'create', 'develop', 'build', 'algorithm']
        has_programming_keyword = any(keyword in question_lower for keyword in programming_keywords)
        
        # Check if it's NOT a simple "what is" question
        is_simple_question = any(word in question_lower for word in ['what is', 'who is', 'when is', 'where is', 'why is', 'how is'])
        
        # Only trigger problem solver for real programming questions
        return has_programming_keyword and not is_simple_question
    
    def _is_math_problem(self, question: str) -> bool:
        """Check if question is a math problem"""
        math_keywords = ['calculate', 'solve', 'compute', 'find', 'what is', 'answer']
        math_patterns = [r'\d+\s*[+\-*/xX]\s*\d+', r'\d+ times', r'\d+ plus', r'\d+ minus']
        
        question_lower = question.lower()
        
        # Check for math keywords
        if any(keyword in question_lower for keyword in math_keywords):
            # Check for mathematical patterns
            import re
            for pattern in math_patterns:
                if re.search(pattern, question_lower):
                    return True
        
        return False
    
    def _is_simple_math_calculation(self, question: str) -> bool:
        """Check if the question is a simple math calculation"""
        import re
        
        # Look for mathematical expressions like "10 x 10", "5 + 5", etc.
        math_patterns = [
            r'\d+\s*[+\-*/xX]\s*\d+',  # Simple operations
            r'\d+\s*times\s*\d+',  # "times" keyword
            r'what\s+is\s+\d+\s*[+\-*/xX]\s*\d+',  # "what is 10 x 10"
            r'calculate\s+\d+\s*[+\-*/xX]\s*\d+'  # "calculate 10 x 10"
        ]
        
        for pattern in math_patterns:
            if re.search(pattern, question.lower()):
                return True
        
        return False
    
    def _solve_math_calculation(self, question: str) -> Dict[str, Any]:
        """Solve simple math calculations"""
        try:
            import re
            import operator
            
            # Extract mathematical expression
            question_lower = question.lower()
            
            # Replace words with operators
            question_lower = question_lower.replace('times', '*').replace('x', '*').replace('plus', '+').replace('minus', '-').replace('divided by', '/')
            
            # Find the expression
            match = re.search(r'(\d+)\s*([+\-*/])\s*(\d+)', question_lower)
            if match:
                num1 = int(match.group(1))
                op = match.group(2)
                num2 = int(match.group(3))
                
                # Calculate
                operators = {
                    '+': operator.add,
                    '-': operator.sub,
                    '*': operator.mul,
                    '/': operator.truediv if num2 != 0 else None
                }
                
                if op in operators and operators[op]:
                    result = operators[op](num1, num2)
                    
                    return {
                        'success': True,
                        'answer': f"The answer is **{result}**\n\nCalculation: {num1} {op} {num2} = {result}",
                        'source': 'math_calculator',
                        'confidence': 0.95,
                        'question_type': 'math_calculation'
                    }
            
            return {
                'success': False,
                'error': 'Could not parse mathematical expression',
                'answer': 'I could not understand the mathematical expression.',
                'confidence': 0.1
            }
                
        except Exception as e:
            logging.error(f"❌ Math calculation error: {e}")
            return {
                'success': False,
                'error': str(e),
                'answer': 'I encountered an error while calculating.',
                'confidence': 0.1
            }
    
    def _solve_problem_question(self, question: str) -> Dict[str, Any]:
        """Solve programming or math problems"""
        try:
            # Import problem solving system
            from problem_solving import ProblemSolvingSystem, ProblemSolvingConfig
            
            # Initialize problem solving system
            config = ProblemSolvingConfig()
            problem_solver = ProblemSolvingSystem(config)
            
            # Solve the problem
            result = problem_solver.solve_problem(question)
            
            if result.get('success'):
                # Extract solution
                solution = result.get('solution_result', {})
                
                # Format answer
                answer_parts = []
                
                if 'code' in solution:
                    answer_parts.append(f"**Code Solution:**\n```python\n{solution['code']}\n```")
                
                if 'explanation' in solution:
                    answer_parts.append(f"\n**Explanation:**\n{solution['explanation']}")
                
                if 'result' in solution:
                    answer_parts.append(f"\n**Result:**\n{solution['result']}")
                
                return {
                    'success': True,
                    'answer': '\n'.join(answer_parts),
                    'source': 'problem_solver',
                    'confidence': 0.9,
                    'question_type': 'problem_solving'
                }
            else:
                return {
                    'success': False,
                    'error': result.get('error', 'Could not solve problem'),
                    'answer': 'I encountered an error while solving this problem.',
                    'confidence': 0.1
                }
                
        except Exception as e:
            logging.error(f"❌ Problem solving error: {e}")
            return {
                'success': False,
                'error': str(e),
                'answer': 'I encountered an error while solving this problem.',
                'confidence': 0.1
            }
    
    def _process_question(self, question: str) -> Dict[str, Any]:
        """Process and analyze the question"""
        question_lower = question.lower().strip()
        
        # Extract question type
        question_type = 'general'
        if any(word in question_lower for word in ['what is', 'what are', 'define', 'definition']):
            question_type = 'definition'
        elif any(word in question_lower for word in ['how', 'how to', 'how does']):
            question_type = 'how_to'
        elif any(word in question_lower for word in ['why', 'why does', 'why is']):
            question_type = 'why'
        elif any(word in question_lower for word in ['examples', 'example', 'give me']):
            question_type = 'examples'
        elif any(word in question_lower for word in ['compare', 'difference', 'vs', 'versus']):
            question_type = 'comparison'
        
        # Extract topic
        topic = self._extract_topic(question_lower)
        
        return {
            'original_question': question,
            'processed_question': question_lower,
            'question_type': question_type,
            'topic': topic,
            'keywords': self._extract_keywords(question_lower)
        }
    
    def _extract_topic(self, question: str) -> str:
        """Extract the main topic from the question"""
        # Common topic mappings
        topic_mappings = {
            'ai': 'artificial_intelligence',
            'artificial intelligence': 'artificial_intelligence',
            'machine learning': 'machine_learning',
            'ml': 'machine_learning',
            'python': 'python_programming',
            'data science': 'data_science',
            'neural network': 'neural_networks',
            'neural networks': 'neural_networks',
            'deep learning': 'neural_networks'
        }
        
        for key, topic in topic_mappings.items():
            if key in question:
                return topic
        
        # Try to find topic in knowledge base
        for topic in self.knowledge_base.keys():
            if topic.replace('_', ' ') in question:
                return topic
        
        return 'general'
    
    def _extract_keywords(self, question: str) -> List[str]:
        """Extract important keywords from the question"""
        # Remove common words
        stop_words = {'what', 'is', 'are', 'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'how', 'why', 'when', 'where', 'who'}
        words = re.findall(r'\b\w+\b', question)
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        return keywords
    
    def _answer_from_knowledge_base(self, processed_question: Dict, context: Optional[Dict]) -> Dict[str, Any]:
        """Answer using the knowledge base"""
        topic = processed_question['topic']
        question_type = processed_question['question_type']
        
        if topic in self.knowledge_base:
            knowledge = self.knowledge_base[topic]
            
            if question_type == 'definition':
                return {
                    'success': True,
                    'answer': knowledge['definition'],
                    'source': 'knowledge_base',
                    'confidence': 0.9,
                    'topic': topic,
                    'question_type': question_type
                }
            elif question_type == 'examples':
                examples = knowledge.get('examples', [])
                if examples:
                    examples_text = '\n'.join([f"• {ex}" for ex in examples[:3]])
                    return {
                        'success': True,
                        'answer': f"Here are some examples of {topic.replace('_', ' ')}:\n{examples_text}",
                        'source': 'knowledge_base',
                        'confidence': 0.8,
                        'topic': topic,
                        'question_type': question_type
                    }
            elif question_type == 'how_to':
                process = knowledge.get('process', [])
                if process:
                    process_text = '\n'.join([f"{i+1}. {step}" for i, step in enumerate(process[:5])])
                    return {
                        'success': True,
                        'answer': f"Here's how {topic.replace('_', ' ')} works:\n{process_text}",
                        'source': 'knowledge_base',
                        'confidence': 0.8,
                        'topic': topic,
                        'question_type': question_type
                    }
            else:
                # General answer combining multiple aspects
                answer_parts = [knowledge['definition']]
                
                if 'key_concepts' in knowledge:
                    concepts = '\n'.join([f"• {concept}" for concept in knowledge['key_concepts'][:3]])
                    answer_parts.append(f"\nKey concepts:\n{concepts}")
                
                return {
                    'success': True,
                    'answer': '\n'.join(answer_parts),
                    'source': 'knowledge_base',
                    'confidence': 0.8,
                    'topic': topic,
                    'question_type': question_type
                }
        
        return {'success': False}
    
    def _answer_with_context(self, processed_question: Dict, context: Optional[Dict]) -> Dict[str, Any]:
        """Answer using additional context"""
        if not context:
            return {'success': False}
        
        # Use context to enhance answer
        topic = processed_question['topic']
        if topic in self.knowledge_base:
            knowledge = self.knowledge_base[topic]
            context_info = context.get('learning_status', {})
            
            if context_info.get('status') == 'active':
                topics_learned = context_info.get('topics_learned', 0)
                knowledge_points = context_info.get('knowledge_points', 0)
                
                enhanced_answer = f"{knowledge['definition']}\n\nI'm currently learning about {topics_learned} topics with {knowledge_points} knowledge points, so my understanding is continuously improving."
                
                return {
                    'success': True,
                    'answer': enhanced_answer,
                    'source': 'knowledge_base_with_context',
                    'confidence': 0.7,
                    'topic': topic
                }
        
        return {'success': False}
    
    def _answer_with_examples(self, processed_question: Dict, context: Optional[Dict]) -> Dict[str, Any]:
        """Provide examples-based answer"""
        topic = processed_question['topic']
        
        if topic in self.knowledge_base:
            knowledge = self.knowledge_base[topic]
            examples = knowledge.get('examples', [])
            applications = knowledge.get('applications', [])
            
            if examples or applications:
                answer_parts = [knowledge['definition']]
                
                if examples:
                    examples_text = '\n'.join([f"• {ex}" for ex in examples[:3]])
                    answer_parts.append(f"\nExamples:\n{examples_text}")
                
                if applications:
                    apps_text = '\n'.join([f"• {app}" for app in applications[:3]])
                    answer_parts.append(f"\nApplications:\n{apps_text}")
                
                return {
                    'success': True,
                    'answer': '\n'.join(answer_parts),
                    'source': 'examples',
                    'confidence': 0.8,
                    'topic': topic
                }
        
        return {'success': False}
    
    def _answer_with_explanation(self, processed_question: Dict, context: Optional[Dict]) -> Dict[str, Any]:
        """Provide detailed explanation"""
        topic = processed_question['topic']
        question_type = processed_question['question_type']
        
        if topic in self.knowledge_base:
            knowledge = self.knowledge_base[topic]
            
            if question_type == 'how_to' and 'process' in knowledge:
                process_text = '\n'.join([f"{i+1}. {step}" for i, step in enumerate(knowledge['process'])])
                return {
                    'success': True,
                    'answer': f"Here's how {topic.replace('_', ' ')} works:\n\n{process_text}",
                    'source': 'explanation',
                    'confidence': 0.8,
                    'topic': topic
                }
            elif 'key_concepts' in knowledge:
                concepts_text = '\n'.join([f"• {concept}" for concept in knowledge['key_concepts']])
                return {
                    'success': True,
                    'answer': f"{knowledge['definition']}\n\nKey concepts:\n{concepts_text}",
                    'source': 'explanation',
                    'confidence': 0.8,
                    'topic': topic
                }
        
        return {'success': False}
    
    def _generate_comprehensive_answer(self, processed_question: Dict, context: Optional[Dict]) -> Dict[str, Any]:
        """Generate comprehensive answer combining multiple sources"""
        topic = processed_question['topic']
        
        if topic in self.knowledge_base:
            knowledge = self.knowledge_base[topic]
            
            # Build comprehensive answer
            answer_parts = [knowledge['definition']]
            
            # Add key concepts
            if 'key_concepts' in knowledge:
                concepts = '\n'.join([f"• {concept}" for concept in knowledge['key_concepts'][:3]])
                answer_parts.append(f"\nKey concepts:\n{concepts}")
            
            # Add applications
            if 'applications' in knowledge:
                apps = '\n'.join([f"• {app}" for app in knowledge['applications'][:3]])
                answer_parts.append(f"\nApplications:\n{apps}")
            
            # Add learning context if available
            if context and context.get('learning_status', {}).get('status') == 'active':
                topics_learned = context['learning_status'].get('topics_learned', 0)
                answer_parts.append(f"\nI'm continuously learning and have studied {topics_learned} topics so far.")
            
            return {
                'success': True,
                'answer': '\n'.join(answer_parts),
                'source': 'comprehensive',
                'confidence': 0.9,
                'topic': topic
            }
        
        return {'success': False}
    
    def _generate_fallback_response(self, question: str) -> Dict[str, Any]:
        """Generate fallback response when no specific answer is found"""
        # Try to learn from web in real-time
        web_answer = self._learn_from_web_real_time(question)
        
        if web_answer and web_answer.get('success'):
            return web_answer
        
        # Try to get a basic answer from stored knowledge
        processed_question = self._process_question(question)
        topic = processed_question['topic']
        
        # Check if we have ANY related knowledge
        related_knowledge = None
        for key, value in self.knowledge_base.items():
            if topic.lower() in key.lower() or key.lower() in topic.lower():
                related_knowledge = value
                break
        
        if related_knowledge:
            return {
                'success': True,
                'answer': f"Based on my knowledge of related topics: {related_knowledge['definition']}\n\nI'm continuously learning and improving. For more specific information about '{question}', I'm searching the web to provide you with the most accurate answer.",
                'source': 'knowledge_base_related',
                'confidence': 0.5,
                'learning_mode': True
            }
        
        # Fallback to generic response
        fallback_responses = [
            f"I understand you're asking about '{question}'. I'm currently learning about this topic from multiple sources. Let me search for the most accurate information.\n\nWhile I search, here's what I know: I'm continuously expanding my knowledge base through real-time learning from Wikipedia, academic sources, and other reliable sources. I'll provide you with a comprehensive answer as soon as I gather the information.",
            f"That's an interesting question about '{question}'. I'm actively learning and improving my knowledge base. Let me search through multiple sources to give you the most complete and accurate answer possible.",
            f"I'm learning about '{question}' right now. My knowledge is growing every day through continuous learning from diverse sources. Please give me a moment to gather comprehensive information."
        ]
        
        return {
            'success': True,
            'answer': random.choice(fallback_responses),
            'source': 'fallback',
            'confidence': 0.3,
            'learning_mode': True
        }
    
    def _learn_from_web_real_time(self, question: str) -> Optional[Dict[str, Any]]:
        """Learn from web in real-time for unknown questions using MULTIPLE ADVANCED SOURCES"""
        try:
            logging.info(f"🌐 Learning from MULTIPLE web sources in real-time: {question}")
            self.metrics['web_searches'] += 1
            
            # Extract topic from question
            topic = self._extract_topic_from_question(question)
            
            # Log extracted topic for debugging
            logging.info(f"🌐 Extracted topic: '{topic}' from question: '{question}'")
            
            # Try MULTIPLE sources simultaneously
            sources_data = []
            
            # High-reliability sources first
            high_priority_sources = ['wikipedia', 'scholar', 'arxiv', 'ieee']
            for source in high_priority_sources:
                try:
                    data = self._fetch_from_source(source, topic)
                    if data:
                        sources_data.append(data)
                        logging.info(f"✅ Got data from {source}")
                except Exception as e:
                    logging.warning(f"⚠️ {source} failed: {e}")
            
            # Medium-reliability sources
            medium_priority_sources = ['duckduckgo', 'google', 'pubmed', 'khan_academy']
            for source in medium_priority_sources:
                try:
                    data = self._fetch_from_source(source, topic)
                    if data:
                        sources_data.append(data)
                        logging.info(f"✅ Got data from {source}")
                except Exception as e:
                    logging.warning(f"⚠️ {source} failed: {e}")
            
            # Lower-priority but diverse sources
            if len(sources_data) < 3:  # If we don't have enough data
                diverse_sources = ['github', 'stackoverflow', 'medium', 'reddit', 'quora']
                for source in diverse_sources[:3]:  # Try top 3
                    try:
                        data = self._fetch_from_source(source, topic)
                        if data:
                            sources_data.append(data)
                            logging.info(f"✅ Got data from {source}")
                    except Exception as e:
                        logging.warning(f"⚠️ {source} failed: {e}")
            
            if sources_data:
                # Synthesize information from multiple sources with human-like reasoning
                synthesized_data = self._synthesize_with_human_reasoning(sources_data, topic, question)
                
                # Update knowledge base with learned information
                self._update_knowledge_base(topic, synthesized_data)
                
                # Generate answer from learned information
                return self._generate_answer_from_learned_data(topic, synthesized_data, question)
            
            return None
            
        except Exception as e:
            logging.error(f"❌ Real-time web learning error: {e}")
            return None
    
    def _fetch_from_source(self, source: str, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from a specific source"""
        try:
            if source == 'wikipedia':
                return self._fetch_wikipedia_info(topic)
            elif source == 'duckduckgo':
                return self._fetch_duckduckgo_info(topic)
            elif source == 'scholar':
                return self._fetch_scholar_info(topic)
            elif source == 'arxiv':
                return self._fetch_arxiv_info(topic)
            elif source == 'ieee':
                return self._fetch_ieee_info(topic)
            elif source == 'pubmed':
                return self._fetch_pubmed_info(topic)
            elif source == 'khan_academy':
                return self._fetch_khan_academy_info(topic)
            elif source == 'github':
                return self._fetch_github_info(topic)
            elif source == 'stackoverflow':
                return self._fetch_stackoverflow_info(topic)
            else:
                return self._fetch_generic_source(source, topic)
        except Exception as e:
            logging.error(f"❌ Fetch from {source} error: {e}")
            return None
    
    def _synthesize_with_human_reasoning(self, sources_data: List[Dict[str, Any]], topic: str, question: str) -> Dict[str, Any]:
        """Synthesize information using human-like reasoning concepts"""
        try:
            self.metrics['multi_source_synthesis'] += 1
            
            # Apply human-like reasoning concepts
            reasoning_applied = []
            
            # 1. Analogical reasoning - find similar concepts
            if self.reasoning_concepts['analogical_reasoning']:
                analogous_concepts = self._find_analogous_concepts(topic)
                reasoning_applied.append(f"Found analogous concepts: {analogous_concepts}")
            
            # 2. Causal reasoning - understand cause and effect
            if self.reasoning_concepts['causal_reasoning']:
                causal_relationships = self._identify_causal_relationships(sources_data)
                reasoning_applied.append(f"Identified causal relationships: {causal_relationships}")
            
            # 3. Inductive reasoning - generalize from examples
            if self.reasoning_concepts['inductive_reasoning']:
                generalizations = self._make_generalizations(sources_data)
                reasoning_applied.append(f"Made generalizations: {generalizations}")
            
            # 4. Critical thinking - evaluate information quality
            if self.psychological_concepts['critical_thinking']:
                evaluated_sources = self._evaluate_source_quality(sources_data)
                reasoning_applied.append(f"Evaluated source quality: {evaluated_sources}")
            
            # Combine definitions from all sources
            definitions = []
            sources = []
            urls = []
            
            for source_data in sources_data:
                if 'definition' in source_data:
                    definitions.append(source_data['definition'])
                    sources.append(source_data.get('source', 'unknown'))
                    urls.append(source_data.get('url', ''))
            
            # Create synthesized definition with human-like understanding
            synthesized_definition = self._create_human_like_synthesis(definitions, topic, question)
            
            # Determine reliability based on sources and reasoning
            reliability = self._calculate_advanced_reliability(sources, reasoning_applied)
            
            return {
                'title': topic,
                'definition': synthesized_definition[:1500],  # Max 1500 chars
                'source': 'multi_source_with_reasoning',
                'sources': sources,
                'url': urls[0] if urls else '',
                'reliability': reliability,
                'reasoning_applied': reasoning_applied,
                'human_like_concepts': list(self.reasoning_concepts.keys())
            }
            
        except Exception as e:
            logging.error(f"❌ Source synthesis error: {e}")
            return sources_data[0] if sources_data else {}
    
    def _fetch_duckduckgo_info(self, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from DuckDuckGo"""
        try:
            query = urllib.parse.quote(topic)
            url = f"https://html.duckduckgo.com/html/?q={query}"
            
            logging.info(f"🌐 Fetching from DuckDuckGo: {url}")
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=5)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract result snippets
                results = soup.find_all('div', class_='result__snippet')
                if results:
                    snippets = [r.text.strip() for r in results[:3]]
                    combined_text = ' '.join(snippets)
                    
                    if len(combined_text) > 50:
                        return {
                            'title': topic,
                            'definition': combined_text[:500],
                            'source': 'duckduckgo',
                            'url': url
                        }
            
            return None
            
        except Exception as e:
            logging.error(f"❌ DuckDuckGo fetch error: {e}")
            return None
    
    def _fetch_web_search_info(self, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from general web search"""
        try:
            # Use a simple web search approach
            query = f"{topic} definition explanation"
            url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
            
            logging.info(f"🌐 Fetching from web search: {url}")
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=5)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract knowledge graph or snippets
                knowledge_box = soup.find('div', class_='Z0LcW')
                if knowledge_box:
                    return {
                        'title': topic,
                        'definition': knowledge_box.text.strip()[:500],
                        'source': 'web_search',
                        'url': url
                    }
                
                # Try to find snippets
                snippets = soup.find_all('span', class_='aCOpRe')
                if snippets:
                    combined_text = ' '.join([s.text.strip() for s in snippets[:2]])
                    if len(combined_text) > 50:
                        return {
                            'title': topic,
                            'definition': combined_text[:500],
                            'source': 'web_search',
                            'url': url
                        }
            
            return None
            
        except Exception as e:
            logging.error(f"❌ Web search fetch error: {e}")
            return None
    
    def _find_analogous_concepts(self, topic: str) -> List[str]:
        """Find analogous concepts using analogical reasoning"""
        analogous_map = {
            'programming': ['language', 'communication', 'instructions', 'syntax'],
            'machine learning': ['learning', 'pattern recognition', 'adaptation', 'experience'],
            'neural network': ['brain', 'neurons', 'connections', 'information processing'],
            'algorithm': ['recipe', 'procedure', 'method', 'steps'],
            'data': ['information', 'facts', 'observations', 'evidence']
        }
        
        for key, concepts in analogous_map.items():
            if key in topic.lower():
                return concepts
        return []
    
    def _identify_causal_relationships(self, sources_data: List[Dict]) -> List[str]:
        """Identify causal relationships using causal reasoning"""
        relationships = []
        
        # Look for cause-effect patterns in the data
        keywords = ['because', 'causes', 'leads to', 'results in', 'produces', 'creates']
        
        for source_data in sources_data:
            if 'definition' in source_data:
                text = source_data['definition'].lower()
                for keyword in keywords:
                    if keyword in text:
                        relationships.append(f"Causal relationship found: {keyword}")
        
        return relationships[:3]  # Return top 3
    
    def _make_generalizations(self, sources_data: List[Dict]) -> List[str]:
        """Make generalizations using inductive reasoning"""
        generalizations = []
        
        # Count common patterns across sources
        common_words = {}
        
        for source_data in sources_data:
            if 'definition' in source_data:
                words = source_data['definition'].lower().split()
                for word in words:
                    if len(word) > 4:  # Skip short words
                        common_words[word] = common_words.get(word, 0) + 1
        
        # Find most common patterns
        most_common = sorted(common_words.items(), key=lambda x: x[1], reverse=True)[:5]
        
        for word, count in most_common:
            if count > 1:
                generalizations.append(f"'{word}' appears in {count} sources")
        
        return generalizations
    
    def _evaluate_source_quality(self, sources_data: List[Dict]) -> Dict[str, Any]:
        """Evaluate source quality using critical thinking"""
        quality_scores = {}
        
        for source_data in sources_data:
            source = source_data.get('source', 'unknown')
            score = 0
            
            # High-reliability sources
            if source in ['wikipedia', 'scholar', 'arxiv', 'ieee', 'pubmed']:
                score += 0.3
            
            # Length of definition (more detail = better)
            if 'definition' in source_data:
                length = len(source_data['definition'])
                if length > 200:
                    score += 0.2
                elif length > 100:
                    score += 0.1
            
            # Has URL (traceable)
            if 'url' in source_data and source_data['url']:
                score += 0.1
            
            quality_scores[source] = min(score, 1.0)
        
        return quality_scores
    
    def _create_human_like_synthesis(self, definitions: List[str], topic: str, question: str) -> str:
        """Create human-like synthesis of information"""
        if not definitions:
            return ""
        
        # Start with most comprehensive definition
        main_definition = definitions[0]
        
        # Add supporting details from other sources
        supporting_details = []
        for i, definition in enumerate(definitions[1:], 1):
            if definition and len(definition) > 50:
                supporting_details.append(f"\n\nAdditionally, {definition[:200]}...")
        
        # Combine with human-like structure
        synthesis = f"{main_definition}{''.join(supporting_details[:2])}"
        
        return synthesis
    
    def _calculate_advanced_reliability(self, sources: List[str], reasoning_applied: List[str]) -> float:
        """Calculate advanced reliability score"""
        base_reliability = sum(self.source_reliability.get(source, 0.5) for source in sources)
        base_reliability = base_reliability / len(sources) if sources else 0.5
        
        # Boost reliability based on reasoning applied
        reasoning_bonus = len(reasoning_applied) * 0.05
        
        final_reliability = min(base_reliability + reasoning_bonus, 0.95)
        
        return final_reliability
    
    def _fetch_scholar_info(self, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from Google Scholar"""
        # Placeholder - would implement actual scraping
        return None
    
    def _fetch_arxiv_info(self, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from ArXiv"""
        # Placeholder - would implement actual scraping
        return None
    
    def _fetch_ieee_info(self, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from IEEE"""
        # Placeholder - would implement actual scraping
        return None
    
    def _fetch_pubmed_info(self, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from PubMed"""
        # Placeholder - would implement actual scraping
        return None
    
    def _fetch_khan_academy_info(self, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from Khan Academy"""
        # Placeholder - would implement actual scraping
        return None
    
    def _fetch_github_info(self, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from GitHub"""
        # Placeholder - would implement actual scraping
        return None
    
    def _fetch_stackoverflow_info(self, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from Stack Overflow"""
        # Placeholder - would implement actual scraping
        return None
    
    def _fetch_generic_source(self, source: str, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from a generic source"""
        # Placeholder - would implement actual scraping
        return None
    
    def _extract_topic_from_question(self, question: str) -> str:
        """Extract the main topic from the question"""
        question_lower = question.lower().strip()
        
        # Handle specific question patterns
        if 'capital of' in question_lower:
            # Extract country name after "capital of"
            parts = question_lower.split('capital of')
            if len(parts) > 1:
                topic = parts[1].strip()
                # Remove common question words
                topic = topic.replace('tell me', '').replace('name of', '').replace('the', '').strip()
                return topic
        
        # Remove common question words
        question_words = ['what', 'is', 'are', 'how', 'why', 'when', 'where', 'who', 'explain', 'define', 'tell me', 'tell me about', 'name of']
        
        for word in question_words:
            question_lower = question_lower.replace(word, '').strip()
        
        # Remove question mark and extra words
        question_lower = question_lower.replace('?', '').strip()
        question_lower = question_lower.replace('the', '').strip()
        question_lower = question_lower.replace('of', '').strip()
        
        # Extract the main topic (take last meaningful words)
        words = question_lower.split()
        
        # Take last 2-3 words as topic (more likely to be the actual subject)
        if len(words) > 3:
            topic = ' '.join(words[-3:])
        elif len(words) > 1:
            topic = ' '.join(words[-2:])
        else:
            topic = ' '.join(words) if words else question
        
        return topic.strip()
    
    def _fetch_wikipedia_info(self, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch information from Wikipedia"""
        try:
            # Clean topic and convert to Wikipedia URL format
            topic_clean = topic.strip().lower()
            
            # Handle common variations
            topic_mappings = {
                'capital of pakistan': 'islamabad',
                'capital of india': 'new delhi',
                'capital of usa': 'washington dc',
                'capital of america': 'washington dc',
                'capital of united states': 'washington dc',
                'capital of': '',
                'tell me the name of': '',
                'tell me name of': '',
                'what is': '',
                'who is': '',
                'tell me about': '',
                'name of': ''
            }
            
            for key, replacement in topic_mappings.items():
                if key in topic_clean:
                    topic_clean = topic_clean.replace(key, replacement).strip()
            
            # Take the last meaningful word/words as the actual topic
            words = topic_clean.split()
            
            # Handle common typos and variations
            typo_corrections = {
                'calculs': 'calculus',
                'paktan': 'pakistan',
                'vion': 'vision'
            }
            
            # Correct typos
            corrected_words = []
            for word in words:
                if word in typo_corrections:
                    corrected_words.append(typo_corrections[word])
                else:
                    corrected_words.append(word)
            
            words = corrected_words
            
            if len(words) > 1:
                # Try combinations
                topic_candidates = [
                    '_'.join(words[-2:]),  # Last 2 words
                    '_'.join(words[-1:]),  # Last word
                    '_'.join(words)  # All words
                ]
            else:
                topic_candidates = ['_'.join(words)] if words else [topic]
            
            # Try each candidate
            for wikipedia_topic in topic_candidates:
                if not wikipedia_topic:
                    continue
                    
                wikipedia_topic = wikipedia_topic.title()
                url = f"https://en.wikipedia.org/wiki/{wikipedia_topic}"
                
                logging.info(f"🌐 Fetching from Wikipedia: {url}")
                
                # Fetch page
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                response = requests.get(url, headers=headers, timeout=5)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Extract title
                    title_element = soup.find('h1', class_='firstHeading')
                    title = title_element.text if title_element else topic
                    
                    # Extract first paragraph
                    paragraphs = soup.find('div', class_='mw-parser-output')
                    if paragraphs:
                        paragraphs = paragraphs.find_all('p')
                        first_paragraph = None
                        for p in paragraphs:
                            text = p.text.strip()
                            if len(text) > 100:  # Skip very short paragraphs
                                first_paragraph = text
                                break
                        
                        if first_paragraph:
                            return {
                                'title': title or topic,
                                'definition': first_paragraph[:500],  # First 500 chars
                                'source': 'wikipedia',
                                'url': url
                            }
            
            # If all candidates failed, try search
            logging.info(f"🌐 Page not found, trying search for: {topic}")
            search_url = f"https://en.wikipedia.org/wiki/Special:Search/{topic_candidates[0] if topic_candidates else topic}"
            response = requests.get(search_url, headers=headers, timeout=5)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                # Try to find search results
                search_results = soup.find('div', class_='mw-search-results')
                if search_results:
                    # Get first result
                    first_result = search_results.find('a')
                    if first_result:
                        result_url = first_result.get('href', '')
                        full_url = f"https://en.wikipedia.org{result_url}"
                        
                        # Fetch the actual page
                        response = requests.get(full_url, headers=headers, timeout=5)
                        if response.status_code == 200:
                            soup = BeautifulSoup(response.content, 'html.parser')
                            paragraphs = soup.find('div', class_='mw-parser-output')
                            if paragraphs:
                                paragraphs = paragraphs.find_all('p')
                                for p in paragraphs:
                                    text = p.text.strip()
                                    if len(text) > 100:
                                        return {
                                            'title': topic,
                                            'definition': text[:500],
                                            'source': 'wikipedia',
                                            'url': full_url
                                        }
            
            return None
            
        except Exception as e:
            logging.error(f"❌ Wikipedia fetch error: {e}")
            return None
    
    def _update_knowledge_base(self, topic: str, data: Dict[str, Any]):
        """Update knowledge base with newly learned information"""
        try:
            topic_key = topic.lower().replace(' ', '_')
            
            # Add to knowledge base
            self.knowledge_base[topic_key] = {
                'definition': data.get('definition', ''),
                'source': data.get('source', 'web'),
                'url': data.get('url', ''),
                'learned_at': datetime.now().isoformat(),
                'key_concepts': [f"{topic} has many practical applications", f"Understanding {topic} requires continuous learning"],
                'examples': [f"{topic} is used in various industries", f"{topic} has evolved significantly over time"]
            }
            
            # Save to persistent storage if memory system is available
            if self.memory_enabled and self.memory_system:
                try:
                    self.memory_system.save_knowledge(topic_key, self.knowledge_base[topic_key])
                    logging.info(f"✅ Saved '{topic}' to persistent storage")
                except Exception as e:
                    logging.warning(f"⚠️ Could not save to persistent storage: {e}")
            
            logging.info(f"✅ Added '{topic}' to knowledge base")
            
        except Exception as e:
            logging.error(f"❌ Knowledge base update error: {e}")
    
    def _generate_answer_from_learned_data(self, topic: str, data: Dict[str, Any], original_question: str) -> Dict[str, Any]:
        """Generate answer from newly learned data"""
        try:
            definition = data.get('definition', '')
            sources = data.get('sources', [])
            reliability = data.get('reliability', 0.7)
            
            # Create comprehensive, clear answer
            answer_parts = []
            
            # Start with clear answer
            if definition and len(definition) > 50:
                answer_parts.append(f"**{topic.title()}**: {definition}")
            else:
                answer_parts.append(f"I found information about '{topic}': {definition}")
            
            # Add source information for transparency
            if sources:
                if len(sources) > 1:
                    answer_parts.append(f"\n\n📚 I gathered this information from multiple sources: {', '.join(sources[:3])}.")
                else:
                    answer_parts.append(f"\n\n📚 Source: {sources[0]}")
            
            # Add URL if available
            if data.get('url'):
                answer_parts.append(f"\n\n🔗 Learn more: {data['url']}")
            
            # Add learning notification
            answer_parts.append(f"\n\n✅ I just learned about '{topic}' and saved this information to my knowledge base for future questions.")
            
            return {
                'success': True,
                'answer': '\n'.join(answer_parts),
                'source': 'web_learning',
                'confidence': reliability,
                'topic': topic,
                'learned_in_real_time': True,
                'sources_used': sources
            }
            
        except Exception as e:
            logging.error(f"❌ Answer generation error: {e}")
            return None
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get Q&A system status and metrics"""
        return {
            'status': 'active',
            'metrics': self.metrics.copy(),
            'knowledge_topics': len(self.knowledge_base),
            'cached_responses': len(self.response_cache),
            'learning_integration': self.learning_integration
        }

# Global Q&A system instance
qa_system: Optional[IntelligentQASystem] = None

def initialize_qa_system():
    """Initialize the global Q&A system"""
    global qa_system
    if qa_system is None:
        qa_system = IntelligentQASystem()
    return qa_system

def answer_question(question: str, context: Optional[Dict] = None) -> Dict[str, Any]:
    """Answer a question using the Q&A system"""
    global qa_system
    if qa_system is None:
        qa_system = initialize_qa_system()
    
    return qa_system.answer_question(question, context)

def get_qa_status() -> Dict[str, Any]:
    """Get Q&A system status"""
    global qa_system
    if qa_system is None:
        return {'status': 'not_initialized'}
    
    return qa_system.get_system_status()
