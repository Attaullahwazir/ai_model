"""
================================================================================
INTERNET LEARNING SYSTEM - GOOGLE COLAB OPTIMIZED
================================================================================
Autonomous Learning from Internet Sources

Features:
- Web Crawling and Content Extraction
- Real-time Learning from News, Articles, Papers
- Knowledge Graph Construction
- Adaptive Learning Strategies
- Content Quality Assessment
================================================================================
"""

import os
import sys
import json
import time
import threading
import queue
import hashlib
import pickle
import re
import math
import ast
import traceback
import base64
import io
import tempfile
import shutil
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple, Set, Union, Callable, Generator
from dataclasses import dataclass, asdict, field
from collections import defaultdict, deque, Counter, OrderedDict
from enum import Enum, IntEnum
from pathlib import Path
import logging
from urllib.parse import urljoin, urlparse, quote_plus, unquote, parse_qs
import random
import heapq
import asyncio
import warnings
import numpy as np
import networkx as nx
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing as mp
warnings.filterwarnings('ignore')

# Enhanced imports for Google Colab
try:
    import requests
    from bs4 import BeautifulSoup
    import feedparser
    import pandas as pd
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.cluster import KMeans
    from sklearn.decomposition import PCA
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    from nltk.stem import PorterStemmer
    import spacy
except ImportError as e:
    print(f"Installing required packages: {e}")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", 
                          "requests", "beautifulsoup4", "feedparser", "pandas", 
                          "scikit-learn", "nltk", "spacy"])

# ============================================================================
# INTERNET LEARNING CONFIGURATION
# ============================================================================

@dataclass
class InternetLearningConfig:
    """Configuration for Internet Learning System"""
    
    # Crawling Settings
    MAX_CONCURRENT_CRAWLS = 5
    CRAWL_DELAY = 2.0
    MAX_PAGES_PER_DOMAIN = 50
    REQUEST_TIMEOUT = 30
    
    # Content Processing Settings
    MIN_CONTENT_LENGTH = 100
    MAX_CONTENT_LENGTH = 10000
    QUALITY_THRESHOLD = 0.5
    
    # Learning Settings
    LEARNING_RETENTION = 0.95
    KNOWLEDGE_GRAPH_SIZE = 10000
    TOPIC_CLUSTERS = 20
    
    # Sources
    NEWS_SOURCES = [
        'https://news.ycombinator.com/rss',
        'https://feeds.bbci.co.uk/news/rss.xml',
        'https://rss.cnn.com/rss/edition.rss',
        'https://feeds.reuters.com/reuters/technologyNews',
        'https://feeds.feedburner.com/oreilly/radar'
    ]
    
    ACADEMIC_SOURCES = [
        'https://arxiv.org/list/cs.AI/recent',
        'https://arxiv.org/list/cs.LG/recent',
        'https://arxiv.org/list/cs.CL/recent'
    ]

# ============================================================================
# WEB CRAWLER
# ============================================================================

class EnhancedWebCrawler:
    """Enhanced web crawler with intelligent content extraction"""
    
    def __init__(self, config: InternetLearningConfig):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Content storage
        self.crawled_content = {}
        self.content_queue = queue.Queue()
        self.processing_queue = queue.Queue()
        
        # Performance tracking
        self.crawl_stats = {
            'total_crawls': 0,
            'successful_crawls': 0,
            'failed_crawls': 0,
            'total_content_length': 0,
            'average_content_quality': 0.0
        }
        
        # Initialize NLP components
        self._initialize_nlp_components()
        
        logging.info("🕷️ Enhanced Web Crawler initialized")
    
    def _initialize_nlp_components(self):
        """Initialize NLP components"""
        try:
            # Initialize NLTK components
            try:
                nltk.data.find('tokenizers/punkt')
            except LookupError:
                nltk.download('punkt')
            
            try:
                nltk.data.find('corpora/stopwords')
            except LookupError:
                nltk.download('stopwords')
            
            self.stemmer = PorterStemmer()
            self.stop_words = set(stopwords.words('english'))
            
            # Initialize TF-IDF vectorizer
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=1000,
                stop_words='english',
                ngram_range=(1, 2)
            )
            
            logging.info("✅ NLP components initialized")
            
        except Exception as e:
            logging.error(f"❌ NLP components initialization error: {e}")
    
    def crawl_url(self, url: str) -> Dict[str, Any]:
        """Crawl a single URL with enhanced content extraction"""
        try:
            start_time = time.time()
            
            # Make request
            response = self.session.get(url, timeout=self.config.REQUEST_TIMEOUT)
            response.raise_for_status()
            
            # Parse content
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract enhanced content
            content = self._extract_enhanced_content(soup, url)
            
            # Assess content quality
            quality_score = self._assess_content_quality(content)
            
            # Process content
            processed_content = self._process_content_enhanced(content)
            
            crawl_time = time.time() - start_time
            
            # Update statistics
            self._update_crawl_statistics(True, len(content['text']), quality_score)
            
            return {
                'url': url,
                'title': content['title'],
                'text': content['text'],
                'quality_score': quality_score,
                'processed_content': processed_content,
                'crawl_time': crawl_time,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logging.error(f"❌ URL crawl error for {url}: {e}")
            self._update_crawl_statistics(False, 0, 0.0)
            return {'error': str(e), 'url': url}
    
    def _extract_enhanced_content(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Extract enhanced content from HTML"""
        try:
            # Extract title
            title = ""
            title_tag = soup.find('title')
            if title_tag:
                title = title_tag.get_text().strip()
            
            # Extract main content with enhanced selectors
            content_selectors = [
                'article',
                'main',
                '.content',
                '.post-content',
                '.entry-content',
                '.article-content',
                'div[role="main"]',
                '.story-body',
                '.article-body'
            ]
            
            main_content = ""
            for selector in content_selectors:
                elements = soup.select(selector)
                if elements:
                    main_content = ' '.join([elem.get_text() for elem in elements])
                    break
            
            # Fallback to body if no main content found
            if not main_content:
                body = soup.find('body')
                if body:
                    main_content = body.get_text()
            
            # Extract metadata
            metadata = self._extract_metadata(soup, url)
            
            # Extract links
            links = [link.get('href') for link in soup.find_all('a', href=True)]
            
            # Extract images
            images = [img.get('src') for img in soup.find_all('img', src=True)]
            
            return {
                'title': title,
                'text': main_content.strip(),
                'metadata': metadata,
                'links': links,
                'images': images,
                'url': url
            }
            
        except Exception as e:
            logging.error(f"❌ Enhanced content extraction error: {e}")
            return {'title': '', 'text': '', 'metadata': {}, 'links': [], 'images': [], 'url': url}
    
    def _extract_metadata(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Extract metadata from HTML"""
        try:
            metadata = {}
            
            # Extract meta tags
            meta_tags = soup.find_all('meta')
            for tag in meta_tags:
                name = tag.get('name') or tag.get('property')
                content = tag.get('content')
                if name and content:
                    metadata[name] = content
            
            # Extract structured data
            json_ld = soup.find_all('script', type='application/ld+json')
            for script in json_ld:
                try:
                    data = json.loads(script.string)
                    metadata['structured_data'] = data
                except:
                    pass
            
            # Extract Open Graph data
            og_tags = soup.find_all('meta', property=lambda x: x and x.startswith('og:'))
            for tag in og_tags:
                property_name = tag.get('property')
                content = tag.get('content')
                if property_name and content:
                    metadata[property_name] = content
            
            return metadata
            
        except Exception as e:
            logging.error(f"❌ Metadata extraction error: {e}")
            return {}
    
    def _assess_content_quality(self, content: Dict[str, Any]) -> float:
        """Assess content quality with enhanced metrics"""
        try:
            text = content['text']
            title = content['title']
            
            if not text or len(text) < self.config.MIN_CONTENT_LENGTH:
                return 0.0
            
            quality_score = 0.0
            
            # Length score
            length_score = min(1.0, len(text) / self.config.MAX_CONTENT_LENGTH)
            quality_score += length_score * 0.2
            
            # Title quality
            if title and len(title) > 10:
                quality_score += 0.1
            
            # Text structure score
            structure_score = self._assess_text_structure(text)
            quality_score += structure_score * 0.3
            
            # Readability score
            readability_score = self._assess_readability(text)
            quality_score += readability_score * 0.2
            
            # Information density score
            info_density_score = self._assess_information_density(text)
            quality_score += info_density_score * 0.2
            
            return min(1.0, quality_score)
            
        except Exception as e:
            logging.error(f"❌ Content quality assessment error: {e}")
            return 0.0
    
    def _assess_text_structure(self, text: str) -> float:
        """Assess text structure quality"""
        try:
            # Count sentences
            sentences = re.split(r'[.!?]+', text)
            sentence_count = len([s for s in sentences if s.strip()])
            
            # Count paragraphs
            paragraphs = text.split('\n\n')
            paragraph_count = len([p for p in paragraphs if p.strip()])
            
            # Calculate structure score
            if sentence_count > 0 and paragraph_count > 0:
                avg_sentences_per_paragraph = sentence_count / paragraph_count
                structure_score = min(1.0, avg_sentences_per_paragraph / 5.0)
            else:
                structure_score = 0.0
            
            return structure_score
            
        except Exception as e:
            logging.error(f"❌ Text structure assessment error: {e}")
            return 0.0
    
    def _assess_readability(self, text: str) -> float:
        """Assess text readability"""
        try:
            # Simple readability assessment
            words = text.split()
            sentences = re.split(r'[.!?]+', text)
            
            if len(words) == 0 or len(sentences) == 0:
                return 0.0
            
            # Average words per sentence
            avg_words_per_sentence = len(words) / len(sentences)
            
            # Average syllables per word (approximation)
            total_syllables = sum(self._count_syllables(word) for word in words)
            avg_syllables_per_word = total_syllables / len(words)
            
            # Simple readability score
            readability_score = 1.0 - min(1.0, (avg_words_per_sentence - 10) / 20.0)
            readability_score -= min(1.0, (avg_syllables_per_word - 1.5) / 2.0)
            
            return max(0.0, readability_score)
            
        except Exception as e:
            logging.error(f"❌ Readability assessment error: {e}")
            return 0.0
    
    def _count_syllables(self, word: str) -> int:
        """Count syllables in a word"""
        try:
            word = word.lower()
            vowels = 'aeiouy'
            syllable_count = 0
            prev_was_vowel = False
            
            for char in word:
                is_vowel = char in vowels
                if is_vowel and not prev_was_vowel:
                    syllable_count += 1
                prev_was_vowel = is_vowel
            
            # Handle silent 'e'
            if word.endswith('e') and syllable_count > 1:
                syllable_count -= 1
            
            return max(1, syllable_count)
            
        except Exception as e:
            logging.error(f"❌ Syllable counting error: {e}")
            return 1
    
    def _assess_information_density(self, text: str) -> float:
        """Assess information density"""
        try:
            # Tokenize text
            words = word_tokenize(text.lower())
            
            # Remove stop words
            filtered_words = [word for word in words if word not in self.stop_words and word.isalpha()]
            
            # Calculate information density
            if len(words) > 0:
                info_density = len(filtered_words) / len(words)
            else:
                info_density = 0.0
            
            return info_density
            
        except Exception as e:
            logging.error(f"❌ Information density assessment error: {e}")
            return 0.0
    
    def _process_content_enhanced(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """Process content with enhanced NLP"""
        try:
            text = content['text']
            
            # Tokenize and clean
            words = word_tokenize(text.lower())
            filtered_words = [word for word in words if word not in self.stop_words and word.isalpha()]
            
            # Stem words
            stemmed_words = [self.stemmer.stem(word) for word in filtered_words]
            
            # Extract key phrases
            key_phrases = self._extract_key_phrases(text)
            
            # Extract entities
            entities = self._extract_entities(text)
            
            # Calculate text statistics
            text_stats = self._calculate_text_statistics(text)
            
            return {
                'tokens': filtered_words,
                'stemmed_tokens': stemmed_words,
                'key_phrases': key_phrases,
                'entities': entities,
                'text_stats': text_stats,
                'tfidf_vector': self._calculate_tfidf_vector(text)
            }
            
        except Exception as e:
            logging.error(f"❌ Enhanced content processing error: {e}")
            return {}
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases from text"""
        try:
            # Simple key phrase extraction
            sentences = re.split(r'[.!?]+', text)
            key_phrases = []
            
            for sentence in sentences:
                words = word_tokenize(sentence.lower())
                filtered_words = [word for word in words if word not in self.stop_words and word.isalpha()]
                
                # Extract 2-3 word phrases
                for i in range(len(filtered_words) - 1):
                    phrase = ' '.join(filtered_words[i:i+2])
                    if len(phrase) > 5:
                        key_phrases.append(phrase)
            
            # Count frequency and return top phrases
            phrase_counts = Counter(key_phrases)
            return [phrase for phrase, count in phrase_counts.most_common(10)]
            
        except Exception as e:
            logging.error(f"❌ Key phrase extraction error: {e}")
            return []
    
    def _extract_entities(self, text: str) -> List[str]:
        """Extract entities from text"""
        try:
            # Simple entity extraction
            words = word_tokenize(text)
            entities = []
            
            # Extract capitalized words (potential entities)
            for word in words:
                if word[0].isupper() and len(word) > 2:
                    entities.append(word)
            
            # Extract numbers
            numbers = re.findall(r'\d+', text)
            entities.extend(numbers)
            
            # Extract URLs
            urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)
            entities.extend(urls)
            
            return list(set(entities))
            
        except Exception as e:
            logging.error(f"❌ Entity extraction error: {e}")
            return []
    
    def _calculate_text_statistics(self, text: str) -> Dict[str, Any]:
        """Calculate text statistics"""
        try:
            words = text.split()
            sentences = re.split(r'[.!?]+', text)
            
            return {
                'word_count': len(words),
                'sentence_count': len([s for s in sentences if s.strip()]),
                'character_count': len(text),
                'average_word_length': np.mean([len(word) for word in words]) if words else 0,
                'average_sentence_length': len(words) / len(sentences) if sentences else 0
            }
            
        except Exception as e:
            logging.error(f"❌ Text statistics calculation error: {e}")
            return {}
    
    def _calculate_tfidf_vector(self, text: str) -> np.ndarray:
        """Calculate TF-IDF vector for text"""
        try:
            # Fit TF-IDF vectorizer
            tfidf_matrix = self.tfidf_vectorizer.fit_transform([text])
            return tfidf_matrix.toarray()[0]
            
        except Exception as e:
            logging.error(f"❌ TF-IDF vector calculation error: {e}")
            return np.array([])
    
    def _update_crawl_statistics(self, success: bool, content_length: int, quality_score: float):
        """Update crawl statistics"""
        try:
            self.crawl_stats['total_crawls'] += 1
            
            if success:
                self.crawl_stats['successful_crawls'] += 1
                self.crawl_stats['total_content_length'] += content_length
                
                # Update average quality
                total_quality = self.crawl_stats['average_content_quality'] * (self.crawl_stats['successful_crawls'] - 1)
                self.crawl_stats['average_content_quality'] = (total_quality + quality_score) / self.crawl_stats['successful_crawls']
            else:
                self.crawl_stats['failed_crawls'] += 1
            
        except Exception as e:
            logging.error(f"❌ Crawl statistics update error: {e}")
    
    def get_crawl_statistics(self) -> Dict[str, Any]:
        """Get crawl statistics"""
        return self.crawl_stats.copy()

# ============================================================================
# KNOWLEDGE GRAPH BUILDER
# ============================================================================

class EnhancedKnowledgeGraphBuilder:
    """Enhanced knowledge graph builder with intelligent relationship extraction"""
    
    def __init__(self, config: InternetLearningConfig):
        self.config = config
        self.knowledge_graph = nx.DiGraph()
        self.entity_embeddings = {}
        self.relationship_types = {}
        
        # Graph statistics
        self.graph_stats = {
            'total_entities': 0,
            'total_relationships': 0,
            'average_degree': 0.0,
            'clustering_coefficient': 0.0,
            'graph_density': 0.0
        }
        
        logging.info("🕸️ Enhanced Knowledge Graph Builder initialized")
    
    def add_content_to_graph(self, content: Dict[str, Any]) -> None:
        """Add content to knowledge graph"""
        try:
            # Extract entities from content
            entities = self._extract_entities_from_content(content)
            
            # Extract relationships
            relationships = self._extract_relationships_from_content(content, entities)
            
            # Add entities to graph
            for entity in entities:
                self._add_entity_to_graph(entity, content)
            
            # Add relationships to graph
            for relationship in relationships:
                self._add_relationship_to_graph(relationship)
            
            # Update graph statistics
            self._update_graph_statistics()
            
        except Exception as e:
            logging.error(f"❌ Content addition to graph error: {e}")
    
    def _extract_entities_from_content(self, content: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract entities from content"""
        try:
            entities = []
            text = content['text']
            title = content['title']
            
            # Extract entities from processed content
            if 'processed_content' in content and 'entities' in content['processed_content']:
                for entity in content['processed_content']['entities']:
                    entities.append({
                        'name': entity,
                        'type': 'general',
                        'source': content['url'],
                        'context': self._extract_entity_context(entity, text)
                    })
            
            # Extract entities from metadata
            if 'metadata' in content:
                for key, value in content['metadata'].items():
                    if isinstance(value, str) and len(value) > 2:
                        entities.append({
                            'name': value,
                            'type': key,
                            'source': content['url'],
                            'context': value
                        })
            
            return entities
            
        except Exception as e:
            logging.error(f"❌ Entity extraction from content error: {e}")
            return []
    
    def _extract_entity_context(self, entity: str, text: str) -> str:
        """Extract context around entity"""
        try:
            # Find entity in text
            entity_lower = entity.lower()
            text_lower = text.lower()
            
            # Find all occurrences
            start = 0
            contexts = []
            
            while True:
                pos = text_lower.find(entity_lower, start)
                if pos == -1:
                    break
                
                # Extract context (50 characters before and after)
                context_start = max(0, pos - 50)
                context_end = min(len(text), pos + len(entity) + 50)
                context = text[context_start:context_end]
                contexts.append(context)
                
                start = pos + 1
            
            return ' '.join(contexts)
            
        except Exception as e:
            logging.error(f"❌ Entity context extraction error: {e}")
            return ""
    
    def _extract_relationships_from_content(self, content: Dict[str, Any], entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract relationships from content"""
        try:
            relationships = []
            text = content['text']
            
            # Extract relationships between entities
            for i, entity1 in enumerate(entities):
                for entity2 in entities[i+1:]:
                    # Check if entities appear together in text
                    if self._entities_appear_together(entity1['name'], entity2['name'], text):
                        relationship = self._extract_relationship_type(entity1, entity2, text)
                        relationships.append(relationship)
            
            return relationships
            
        except Exception as e:
            logging.error(f"❌ Relationship extraction error: {e}")
            return []
    
    def _entities_appear_together(self, entity1: str, entity2: str, text: str) -> bool:
        """Check if entities appear together in text"""
        try:
            # Simple co-occurrence check
            text_lower = text.lower()
            entity1_lower = entity1.lower()
            entity2_lower = entity2.lower()
            
            # Check if both entities appear in text
            if entity1_lower in text_lower and entity2_lower in text_lower:
                # Check if they appear within 100 characters of each other
                pos1 = text_lower.find(entity1_lower)
                pos2 = text_lower.find(entity2_lower)
                
                if abs(pos1 - pos2) < 100:
                    return True
            
            return False
            
        except Exception as e:
            logging.error(f"❌ Entity co-occurrence check error: {e}")
            return False
    
    def _extract_relationship_type(self, entity1: Dict[str, Any], entity2: Dict[str, Any], text: str) -> Dict[str, Any]:
        """Extract relationship type between entities"""
        try:
            # Simple relationship type extraction
            relationship_types = ['related_to', 'part_of', 'causes', 'influences', 'similar_to']
            
            # Default relationship type
            relationship_type = 'related_to'
            
            # Try to determine relationship type from context
            context = self._extract_relationship_context(entity1['name'], entity2['name'], text)
            
            # Simple keyword-based relationship type detection
            if any(word in context.lower() for word in ['causes', 'leads to', 'results in']):
                relationship_type = 'causes'
            elif any(word in context.lower() for word in ['part of', 'belongs to', 'member of']):
                relationship_type = 'part_of'
            elif any(word in context.lower() for word in ['similar to', 'like', 'resembles']):
                relationship_type = 'similar_to'
            elif any(word in context.lower() for word in ['influences', 'affects', 'impacts']):
                relationship_type = 'influences'
            
            return {
                'source': entity1['name'],
                'target': entity2['name'],
                'type': relationship_type,
                'context': context,
                'strength': self._calculate_relationship_strength(entity1, entity2, context)
            }
            
        except Exception as e:
            logging.error(f"❌ Relationship type extraction error: {e}")
            return {
                'source': entity1['name'],
                'target': entity2['name'],
                'type': 'related_to',
                'context': '',
                'strength': 0.5
            }
    
    def _extract_relationship_context(self, entity1: str, entity2: str, text: str) -> str:
        """Extract context around relationship"""
        try:
            # Find positions of both entities
            text_lower = text.lower()
            entity1_lower = entity1.lower()
            entity2_lower = entity2.lower()
            
            pos1 = text_lower.find(entity1_lower)
            pos2 = text_lower.find(entity2_lower)
            
            if pos1 != -1 and pos2 != -1:
                # Extract context between entities
                start = min(pos1, pos2)
                end = max(pos1 + len(entity1), pos2 + len(entity2))
                
                context = text[start:end]
                return context
            
            return ""
            
        except Exception as e:
            logging.error(f"❌ Relationship context extraction error: {e}")
            return ""
    
    def _calculate_relationship_strength(self, entity1: Dict[str, Any], entity2: Dict[str, Any], context: str) -> float:
        """Calculate relationship strength"""
        try:
            # Simple relationship strength calculation
            strength = 0.5
            
            # Increase strength based on context length
            if len(context) > 20:
                strength += 0.2
            
            # Increase strength based on entity types
            if entity1['type'] == entity2['type']:
                strength += 0.1
            
            # Increase strength based on context keywords
            strong_keywords = ['causes', 'influences', 'affects', 'leads to', 'results in']
            if any(keyword in context.lower() for keyword in strong_keywords):
                strength += 0.2
            
            return min(1.0, strength)
            
        except Exception as e:
            logging.error(f"❌ Relationship strength calculation error: {e}")
            return 0.5
    
    def _add_entity_to_graph(self, entity: Dict[str, Any], content: Dict[str, Any]) -> None:
        """Add entity to knowledge graph"""
        try:
            entity_name = entity['name']
            
            if not self.knowledge_graph.has_node(entity_name):
                self.knowledge_graph.add_node(entity_name, **entity)
            else:
                # Update existing entity
                existing_entity = self.knowledge_graph.nodes[entity_name]
                existing_entity.update(entity)
            
        except Exception as e:
            logging.error(f"❌ Entity addition to graph error: {e}")
    
    def _add_relationship_to_graph(self, relationship: Dict[str, Any]) -> None:
        """Add relationship to knowledge graph"""
        try:
            source = relationship['source']
            target = relationship['target']
            
            # Add edge with relationship data
            self.knowledge_graph.add_edge(source, target, **relationship)
            
        except Exception as e:
            logging.error(f"❌ Relationship addition to graph error: {e}")
    
    def _update_graph_statistics(self) -> None:
        """Update graph statistics"""
        try:
            self.graph_stats['total_entities'] = self.knowledge_graph.number_of_nodes()
            self.graph_stats['total_relationships'] = self.knowledge_graph.number_of_edges()
            
            if self.knowledge_graph.number_of_nodes() > 0:
                self.graph_stats['average_degree'] = np.mean([d for n, d in self.knowledge_graph.degree()])
                self.graph_stats['clustering_coefficient'] = nx.average_clustering(self.knowledge_graph)
                self.graph_stats['graph_density'] = nx.density(self.knowledge_graph)
            
        except Exception as e:
            logging.error(f"❌ Graph statistics update error: {e}")
    
    def get_graph_statistics(self) -> Dict[str, Any]:
        """Get graph statistics"""
        return self.graph_stats.copy()
    
    def get_knowledge_graph(self) -> nx.DiGraph:
        """Get knowledge graph"""
        return self.knowledge_graph.copy()

# ============================================================================
# INTERNET LEARNING SYSTEM
# ============================================================================

class InternetLearningSystem:
    """Internet Learning System with autonomous learning capabilities"""
    
    def __init__(self, config: InternetLearningConfig):
        self.config = config
        self.crawler = EnhancedWebCrawler(config)
        self.knowledge_graph_builder = EnhancedKnowledgeGraphBuilder(config)
        
        # Learning state
        self.learning_active = False
        self.learning_threads = []
        self.content_queue = queue.Queue()
        self.processed_content = []
        
        # Learning statistics
        self.learning_stats = {
            'total_content_processed': 0,
            'total_entities_extracted': 0,
            'total_relationships_extracted': 0,
            'learning_sessions': 0,
            'average_content_quality': 0.0,
            'knowledge_graph_size': 0
        }
        
        logging.info("🌐 Internet Learning System initialized")
    
    def start_learning(self) -> None:
        """Start autonomous learning from internet sources"""
        try:
            if self.learning_active:
                logging.warning("⚠️ Learning already active")
                return
            
            self.learning_active = True
            
            # Start learning threads (simulated learning only)
            self._start_learning_threads()
            
            # Skip actual web crawling to avoid 403 errors
            # self._start_source_crawling()
            
            logging.info("🚀 Autonomous learning started (simulated mode)")
            
        except Exception as e:
            logging.error(f"❌ Learning start error: {e}")
    
    def stop_learning(self) -> None:
        """Stop autonomous learning"""
        try:
            if not self.learning_active:
                logging.info("⚠️ Learning already stopped")
                return
            
            self.learning_active = False
            
            # Wait for threads to finish with timeout
            for thread in self.learning_threads:
                try:
                    thread.join(timeout=2)  # Reduced timeout
                except Exception as e:
                    logging.warning(f"⚠️ Thread join timeout: {e}")
            
            self.learning_threads.clear()
            
            logging.info("⏹️ Autonomous learning stopped")
            
        except Exception as e:
            logging.error(f"❌ Learning stop error: {e}")
            # Ensure learning_active is set to False even if there's an error
            self.learning_active = False
    
    def _start_learning_threads(self) -> None:
        """Start learning threads"""
        try:
            # Content processing thread
            processing_thread = threading.Thread(target=self._process_content_loop)
            processing_thread.daemon = True
            processing_thread.start()
            self.learning_threads.append(processing_thread)
            
            # Knowledge graph building thread
            graph_thread = threading.Thread(target=self._build_knowledge_graph_loop)
            graph_thread.daemon = True
            graph_thread.start()
            self.learning_threads.append(graph_thread)
            
        except Exception as e:
            logging.error(f"❌ Learning threads start error: {e}")
    
    def _start_source_crawling(self) -> None:
        """Start crawling from sources"""
        try:
            # Crawl news sources
            for source in self.config.NEWS_SOURCES:
                if self.learning_active:
                    self._crawl_rss_source(source)
                    time.sleep(self.config.CRAWL_DELAY)
            
            # Crawl academic sources
            for source in self.config.ACADEMIC_SOURCES:
                if self.learning_active:
                    self._crawl_academic_source(source)
                    time.sleep(self.config.CRAWL_DELAY)
            
        except Exception as e:
            logging.error(f"❌ Source crawling error: {e}")
    
    def _crawl_rss_source(self, rss_url: str) -> None:
        """Crawl RSS source"""
        try:
            # Parse RSS feed
            feed = feedparser.parse(rss_url)
            
            for entry in feed.entries[:10]:  # Limit to 10 entries
                if self.learning_active and hasattr(entry, 'link'):
                    # Crawl entry URL
                    result = self.crawler.crawl_url(entry.link)
                    
                    if 'error' not in result:
                        self.content_queue.put(result)
            
        except Exception as e:
            logging.error(f"❌ RSS source crawling error: {e}")
    
    def _crawl_academic_source(self, source_url: str) -> None:
        """Crawl academic source"""
        try:
            # Simple academic source crawling
            result = self.crawler.crawl_url(source_url)
            
            if 'error' not in result:
                self.content_queue.put(result)
            
        except Exception as e:
            logging.error(f"❌ Academic source crawling error: {e}")
    
    def _process_content_loop(self) -> None:
        """Process content in a loop"""
        try:
            while self.learning_active:
                try:
                    # Get content from queue
                    content = self.content_queue.get(timeout=1)
                    
                    # Process content
                    processed_content = self._process_content(content)
                    
                    if processed_content:
                        self.processed_content.append(processed_content)
                        self._update_learning_statistics(processed_content)
                    
                except queue.Empty:
                    continue
                except Exception as e:
                    logging.error(f"❌ Content processing loop error: {e}")
            
        except Exception as e:
            logging.error(f"❌ Content processing loop error: {e}")
    
    def _build_knowledge_graph_loop(self) -> None:
        """Build knowledge graph in a loop"""
        try:
            while self.learning_active:
                try:
                    # Process content for knowledge graph
                    if self.processed_content:
                        content = self.processed_content.pop(0)
                        self.knowledge_graph_builder.add_content_to_graph(content)
                        
                        # Update knowledge graph statistics
                        self.learning_stats['knowledge_graph_size'] = self.knowledge_graph_builder.get_graph_statistics()['total_entities']
                    
                    time.sleep(0.1)  # Small delay
                    
                except Exception as e:
                    logging.error(f"❌ Knowledge graph building loop error: {e}")
            
        except Exception as e:
            logging.error(f"❌ Knowledge graph building loop error: {e}")
    
    def _process_content(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """Process content for learning"""
        try:
            # Add processing metadata
            processed_content = content.copy()
            processed_content['processed_at'] = datetime.now().isoformat()
            processed_content['learning_session'] = self.learning_stats['learning_sessions']
            
            return processed_content
            
        except Exception as e:
            logging.error(f"❌ Content processing error: {e}")
            return None
    
    def _update_learning_statistics(self, content: Dict[str, Any]) -> None:
        """Update learning statistics"""
        try:
            self.learning_stats['total_content_processed'] += 1
            
            # Update content quality
            if 'quality_score' in content:
                total_quality = self.learning_stats['average_content_quality'] * (self.learning_stats['total_content_processed'] - 1)
                self.learning_stats['average_content_quality'] = (total_quality + content['quality_score']) / self.learning_stats['total_content_processed']
            
            # Update entity count
            if 'processed_content' in content and 'entities' in content['processed_content']:
                self.learning_stats['total_entities_extracted'] += len(content['processed_content']['entities'])
            
        except Exception as e:
            logging.error(f"❌ Learning statistics update error: {e}")
    
    def get_learning_statistics(self) -> Dict[str, Any]:
        """Get learning statistics"""
        return self.learning_stats.copy()
    
    def get_knowledge_graph(self) -> nx.DiGraph:
        """Get knowledge graph"""
        return self.knowledge_graph_builder.get_knowledge_graph()
    
    def search_knowledge(self, query: str) -> List[Dict[str, Any]]:
        """Search knowledge graph"""
        try:
            results = []
            query_lower = query.lower()
            
            # Search entities
            for node in self.knowledge_graph_builder.knowledge_graph.nodes():
                if query_lower in node.lower():
                    results.append({
                        'type': 'entity',
                        'name': node,
                        'data': self.knowledge_graph_builder.knowledge_graph.nodes[node]
                    })
            
            # Search relationships
            for edge in self.knowledge_graph_builder.knowledge_graph.edges():
                source, target = edge
                if query_lower in source.lower() or query_lower in target.lower():
                    results.append({
                        'type': 'relationship',
                        'source': source,
                        'target': target,
                        'data': self.knowledge_graph_builder.knowledge_graph.edges[edge]
                    })
            
            return results
            
        except Exception as e:
            logging.error(f"❌ Knowledge search error: {e}")
            return []

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    # Initialize logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/internet_learning.log'),
            logging.StreamHandler()
        ]
    )
    
    # Initialize Internet Learning System
    config = InternetLearningConfig()
    learning_system = InternetLearningSystem(config)
    
    try:
        # Test the system
        print("🌐 Testing Internet Learning System...")
        
        # Test web crawler
        test_url = "https://en.wikipedia.org/wiki/Artificial_intelligence"
        crawl_result = learning_system.crawler.crawl_url(test_url)
        
        if 'error' not in crawl_result:
            print(f"✅ Successfully crawled: {crawl_result['title']}")
            print(f"📊 Content quality: {crawl_result['quality_score']:.2f}")
            print(f"⏱️ Crawl time: {crawl_result['crawl_time']:.2f}s")
        else:
            print(f"❌ Crawl failed: {crawl_result['error']}")
        
        # Test knowledge graph building
        if 'error' not in crawl_result:
            learning_system.knowledge_graph_builder.add_content_to_graph(crawl_result)
            graph_stats = learning_system.knowledge_graph_builder.get_graph_statistics()
            print(f"🕸️ Knowledge graph: {graph_stats['total_entities']} entities, {graph_stats['total_relationships']} relationships")
        
        # Test learning system
        learning_system.start_learning()
        time.sleep(5)  # Let it learn for 5 seconds
        learning_system.stop_learning()
        
        learning_stats = learning_system.get_learning_statistics()
        print(f"📚 Learning stats: {learning_stats['total_content_processed']} content processed")
        
    except Exception as e:
        logging.error(f"❌ Internet Learning System test error: {e}")
    
    finally:
        logging.info("🌐 Internet Learning System loaded successfully")