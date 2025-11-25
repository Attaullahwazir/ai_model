"""
================================================================================
ADVANCED EMOTION UNDERSTANDING & EMPATHY SYSTEM
================================================================================
This implements human-like emotion understanding:
- Emotion detection in user queries
- Empathetic responses
- Emotional context awareness
- Adaptive emotional tone
- User emotional state tracking
================================================================================
"""

import re
import logging
from typing import Dict, List, Any, Optional
from collections import defaultdict
import random

class EmotionUnderstandingSystem:
    """Advanced emotion understanding and empathy system"""
    
    def __init__(self):
        self.emotion_patterns = {
            'frustration': [
                r'not working', r'error', r'failed', r'broken', r'wrong',
                r'problem', r'issue', r'can\'t', r'cant', r'don\'t work'
            ],
            'excitement': [
                r'great', r'awesome', r'cool', r'amazing', r'wonderful',
                r'excellent', r'fantastic', r'love', r'brilliant'
            ],
            'confusion': [
                r'confused', r'don\'t understand', r'unclear', r'not sure',
                r'how does', r'what is', r'explain', r'help me'
            ],
            'curiosity': [
                r'interesting', r'wonder', r'curious', r'want to know',
                r'learn', r'teach', r'how', r'why'
            ],
            'urgency': [
                r'urgent', r'asap', r'immediately', r'hurry', r'quick',
                r'fast', r'now', r'right away'
            ],
            'gratitude': [
                r'thank', r'thanks', r'appreciate', r'helpful', r'useful'
            ]
        }
        
        self.emotional_responses = {
            'frustration': [
                "I understand your frustration. Let me help you solve this problem step by step.",
                "I can see you're having trouble. Let's work through this together.",
                "Don't worry, I'm here to help. Let's figure this out."
            ],
            'excitement': [
                "That's great! I'm excited to help you with this.",
                "Wonderful! Let's explore this together.",
                "I love your enthusiasm! Let's dive in."
            ],
            'confusion': [
                "I understand this can be confusing. Let me explain it clearly.",
                "Let me break this down into simple steps for you.",
                "Don't worry, I'll make sure you understand this completely."
            ],
            'curiosity': [
                "That's a great question! I'm curious to explore this with you.",
                "Excellent curiosity! Let's learn about this together.",
                "I love your enthusiasm for learning! Let me explain."
            ],
            'urgency': [
                "I understand this is urgent. Let me help you quickly.",
                "Right away! Let me solve this for you.",
                "I'll prioritize this. Let me help you immediately."
            ],
            'gratitude': [
                "You're very welcome! I'm glad I could help.",
                "Happy to help! Let me know if you need anything else.",
                "No problem at all! I'm here whenever you need me."
            ]
        }
        
        self.user_emotional_state = defaultdict(int)
        logging.info("💭 Emotion Understanding System initialized")
    
    def detect_emotion(self, text: str) -> Dict[str, Any]:
        """Detect emotion in user text"""
        try:
            text_lower = text.lower()
            emotion_scores = {}
            
            for emotion, patterns in self.emotion_patterns.items():
                score = 0
                for pattern in patterns:
                    matches = len(re.findall(pattern, text_lower))
                    score += matches
                emotion_scores[emotion] = score
            
            # Determine primary emotion
            primary_emotion = max(emotion_scores.items(), key=lambda x: x[1])[0]
            
            # Update user emotional state
            self.user_emotional_state[primary_emotion] += 1
            
            return {
                'success': True,
                'primary_emotion': primary_emotion,
                'emotion_scores': emotion_scores,
                'confidence': emotion_scores[primary_emotion] / max(sum(emotion_scores.values()), 1)
            }
            
        except Exception as e:
            logging.error(f"❌ Emotion detection error: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_empathetic_response(self, emotion: str) -> str:
        """Get empathetic response based on detected emotion"""
        responses = self.emotional_responses.get(emotion, [
            "I understand. Let me help you with that."
        ])
        return random.choice(responses)
    
    def should_adjust_tone(self, emotion: str) -> bool:
        """Determine if response tone should be adjusted"""
        urgent_emotions = ['frustration', 'urgency', 'confusion']
        return emotion in urgent_emotions
    
    def get_user_emotional_profile(self) -> Dict[str, Any]:
        """Get user's emotional profile"""
        total_interactions = sum(self.user_emotional_state.values())
        
        if total_interactions == 0:
            return {'message': 'No emotional data yet'}
        
        emotional_profile = {}
        for emotion, count in self.user_emotional_state.items():
            emotional_profile[emotion] = count / total_interactions
        
        return {
            'total_interactions': total_interactions,
            'emotional_distribution': emotional_profile,
            'dominant_emotion': max(self.user_emotional_state.items(), key=lambda x: x[1])[0]
        }
