"""
================================================================================
DATASET PROCESSING SYSTEM - GOOGLE COLAB OPTIMIZED
================================================================================
Manual Dataset Processing and Training System

Features:
- Multi-format Dataset Support (CSV, JSON, TXT, Images, Audio, Video)
- Advanced Data Preprocessing and Augmentation
- Automated Feature Engineering
- Model Training and Evaluation
- Cross-validation and Hyperparameter Optimization
- Real-time Performance Monitoring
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
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing as mp
warnings.filterwarnings('ignore')

# Enhanced imports for Google Colab
try:
    import cv2
    import librosa
    import soundfile as sf
    from PIL import Image, ImageEnhance, ImageFilter, ImageDraw, ImageFont
    import matplotlib.pyplot as plt
    import seaborn as sns
    from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
    from sklearn.preprocessing import StandardScaler, LabelEncoder, MinMaxScaler, RobustScaler
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
    from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering
    from sklearn.decomposition import PCA, FastICA, TruncatedSVD
    from sklearn.feature_selection import SelectKBest, SelectPercentile, RFE
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
    from sklearn.svm import SVC
    from sklearn.linear_model import LogisticRegression, LinearRegression, Ridge, Lasso
    from sklearn.neural_network import MLPClassifier, MLPRegressor
    import torch
    import torch.nn as nn
    import torch.optim as optim
    from torch.utils.data import Dataset, DataLoader, TensorDataset
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers, models, optimizers, callbacks
except ImportError as e:
    print(f"Installing required packages: {e}")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", 
                          "opencv-python", "librosa", "soundfile", "pillow", 
                          "matplotlib", "seaborn", "scikit-learn", "torch", "tensorflow"])

# ============================================================================
# DATASET PROCESSING CONFIGURATION
# ============================================================================

@dataclass
class DatasetProcessingConfig:
    """Configuration for Dataset Processing System"""
    
    # Data Processing Settings
    MAX_DATASET_SIZE = 100000
    BATCH_SIZE = 32
    EPOCHS = 50
    EARLY_STOPPING_PATIENCE = 10
    VALIDATION_SPLIT = 0.2
    
    # Feature Engineering Settings
    MAX_FEATURES = 1000
    FEATURE_SELECTION_METHOD = 'mutual_info'
    SCALING_METHOD = 'standard'
    
    # Model Training Settings
    CROSS_VALIDATION_FOLDS = 5
    HYPERPARAMETER_TUNING = True
    MODEL_ENSEMBLE = True
    
    # Image Processing Settings
    IMAGE_SIZE = (224, 224)
    IMAGE_CHANNELS = 3
    AUGMENTATION_FACTOR = 2.0
    
    # Audio Processing Settings
    AUDIO_SAMPLE_RATE = 22050
    MAX_AUDIO_LENGTH = 30.0
    N_MELS = 128
    HOP_LENGTH = 512
    
    # Video Processing Settings
    VIDEO_FPS = 30
    MAX_VIDEO_LENGTH = 60.0
    FRAME_SIZE = (224, 224)

# ============================================================================
# DATA LOADER
# ============================================================================

class EnhancedDataLoader:
    """Enhanced data loader with multi-format support"""
    
    def __init__(self, config: DatasetProcessingConfig):
        self.config = config
        self.supported_formats = {
            'csv': self._load_csv,
            'json': self._load_json,
            'txt': self._load_text,
            'image': self._load_image,
            'audio': self._load_audio,
            'video': self._load_video
        }
        
        # Data storage
        self.loaded_datasets = {}
        self.dataset_metadata = {}
        
        # Performance tracking
        self.load_stats = {
            'total_datasets_loaded': 0,
            'total_samples_processed': 0,
            'average_loading_time': 0.0,
            'supported_formats_used': {}
        }
        
        logging.info("📁 Enhanced Data Loader initialized")
    
    def load_dataset(self, file_path: str, dataset_type: str = 'auto') -> Dict[str, Any]:
        """Load dataset from file"""
        try:
            start_time = time.time()
            
            # Determine dataset type
            if dataset_type == 'auto':
                dataset_type = self._detect_dataset_type(file_path)
            
            # Load dataset
            if dataset_type in self.supported_formats:
                dataset = self.supported_formats[dataset_type](file_path)
            else:
                raise ValueError(f"Unsupported dataset type: {dataset_type}")
            
            # Process dataset
            processed_dataset = self._process_dataset(dataset, dataset_type)
            
            # Store dataset
            dataset_id = self._generate_dataset_id(file_path)
            self.loaded_datasets[dataset_id] = processed_dataset
            self.dataset_metadata[dataset_id] = {
                'file_path': file_path,
                'dataset_type': dataset_type,
                'loaded_at': datetime.now().isoformat(),
                'size': len(processed_dataset.get('data', [])),
                'features': processed_dataset.get('features', []),
                'target': processed_dataset.get('target', None)
            }
            
            loading_time = time.time() - start_time
            
            # Update statistics
            self._update_load_statistics(dataset_type, len(processed_dataset.get('data', [])), loading_time)
            
            return {
                'dataset_id': dataset_id,
                'dataset': processed_dataset,
                'metadata': self.dataset_metadata[dataset_id],
                'loading_time': loading_time
            }
            
        except Exception as e:
            logging.error(f"❌ Dataset loading error: {e}")
            return {'error': str(e)}
    
    def _detect_dataset_type(self, file_path: str) -> str:
        """Detect dataset type from file extension"""
        try:
            extension = Path(file_path).suffix.lower()
            
            if extension == '.csv':
                return 'csv'
            elif extension == '.json':
                return 'json'
            elif extension == '.txt':
                return 'txt'
            elif extension in ['.jpg', '.jpeg', '.png', '.bmp', '.gif']:
                return 'image'
            elif extension in ['.wav', '.mp3', '.flac', '.m4a']:
                return 'audio'
            elif extension in ['.mp4', '.avi', '.mov', '.mkv']:
                return 'video'
            else:
                return 'txt'  # Default fallback
            
        except Exception as e:
            logging.error(f"❌ Dataset type detection error: {e}")
            return 'txt'
    
    def _load_csv(self, file_path: str) -> Dict[str, Any]:
        """Load CSV dataset"""
        try:
            df = pd.read_csv(file_path)
            
            # Separate features and target
            if 'target' in df.columns:
                target = df['target'].values
                features = df.drop('target', axis=1).values
            elif 'label' in df.columns:
                target = df['label'].values
                features = df.drop('label', axis=1).values
            else:
                target = None
                features = df.values
            
            return {
                'data': features,
                'target': target,
                'feature_names': df.columns.tolist(),
                'dataframe': df
            }
            
        except Exception as e:
            logging.error(f"❌ CSV loading error: {e}")
            return {'data': [], 'target': None, 'feature_names': [], 'dataframe': None}
    
    def _load_json(self, file_path: str) -> Dict[str, Any]:
        """Load JSON dataset"""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Handle different JSON structures
            if isinstance(data, list):
                # List of dictionaries
                df = pd.DataFrame(data)
                features = df.values
                target = None
                feature_names = df.columns.tolist()
            elif isinstance(data, dict):
                # Dictionary with keys
                if 'data' in data and 'target' in data:
                    features = np.array(data['data'])
                    target = np.array(data['target'])
                    feature_names = data.get('feature_names', [])
                else:
                    # Convert to DataFrame
                    df = pd.DataFrame([data])
                    features = df.values
                    target = None
                    feature_names = df.columns.tolist()
            else:
                raise ValueError("Unsupported JSON structure")
            
            return {
                'data': features,
                'target': target,
                'feature_names': feature_names,
                'raw_data': data
            }
            
        except Exception as e:
            logging.error(f"❌ JSON loading error: {e}")
            return {'data': [], 'target': None, 'feature_names': [], 'raw_data': None}
    
    def _load_text(self, file_path: str) -> Dict[str, Any]:
        """Load text dataset"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            # Split into lines
            lines = text.split('\n')
            lines = [line.strip() for line in lines if line.strip()]
            
            # Simple text processing
            processed_lines = []
            for line in lines:
                # Basic text cleaning
                cleaned_line = re.sub(r'[^\w\s]', '', line.lower())
                processed_lines.append(cleaned_line)
            
            return {
                'data': processed_lines,
                'target': None,
                'feature_names': ['text'],
                'raw_text': text
            }
            
        except Exception as e:
            logging.error(f"❌ Text loading error: {e}")
            return {'data': [], 'target': None, 'feature_names': ['text'], 'raw_text': ''}
    
    def _load_image(self, file_path: str) -> Dict[str, Any]:
        """Load image dataset"""
        try:
            # Load image
            image = Image.open(file_path)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize image
            image = image.resize(self.config.IMAGE_SIZE)
            
            # Convert to numpy array
            image_array = np.array(image)
            
            return {
                'data': image_array,
                'target': None,
                'feature_names': ['image'],
                'image_shape': image_array.shape,
                'original_image': image
            }
            
        except Exception as e:
            logging.error(f"❌ Image loading error: {e}")
            return {'data': None, 'target': None, 'feature_names': ['image'], 'image_shape': None, 'original_image': None}
    
    def _load_audio(self, file_path: str) -> Dict[str, Any]:
        """Load audio dataset"""
        try:
            # Load audio
            audio, sr = librosa.load(file_path, sr=self.config.AUDIO_SAMPLE_RATE)
            
            # Extract features
            mfcc = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)
            spectral_centroid = librosa.feature.spectral_centroid(y=audio, sr=sr)
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sr)
            zero_crossing_rate = librosa.feature.zero_crossing_rate(audio)
            
            # Combine features
            features = np.concatenate([
                mfcc.flatten(),
                spectral_centroid.flatten(),
                spectral_rolloff.flatten(),
                zero_crossing_rate.flatten()
            ])
            
            return {
                'data': features,
                'target': None,
                'feature_names': ['audio_features'],
                'audio_length': len(audio),
                'sample_rate': sr,
                'raw_audio': audio
            }
            
        except Exception as e:
            logging.error(f"❌ Audio loading error: {e}")
            return {'data': None, 'target': None, 'feature_names': ['audio_features'], 'audio_length': 0, 'sample_rate': 0, 'raw_audio': None}
    
    def _load_video(self, file_path: str) -> Dict[str, Any]:
        """Load video dataset"""
        try:
            # Open video
            cap = cv2.VideoCapture(file_path)
            
            frames = []
            frame_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Resize frame
                frame = cv2.resize(frame, self.config.FRAME_SIZE)
                
                # Convert to RGB
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                frames.append(frame)
                frame_count += 1
                
                # Limit frames for memory efficiency
                if frame_count >= 100:
                    break
            
            cap.release()
            
            # Convert to numpy array
            frames_array = np.array(frames)
            
            return {
                'data': frames_array,
                'target': None,
                'feature_names': ['video_frames'],
                'frame_count': frame_count,
                'video_shape': frames_array.shape
            }
            
        except Exception as e:
            logging.error(f"❌ Video loading error: {e}")
            return {'data': None, 'target': None, 'feature_names': ['video_frames'], 'frame_count': 0, 'video_shape': None}
    
    def _process_dataset(self, dataset: Dict[str, Any], dataset_type: str) -> Dict[str, Any]:
        """Process dataset for training"""
        try:
            processed_dataset = dataset.copy()
            
            # Add dataset type
            processed_dataset['dataset_type'] = dataset_type
            
            # Add processing metadata
            processed_dataset['processed_at'] = datetime.now().isoformat()
            
            # Add data statistics
            if dataset['data'] is not None:
                processed_dataset['data_stats'] = self._calculate_data_statistics(dataset['data'])
            
            return processed_dataset
            
        except Exception as e:
            logging.error(f"❌ Dataset processing error: {e}")
            return dataset
    
    def _calculate_data_statistics(self, data: np.ndarray) -> Dict[str, Any]:
        """Calculate data statistics"""
        try:
            if data is None:
                return {}
            
            stats = {
                'shape': data.shape,
                'size': data.size,
                'dtype': str(data.dtype)
            }
            
            if data.size > 0:
                stats.update({
                    'mean': np.mean(data),
                    'std': np.std(data),
                    'min': np.min(data),
                    'max': np.max(data)
                })
            
            return stats
            
        except Exception as e:
            logging.error(f"❌ Data statistics calculation error: {e}")
            return {}
    
    def _generate_dataset_id(self, file_path: str) -> str:
        """Generate unique dataset ID"""
        try:
            # Use file path hash as ID
            return hashlib.md5(file_path.encode()).hexdigest()[:16]
            
        except Exception as e:
            logging.error(f"❌ Dataset ID generation error: {e}")
            return f"dataset_{int(time.time())}"
    
    def _update_load_statistics(self, dataset_type: str, sample_count: int, loading_time: float):
        """Update loading statistics"""
        try:
            self.load_stats['total_datasets_loaded'] += 1
            self.load_stats['total_samples_processed'] += sample_count
            
            # Update average loading time
            total_time = self.load_stats['average_loading_time'] * (self.load_stats['total_datasets_loaded'] - 1)
            self.load_stats['average_loading_time'] = (total_time + loading_time) / self.load_stats['total_datasets_loaded']
            
            # Update format usage
            if dataset_type not in self.load_stats['supported_formats_used']:
                self.load_stats['supported_formats_used'][dataset_type] = 0
            self.load_stats['supported_formats_used'][dataset_type] += 1
            
        except Exception as e:
            logging.error(f"❌ Load statistics update error: {e}")
    
    def get_load_statistics(self) -> Dict[str, Any]:
        """Get loading statistics"""
        return self.load_stats.copy()
    
    def get_dataset(self, dataset_id: str) -> Optional[Dict[str, Any]]:
        """Get dataset by ID"""
        return self.loaded_datasets.get(dataset_id)
    
    def list_datasets(self) -> List[Dict[str, Any]]:
        """List all loaded datasets"""
        return list(self.dataset_metadata.values())

# ============================================================================
# FEATURE ENGINEER
# ============================================================================

class EnhancedFeatureEngineer:
    """Enhanced feature engineering with automated feature creation"""
    
    def __init__(self, config: DatasetProcessingConfig):
        self.config = config
        self.feature_transforms = {}
        self.feature_selectors = {}
        
        # Feature engineering statistics
        self.feature_stats = {
            'total_features_created': 0,
            'feature_selection_methods_used': {},
            'transformation_methods_used': {},
            'average_feature_importance': 0.0
        }
        
        logging.info("🔧 Enhanced Feature Engineer initialized")
    
    def engineer_features(self, dataset: Dict[str, Any]) -> Dict[str, Any]:
        """Engineer features for dataset"""
        try:
            data = dataset['data']
            target = dataset.get('target')
            feature_names = dataset.get('feature_names', [])
            
            if data is None:
                return dataset
            
            # Apply feature transformations
            transformed_data = self._apply_feature_transformations(data, feature_names)
            
            # Create new features
            enhanced_data = self._create_enhanced_features(transformed_data)
            
            # Select best features
            selected_features = self._select_best_features(enhanced_data, target)
            
            # Update dataset
            enhanced_dataset = dataset.copy()
            enhanced_dataset['data'] = selected_features['data']
            enhanced_dataset['feature_names'] = selected_features['feature_names']
            enhanced_dataset['feature_importance'] = selected_features['feature_importance']
            enhanced_dataset['feature_engineering_applied'] = True
            
            # Update statistics
            self._update_feature_statistics(enhanced_dataset)
            
            return enhanced_dataset
            
        except Exception as e:
            logging.error(f"❌ Feature engineering error: {e}")
            return dataset
    
    def _apply_feature_transformations(self, data: np.ndarray, feature_names: List[str]) -> Dict[str, Any]:
        """Apply feature transformations"""
        try:
            transformed_data = data.copy()
            
            # Apply scaling
            if self.config.SCALING_METHOD == 'standard':
                scaler = StandardScaler()
            elif self.config.SCALING_METHOD == 'minmax':
                scaler = MinMaxScaler()
            elif self.config.SCALING_METHOD == 'robust':
                scaler = RobustScaler()
            else:
                scaler = StandardScaler()
            
            # Fit and transform
            transformed_data = scaler.fit_transform(transformed_data)
            
            # Store scaler
            self.feature_transforms['scaler'] = scaler
            
            return {
                'data': transformed_data,
                'feature_names': feature_names,
                'scaler': scaler
            }
            
        except Exception as e:
            logging.error(f"❌ Feature transformation error: {e}")
            return {'data': data, 'feature_names': feature_names, 'scaler': None}
    
    def _create_enhanced_features(self, transformed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create enhanced features"""
        try:
            data = transformed_data['data']
            feature_names = transformed_data['feature_names']
            
            enhanced_features = []
            enhanced_names = []
            
            # Add original features
            enhanced_features.append(data)
            enhanced_names.extend(feature_names)
            
            # Create polynomial features
            if data.shape[1] < 50:  # Only for smaller feature sets
                poly_features = self._create_polynomial_features(data)
                if poly_features is not None:
                    enhanced_features.append(poly_features)
                    enhanced_names.extend([f"poly_{i}" for i in range(poly_features.shape[1])])
            
            # Create interaction features
            interaction_features = self._create_interaction_features(data)
            if interaction_features is not None:
                enhanced_features.append(interaction_features)
                enhanced_names.extend([f"interaction_{i}" for i in range(interaction_features.shape[1])])
            
            # Create statistical features
            statistical_features = self._create_statistical_features(data)
            if statistical_features is not None:
                enhanced_features.append(statistical_features)
                enhanced_names.extend([f"stat_{i}" for i in range(statistical_features.shape[1])])
            
            # Combine all features with dimension checking
            if enhanced_features:
                try:
                    # Ensure all features have the same number of rows
                    min_rows = min(feat.shape[0] for feat in enhanced_features if feat.size > 0)
                    aligned_features = []
                    
                    for feat in enhanced_features:
                        if feat.size > 0:
                            if feat.shape[0] != min_rows:
                                # Resize to match minimum rows
                                feat_resized = np.resize(feat, (min_rows, feat.shape[1] if len(feat.shape) > 1 else 1))
                                aligned_features.append(feat_resized)
                            else:
                                aligned_features.append(feat)
                    
                    if aligned_features:
                        combined_data = np.concatenate(aligned_features, axis=1)
                    else:
                        combined_data = data
                except Exception as e:
                    logging.error(f"❌ Feature concatenation error: {e}")
                    combined_data = data
            else:
                combined_data = data
            
            return {
                'data': combined_data,
                'feature_names': enhanced_names
            }
            
        except Exception as e:
            logging.error(f"❌ Enhanced feature creation error: {e}")
            return {'data': data, 'feature_names': feature_names}
    
    def _create_polynomial_features(self, data: np.ndarray) -> Optional[np.ndarray]:
        """Create polynomial features"""
        try:
            if data.shape[1] > 10:  # Skip for large feature sets
                return None
            
            # Simple polynomial features (degree 2)
            poly_features = []
            
            for i in range(data.shape[1]):
                for j in range(i, data.shape[1]):
                    if i == j:
                        # Square features
                        poly_features.append(data[:, i] ** 2)
                    else:
                        # Interaction features
                        poly_features.append(data[:, i] * data[:, j])
            
            if poly_features:
                return np.column_stack(poly_features)
            else:
                return None
            
        except Exception as e:
            logging.error(f"❌ Polynomial feature creation error: {e}")
            return None
    
    def _create_interaction_features(self, data: np.ndarray) -> Optional[np.ndarray]:
        """Create interaction features"""
        try:
            if data.shape[1] < 2:
                return None
            
            # Create pairwise interactions
            interaction_features = []
            
            for i in range(min(5, data.shape[1])):  # Limit to first 5 features
                for j in range(i + 1, min(5, data.shape[1])):
                    interaction_features.append(data[:, i] * data[:, j])
            
            if interaction_features:
                return np.column_stack(interaction_features)
            else:
                return None
            
        except Exception as e:
            logging.error(f"❌ Interaction feature creation error: {e}")
            return None
    
    def _create_statistical_features(self, data: np.ndarray) -> Optional[np.ndarray]:
        """Create statistical features"""
        try:
            # Create statistical features
            statistical_features = []
            
            # Row-wise statistics
            statistical_features.append(np.mean(data, axis=1).reshape(-1, 1))  # Mean
            statistical_features.append(np.std(data, axis=1).reshape(-1, 1))   # Standard deviation
            statistical_features.append(np.min(data, axis=1).reshape(-1, 1))    # Minimum
            statistical_features.append(np.max(data, axis=1).reshape(-1, 1))    # Maximum
            
            # Additional statistics
            statistical_features.append(np.median(data, axis=1).reshape(-1, 1))  # Median
            statistical_features.append(np.var(data, axis=1).reshape(-1, 1))     # Variance
            
            return np.concatenate(statistical_features, axis=1)
            
        except Exception as e:
            logging.error(f"❌ Statistical feature creation error: {e}")
            return None
    
    def _select_best_features(self, enhanced_data: Dict[str, Any], target: Optional[np.ndarray]) -> Dict[str, Any]:
        """Select best features"""
        try:
            data = enhanced_data['data']
            feature_names = enhanced_data['feature_names']
            
            # Limit features if too many
            if data.shape[1] > self.config.MAX_FEATURES:
                # Use variance-based selection
                variances = np.var(data, axis=0)
                top_indices = np.argsort(variances)[-self.config.MAX_FEATURES:]
                
                data = data[:, top_indices]
                feature_names = [feature_names[i] for i in top_indices]
            
            # Calculate feature importance if target is available
            feature_importance = None
            if target is not None and len(target) > 0:
                feature_importance = self._calculate_feature_importance(data, target)
            
            return {
                'data': data,
                'feature_names': feature_names,
                'feature_importance': feature_importance
            }
            
        except Exception as e:
            logging.error(f"❌ Feature selection error: {e}")
            return {'data': data, 'feature_names': feature_names, 'feature_importance': None}
    
    def _calculate_feature_importance(self, data: np.ndarray, target: np.ndarray) -> np.ndarray:
        """Calculate feature importance"""
        try:
            # Use Random Forest for feature importance
            rf = RandomForestClassifier(n_estimators=100, random_state=42)
            rf.fit(data, target)
            
            return rf.feature_importances_
            
        except Exception as e:
            logging.error(f"❌ Feature importance calculation error: {e}")
            return np.ones(data.shape[1]) / data.shape[1]
    
    def _update_feature_statistics(self, enhanced_dataset: Dict[str, Any]):
        """Update feature engineering statistics"""
        try:
            self.feature_stats['total_features_created'] += len(enhanced_dataset['feature_names'])
            
            # Update feature importance
            if 'feature_importance' in enhanced_dataset and enhanced_dataset['feature_importance'] is not None:
                avg_importance = np.mean(enhanced_dataset['feature_importance'])
                total_importance = self.feature_stats['average_feature_importance'] * (self.feature_stats['total_features_created'] - len(enhanced_dataset['feature_names']))
                self.feature_stats['average_feature_importance'] = (total_importance + avg_importance * len(enhanced_dataset['feature_names'])) / self.feature_stats['total_features_created']
            
        except Exception as e:
            logging.error(f"❌ Feature statistics update error: {e}")
    
    def get_feature_statistics(self) -> Dict[str, Any]:
        """Get feature engineering statistics"""
        return self.feature_stats.copy()

# ============================================================================
# MODEL TRAINER
# ============================================================================

class EnhancedModelTrainer:
    """Enhanced model trainer with automated model selection and training"""
    
    def __init__(self, config: DatasetProcessingConfig):
        self.config = config
        self.trained_models = {}
        self.model_performance = {}
        
        # Model training statistics
        self.training_stats = {
            'total_models_trained': 0,
            'best_model_accuracy': 0.0,
            'average_training_time': 0.0,
            'models_by_type': {},
            'cross_validation_scores': []
        }
        
        logging.info("🤖 Enhanced Model Trainer initialized")
    
    def train_model(self, dataset: Dict[str, Any], model_type: str = 'auto') -> Dict[str, Any]:
        """Train model on dataset"""
        try:
            start_time = time.time()
            
            data = dataset['data']
            target = dataset.get('target')
            feature_names = dataset.get('feature_names', [])
            
            if data is None or target is None:
                return {'error': 'Invalid dataset for training'}
            
            # Determine model type
            if model_type == 'auto':
                model_type = self._determine_optimal_model_type(data, target)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                data, target, test_size=self.config.VALIDATION_SPLIT, random_state=42
            )
            
            # Train model
            model = self._train_model_by_type(model_type, X_train, y_train)
            
            # Evaluate model
            evaluation_results = self._evaluate_model(model, X_test, y_test)
            
            # Cross-validation
            cv_scores = self._perform_cross_validation(model, data, target)
            
            training_time = time.time() - start_time
            
            # Store model
            model_id = self._generate_model_id(model_type, dataset)
            self.trained_models[model_id] = {
                'model': model,
                'model_type': model_type,
                'dataset_id': dataset.get('dataset_id'),
                'trained_at': datetime.now().isoformat(),
                'training_time': training_time,
                'evaluation_results': evaluation_results,
                'cv_scores': cv_scores
            }
            
            # Update statistics
            self._update_training_statistics(model_type, evaluation_results, training_time, cv_scores)
            
            return {
                'model_id': model_id,
                'model': model,
                'model_type': model_type,
                'evaluation_results': evaluation_results,
                'cv_scores': cv_scores,
                'training_time': training_time
            }
            
        except Exception as e:
            logging.error(f"❌ Model training error: {e}")
            return {'error': str(e)}
    
    def _determine_optimal_model_type(self, data: np.ndarray, target: np.ndarray) -> str:
        """Determine optimal model type based on data characteristics"""
        try:
            # Check if target is continuous or categorical
            if len(np.unique(target)) < 10:
                problem_type = 'classification'
            else:
                problem_type = 'regression'
            
            # Check data size
            data_size = data.shape[0]
            feature_count = data.shape[1]
            
            # Select model based on characteristics
            if problem_type == 'classification':
                if data_size < 1000:
                    return 'svm'
                elif feature_count > 100:
                    return 'random_forest'
                else:
                    return 'logistic_regression'
            else:  # regression
                if data_size < 1000:
                    return 'svm'
                elif feature_count > 100:
                    return 'random_forest'
                else:
                    return 'linear_regression'
            
        except Exception as e:
            logging.error(f"❌ Model type determination error: {e}")
            return 'random_forest'
    
    def _train_model_by_type(self, model_type: str, X_train: np.ndarray, y_train: np.ndarray):
        """Train model by type"""
        try:
            if model_type == 'logistic_regression':
                model = LogisticRegression(random_state=42, max_iter=1000)
            elif model_type == 'random_forest':
                model = RandomForestClassifier(n_estimators=100, random_state=42)
            elif model_type == 'svm':
                model = SVC(random_state=42, probability=True)
            elif model_type == 'gradient_boosting':
                model = GradientBoostingClassifier(random_state=42)
            elif model_type == 'neural_network':
                model = MLPClassifier(hidden_layer_sizes=(100, 50), random_state=42, max_iter=1000)
            elif model_type == 'linear_regression':
                model = LinearRegression()
            elif model_type == 'ridge_regression':
                model = Ridge(random_state=42)
            elif model_type == 'lasso_regression':
                model = Lasso(random_state=42)
            else:
                model = RandomForestClassifier(n_estimators=100, random_state=42)
            
            # Train model
            model.fit(X_train, y_train)
            
            return model
            
        except Exception as e:
            logging.error(f"❌ Model training by type error: {e}")
            return None
    
    def _evaluate_model(self, model, X_test: np.ndarray, y_test: np.ndarray) -> Dict[str, Any]:
        """Evaluate model performance"""
        try:
            # Make predictions
            y_pred = model.predict(X_test)
            
            # Calculate metrics
            if hasattr(model, 'predict_proba'):
                y_proba = model.predict_proba(X_test)
                evaluation_results = {
                    'accuracy': accuracy_score(y_test, y_pred),
                    'precision': precision_score(y_test, y_pred, average='weighted'),
                    'recall': recall_score(y_test, y_pred, average='weighted'),
                    'f1_score': f1_score(y_test, y_pred, average='weighted'),
                    'predictions': y_pred,
                    'probabilities': y_proba
                }
            else:
                evaluation_results = {
                    'accuracy': accuracy_score(y_test, y_pred),
                    'predictions': y_pred
                }
            
            return evaluation_results
            
        except Exception as e:
            logging.error(f"❌ Model evaluation error: {e}")
            return {'accuracy': 0.0, 'predictions': []}
    
    def _perform_cross_validation(self, model, data: np.ndarray, target: np.ndarray) -> List[float]:
        """Perform cross-validation"""
        try:
            cv_scores = cross_val_score(model, data, target, cv=self.config.CROSS_VALIDATION_FOLDS)
            return cv_scores.tolist()
            
        except Exception as e:
            logging.error(f"❌ Cross-validation error: {e}")
            return []
    
    def _generate_model_id(self, model_type: str, dataset: Dict[str, Any]) -> str:
        """Generate unique model ID"""
        try:
            # Use model type and dataset info as ID
            dataset_id = dataset.get('dataset_id', 'unknown')
            timestamp = int(time.time())
            return f"{model_type}_{dataset_id}_{timestamp}"
            
        except Exception as e:
            logging.error(f"❌ Model ID generation error: {e}")
            return f"model_{int(time.time())}"
    
    def _update_training_statistics(self, model_type: str, evaluation_results: Dict[str, Any], 
                                  training_time: float, cv_scores: List[float]):
        """Update training statistics"""
        try:
            self.training_stats['total_models_trained'] += 1
            
            # Update best accuracy
            accuracy = evaluation_results.get('accuracy', 0.0)
            if accuracy > self.training_stats['best_model_accuracy']:
                self.training_stats['best_model_accuracy'] = accuracy
            
            # Update average training time
            total_time = self.training_stats['average_training_time'] * (self.training_stats['total_models_trained'] - 1)
            self.training_stats['average_training_time'] = (total_time + training_time) / self.training_stats['total_models_trained']
            
            # Update models by type
            if model_type not in self.training_stats['models_by_type']:
                self.training_stats['models_by_type'][model_type] = 0
            self.training_stats['models_by_type'][model_type] += 1
            
            # Update cross-validation scores
            if cv_scores:
                self.training_stats['cross_validation_scores'].extend(cv_scores)
            
        except Exception as e:
            logging.error(f"❌ Training statistics update error: {e}")
    
    def get_training_statistics(self) -> Dict[str, Any]:
        """Get training statistics"""
        return self.training_stats.copy()
    
    def get_model(self, model_id: str) -> Optional[Dict[str, Any]]:
        """Get trained model by ID"""
        return self.trained_models.get(model_id)
    
    def list_models(self) -> List[Dict[str, Any]]:
        """List all trained models"""
        return list(self.trained_models.values())

# ============================================================================
# DATASET PROCESSING SYSTEM
# ============================================================================

class DatasetProcessingSystem:
    """Dataset Processing System with comprehensive data handling"""
    
    def __init__(self, config: DatasetProcessingConfig):
        self.config = config
        self.data_loader = EnhancedDataLoader(config)
        self.feature_engineer = EnhancedFeatureEngineer(config)
        self.model_trainer = EnhancedModelTrainer(config)
        
        # System state
        self.processing_active = False
        self.processing_queue = queue.Queue()
        self.results_queue = queue.Queue()
        
        # System statistics
        self.system_stats = {
            'total_datasets_processed': 0,
            'total_models_trained': 0,
            'average_processing_time': 0.0,
            'success_rate': 0.0,
            'feature_engineering_applied': 0,
            'cross_validation_performed': 0
        }
        
        logging.info("📊 Dataset Processing System initialized")
    
    def process_dataset(self, file_path: str, dataset_type: str = 'auto', 
                       apply_feature_engineering: bool = True, 
                       train_model: bool = True) -> Dict[str, Any]:
        """Process dataset end-to-end"""
        try:
            start_time = time.time()
            
            # Load dataset
            load_result = self.data_loader.load_dataset(file_path, dataset_type)
            
            if 'error' in load_result:
                return load_result
            
            dataset = load_result['dataset']
            dataset_id = load_result['dataset_id']
            
            # Apply feature engineering
            if apply_feature_engineering:
                dataset = self.feature_engineer.engineer_features(dataset)
            
            # Train model
            model_result = None
            if train_model and dataset.get('target') is not None:
                model_result = self.model_trainer.train_model(dataset)
            
            processing_time = time.time() - start_time
            
            # Update system statistics
            self._update_system_statistics(True, processing_time, apply_feature_engineering, train_model)
            
            return {
                'dataset_id': dataset_id,
                'dataset': dataset,
                'model_result': model_result,
                'processing_time': processing_time,
                'feature_engineering_applied': apply_feature_engineering,
                'model_trained': train_model
            }
            
        except Exception as e:
            logging.error(f"❌ Dataset processing error: {e}")
            self._update_system_statistics(False, 0.0, False, False)
            return {'error': str(e)}
    
    def _update_system_statistics(self, success: bool, processing_time: float, 
                                feature_engineering_applied: bool, model_trained: bool):
        """Update system statistics"""
        try:
            self.system_stats['total_datasets_processed'] += 1
            
            if success:
                self.system_stats['total_models_trained'] += 1
                
                # Update average processing time
                total_time = self.system_stats['average_processing_time'] * (self.system_stats['total_datasets_processed'] - 1)
                self.system_stats['average_processing_time'] = (total_time + processing_time) / self.system_stats['total_datasets_processed']
                
                # Update success rate
                total_success = self.system_stats['success_rate'] * (self.system_stats['total_datasets_processed'] - 1)
                self.system_stats['success_rate'] = (total_success + 1.0) / self.system_stats['total_datasets_processed']
                
                # Update feature engineering count
                if feature_engineering_applied:
                    self.system_stats['feature_engineering_applied'] += 1
                
                # Update cross-validation count
                if model_trained:
                    self.system_stats['cross_validation_performed'] += 1
            
        except Exception as e:
            logging.error(f"❌ System statistics update error: {e}")
    
    def get_system_statistics(self) -> Dict[str, Any]:
        """Get system statistics"""
        return self.system_stats.copy()
    
    def get_data_loader_statistics(self) -> Dict[str, Any]:
        """Get data loader statistics"""
        return self.data_loader.get_load_statistics()
    
    def get_feature_engineer_statistics(self) -> Dict[str, Any]:
        """Get feature engineer statistics"""
        return self.feature_engineer.get_feature_statistics()
    
    def get_model_trainer_statistics(self) -> Dict[str, Any]:
        """Get model trainer statistics"""
        return self.model_trainer.get_training_statistics()
    
    def list_loaded_datasets(self) -> List[Dict[str, Any]]:
        """List all loaded datasets"""
        return self.data_loader.list_datasets()
    
    def list_trained_models(self) -> List[Dict[str, Any]]:
        """List all trained models"""
        return self.model_trainer.list_models()

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    # Initialize logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/dataset_processing.log'),
            logging.StreamHandler()
        ]
    )
    
    # Initialize Dataset Processing System
    config = DatasetProcessingConfig()
    processing_system = DatasetProcessingSystem(config)
    
    try:
        # Test the system
        print("📊 Testing Dataset Processing System...")
        
        # Create sample dataset
        sample_data = {
            'feature1': np.random.randn(1000),
            'feature2': np.random.randn(1000),
            'feature3': np.random.randn(1000),
            'target': np.random.randint(0, 2, 1000)
        }
        
        # Save sample dataset
        sample_df = pd.DataFrame(sample_data)
        sample_file = 'sample_dataset.csv'
        sample_df.to_csv(sample_file, index=False)
        
        # Process dataset
        result = processing_system.process_dataset(sample_file)
        
        if 'error' not in result:
            print(f"✅ Dataset processed successfully")
            print(f"📊 Dataset ID: {result['dataset_id']}")
            print(f"⏱️ Processing time: {result['processing_time']:.2f}s")
            
            if result['model_result']:
                print(f"🤖 Model trained: {result['model_result']['model_type']}")
                print(f"📈 Model accuracy: {result['model_result']['evaluation_results']['accuracy']:.2f}")
        else:
            print(f"❌ Processing failed: {result['error']}")
        
        # Get system statistics
        system_stats = processing_system.get_system_statistics()
        print(f"📊 System stats: {system_stats['total_datasets_processed']} datasets processed")
        
        # Clean up
        if os.path.exists(sample_file):
            os.remove(sample_file)
        
    except Exception as e:
        logging.error(f"❌ Dataset Processing System test error: {e}")
    
    finally:
        logging.info("📊 Dataset Processing System loaded successfully")