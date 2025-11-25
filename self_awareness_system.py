"""
================================================================================
ADVANCED SELF-AWARENESS & META-COGNITION SYSTEM
================================================================================
This implements self-awareness capabilities:
- Understanding own limitations
- Reflecting on own reasoning
- Meta-cognitive awareness
- Self-correction
- Confidence calibration
================================================================================
"""

import logging
from typing import Dict, List, Any, Optional
from collections import defaultdict
import random

class SelfAwarenessSystem:
    """Advanced self-awareness and meta-cognition system"""
    
    def __init__(self):
        self.self_knowledge = {
            'strengths': [
                'Can search multiple sources simultaneously',
                'Can synthesize information from different domains',
                'Can learn in real-time from web',
                'Can reason through complex problems',
                'Can remember context from conversations'
            ],
            'limitations': [
                'May not have information on very recent events',
                'Cannot access private databases',
                'Limited by available web sources',
                'May not understand ambiguous questions perfectly',
                'Cannot execute code on external systems'
            ],
            'capabilities': [
                'Question answering',
                'Code generation',
                'Problem solving',
                'Real-time learning',
                'Multi-source synthesis',
                'Emotion understanding',
                'Context awareness'
            ],
            'uncertainty_handling': [
                'Express uncertainty when appropriate',
                'Provide confidence scores',
                'Offer alternative explanations',
                'Ask clarifying questions'
            ]
        }
        
        self.reasoning_history = []
        self.confidence_calibration = {}
        self.correction_log = []
        
        logging.info("🧠 Self-Awareness System initialized")
    
    def reflect_on_answer(self, answer: Dict[str, Any], question: str) -> Dict[str, Any]:
        """Reflect on the quality of the answer"""
        try:
            confidence = answer.get('confidence', 0.5)
            source = answer.get('source', 'unknown')
            
            # Assess answer quality
            quality_assessment = {
                'confidence': confidence,
                'completeness': self._assess_completeness(answer),
                'accuracy': self._assess_accuracy(answer),
                'relevance': self._assess_relevance(answer, question)
            }
            
            # Determine if correction is needed
            needs_correction = confidence < 0.5 or quality_assessment['completeness'] < 0.5
            
            return {
                'success': True,
                'quality_assessment': quality_assessment,
                'needs_correction': needs_correction,
                'suggested_improvements': self._suggest_improvements(quality_assessment)
            }
            
        except Exception as e:
            logging.error(f"❌ Self-reflection error: {e}")
            return {'success': False, 'error': str(e)}
    
    def acknowledge_limitations(self, context: str) -> str:
        """Acknowledge limitations appropriately"""
        acknowledgments = [
            "I should mention that my knowledge is based on what I've learned from web sources.",
            "Let me be transparent: I'm synthesizing information from multiple sources.",
            "I want to be clear about my limitations: I may not have the most recent information.",
            "I should note that I'm constantly learning and may not have complete knowledge."
        ]
        
        return random.choice(acknowledgments)
    
    def express_uncertainty(self, confidence: float) -> str:
        """Express uncertainty appropriately"""
        if confidence < 0.3:
            return "I'm not entirely certain about this, but based on my understanding..."
        elif confidence < 0.5:
            return "I'm somewhat confident about this, though there may be nuances..."
        elif confidence < 0.7:
            return "I'm fairly confident about this..."
        else:
            return "I'm confident about this..."
    
    def suggest_clarification(self, question: str) -> List[str]:
        """Suggest clarifying questions"""
        suggestions = [
            "Could you provide more context about what you're trying to achieve?",
            "Let me clarify: are you looking for a specific implementation or general knowledge?",
            "It would help if you could specify what aspect you're most interested in.",
            "Could you tell me more about your use case?"
        ]
        
        return suggestions[:2]  # Return top 2 suggestions
    
    def track_reasoning(self, reasoning_step: Dict[str, Any]):
        """Track reasoning steps for meta-cognition"""
        self.reasoning_history.append(reasoning_step)
        
        # Keep only last 100 reasoning steps
        if len(self.reasoning_history) > 100:
            self.reasoning_history.pop(0)
    
    def _assess_completeness(self, answer: Dict[str, Any]) -> float:
        """Assess how complete the answer is"""
        answer_text = answer.get('answer', '')
        
        # Check if answer has substantial content
        if len(answer_text) < 50:
            return 0.3
        elif len(answer_text) < 100:
            return 0.6
        else:
            return 0.9
    
    def _assess_accuracy(self, answer: Dict[str, Any]) -> float:
        """Assess answer accuracy"""
        confidence = answer.get('confidence', 0.5)
        
        # Use confidence as proxy for accuracy
        return confidence
    
    def _assess_relevance(self, answer: Dict[str, Any], question: str) -> float:
        """Assess how relevant the answer is to the question"""
        answer_text = answer.get('answer', '').lower()
        question_words = set(question.lower().split())
        
        # Check overlap between question and answer
        answer_words = set(answer_text.split())
        overlap = len(question_words & answer_words)
        
        if overlap > len(question_words) * 0.3:
            return 0.9
        elif overlap > len(question_words) * 0.1:
            return 0.6
        else:
            return 0.3
    
    def _suggest_improvements(self, assessment: Dict[str, Any]) -> List[str]:
        """Suggest improvements based on assessment"""
        improvements = []
        
        if assessment['completeness'] < 0.5:
            improvements.append("The answer could be more comprehensive")
        
        if assessment['accuracy'] < 0.5:
            improvements.append("The answer confidence is low - verify sources")
        
        if assessment['relevance'] < 0.5:
            improvements.append("The answer may not fully address the question")
        
        return improvements
