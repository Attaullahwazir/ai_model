"""
================================================================================
ADVANCED REAL-TIME LEARNING & CONTEXT PERSISTENCE SYSTEM
================================================================================
This module implements continuous learning and context management:
- Real-time learning from user interactions
- Advanced context persistence with long-term memory
- Multi-modal fusion with attention mechanisms
- Recursive reasoning with depth control
- Adaptive learning algorithms
- Knowledge graph construction and maintenance
================================================================================
"""

import os
import json
import time
import logging
import threading
import asyncio
from typing import Dict, List, Any, Optional, Tuple, Union, Callable
from dataclasses import dataclass, field
from collections import defaultdict, deque, OrderedDict
from datetime import datetime, timedelta
import numpy as np
import sqlite3
import pickle
import hashlib
import networkx as nx
from concurrent.futures import ThreadPoolExecutor
import queue
import weakref

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.cluster import KMeans
    from sklearn.decomposition import PCA
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

@dataclass
class LearningConfig:
    """Configuration for learning system"""
    # Learning Parameters
    learning_rate: float = 0.001
    batch_size: int = 32
    max_context_length: int = 1000
    memory_decay_factor: float = 0.95
    
    # Context Management
    context_persistence_file: str = "learning/context.db"
    knowledge_graph_file: str = "learning/knowledge_graph.pkl"
    max_context_history: int = 10000
    context_compression_threshold: int = 1000
    
    # Real-time Learning
    learning_enabled: bool = True
    adaptation_rate: float = 0.1
    feedback_weight: float = 0.3
    exploration_rate: float = 0.1
    
    # Multi-modal Processing
    attention_heads: int = 8
    embedding_dim: int = 512
    fusion_method: str = "attention"  # attention, concatenation, weighted
    
    # Recursive Reasoning
    max_reasoning_depth: int = 5
    reasoning_timeout: float = 30.0
    backtracking_enabled: bool = True

class AdvancedContextManager:
    """Advanced context management with persistence"""
    
    def __init__(self, config: LearningConfig):
        self.config = config
        self.context_db = config.context_persistence_file
        self.context_cache = OrderedDict()
        self.context_graph = nx.DiGraph()
        self.context_embeddings = {}
        
        # Initialize database
        self._initialize_context_database()
        
        # Load existing context
        self._load_context_from_database()
        
        logging.info("🧠 Advanced Context Manager initialized")
    
    def _initialize_context_database(self):
        """Initialize context persistence database"""
        try:
            os.makedirs(os.path.dirname(self.context_db), exist_ok=True)
            
            conn = sqlite3.connect(self.context_db)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS contexts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    context_id TEXT UNIQUE NOT NULL,
                    content TEXT NOT NULL,
                    context_type TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    importance_score REAL DEFAULT 0.5,
                    access_count INTEGER DEFAULT 0,
                    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS context_relationships (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_context_id TEXT NOT NULL,
                    target_context_id TEXT NOT NULL,
                    relationship_type TEXT NOT NULL,
                    strength REAL DEFAULT 1.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (source_context_id) REFERENCES contexts (context_id),
                    FOREIGN KEY (target_context_id) REFERENCES contexts (context_id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS learning_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    context_id TEXT,
                    data TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    learning_outcome TEXT,
                    FOREIGN KEY (context_id) REFERENCES contexts (context_id)
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logging.error(f"❌ Context database initialization error: {e}")
    
    def _load_context_from_database(self):
        """Load context from database"""
        try:
            conn = sqlite3.connect(self.context_db)
            cursor = conn.cursor()
            
            # Load contexts
            cursor.execute('SELECT * FROM contexts ORDER BY last_accessed DESC LIMIT ?', 
                          (self.config.max_context_history,))
            
            for row in cursor.fetchall():
                context_id, content, context_type, timestamp, importance, access_count, last_accessed, metadata = row[1:]
                
                self.context_cache[context_id] = {
                    'content': content,
                    'type': context_type,
                    'timestamp': timestamp,
                    'importance': importance,
                    'access_count': access_count,
                    'last_accessed': last_accessed,
                    'metadata': json.loads(metadata) if metadata else {}
                }
            
            # Load relationships
            cursor.execute('SELECT * FROM context_relationships')
            
            for row in cursor.fetchall():
                source_id, target_id, rel_type, strength, created_at = row[1:]
                
                if source_id in self.context_cache and target_id in self.context_cache:
                    self.context_graph.add_edge(
                        source_id, target_id, 
                        relationship_type=rel_type,
                        strength=strength,
                        created_at=created_at
                    )
            
            conn.close()
            
            logging.info(f"✅ Loaded {len(self.context_cache)} contexts and {self.context_graph.number_of_edges()} relationships")
            
        except Exception as e:
            logging.error(f"❌ Context loading error: {e}")
    
    def add_context(self, content: str, context_type: str = "general", 
                   importance: float = 0.5, metadata: Optional[Dict] = None) -> str:
        """Add new context"""
        try:
            context_id = self._generate_context_id(content, context_type)
            
            context_data = {
                'content': content,
                'type': context_type,
                'timestamp': datetime.now().isoformat(),
                'importance': importance,
                'access_count': 0,
                'last_accessed': datetime.now().isoformat(),
                'metadata': metadata or {}
            }
            
            # Add to cache
            self.context_cache[context_id] = context_data
            
            # Add to database
            self._save_context_to_database(context_id, context_data)
            
            # Update embeddings
            self._update_context_embeddings(context_id, content)
            
            # Compress if needed
            if len(self.context_cache) > self.config.context_compression_threshold:
                self._compress_context_cache()
            
            return context_id
            
        except Exception as e:
            logging.error(f"❌ Context addition error: {e}")
            return ""
    
    def get_relevant_context(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get relevant context for query"""
        try:
            # Calculate relevance scores
            relevance_scores = {}
            
            for context_id, context_data in self.context_cache.items():
                score = self._calculate_relevance_score(query, context_data['content'])
                
                # Boost score based on importance and recency
                importance_boost = context_data['importance'] * 0.3
                recency_boost = self._calculate_recency_boost(context_data['last_accessed']) * 0.2
                
                relevance_scores[context_id] = score + importance_boost + recency_boost
            
            # Sort by relevance
            sorted_contexts = sorted(relevance_scores.items(), key=lambda x: x[1], reverse=True)
            
            # Return top contexts
            relevant_contexts = []
            for context_id, score in sorted_contexts[:limit]:
                context_data = self.context_cache[context_id].copy()
                context_data['relevance_score'] = score
                context_data['context_id'] = context_id
                
                # Update access count
                context_data['access_count'] += 1
                context_data['last_accessed'] = datetime.now().isoformat()
                
                relevant_contexts.append(context_data)
            
            # Update database with access information
            self._update_context_access(context_id)
            
            return relevant_contexts
            
        except Exception as e:
            logging.error(f"❌ Context retrieval error: {e}")
            return []
    
    def _generate_context_id(self, content: str, context_type: str) -> str:
        """Generate unique context ID"""
        content_hash = hashlib.md5(content.encode()).hexdigest()[:16]
        timestamp = str(int(time.time()))[-8:]
        return f"{context_type}_{content_hash}_{timestamp}"
    
    def _calculate_relevance_score(self, query: str, content: str) -> float:
        """Calculate relevance score between query and content"""
        try:
            # Simple keyword matching
            query_words = set(query.lower().split())
            content_words = set(content.lower().split())
            
            if not query_words:
                return 0.0
            
            # Calculate Jaccard similarity
            intersection = len(query_words & content_words)
            union = len(query_words | content_words)
            
            jaccard_score = intersection / union if union > 0 else 0.0
            
            # Calculate word overlap
            overlap_score = intersection / len(query_words)
            
            # Combine scores
            relevance_score = (jaccard_score * 0.6) + (overlap_score * 0.4)
            
            return relevance_score
            
        except Exception as e:
            logging.error(f"❌ Relevance calculation error: {e}")
            return 0.0
    
    def _calculate_recency_boost(self, last_accessed: str) -> float:
        """Calculate recency boost for context"""
        try:
            last_accessed_time = datetime.fromisoformat(last_accessed)
            time_diff = datetime.now() - last_accessed_time
            
            # Boost decreases with time (exponential decay)
            hours_diff = time_diff.total_seconds() / 3600
            recency_boost = np.exp(-hours_diff / 24)  # Decay over 24 hours
            
            return recency_boost
            
        except Exception as e:
            logging.error(f"❌ Recency calculation error: {e}")
            return 0.0
    
    def _update_context_embeddings(self, context_id: str, content: str):
        """Update context embeddings"""
        try:
            if SKLEARN_AVAILABLE:
                # Simple TF-IDF embedding
                if not hasattr(self, 'vectorizer'):
                    self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
                    self.vectorizer.fit([content])
                else:
                    # Update vectorizer with new content
                    self.vectorizer.fit([content])
                
                embedding = self.vectorizer.transform([content]).toarray()[0]
                self.context_embeddings[context_id] = embedding
                
        except Exception as e:
            logging.error(f"❌ Embedding update error: {e}")
    
    def _compress_context_cache(self):
        """Compress context cache by removing least important contexts"""
        try:
            # Calculate compression score for each context
            compression_scores = {}
            
            for context_id, context_data in self.context_cache.items():
                # Score based on importance, access count, and recency
                importance_score = context_data['importance']
                access_score = min(context_data['access_count'] / 10, 1.0)
                recency_score = self._calculate_recency_boost(context_data['last_accessed'])
                
                compression_score = (importance_score * 0.5) + (access_score * 0.3) + (recency_score * 0.2)
                compression_scores[context_id] = compression_score
            
            # Remove contexts with lowest scores
            sorted_contexts = sorted(compression_scores.items(), key=lambda x: x[1])
            contexts_to_remove = sorted_contexts[:len(sorted_contexts) // 2]  # Remove bottom 50%
            
            for context_id, _ in contexts_to_remove:
                if context_id in self.context_cache:
                    del self.context_cache[context_id]
                if context_id in self.context_embeddings:
                    del self.context_embeddings[context_id]
            
            logging.info(f"🧹 Compressed context cache: removed {len(contexts_to_remove)} contexts")
            
        except Exception as e:
            logging.error(f"❌ Context compression error: {e}")
    
    def _save_context_to_database(self, context_id: str, context_data: Dict[str, Any]):
        """Save context to database"""
        try:
            conn = sqlite3.connect(self.context_db)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO contexts 
                (context_id, content, context_type, timestamp, importance_score, 
                 access_count, last_accessed, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                context_id,
                context_data['content'],
                context_data['type'],
                context_data['timestamp'],
                context_data['importance'],
                context_data['access_count'],
                context_data['last_accessed'],
                json.dumps(context_data['metadata'])
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logging.error(f"❌ Context database save error: {e}")
    
    def _update_context_access(self, context_id: str):
        """Update context access information"""
        try:
            conn = sqlite3.connect(self.context_db)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE contexts 
                SET access_count = access_count + 1, last_accessed = CURRENT_TIMESTAMP
                WHERE context_id = ?
            ''', (context_id,))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logging.error(f"❌ Context access update error: {e}")

class MultiModalFusion:
    """Advanced multi-modal fusion with attention mechanisms"""
    
    def __init__(self, config: LearningConfig):
        self.config = config
        self.attention_weights = {}
        self.fusion_history = deque(maxlen=1000)
        
        if TORCH_AVAILABLE:
            self.attention_layer = nn.MultiheadAttention(
                embed_dim=config.embedding_dim,
                num_heads=config.attention_heads,
                batch_first=True
            )
        
        logging.info("🔗 Multi-Modal Fusion initialized")
    
    def fuse_modalities(self, modalities: Dict[str, Any]) -> Dict[str, Any]:
        """Fuse multiple modalities using attention mechanism"""
        try:
            fusion_result = {
                'modalities': list(modalities.keys()),
                'fusion_method': self.config.fusion_method,
                'attention_weights': {},
                'fused_representation': None,
                'confidence_scores': {}
            }
            
            if self.config.fusion_method == "attention":
                fusion_result = self._attention_fusion(modalities)
            elif self.config.fusion_method == "concatenation":
                fusion_result = self._concatenation_fusion(modalities)
            elif self.config.fusion_method == "weighted":
                fusion_result = self._weighted_fusion(modalities)
            
            # Record fusion
            self.fusion_history.append({
                'timestamp': datetime.now().isoformat(),
                'modalities': list(modalities.keys()),
                'method': self.config.fusion_method,
                'result': fusion_result
            })
            
            return fusion_result
            
        except Exception as e:
            logging.error(f"❌ Multi-modal fusion error: {e}")
            return {'error': str(e)}
    
    def _attention_fusion(self, modalities: Dict[str, Any]) -> Dict[str, Any]:
        """Attention-based fusion"""
        try:
            if not TORCH_AVAILABLE:
                return self._simple_fusion(modalities)
            
            # Prepare embeddings for each modality
            embeddings = {}
            for modality, data in modalities.items():
                embedding = self._extract_modality_embedding(modality, data)
                embeddings[modality] = embedding
            
            # Convert to tensors
            modality_keys = list(embeddings.keys())
            embedding_tensors = torch.stack([embeddings[key] for key in modality_keys])
            
            # Apply attention
            attended_output, attention_weights = self.attention_layer(
                embedding_tensors, embedding_tensors, embedding_tensors
            )
            
            # Calculate attention weights
            attention_weights_np = attention_weights.detach().numpy()
            attention_dict = {
                modality_keys[i]: float(attention_weights_np[0, i])
                for i in range(len(modality_keys))
            }
            
            # Fused representation
            fused_representation = attended_output.mean(dim=0).detach().numpy()
            
            return {
                'modalities': modality_keys,
                'fusion_method': 'attention',
                'attention_weights': attention_dict,
                'fused_representation': fused_representation,
                'confidence_scores': attention_dict
            }
            
        except Exception as e:
            logging.error(f"❌ Attention fusion error: {e}")
            return self._simple_fusion(modalities)
    
    def _concatenation_fusion(self, modalities: Dict[str, Any]) -> Dict[str, Any]:
        """Concatenation-based fusion"""
        try:
            embeddings = []
            modality_keys = []
            
            for modality, data in modalities.items():
                embedding = self._extract_modality_embedding(modality, data)
                embeddings.append(embedding)
                modality_keys.append(modality)
            
            # Concatenate embeddings
            fused_representation = np.concatenate(embeddings)
            
            # Equal weights for all modalities
            equal_weights = {key: 1.0 / len(modality_keys) for key in modality_keys}
            
            return {
                'modalities': modality_keys,
                'fusion_method': 'concatenation',
                'attention_weights': equal_weights,
                'fused_representation': fused_representation,
                'confidence_scores': equal_weights
            }
            
        except Exception as e:
            logging.error(f"❌ Concatenation fusion error: {e}")
            return self._simple_fusion(modalities)
    
    def _weighted_fusion(self, modalities: Dict[str, Any]) -> Dict[str, Any]:
        """Weighted fusion based on modality importance"""
        try:
            embeddings = {}
            modality_keys = []
            
            for modality, data in modalities.items():
                embedding = self._extract_modality_embedding(modality, data)
                embeddings[modality] = embedding
                modality_keys.append(modality)
            
            # Calculate weights based on data quality/importance
            weights = {}
            for modality in modality_keys:
                # Simple heuristic: longer content = higher weight
                data = modalities[modality]
                if isinstance(data, str):
                    weight = min(len(data) / 1000, 1.0)  # Normalize to 0-1
                else:
                    weight = 0.5  # Default weight
                weights[modality] = weight
            
            # Normalize weights
            total_weight = sum(weights.values())
            normalized_weights = {k: v / total_weight for k, v in weights.items()}
            
            # Weighted combination
            fused_representation = np.zeros_like(embeddings[modality_keys[0]])
            for modality, weight in normalized_weights.items():
                fused_representation += weight * embeddings[modality]
            
            return {
                'modalities': modality_keys,
                'fusion_method': 'weighted',
                'attention_weights': normalized_weights,
                'fused_representation': fused_representation,
                'confidence_scores': normalized_weights
            }
            
        except Exception as e:
            logging.error(f"❌ Weighted fusion error: {e}")
            return self._simple_fusion(modalities)
    
    def _simple_fusion(self, modalities: Dict[str, Any]) -> Dict[str, Any]:
        """Simple fusion fallback"""
        try:
            modality_keys = list(modalities.keys())
            equal_weights = {key: 1.0 / len(modality_keys) for key in modality_keys}
            
            # Simple concatenation
            fused_data = {}
            for modality, data in modalities.items():
                fused_data[modality] = str(data)[:100]  # Truncate for simplicity
            
            return {
                'modalities': modality_keys,
                'fusion_method': 'simple',
                'attention_weights': equal_weights,
                'fused_representation': fused_data,
                'confidence_scores': equal_weights
            }
            
        except Exception as e:
            logging.error(f"❌ Simple fusion error: {e}")
            return {'error': str(e)}
    
    def _extract_modality_embedding(self, modality: str, data: Any) -> np.ndarray:
        """Extract embedding for a specific modality"""
        try:
            if modality == "text":
                # Simple text embedding
                if isinstance(data, str):
                    # Use character-level features
                    embedding = np.zeros(128)
                    for i, char in enumerate(data[:128]):
                        embedding[i] = ord(char) % 256
                    return embedding
                else:
                    return np.zeros(128)
            
            elif modality == "image":
                # Simple image embedding
                if isinstance(data, str):
                    # Assume it's a path or description
                    embedding = np.zeros(128)
                    embedding[0] = len(data)
                    return embedding
                else:
                    return np.zeros(128)
            
            elif modality == "audio":
                # Simple audio embedding
                embedding = np.zeros(128)
                embedding[0] = 1.0  # Placeholder
                return embedding
            
            else:
                # Default embedding
                return np.zeros(128)
                
        except Exception as e:
            logging.error(f"❌ Embedding extraction error: {e}")
            return np.zeros(128)

class RecursiveReasoningEngine:
    """Advanced recursive reasoning with depth control"""
    
    def __init__(self, config: LearningConfig):
        self.config = config
        self.reasoning_cache = {}
        self.reasoning_history = deque(maxlen=1000)
        self.reasoning_patterns = {
            'causal': self._causal_reasoning,
            'logical': self._logical_reasoning,
            'analogical': self._analogical_reasoning,
            'abductive': self._abductive_reasoning
        }
        
        logging.info("🔄 Recursive Reasoning Engine initialized")
    
    def reason_recursively(self, problem: str, context: Dict[str, Any], 
                          reasoning_type: str = "logical", 
                          max_depth: Optional[int] = None) -> Dict[str, Any]:
        """Perform recursive reasoning"""
        try:
            if max_depth is None:
                max_depth = self.config.max_reasoning_depth
            
            reasoning_result = {
                'problem': problem,
                'reasoning_type': reasoning_type,
                'max_depth': max_depth,
                'reasoning_chain': [],
                'conclusions': [],
                'confidence': 0.0,
                'execution_time': 0.0
            }
            
            start_time = time.time()
            
            # Check cache first
            cache_key = self._generate_cache_key(problem, reasoning_type, max_depth)
            if cache_key in self.reasoning_cache:
                cached_result = self.reasoning_cache[cache_key]
                cached_result['from_cache'] = True
                return cached_result
            
            # Perform recursive reasoning
            reasoning_chain = self._recursive_reasoning_step(
                problem, context, reasoning_type, max_depth, 0
            )
            
            reasoning_result['reasoning_chain'] = reasoning_chain
            reasoning_result['conclusions'] = self._extract_conclusions(reasoning_chain)
            reasoning_result['confidence'] = self._calculate_confidence(reasoning_chain)
            reasoning_result['execution_time'] = time.time() - start_time
            
            # Cache result
            self.reasoning_cache[cache_key] = reasoning_result.copy()
            
            # Record reasoning
            self.reasoning_history.append({
                'timestamp': datetime.now().isoformat(),
                'problem': problem,
                'reasoning_type': reasoning_type,
                'depth': max_depth,
                'confidence': reasoning_result['confidence'],
                'execution_time': reasoning_result['execution_time']
            })
            
            return reasoning_result
            
        except Exception as e:
            logging.error(f"❌ Recursive reasoning error: {e}")
            return {
                'error': str(e),
                'problem': problem,
                'reasoning_type': reasoning_type
            }
    
    def _recursive_reasoning_step(self, problem: str, context: Dict[str, Any],
                                 reasoning_type: str, max_depth: int, current_depth: int) -> List[Dict[str, Any]]:
        """Single step of recursive reasoning"""
        try:
            if current_depth >= max_depth:
                return [{'step': current_depth, 'action': 'max_depth_reached', 'result': 'Maximum depth reached'}]
            
            # Get reasoning function
            reasoning_func = self.reasoning_patterns.get(reasoning_type, self._logical_reasoning)
            
            # Perform reasoning step
            step_result = reasoning_func(problem, context, current_depth)
            
            reasoning_chain = [step_result]
            
            # Check if we need to continue reasoning
            if self._should_continue_reasoning(step_result, current_depth, max_depth):
                # Extract sub-problems
                sub_problems = self._extract_sub_problems(step_result)
                
                # Recursively reason about sub-problems
                for sub_problem in sub_problems:
                    sub_context = self._create_sub_context(context, step_result)
                    sub_chain = self._recursive_reasoning_step(
                        sub_problem, sub_context, reasoning_type, max_depth, current_depth + 1
                    )
                    reasoning_chain.extend(sub_chain)
            
            return reasoning_chain
            
        except Exception as e:
            logging.error(f"❌ Reasoning step error: {e}")
            return [{'step': current_depth, 'action': 'error', 'result': str(e)}]
    
    def _logical_reasoning(self, problem: str, context: Dict[str, Any], depth: int) -> Dict[str, Any]:
        """Logical reasoning step"""
        try:
            # Extract logical components
            premises = self._extract_premises(problem)
            conclusion = self._draw_logical_conclusion(premises, context)
            
            return {
                'step': depth,
                'action': 'logical_reasoning',
                'premises': premises,
                'conclusion': conclusion,
                'confidence': 0.8,
                'reasoning_type': 'logical'
            }
            
        except Exception as e:
            logging.error(f"❌ Logical reasoning error: {e}")
            return {'step': depth, 'action': 'error', 'result': str(e)}
    
    def _causal_reasoning(self, problem: str, context: Dict[str, Any], depth: int) -> Dict[str, Any]:
        """Causal reasoning step"""
        try:
            # Identify cause-effect relationships
            causes = self._identify_causes(problem)
            effects = self._identify_effects(problem)
            causal_chain = self._build_causal_chain(causes, effects)
            
            return {
                'step': depth,
                'action': 'causal_reasoning',
                'causes': causes,
                'effects': effects,
                'causal_chain': causal_chain,
                'confidence': 0.7,
                'reasoning_type': 'causal'
            }
            
        except Exception as e:
            logging.error(f"❌ Causal reasoning error: {e}")
            return {'step': depth, 'action': 'error', 'result': str(e)}
    
    def _analogical_reasoning(self, problem: str, context: Dict[str, Any], depth: int) -> Dict[str, Any]:
        """Analogical reasoning step"""
        try:
            # Find analogies
            analogies = self._find_analogies(problem, context)
            mapped_solution = self._map_analogical_solution(analogies, problem)
            
            return {
                'step': depth,
                'action': 'analogical_reasoning',
                'analogies': analogies,
                'mapped_solution': mapped_solution,
                'confidence': 0.6,
                'reasoning_type': 'analogical'
            }
            
        except Exception as e:
            logging.error(f"❌ Analogical reasoning error: {e}")
            return {'step': depth, 'action': 'error', 'result': str(e)}
    
    def _abductive_reasoning(self, problem: str, context: Dict[str, Any], depth: int) -> Dict[str, Any]:
        """Abductive reasoning step"""
        try:
            # Generate hypotheses
            hypotheses = self._generate_hypotheses(problem, context)
            best_hypothesis = self._select_best_hypothesis(hypotheses)
            
            return {
                'step': depth,
                'action': 'abductive_reasoning',
                'hypotheses': hypotheses,
                'best_hypothesis': best_hypothesis,
                'confidence': 0.7,
                'reasoning_type': 'abductive'
            }
            
        except Exception as e:
            logging.error(f"❌ Abductive reasoning error: {e}")
            return {'step': depth, 'action': 'error', 'result': str(e)}
    
    def _should_continue_reasoning(self, step_result: Dict[str, Any], current_depth: int, max_depth: int) -> bool:
        """Determine if reasoning should continue"""
        if current_depth >= max_depth - 1:
            return False
        
        # Continue if confidence is low
        confidence = step_result.get('confidence', 0.5)
        if confidence < 0.6:
            return True
        
        # Continue if conclusion is incomplete
        conclusion = step_result.get('conclusion', '')
        if len(conclusion) < 50:
            return True
        
        return False
    
    def _extract_sub_problems(self, step_result: Dict[str, Any]) -> List[str]:
        """Extract sub-problems from reasoning step"""
        sub_problems = []
        
        # Extract from premises
        premises = step_result.get('premises', [])
        for premise in premises:
            if isinstance(premise, str) and len(premise) > 20:
                sub_problems.append(f"Analyze: {premise}")
        
        # Extract from hypotheses
        hypotheses = step_result.get('hypotheses', [])
        for hypothesis in hypotheses:
            if isinstance(hypothesis, str) and len(hypothesis) > 20:
                sub_problems.append(f"Verify: {hypothesis}")
        
        return sub_problems[:3]  # Limit to 3 sub-problems
    
    def _create_sub_context(self, parent_context: Dict[str, Any], step_result: Dict[str, Any]) -> Dict[str, Any]:
        """Create context for sub-problem"""
        sub_context = parent_context.copy()
        sub_context['parent_step'] = step_result
        sub_context['reasoning_depth'] = parent_context.get('reasoning_depth', 0) + 1
        return sub_context
    
    def _extract_premises(self, problem: str) -> List[str]:
        """Extract premises from problem"""
        # Simple premise extraction
        sentences = problem.split('.')
        premises = [s.strip() for s in sentences if len(s.strip()) > 10]
        return premises[:5]  # Limit to 5 premises
    
    def _draw_logical_conclusion(self, premises: List[str], context: Dict[str, Any]) -> str:
        """Draw logical conclusion from premises"""
        if not premises:
            return "No premises available for logical conclusion"
        
        # Simple logical conclusion
        conclusion = f"Based on the premises: {', '.join(premises[:2])}, "
        conclusion += "we can conclude that the problem requires further analysis."
        
        return conclusion
    
    def _identify_causes(self, problem: str) -> List[str]:
        """Identify causes in problem"""
        cause_keywords = ['because', 'due to', 'caused by', 'result of', 'since']
        causes = []
        
        for keyword in cause_keywords:
            if keyword in problem.lower():
                # Extract cause
                parts = problem.lower().split(keyword)
                if len(parts) > 1:
                    causes.append(parts[1].strip())
        
        return causes[:3]  # Limit to 3 causes
    
    def _identify_effects(self, problem: str) -> List[str]:
        """Identify effects in problem"""
        effect_keywords = ['leads to', 'results in', 'causes', 'produces', 'creates']
        effects = []
        
        for keyword in effect_keywords:
            if keyword in problem.lower():
                # Extract effect
                parts = problem.lower().split(keyword)
                if len(parts) > 1:
                    effects.append(parts[1].strip())
        
        return effects[:3]  # Limit to 3 effects
    
    def _build_causal_chain(self, causes: List[str], effects: List[str]) -> List[str]:
        """Build causal chain"""
        chain = []
        
        for cause in causes:
            chain.append(f"Cause: {cause}")
        
        for effect in effects:
            chain.append(f"Effect: {effect}")
        
        return chain
    
    def _find_analogies(self, problem: str, context: Dict[str, Any]) -> List[str]:
        """Find analogies for problem"""
        # Simple analogy finding
        analogies = [
            f"Similar to: {problem[:50]}...",
            f"Like: {problem[:50]}...",
            f"Analogous to: {problem[:50]}..."
        ]
        
        return analogies
    
    def _map_analogical_solution(self, analogies: List[str], problem: str) -> str:
        """Map analogical solution"""
        if not analogies:
            return "No analogies found"
        
        return f"Using analogy: {analogies[0]}, we can approach this problem similarly."
    
    def _generate_hypotheses(self, problem: str, context: Dict[str, Any]) -> List[str]:
        """Generate hypotheses for problem"""
        hypotheses = [
            f"Hypothesis 1: {problem[:50]}...",
            f"Hypothesis 2: {problem[:50]}...",
            f"Hypothesis 3: {problem[:50]}..."
        ]
        
        return hypotheses
    
    def _select_best_hypothesis(self, hypotheses: List[str]) -> str:
        """Select best hypothesis"""
        if not hypotheses:
            return "No hypotheses generated"
        
        return hypotheses[0]  # Simple selection
    
    def _extract_conclusions(self, reasoning_chain: List[Dict[str, Any]]) -> List[str]:
        """Extract conclusions from reasoning chain"""
        conclusions = []
        
        for step in reasoning_chain:
            if 'conclusion' in step:
                conclusions.append(step['conclusion'])
            elif 'best_hypothesis' in step:
                conclusions.append(step['best_hypothesis'])
            elif 'mapped_solution' in step:
                conclusions.append(step['mapped_solution'])
        
        return conclusions
    
    def _calculate_confidence(self, reasoning_chain: List[Dict[str, Any]]) -> float:
        """Calculate overall confidence"""
        if not reasoning_chain:
            return 0.0
        
        confidences = [step.get('confidence', 0.5) for step in reasoning_chain]
        return sum(confidences) / len(confidences)
    
    def _generate_cache_key(self, problem: str, reasoning_type: str, max_depth: int) -> str:
        """Generate cache key for reasoning"""
        content = f"{problem}_{reasoning_type}_{max_depth}"
        return hashlib.md5(content.encode()).hexdigest()

class RealTimeLearningSystem:
    """Real-time learning from user interactions"""
    
    def __init__(self, config: LearningConfig):
        self.config = config
        self.learning_queue = queue.Queue()
        self.feedback_history = deque(maxlen=10000)
        self.adaptation_weights = defaultdict(float)
        self.learning_threads = []
        
        # Start learning threads
        self._start_learning_threads()
        
        logging.info("📚 Real-Time Learning System initialized")
    
    def _start_learning_threads(self):
        """Start learning threads"""
        if not self.config.learning_enabled:
            return
        
        # Start learning processor
        learning_thread = threading.Thread(target=self._process_learning_queue, daemon=True)
        learning_thread.start()
        self.learning_threads.append(learning_thread)
        
        # Start adaptation thread
        adaptation_thread = threading.Thread(target=self._adapt_learning, daemon=True)
        adaptation_thread.start()
        self.learning_threads.append(adaptation_thread)
    
    def add_learning_event(self, event_type: str, data: Dict[str, Any], 
                          feedback: Optional[float] = None) -> None:
        """Add learning event to queue"""
        try:
            learning_event = {
                'timestamp': datetime.now().isoformat(),
                'event_type': event_type,
                'data': data,
                'feedback': feedback,
                'processed': False
            }
            
            self.learning_queue.put(learning_event)
            
        except Exception as e:
            logging.error(f"❌ Learning event addition error: {e}")
    
    def _process_learning_queue(self):
        """Process learning events from queue"""
        while True:
            try:
                if not self.learning_queue.empty():
                    event = self.learning_queue.get(timeout=1)
                    self._process_learning_event(event)
                    self.learning_queue.task_done()
                else:
                    time.sleep(0.1)
                    
            except queue.Empty:
                continue
            except Exception as e:
                logging.error(f"❌ Learning queue processing error: {e}")
                time.sleep(1)
    
    def _process_learning_event(self, event: Dict[str, Any]):
        """Process individual learning event"""
        try:
            event_type = event['event_type']
            data = event['data']
            feedback = event.get('feedback')
            
            if event_type == 'user_interaction':
                self._learn_from_interaction(data, feedback)
            elif event_type == 'question_answer':
                self._learn_from_qa(data, feedback)
            elif event_type == 'problem_solving':
                self._learn_from_problem_solving(data, feedback)
            elif event_type == 'feedback':
                self._learn_from_feedback(data, feedback)
            
            # Record feedback
            if feedback is not None:
                self.feedback_history.append({
                    'timestamp': event['timestamp'],
                    'event_type': event_type,
                    'feedback': feedback,
                    'data_summary': str(data)[:100]
                })
            
            event['processed'] = True
            
        except Exception as e:
            logging.error(f"❌ Learning event processing error: {e}")
    
    def _learn_from_interaction(self, data: Dict[str, Any], feedback: Optional[float]):
        """Learn from user interaction"""
        try:
            interaction_type = data.get('type', 'general')
            
            # Update adaptation weights based on feedback
            if feedback is not None:
                weight_change = feedback * self.config.adaptation_rate
                self.adaptation_weights[interaction_type] += weight_change
                
                # Clamp weights
                self.adaptation_weights[interaction_type] = max(-1.0, min(1.0, self.adaptation_weights[interaction_type]))
            
        except Exception as e:
            logging.error(f"❌ Interaction learning error: {e}")
    
    def _learn_from_qa(self, data: Dict[str, Any], feedback: Optional[float]):
        """Learn from question-answer pairs"""
        try:
            question = data.get('question', '')
            answer = data.get('answer', '')
            
            # Extract patterns from successful Q&A
            if feedback and feedback > 0.7:
                # Learn successful patterns
                self._extract_successful_patterns(question, answer)
            
        except Exception as e:
            logging.error(f"❌ Q&A learning error: {e}")
    
    def _learn_from_problem_solving(self, data: Dict[str, Any], feedback: Optional[float]):
        """Learn from problem-solving attempts"""
        try:
            problem = data.get('problem', '')
            solution = data.get('solution', '')
            
            # Learn solution patterns
            if feedback and feedback > 0.6:
                self._extract_solution_patterns(problem, solution)
            
        except Exception as e:
            logging.error(f"❌ Problem-solving learning error: {e}")
    
    def _learn_from_feedback(self, data: Dict[str, Any], feedback: Optional[float]):
        """Learn from explicit feedback"""
        try:
            feedback_type = data.get('type', 'general')
            
            # Update learning parameters based on feedback
            if feedback is not None:
                if feedback > 0.8:
                    # Positive feedback - increase confidence
                    self.config.adaptation_rate = min(0.2, self.config.adaptation_rate * 1.1)
                elif feedback < 0.3:
                    # Negative feedback - decrease confidence
                    self.config.adaptation_rate = max(0.01, self.config.adaptation_rate * 0.9)
            
        except Exception as e:
            logging.error(f"❌ Feedback learning error: {e}")
    
    def _extract_successful_patterns(self, question: str, answer: str):
        """Extract successful patterns from Q&A"""
        try:
            # Simple pattern extraction
            patterns = {
                'question_length': len(question),
                'answer_length': len(answer),
                'question_type': self._classify_question_type(question),
                'answer_quality': len(answer.split()) / max(len(question.split()), 1)
            }
            
            # Store patterns for future use
            # In a real implementation, this would update a pattern database
            
        except Exception as e:
            logging.error(f"❌ Pattern extraction error: {e}")
    
    def _extract_solution_patterns(self, problem: str, solution: str):
        """Extract solution patterns"""
        try:
            # Simple solution pattern extraction
            patterns = {
                'problem_complexity': len(problem.split()),
                'solution_length': len(solution),
                'solution_type': self._classify_solution_type(solution)
            }
            
            # Store patterns for future use
            
        except Exception as e:
            logging.error(f"❌ Solution pattern extraction error: {e}")
    
    def _classify_question_type(self, question: str) -> str:
        """Classify question type"""
        question_lower = question.lower()
        
        if any(word in question_lower for word in ['what', 'define', 'explain']):
            return 'definition'
        elif any(word in question_lower for word in ['how', 'steps', 'process']):
            return 'how_to'
        elif any(word in question_lower for word in ['why', 'reason', 'cause']):
            return 'why'
        elif any(word in question_lower for word in ['when', 'where', 'who']):
            return 'factual'
        else:
            return 'general'
    
    def _classify_solution_type(self, solution: str) -> str:
        """Classify solution type"""
        solution_lower = solution.lower()
        
        if 'code' in solution_lower or 'function' in solution_lower:
            return 'programming'
        elif any(word in solution_lower for word in ['calculate', 'solve', 'compute']):
            return 'mathematical'
        elif any(word in solution_lower for word in ['step', 'process', 'method']):
            return 'procedural'
        else:
            return 'general'
    
    def _adapt_learning(self):
        """Adapt learning parameters based on feedback"""
        while True:
            try:
                if len(self.feedback_history) > 10:
                    # Analyze recent feedback
                    recent_feedback = list(self.feedback_history)[-10:]
                    avg_feedback = sum(f['feedback'] for f in recent_feedback) / len(recent_feedback)
                    
                    # Adapt learning rate based on feedback
                    if avg_feedback > 0.7:
                        # Good performance - maintain or slightly increase learning rate
                        self.config.adaptation_rate = min(0.2, self.config.adaptation_rate * 1.05)
                    elif avg_feedback < 0.4:
                        # Poor performance - decrease learning rate
                        self.config.adaptation_rate = max(0.01, self.config.adaptation_rate * 0.95)
                
                time.sleep(60)  # Adapt every minute
                
            except Exception as e:
                logging.error(f"❌ Learning adaptation error: {e}")
                time.sleep(60)
    
    def get_learning_stats(self) -> Dict[str, Any]:
        """Get learning statistics"""
        try:
            recent_feedback = list(self.feedback_history)[-100:] if self.feedback_history else []
            
            avg_feedback = (
                sum(f['feedback'] for f in recent_feedback) / len(recent_feedback)
                if recent_feedback else 0.0
            )
            
            return {
                'learning_enabled': self.config.learning_enabled,
                'adaptation_rate': self.config.adaptation_rate,
                'feedback_weight': self.config.feedback_weight,
                'total_feedback_events': len(self.feedback_history),
                'recent_feedback_average': avg_feedback,
                'adaptation_weights': dict(self.adaptation_weights),
                'learning_queue_size': self.learning_queue.qsize(),
                'active_learning_threads': len(self.learning_threads)
            }
            
        except Exception as e:
            logging.error(f"❌ Learning stats error: {e}")
            return {'error': str(e)}

class AdvancedLearningSystem:
    """Main advanced learning and context system"""
    
    def __init__(self, config: Optional[LearningConfig] = None):
        self.config = config or LearningConfig()
        
        # Initialize components
        self.context_manager = AdvancedContextManager(self.config)
        self.multimodal_fusion = MultiModalFusion(self.config)
        self.reasoning_engine = RecursiveReasoningEngine(self.config)
        self.real_time_learning = RealTimeLearningSystem(self.config)
        
        # System state
        self.learning_active = True
        self.context_active = True
        
        logging.info("🚀 Advanced Learning System initialized")
    
    def process_with_context(self, input_data: Union[str, Dict], 
                           context_type: str = "general",
                           modalities: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process input with full context and learning"""
        try:
            processing_result = {
                'input': input_data,
                'context_type': context_type,
                'processing_steps': [],
                'context_used': [],
                'learning_events': [],
                'reasoning_applied': [],
                'multimodal_fusion': None,
                'final_result': None
            }
            
            # Step 1: Add to context
            if self.context_active:
                context_id = self.context_manager.add_context(
                    str(input_data), context_type, importance=0.7
                )
                processing_result['processing_steps'].append(f"Added to context: {context_id}")
            
            # Step 2: Get relevant context
            relevant_context = self.context_manager.get_relevant_context(str(input_data), limit=5)
            processing_result['context_used'] = relevant_context
            
            # Step 3: Multi-modal fusion if modalities provided
            if modalities:
                fusion_result = self.multimodal_fusion.fuse_modalities(modalities)
                processing_result['multimodal_fusion'] = fusion_result
                processing_result['processing_steps'].append("Applied multi-modal fusion")
            
            # Step 4: Recursive reasoning
            reasoning_result = self.reasoning_engine.reason_recursively(
                str(input_data), {'context': relevant_context}, 
                reasoning_type="logical", max_depth=3
            )
            processing_result['reasoning_applied'] = reasoning_result
            processing_result['processing_steps'].append("Applied recursive reasoning")
            
            # Step 5: Generate final result
            final_result = self._synthesize_result(
                input_data, relevant_context, reasoning_result, modalities
            )
            processing_result['final_result'] = final_result
            
            # Step 6: Record learning event
            if self.learning_active:
                self.real_time_learning.add_learning_event(
                    'user_interaction', 
                    {'input': str(input_data), 'result': final_result},
                    feedback=None  # Would be provided by user
                )
                processing_result['learning_events'].append("Recorded learning event")
            
            return processing_result
            
        except Exception as e:
            logging.error(f"❌ Context processing error: {e}")
            return {
                'error': str(e),
                'input': input_data,
                'context_type': context_type
            }
    
    def _synthesize_result(self, input_data: Union[str, Dict], 
                         context: List[Dict[str, Any]], 
                         reasoning: Dict[str, Any],
                         modalities: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Synthesize final result from all components"""
        try:
            # Combine context insights
            context_insights = []
            for ctx in context[:3]:  # Top 3 contexts
                context_insights.append(ctx['content'][:100])
            
            # Extract reasoning conclusions
            reasoning_conclusions = reasoning.get('conclusions', [])
            
            # Create synthesized result
            result = {
                'input_summary': str(input_data)[:200],
                'context_insights': context_insights,
                'reasoning_conclusions': reasoning_conclusions,
                'confidence': reasoning.get('confidence', 0.5),
                'processing_metadata': {
                    'context_count': len(context),
                    'reasoning_depth': len(reasoning.get('reasoning_chain', [])),
                    'modalities_processed': len(modalities) if modalities else 0,
                    'timestamp': datetime.now().isoformat()
                }
            }
            
            return result
            
        except Exception as e:
            logging.error(f"❌ Result synthesis error: {e}")
            return {'error': str(e)}
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        return {
            'learning_active': self.learning_active,
            'context_active': self.context_active,
            'config': {
                'learning_enabled': self.config.learning_enabled,
                'max_context_length': self.config.max_context_length,
                'max_reasoning_depth': self.config.max_reasoning_depth,
                'fusion_method': self.config.fusion_method
            },
            'context_stats': {
                'cached_contexts': len(self.context_manager.context_cache),
                'context_relationships': self.context_manager.context_graph.number_of_edges(),
                'embeddings_count': len(self.context_manager.context_embeddings)
            },
            'learning_stats': self.real_time_learning.get_learning_stats(),
            'reasoning_stats': {
                'cached_reasoning': len(self.reasoning_engine.reasoning_cache),
                'reasoning_history': len(self.reasoning_engine.reasoning_history)
            },
            'fusion_stats': {
                'fusion_history': len(self.multimodal_fusion.fusion_history),
                'attention_weights': len(self.multimodal_fusion.attention_weights)
            }
        }
    
    def optimize_system(self) -> Dict[str, Any]:
        """Optimize learning system"""
        optimizations = []
        
        try:
            # Compress context cache
            if len(self.context_manager.context_cache) > self.config.context_compression_threshold:
                self.context_manager._compress_context_cache()
                optimizations.append("Compressed context cache")
            
            # Clean reasoning cache
            if len(self.reasoning_engine.reasoning_cache) > 1000:
                # Keep only recent reasoning
                recent_keys = list(self.reasoning_engine.reasoning_cache.keys())[-500:]
                self.reasoning_engine.reasoning_cache = {
                    k: self.reasoning_engine.reasoning_cache[k] for k in recent_keys
                }
                optimizations.append("Cleaned reasoning cache")
            
            # Optimize learning parameters
            if self.real_time_learning.feedback_history:
                recent_feedback = list(self.real_time_learning.feedback_history)[-50:]
                avg_feedback = sum(f['feedback'] for f in recent_feedback) / len(recent_feedback)
                
                if avg_feedback > 0.8:
                    # High performance - can increase learning rate
                    self.config.adaptation_rate = min(0.2, self.config.adaptation_rate * 1.1)
                    optimizations.append("Increased learning rate")
                elif avg_feedback < 0.3:
                    # Low performance - decrease learning rate
                    self.config.adaptation_rate = max(0.01, self.config.adaptation_rate * 0.9)
                    optimizations.append("Decreased learning rate")
            
            return {
                'success': True,
                'optimizations': optimizations,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logging.error(f"❌ System optimization error: {e}")
            return {
                'success': False,
                'error': str(e)
            }

# Global instance
learning_system = AdvancedLearningSystem()

def get_learning_system() -> AdvancedLearningSystem:
    """Get global learning system instance"""
    return learning_system

def process_with_context(input_data: Union[str, Dict], context_type: str = "general", 
                        modalities: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Process input with full context and learning"""
    return learning_system.process_with_context(input_data, context_type, modalities)

def get_learning_status() -> Dict[str, Any]:
    """Get learning system status"""
    return learning_system.get_system_status()
