"""
================================================================================
LONG-TERM MEMORY & KNOWLEDGE PERSISTENCE SYSTEM
================================================================================
Feature 3: Persist knowledge between sessions
- Save learned knowledge to disk
- Load knowledge on startup
- Update knowledge incrementally
- Version control for knowledge
================================================================================
"""

import os
import json
import pickle
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
import hashlib

class MemoryPersistenceSystem:
    """Long-term memory and knowledge persistence system"""
    
    def __init__(self, storage_dir: str = 'knowledge_storage'):
        self.storage_dir = storage_dir
        self.knowledge_file = os.path.join(storage_dir, 'knowledge_base.json')
        self.conversation_file = os.path.join(storage_dir, 'conversations.json')
        self.version_file = os.path.join(storage_dir, 'versions.json')
        
        # Create storage directory
        os.makedirs(storage_dir, exist_ok=True)
        
        # Initialize storage
        self.knowledge_base = self._load_knowledge()
        self.conversations = self._load_conversations()
        self.versions = self._load_versions()
        
        logging.info("💾 Memory Persistence System initialized")
    
    def save_knowledge(self, topic: str, knowledge: Dict[str, Any]) -> bool:
        """Save knowledge to persistent storage"""
        try:
            self.knowledge_base[topic] = {
                **knowledge,
                'last_updated': datetime.now().isoformat(),
                'version': self._get_next_version()
            }
            
            self._save_to_file(self.knowledge_file, self.knowledge_base)
            
            logging.info(f"✅ Saved knowledge for: {topic}")
            return True
            
        except Exception as e:
            logging.error(f"❌ Save knowledge error: {e}")
            return False
    
    def load_knowledge(self, topic: str) -> Optional[Dict[str, Any]]:
        """Load knowledge from persistent storage"""
        return self.knowledge_base.get(topic)
    
    def save_conversation(self, conversation: Dict[str, Any]) -> bool:
        """Save conversation to persistent storage"""
        try:
            conversation_id = self._generate_conversation_id(conversation)
            self.conversations[conversation_id] = {
                **conversation,
                'timestamp': datetime.now().isoformat()
            }
            
            self._save_to_file(self.conversation_file, self.conversations)
            
            logging.info(f"✅ Saved conversation: {conversation_id}")
            return True
            
        except Exception as e:
            logging.error(f"❌ Save conversation error: {e}")
            return False
    
    def get_conversation_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent conversation history"""
        return list(self.conversations.values())[-limit:]
    
    def update_knowledge(self, topic: str, new_info: Dict[str, Any]) -> bool:
        """Update existing knowledge"""
        try:
            if topic in self.knowledge_base:
                old_info = self.knowledge_base[topic]
                updated_info = {**old_info, **new_info}
                updated_info['last_updated'] = datetime.now().isoformat()
                updated_info['version'] = self._get_next_version()
                
                self.knowledge_base[topic] = updated_info
                self._save_to_file(self.knowledge_file, self.knowledge_base)
                
                logging.info(f"✅ Updated knowledge for: {topic}")
                return True
            
            return False
            
        except Exception as e:
            logging.error(f"❌ Update knowledge error: {e}")
            return False
    
    def _load_knowledge(self) -> Dict[str, Any]:
        """Load knowledge from disk"""
        try:
            if os.path.exists(self.knowledge_file):
                with open(self.knowledge_file, 'r') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logging.error(f"❌ Load knowledge error: {e}")
            return {}
    
    def _load_conversations(self) -> Dict[str, Any]:
        """Load conversations from disk"""
        try:
            if os.path.exists(self.conversation_file):
                with open(self.conversation_file, 'r') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logging.error(f"❌ Load conversations error: {e}")
            return {}
    
    def _load_versions(self) -> Dict[str, Any]:
        """Load version information"""
        try:
            if os.path.exists(self.version_file):
                with open(self.version_file, 'r') as f:
                    return json.load(f)
            return {'version': 1}
        except Exception as e:
            logging.error(f"❌ Load versions error: {e}")
            return {'version': 1}
    
    def _save_to_file(self, filepath: str, data: Dict[str, Any]):
        """Save data to file"""
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def _generate_conversation_id(self, conversation: Dict[str, Any]) -> str:
        """Generate unique conversation ID"""
        content = str(conversation)
        return hashlib.md5(content.encode()).hexdigest()[:16]
    
    def _get_next_version(self) -> int:
        """Get next version number"""
        self.versions['version'] += 1
        self._save_to_file(self.version_file, self.versions)
        return self.versions['version']
