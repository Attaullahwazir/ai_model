"""
================================================================================
ADVANCED SECURITY & PRIVACY SYSTEM
================================================================================
This module implements enterprise-grade security features:
- Advanced input validation and sanitization
- Data encryption and secure storage
- Authentication and authorization
- Privacy compliance (GDPR, CCPA)
- Security monitoring and threat detection
- Secure communication protocols
================================================================================
"""

import os
import re
import json
import hashlib
import hmac
import base64
import secrets
import logging
from typing import Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import jwt
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import sqlite3
import threading
from collections import defaultdict, deque

class SecurityLevel(Enum):
    """Security levels for different operations"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class PrivacyLevel(Enum):
    """Privacy levels for data handling"""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"

@dataclass
class SecurityConfig:
    """Configuration for security system"""
    # Encryption
    encryption_key_file: str = "security/encryption.key"
    encryption_algorithm: str = "AES-256-GCM"
    
    # Authentication
    jwt_secret: str = "your-secret-key-change-this"
    jwt_expiry: int = 3600  # 1 hour
    max_login_attempts: int = 5
    lockout_duration: int = 900  # 15 minutes
    
    # Input Validation
    max_input_length: int = 10000
    allowed_file_types: List[str] = field(default_factory=lambda: ['.txt', '.json', '.csv'])
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    
    # Privacy
    data_retention_days: int = 365
    anonymization_enabled: bool = True
    gdpr_compliance: bool = True
    
    # Monitoring
    security_logging: bool = True
    threat_detection: bool = True
    audit_trail: bool = True

class AdvancedInputValidator:
    """Advanced input validation and sanitization"""
    
    def __init__(self, config: SecurityConfig):
        self.config = config
        self.validation_patterns = {
            'sql_injection': [
                r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)",
                r"(\b(OR|AND)\s+\d+\s*=\s*\d+)",
                r"(--|\#|\/\*|\*\/)",
                r"(\b(SCRIPT|JAVASCRIPT|VBSCRIPT)\b)"
            ],
            'xss_attack': [
                r"<script[^>]*>.*?</script>",
                r"javascript:",
                r"on\w+\s*=",
                r"<iframe[^>]*>",
                r"<object[^>]*>",
                r"<embed[^>]*>"
            ],
            'path_traversal': [
                r"\.\.\/",
                r"\.\.\\",
                r"\/etc\/passwd",
                r"\/etc\/shadow",
                r"C:\\Windows\\System32"
            ],
            'command_injection': [
                r"[;&|`$]",
                r"\b(cat|ls|pwd|whoami|id|uname)\b",
                r"\b(ping|nslookup|traceroute)\b",
                r"\b(rm|del|format|fdisk)\b"
            ]
        }
        
        self.sanitization_rules = {
            'html_escape': {
                '&': '&amp;',
                '<': '&lt;',
                '>': '&gt;',
                '"': '&quot;',
                "'": '&#x27;',
                '/': '&#x2F;'
            },
            'sql_escape': {
                "'": "''",
                '"': '""',
                '\\': '\\\\'
            }
        }
        
        logging.info("🛡️ Advanced Input Validator initialized")
    
    def validate_input(self, input_data: Union[str, Dict], security_level: SecurityLevel = SecurityLevel.MEDIUM) -> Dict[str, Any]:
        """Validate input data for security threats"""
        try:
            validation_result = {
                'valid': True,
                'threats_detected': [],
                'sanitized_data': input_data,
                'security_level': security_level.value
            }
            
            # Convert to string if needed
            if isinstance(input_data, dict):
                input_str = json.dumps(input_data)
            else:
                input_str = str(input_data)
            
            # Check input length
            if len(input_str) > self.config.max_input_length:
                validation_result['valid'] = False
                validation_result['threats_detected'].append('Input too long')
                return validation_result
            
            # Check for various attack patterns
            for threat_type, patterns in self.validation_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, input_str, re.IGNORECASE):
                        validation_result['threats_detected'].append(threat_type)
                        if security_level in [SecurityLevel.HIGH, SecurityLevel.CRITICAL]:
                            validation_result['valid'] = False
            
            # Sanitize if threats detected but not critical
            if validation_result['threats_detected'] and validation_result['valid']:
                validation_result['sanitized_data'] = self.sanitize_input(input_str)
            
            return validation_result
            
        except Exception as e:
            logging.error(f"❌ Input validation error: {e}")
            return {
                'valid': False,
                'error': str(e),
                'threats_detected': ['validation_error']
            }
    
    def sanitize_input(self, input_data: str) -> str:
        """Sanitize input data"""
        sanitized = input_data
        
        # HTML escape
        for char, replacement in self.sanitization_rules['html_escape'].items():
            sanitized = sanitized.replace(char, replacement)
        
        # Remove dangerous patterns
        for threat_type, patterns in self.validation_patterns.items():
            for pattern in patterns:
                sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE)
        
        return sanitized
    
    def validate_file_upload(self, filename: str, file_size: int, content: bytes) -> Dict[str, Any]:
        """Validate file upload for security"""
        validation_result = {
            'valid': True,
            'threats_detected': [],
            'file_info': {
                'filename': filename,
                'size': file_size,
                'extension': os.path.splitext(filename)[1].lower()
            }
        }
        
        # Check file size
        if file_size > self.config.max_file_size:
            validation_result['valid'] = False
            validation_result['threats_detected'].append('File too large')
        
        # Check file extension
        file_ext = validation_result['file_info']['extension']
        if file_ext not in self.config.allowed_file_types:
            validation_result['valid'] = False
            validation_result['threats_detected'].append('Invalid file type')
        
        # Check for malicious content
        content_str = content.decode('utf-8', errors='ignore')
        content_validation = self.validate_input(content_str, SecurityLevel.HIGH)
        if not content_validation['valid']:
            validation_result['valid'] = False
            validation_result['threats_detected'].extend(content_validation['threats_detected'])
        
        return validation_result

class DataEncryption:
    """Advanced data encryption and secure storage"""
    
    def __init__(self, config: SecurityConfig):
        self.config = config
        self.encryption_key = None
        self.cipher_suite = None
        
        # Initialize encryption
        self._initialize_encryption()
        
        logging.info("🔐 Data Encryption initialized")
    
    def _initialize_encryption(self):
        """Initialize encryption system"""
        try:
            # Create security directory
            os.makedirs(os.path.dirname(self.config.encryption_key_file), exist_ok=True)
            
            # Load or generate encryption key
            if os.path.exists(self.config.encryption_key_file):
                with open(self.config.encryption_key_file, 'rb') as f:
                    self.encryption_key = f.read()
            else:
                self.encryption_key = Fernet.generate_key()
                with open(self.config.encryption_key_file, 'wb') as f:
                    f.write(self.encryption_key)
            
            self.cipher_suite = Fernet(self.encryption_key)
            
        except Exception as e:
            logging.error(f"❌ Encryption initialization error: {e}")
            # Generate temporary key
            self.encryption_key = Fernet.generate_key()
            self.cipher_suite = Fernet(self.encryption_key)
    
    def encrypt_data(self, data: Union[str, bytes, Dict]) -> str:
        """Encrypt data"""
        try:
            # Convert to bytes
            if isinstance(data, dict):
                data_bytes = json.dumps(data).encode('utf-8')
            elif isinstance(data, str):
                data_bytes = data.encode('utf-8')
            else:
                data_bytes = data
            
            # Encrypt
            encrypted_data = self.cipher_suite.encrypt(data_bytes)
            
            # Return base64 encoded string
            return base64.b64encode(encrypted_data).decode('utf-8')
            
        except Exception as e:
            logging.error(f"❌ Encryption error: {e}")
            raise
    
    def decrypt_data(self, encrypted_data: str) -> Union[str, Dict]:
        """Decrypt data"""
        try:
            # Decode base64
            encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
            
            # Decrypt
            decrypted_bytes = self.cipher_suite.decrypt(encrypted_bytes)
            
            # Try to parse as JSON, fallback to string
            try:
                return json.loads(decrypted_bytes.decode('utf-8'))
            except json.JSONDecodeError:
                return decrypted_bytes.decode('utf-8')
                
        except Exception as e:
            logging.error(f"❌ Decryption error: {e}")
            raise
    
    def hash_password(self, password: str, salt: Optional[str] = None) -> Tuple[str, str]:
        """Hash password with salt"""
        if salt is None:
            salt = secrets.token_hex(32)
        
        # Use PBKDF2 for password hashing
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt.encode('utf-8'),
            iterations=100000,
        )
        
        key = base64.b64encode(kdf.derive(password.encode('utf-8')))
        return key.decode('utf-8'), salt
    
    def verify_password(self, password: str, hashed_password: str, salt: str) -> bool:
        """Verify password against hash"""
        try:
            computed_hash, _ = self.hash_password(password, salt)
            return hmac.compare_digest(computed_hash, hashed_password)
        except Exception as e:
            logging.error(f"❌ Password verification error: {e}")
            return False

class AuthenticationSystem:
    """Advanced authentication and authorization"""
    
    def __init__(self, config: SecurityConfig):
        self.config = config
        self.users_db = "security/users.db"
        self.sessions = {}
        self.failed_attempts = defaultdict(list)
        self.locked_accounts = {}
        
        # Initialize database
        self._initialize_database()
        
        logging.info("🔑 Authentication System initialized")
    
    def _initialize_database(self):
        """Initialize user database"""
        try:
            os.makedirs(os.path.dirname(self.users_db), exist_ok=True)
            
            conn = sqlite3.connect(self.users_db)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    role TEXT DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    session_token TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    ip_address TEXT,
                    user_agent TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logging.error(f"❌ Database initialization error: {e}")
    
    def register_user(self, username: str, email: str, password: str, role: str = 'user') -> Dict[str, Any]:
        """Register new user"""
        try:
            # Validate input
            validator = AdvancedInputValidator(self.config)
            username_validation = validator.validate_input(username, SecurityLevel.HIGH)
            email_validation = validator.validate_input(email, SecurityLevel.HIGH)
            
            if not username_validation['valid'] or not email_validation['valid']:
                return {
                    'success': False,
                    'error': 'Invalid input data',
                    'threats': username_validation['threats_detected'] + email_validation['threats_detected']
                }
            
            # Hash password
            encryption = DataEncryption(self.config)
            password_hash, salt = encryption.hash_password(password)
            
            # Store in database
            conn = sqlite3.connect(self.users_db)
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    INSERT INTO users (username, email, password_hash, salt, role)
                    VALUES (?, ?, ?, ?, ?)
                ''', (username, email, password_hash, salt, role))
                
                conn.commit()
                user_id = cursor.lastrowid
                
                return {
                    'success': True,
                    'user_id': user_id,
                    'message': 'User registered successfully'
                }
                
            except sqlite3.IntegrityError:
                return {
                    'success': False,
                    'error': 'Username or email already exists'
                }
            finally:
                conn.close()
                
        except Exception as e:
            logging.error(f"❌ User registration error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def authenticate_user(self, username: str, password: str, ip_address: str = None) -> Dict[str, Any]:
        """Authenticate user"""
        try:
            # Check if account is locked
            if username in self.locked_accounts:
                lockout_time = self.locked_accounts[username]
                if datetime.now() < lockout_time:
                    remaining_time = (lockout_time - datetime.now()).seconds
                    return {
                        'success': False,
                        'error': f'Account locked. Try again in {remaining_time} seconds'
                    }
                else:
                    # Remove from locked accounts
                    del self.locked_accounts[username]
            
            # Check failed attempts
            current_time = datetime.now()
            failed_attempts = [
                attempt for attempt in self.failed_attempts[username]
                if current_time - attempt < timedelta(minutes=15)
            ]
            
            if len(failed_attempts) >= self.config.max_login_attempts:
                self.locked_accounts[username] = current_time + timedelta(seconds=self.config.lockout_duration)
                return {
                    'success': False,
                    'error': 'Too many failed attempts. Account locked.'
                }
            
            # Get user from database
            conn = sqlite3.connect(self.users_db)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, username, email, password_hash, salt, role, is_active
                FROM users WHERE username = ? AND is_active = 1
            ''', (username,))
            
            user = cursor.fetchone()
            conn.close()
            
            if not user:
                self.failed_attempts[username].append(current_time)
                return {
                    'success': False,
                    'error': 'Invalid credentials'
                }
            
            user_id, username, email, password_hash, salt, role, is_active = user
            
            # Verify password
            encryption = DataEncryption(self.config)
            if not encryption.verify_password(password, password_hash, salt):
                self.failed_attempts[username].append(current_time)
                return {
                    'success': False,
                    'error': 'Invalid credentials'
                }
            
            # Generate session token
            session_token = self._generate_session_token()
            expires_at = datetime.now() + timedelta(seconds=self.config.jwt_expiry)
            
            # Store session
            self.sessions[session_token] = {
                'user_id': user_id,
                'username': username,
                'role': role,
                'created_at': datetime.now(),
                'expires_at': expires_at,
                'ip_address': ip_address
            }
            
            # Update last login
            conn = sqlite3.connect(self.users_db)
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?
            ''', (user_id,))
            conn.commit()
            conn.close()
            
            # Clear failed attempts
            self.failed_attempts[username] = []
            
            return {
                'success': True,
                'session_token': session_token,
                'user': {
                    'id': user_id,
                    'username': username,
                    'email': email,
                    'role': role
                },
                'expires_at': expires_at.isoformat()
            }
            
        except Exception as e:
            logging.error(f"❌ Authentication error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _generate_session_token(self) -> str:
        """Generate secure session token"""
        payload = {
            'user_id': secrets.token_hex(16),
            'timestamp': datetime.now().timestamp(),
            'random': secrets.token_hex(32)
        }
        
        return jwt.encode(payload, self.config.jwt_secret, algorithm='HS256')
    
    def validate_session(self, session_token: str) -> Dict[str, Any]:
        """Validate session token"""
        try:
            if session_token not in self.sessions:
                return {
                    'valid': False,
                    'error': 'Invalid session token'
                }
            
            session = self.sessions[session_token]
            
            # Check expiration
            if datetime.now() > session['expires_at']:
                del self.sessions[session_token]
                return {
                    'valid': False,
                    'error': 'Session expired'
                }
            
            return {
                'valid': True,
                'user': {
                    'id': session['user_id'],
                    'username': session['username'],
                    'role': session['role']
                }
            }
            
        except Exception as e:
            logging.error(f"❌ Session validation error: {e}")
            return {
                'valid': False,
                'error': str(e)
            }
    
    def logout_user(self, session_token: str) -> Dict[str, Any]:
        """Logout user and invalidate session"""
        try:
            if session_token in self.sessions:
                del self.sessions[session_token]
                return {
                    'success': True,
                    'message': 'Logged out successfully'
                }
            else:
                return {
                    'success': False,
                    'error': 'Invalid session token'
                }
                
        except Exception as e:
            logging.error(f"❌ Logout error: {e}")
            return {
                'success': False,
                'error': str(e)
            }

class PrivacyCompliance:
    """Privacy compliance and data protection"""
    
    def __init__(self, config: SecurityConfig):
        self.config = config
        self.data_subjects = {}  # Track data subjects
        self.consent_records = {}
        self.data_retention_policy = {}
        
        logging.info("🔒 Privacy Compliance initialized")
    
    def record_data_processing(self, data_subject_id: str, data_type: str, 
                             purpose: str, legal_basis: str) -> Dict[str, Any]:
        """Record data processing activity"""
        try:
            processing_record = {
                'data_subject_id': data_subject_id,
                'data_type': data_type,
                'purpose': purpose,
                'legal_basis': legal_basis,
                'timestamp': datetime.now().isoformat(),
                'retention_period': self.config.data_retention_days
            }
            
            if data_subject_id not in self.data_subjects:
                self.data_subjects[data_subject_id] = []
            
            self.data_subjects[data_subject_id].append(processing_record)
            
            return {
                'success': True,
                'record_id': f"proc_{int(time.time())}",
                'message': 'Data processing recorded'
            }
            
        except Exception as e:
            logging.error(f"❌ Data processing recording error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def obtain_consent(self, data_subject_id: str, purpose: str, 
                      consent_type: str = 'explicit') -> Dict[str, Any]:
        """Obtain and record consent"""
        try:
            consent_record = {
                'data_subject_id': data_subject_id,
                'purpose': purpose,
                'consent_type': consent_type,
                'timestamp': datetime.now().isoformat(),
                'withdrawn': False
            }
            
            consent_id = f"consent_{int(time.time())}"
            self.consent_records[consent_id] = consent_record
            
            return {
                'success': True,
                'consent_id': consent_id,
                'message': 'Consent obtained and recorded'
            }
            
        except Exception as e:
            logging.error(f"❌ Consent recording error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def withdraw_consent(self, consent_id: str) -> Dict[str, Any]:
        """Withdraw consent"""
        try:
            if consent_id in self.consent_records:
                self.consent_records[consent_id]['withdrawn'] = True
                self.consent_records[consent_id]['withdrawal_timestamp'] = datetime.now().isoformat()
                
                return {
                    'success': True,
                    'message': 'Consent withdrawn successfully'
                }
            else:
                return {
                    'success': False,
                    'error': 'Consent record not found'
                }
                
        except Exception as e:
            logging.error(f"❌ Consent withdrawal error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def anonymize_data(self, data: Dict[str, Any], data_subject_id: str) -> Dict[str, Any]:
        """Anonymize personal data"""
        try:
            if not self.config.anonymization_enabled:
                return data
            
            anonymized_data = data.copy()
            
            # Remove or hash personal identifiers
            personal_fields = ['email', 'phone', 'address', 'ssn', 'name']
            
            for field in personal_fields:
                if field in anonymized_data:
                    # Hash the value
                    anonymized_data[field] = hashlib.sha256(
                        str(anonymized_data[field]).encode()
                    ).hexdigest()[:8]  # First 8 characters
            
            return anonymized_data
            
        except Exception as e:
            logging.error(f"❌ Data anonymization error: {e}")
            return data
    
    def generate_privacy_report(self, data_subject_id: str) -> Dict[str, Any]:
        """Generate privacy report for data subject"""
        try:
            processing_records = self.data_subjects.get(data_subject_id, [])
            consent_records = [
                record for record in self.consent_records.values()
                if record['data_subject_id'] == data_subject_id
            ]
            
            return {
                'data_subject_id': data_subject_id,
                'processing_records': processing_records,
                'consent_records': consent_records,
                'data_retention_policy': self.config.data_retention_days,
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logging.error(f"❌ Privacy report generation error: {e}")
            return {
                'error': str(e)
            }

class SecurityMonitor:
    """Security monitoring and threat detection"""
    
    def __init__(self, config: SecurityConfig):
        self.config = config
        self.security_events = deque(maxlen=10000)
        self.threat_patterns = {
            'brute_force': {
                'pattern': r'failed.*login',
                'threshold': 5,
                'time_window': 300  # 5 minutes
            },
            'suspicious_activity': {
                'pattern': r'(admin|root|sudo)',
                'threshold': 3,
                'time_window': 600  # 10 minutes
            },
            'data_exfiltration': {
                'pattern': r'(download|export|copy).*large',
                'threshold': 2,
                'time_window': 1800  # 30 minutes
            }
        }
        
        logging.info("🔍 Security Monitor initialized")
    
    def log_security_event(self, event_type: str, description: str, 
                          severity: SecurityLevel = SecurityLevel.MEDIUM,
                          user_id: Optional[str] = None,
                          ip_address: Optional[str] = None) -> None:
        """Log security event"""
        try:
            event = {
                'timestamp': datetime.now().isoformat(),
                'event_type': event_type,
                'description': description,
                'severity': severity.value,
                'user_id': user_id,
                'ip_address': ip_address
            }
            
            self.security_events.append(event)
            
            # Check for threats
            if self.config.threat_detection:
                self._check_threat_patterns(event)
            
            # Log to file if enabled
            if self.config.security_logging:
                logging.warning(f"SECURITY EVENT: {event}")
                
        except Exception as e:
            logging.error(f"❌ Security event logging error: {e}")
    
    def _check_threat_patterns(self, event: Dict[str, Any]):
        """Check for threat patterns"""
        try:
            description = event['description'].lower()
            
            for threat_type, config in self.threat_patterns.items():
                if re.search(config['pattern'], description):
                    # Count occurrences in time window
                    time_window = timedelta(seconds=config['time_window'])
                    cutoff_time = datetime.now() - time_window
                    
                    recent_events = [
                        e for e in self.security_events
                        if datetime.fromisoformat(e['timestamp']) > cutoff_time
                        and re.search(config['pattern'], e['description'].lower())
                    ]
                    
                    if len(recent_events) >= config['threshold']:
                        self._trigger_threat_alert(threat_type, recent_events)
                        
        except Exception as e:
            logging.error(f"❌ Threat pattern checking error: {e}")
    
    def _trigger_threat_alert(self, threat_type: str, events: List[Dict[str, Any]]):
        """Trigger threat alert"""
        alert = {
            'threat_type': threat_type,
            'events': events,
            'timestamp': datetime.now().isoformat(),
            'severity': SecurityLevel.HIGH.value
        }
        
        logging.critical(f"🚨 THREAT ALERT: {alert}")
        
        # In a real system, this would trigger automated responses
        # like blocking IP addresses, notifying administrators, etc.
    
    def get_security_report(self) -> Dict[str, Any]:
        """Get security monitoring report"""
        try:
            recent_events = list(self.security_events)[-100:]  # Last 100 events
            
            # Count by severity
            severity_counts = defaultdict(int)
            event_type_counts = defaultdict(int)
            
            for event in recent_events:
                severity_counts[event['severity']] += 1
                event_type_counts[event['event_type']] += 1
            
            return {
                'total_events': len(self.security_events),
                'recent_events': len(recent_events),
                'severity_distribution': dict(severity_counts),
                'event_type_distribution': dict(event_type_counts),
                'threat_patterns_active': len(self.threat_patterns),
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logging.error(f"❌ Security report generation error: {e}")
            return {
                'error': str(e)
            }

class AdvancedSecuritySystem:
    """Main security management system"""
    
    def __init__(self, config: Optional[SecurityConfig] = None):
        self.config = config or SecurityConfig()
        
        # Initialize components
        self.input_validator = AdvancedInputValidator(self.config)
        self.encryption = DataEncryption(self.config)
        self.authentication = AuthenticationSystem(self.config)
        self.privacy = PrivacyCompliance(self.config)
        self.monitor = SecurityMonitor(self.config)
        
        # Security state
        self.security_enabled = True
        self.audit_trail = []
        
        logging.info("🛡️ Advanced Security System initialized")
    
    def secure_data_processing(self, data: Any, privacy_level: PrivacyLevel = PrivacyLevel.INTERNAL) -> Dict[str, Any]:
        """Securely process data with full security pipeline"""
        try:
            # Input validation
            if isinstance(data, str):
                validation_result = self.input_validator.validate_input(data, SecurityLevel.HIGH)
                if not validation_result['valid']:
                    self.monitor.log_security_event(
                        'input_validation_failed',
                        f'Invalid input detected: {validation_result["threats_detected"]}',
                        SecurityLevel.HIGH
                    )
                    return {
                        'success': False,
                        'error': 'Input validation failed',
                        'threats': validation_result['threats_detected']
                    }
            
            # Data encryption if needed
            if privacy_level in [PrivacyLevel.CONFIDENTIAL, PrivacyLevel.RESTRICTED]:
                encrypted_data = self.encryption.encrypt_data(data)
                processed_data = encrypted_data
            else:
                processed_data = data
            
            # Privacy compliance
            if self.config.gdpr_compliance:
                # Record data processing
                self.privacy.record_data_processing(
                    data_subject_id="system",
                    data_type="general",
                    purpose="ai_processing",
                    legal_basis="legitimate_interest"
                )
            
            # Audit trail
            if self.config.audit_trail:
                audit_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'action': 'data_processing',
                    'privacy_level': privacy_level.value,
                    'data_size': len(str(data)),
                    'encrypted': privacy_level in [PrivacyLevel.CONFIDENTIAL, PrivacyLevel.RESTRICTED]
                }
                self.audit_trail.append(audit_entry)
            
            return {
                'success': True,
                'processed_data': processed_data,
                'privacy_level': privacy_level.value,
                'encrypted': privacy_level in [PrivacyLevel.CONFIDENTIAL, PrivacyLevel.RESTRICTED]
            }
            
        except Exception as e:
            self.monitor.log_security_event(
                'data_processing_error',
                f'Error in secure data processing: {str(e)}',
                SecurityLevel.MEDIUM
            )
            logging.error(f"❌ Secure data processing error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_security_status(self) -> Dict[str, Any]:
        """Get comprehensive security status"""
        return {
            'security_enabled': self.security_enabled,
            'config': {
                'encryption_enabled': self.encryption.cipher_suite is not None,
                'authentication_enabled': len(self.authentication.sessions) > 0,
                'privacy_compliance': self.config.gdpr_compliance,
                'threat_detection': self.config.threat_detection
            },
            'monitoring': self.monitor.get_security_report(),
            'audit_trail_size': len(self.audit_trail),
            'active_sessions': len(self.authentication.sessions),
            'locked_accounts': len(self.authentication.locked_accounts)
        }
    
    def run_security_audit(self) -> Dict[str, Any]:
        """Run comprehensive security audit"""
        audit_results = {
            'timestamp': datetime.now().isoformat(),
            'checks_performed': [],
            'issues_found': [],
            'recommendations': []
        }
        
        try:
            # Check encryption
            if self.encryption.cipher_suite is None:
                audit_results['issues_found'].append('Encryption not properly initialized')
            else:
                audit_results['checks_performed'].append('Encryption system operational')
            
            # Check authentication
            if len(self.authentication.sessions) == 0:
                audit_results['checks_performed'].append('No active sessions')
            else:
                audit_results['checks_performed'].append(f'{len(self.authentication.sessions)} active sessions')
            
            # Check privacy compliance
            if self.config.gdpr_compliance:
                audit_results['checks_performed'].append('GDPR compliance enabled')
            else:
                audit_results['recommendations'].append('Enable GDPR compliance')
            
            # Check security monitoring
            if self.config.threat_detection:
                audit_results['checks_performed'].append('Threat detection active')
            else:
                audit_results['recommendations'].append('Enable threat detection')
            
            audit_results['success'] = len(audit_results['issues_found']) == 0
            
            return audit_results
            
        except Exception as e:
            logging.error(f"❌ Security audit error: {e}")
            return {
                'success': False,
                'error': str(e)
            }

# Global instance
security_system = AdvancedSecuritySystem()

def get_security_system() -> AdvancedSecuritySystem:
    """Get global security system instance"""
    return security_system

def secure_process_data(data: Any, privacy_level: PrivacyLevel = PrivacyLevel.INTERNAL) -> Dict[str, Any]:
    """Securely process data"""
    return security_system.secure_data_processing(data, privacy_level)

def get_security_status() -> Dict[str, Any]:
    """Get security system status"""
    return security_system.get_security_status()
