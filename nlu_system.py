"""
================================================================================
ADVANCED NATURAL LANGUAGE UNDERSTANDING SYSTEM
================================================================================
Feature 2: Deep understanding of user intent and context
- Intent classification
- Entity extraction
- Sentiment analysis
- Context understanding
- Question type detection
================================================================================
"""

import re
import logging
from typing import Dict, List, Any, Optional
from collections import Counter

class NLUSystem:
    """Advanced Natural Language Understanding System"""
    
    def __init__(self):
        self.intent_patterns = {
            'definition': [
                r'what is', r'what are', r'define', r'definition', r'explain',
                r'tell me about', r'describe', r'what does'
            ],
            'how_to': [
                r'how to', r'how do', r'how does', r'how can', r'steps to',
                r'way to', r'process of', r'procedure'
            ],
            'comparison': [
                r'compare', r'difference between', r'vs', r'versus', r'better than',
                r'compared to', r'distinguish'
            ],
            'code_generation': [
                r'write code', r'create function', r'program', r'generate code',
                r'implement', r'build', r'develop', r'code snippet'
            ],
            'problem_solving': [
                r'solve', r'fix', r'debug', r'error', r'problem', r'issue',
                r'troubleshoot', r'help me'
            ],
            'mathematical': [
                r'calculate', r'compute', r'solve', r'find', r'evaluate',
                r'what is \d+', r'\d+ \+\d+', r'\d+ \*\d+'
            ],
            'factual': [
                r'when', r'where', r'who', r'which', r'fact about'
            ],
            'reasoning': [
                r'why', r'explain why', r'reason', r'because', r'cause'
            ]
        }
        
        self.entity_types = {
            'programming_language': ['python', 'javascript', 'java', 'c++', 'cpp', 'ruby', 'go', 'rust'],
            'technology': ['flask', 'django', 'react', 'node', 'sql', 'database', 'api'],
            'mathematical': ['prime', 'factorial', 'fibonacci', 'matrix', 'vector'],
            'ai_concept': ['neural network', 'machine learning', 'deep learning', 'ai', 'algorithm']
        }
        
        self.sentiment_words = {
            'positive': ['good', 'great', 'excellent', 'amazing', 'wonderful', 'perfect'],
            'negative': ['bad', 'wrong', 'error', 'failed', 'broken', 'problem'],
            'question': ['what', 'how', 'why', 'when', 'where', 'who', 'which']
        }
        
        logging.info("🧠 Natural Language Understanding System initialized")
    
    def understand(self, text: str) -> Dict[str, Any]:
        """Deeply understand the text"""
        try:
            text_lower = text.lower()
            
            # Classify intent
            intent = self._classify_intent(text_lower)
            
            # Extract entities
            entities = self._extract_entities(text_lower)
            
            # Analyze sentiment
            sentiment = self._analyze_sentiment(text_lower)
            
            # Determine question type
            question_type = self._determine_question_type(text_lower)
            
            # Extract key concepts
            concepts = self._extract_concepts(text_lower)
            
            return {
                'success': True,
                'intent': intent,
                'entities': entities,
                'sentiment': sentiment,
                'question_type': question_type,
                'concepts': concepts,
                'original_text': text
            }
            
        except Exception as e:
            logging.error(f"❌ NLU error: {e}")
            return {'success': False, 'error': str(e)}
    
    def _classify_intent(self, text: str) -> str:
        """Classify user intent"""
        intent_scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                matches = len(re.findall(pattern, text))
                score += matches
            intent_scores[intent] = score
        
        # Return intent with highest score
        if intent_scores:
            return max(intent_scores.items(), key=lambda x: x[1])[0]
        
        return 'general'
    
    def _extract_entities(self, text: str) -> List[Dict[str, str]]:
        """Extract named entities"""
        entities = []
        
        for entity_type, keywords in self.entity_types.items():
            for keyword in keywords:
                if keyword in text:
                    entities.append({
                        'type': entity_type,
                        'value': keyword
                    })
        
        return entities
    
    def _analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment"""
        positive_count = sum(1 for word in self.sentiment_words['positive'] if word in text)
        negative_count = sum(1 for word in self.sentiment_words['negative'] if word in text)
        
        if positive_count > negative_count:
            sentiment = 'positive'
        elif negative_count > positive_count:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        return {
            'sentiment': sentiment,
            'positive_score': positive_count,
            'negative_score': negative_count
        }
    
    def _determine_question_type(self, text: str) -> str:
        """Determine question type"""
        question_patterns = {
            'what': ['what'],
            'how': ['how'],
            'why': ['why'],
            'when': ['when'],
            'where': ['where'],
            'who': ['who'],
            'which': ['which']
        }
        
        for q_type, keywords in question_patterns.items():
            if any(keyword in text for keyword in keywords):
                return q_type
        
        return 'general'
    
    def _extract_concepts(self, text: str) -> List[str]:
        """Extract key concepts"""
        concepts = []
        
        # Extract potential concepts (words longer than 4 chars)
        words = text.split()
        for word in words:
            if len(word) > 4 and word.isalpha():
                concepts.append(word)
        
        return concepts[:5]  # Return top 5 concepts
