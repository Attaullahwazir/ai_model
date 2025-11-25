"""
================================================================================
ADVANCED MULTI-TURN CONVERSATION CONTEXT SYSTEM
================================================================================
Feature: Context awareness like ChatGPT
- Long conversation memory
- Context tracking across turns
- Reference resolution
- Conversation continuity
- Context-aware responses
================================================================================
"""

import logging
import re
from typing import Dict, List, Any, Optional
from collections import deque
from datetime import datetime

class ConversationContextSystem:
    """Advanced multi-turn conversation context system"""
    
    def __init__(self):
        self.conversation_history = deque(maxlen=100)  # Last 100 exchanges
        self.context_variables = {}  # Track variables mentioned
        self.referenced_topics = []  # Track referenced topics
        self.conversation_state = {
            'current_topic': None,
            'current_task': None,
            'pending_questions': [],
            'clarifications_needed': []
        }
        
        logging.info("💬 Conversation Context System initialized")
    
    def add_exchange(self, user_input: str, ai_response: str) -> None:
        """Add exchange to conversation history"""
        exchange = {
            'user': user_input,
            'ai': ai_response,
            'timestamp': self._get_timestamp()
        }
        self.conversation_history.append(exchange)
    
    def get_context(self) -> Dict[str, Any]:
        """Get current conversation context"""
        return {
            'history': list(self.conversation_history)[-10:],  # Last 10 exchanges
            'context_variables': self.context_variables.copy(),
            'referenced_topics': self.referenced_topics[-5:],  # Last 5 topics
            'state': self.conversation_state.copy()
        }
    
    def resolve_reference(self, user_input: str) -> Optional[str]:
        """Resolve references to previous conversation"""
        # Check for references like "it", "that", "this", "the previous"
        reference_patterns = [
            r'\bit\b',
            r'\bthat\b',
            r'\bthis\b',
            r'\bthe previous\b',
            r'\bmentioned\b'
        ]
        
        for pattern in reference_patterns:
            if re.search(pattern, user_input.lower()):
                # Find referenced topic from history
                if self.referenced_topics:
                    return self.referenced_topics[-1]
        
        return None
    
    def update_context(self, user_input: str, ai_response: str) -> None:
        """Update conversation context"""
        # Extract topics
        topics = self._extract_topics(user_input)
        self.referenced_topics.extend(topics)
        
        # Update conversation state
        self._update_state(user_input)
        
        # Add to history
        self.add_exchange(user_input, ai_response)
    
    def get_relevant_context(self, query: str) -> Dict[str, Any]:
        """Get relevant context for a query"""
        relevant_exchanges = []
        
        # Find relevant exchanges from history
        for exchange in self.conversation_history:
            if self._is_relevant(exchange, query):
                relevant_exchanges.append(exchange)
        
        return {
            'relevant_exchanges': relevant_exchanges[-5:],  # Last 5 relevant
            'current_topic': self.conversation_state.get('current_topic'),
            'context_variables': self._get_relevant_variables(query)
        }
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract topics from text"""
        topics = []
        
        # Simple topic extraction
        common_topics = ['ai', 'python', 'code', 'programming', 'learning', 'problem']
        
        for topic in common_topics:
            if topic in text.lower():
                topics.append(topic)
        
        return topics
    
    def _update_state(self, user_input: str) -> None:
        """Update conversation state"""
        # Detect if user is asking about current topic
        if any(word in user_input.lower() for word in ['more', 'tell me', 'explain']):
            # Continue current topic
            pass
        
        # Detect if user is starting new topic
        if any(word in user_input.lower() for word in ['new', 'different', 'another']):
            # Reset current topic
            self.conversation_state['current_topic'] = None
    
    def _is_relevant(self, exchange: Dict[str, Any], query: str) -> bool:
        """Check if exchange is relevant to query"""
        # Simple relevance check
        query_words = set(query.lower().split())
        exchange_text = exchange['user'].lower()
        
        # Check for word overlap
        exchange_words = set(exchange_text.split())
        overlap = len(query_words & exchange_words)
        
        return overlap > 0
    
    def _get_relevant_variables(self, query: str) -> Dict[str, Any]:
        """Get relevant context variables"""
        relevant = {}
        
        query_words = set(query.lower().split())
        
        for var, value in self.context_variables.items():
            if var.lower() in query_words:
                relevant[var] = value
        
        return relevant
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
