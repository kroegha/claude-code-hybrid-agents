#!/usr/bin/env python3
"""
Security Architect for Claude Code

Design comprehensive security architectures with threat modeling and defense-in-depth.
Implements STRIDE threat analysis, security patterns, and authentication/authorization design.

Usage:
    python security_architect.py ./app --feature authentication --output auth-security.json
    python security_architect.py ./app --feature payments --threat-model --output payment-threats.json
    python security_architect.py ./app --comprehensive --output full-security-arch.json
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional, Set, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum


class ThreatCategory(Enum):
    """STRIDE threat categories"""
    SPOOFING = "Spoofing Identity"
    TAMPERING = "Tampering with Data"
    REPUDIATION = "Repudiation"
    INFORMATION_DISCLOSURE = "Information Disclosure"
    DENIAL_OF_SERVICE = "Denial of Service"
    ELEVATION_OF_PRIVILEGE = "Elevation of Privilege"


class Severity(Enum):
    """Threat severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class Threat:
    """Represents a security threat"""
    category: str  # STRIDE category
    description: str
    severity: str
    likelihood: str  # high, medium, low
    impact: str  # high, medium, low
    risk_score: float  # 0-10
    attack_vector: str
    affected_assets: List[str]
    mitigations: List[str]
    implementation_notes: Optional[str] = None


@dataclass
class SecurityControl:
    """Security control or countermeasure"""
    name: str
    type: str  # preventive, detective, corrective
    description: str
    implementation: str
    technologies: List[str]
    cost: str  # low, medium, high
    effectiveness: str  # low, medium, high


@dataclass
class SecurityArchitecture:
    """Complete security architecture"""
    timestamp: str
    project_path: str
    feature: str

    # Threat Model
    threats: List[Threat]
    attack_surface: Dict[str, Any]
    risk_score: float

    # Architecture
    authentication: Dict[str, Any]
    authorization: Dict[str, Any]
    encryption: Dict[str, Any]
    data_protection: Dict[str, Any]
    api_security: Dict[str, Any]

    # Controls
    security_controls: List[SecurityControl]
    security_patterns: List[str]

    # Recommendations
    recommendations: List[Dict[str, Any]]

    # Diagrams (as structured data)
    data_flow_diagram: Optional[Dict[str, Any]] = None
    trust_boundaries: Optional[List[Dict[str, Any]]] = None


class SecurityArchitect:
    """
    Security architecture designer and threat modeler

    Capabilities:
    - STRIDE threat modeling
    - Security architecture design
    - Authentication/authorization patterns
    - Cryptography design
    - Defense-in-depth strategies
    """

    # Common threat patterns
    THREAT_PATTERNS = {
        'authentication': {
            ThreatCategory.SPOOFING: [
                {
                    'description': 'Attacker steals user credentials through phishing',
                    'severity': Severity.HIGH,
                    'likelihood': 'high',
                    'impact': 'high',
                    'attack_vector': 'Social engineering, phishing emails',
                    'mitigations': [
                        'Implement multi-factor authentication (MFA)',
                        'Security awareness training',
                        'Anti-phishing email filters',
                        'Password complexity requirements'
                    ]
                },
                {
                    'description': 'Brute force attack on login endpoint',
                    'severity': Severity.MEDIUM,
                    'likelihood': 'medium',
                    'impact': 'high',
                    'attack_vector': 'Automated brute force tools',
                    'mitigations': [
                        'Implement account lockout after failed attempts',
                        'Rate limiting on login endpoint',
                        'CAPTCHA after multiple failures',
                        'Monitor for brute force patterns'
                    ]
                }
            ],
            ThreatCategory.TAMPERING: [
                {
                    'description': 'JWT token manipulation to escalate privileges',
                    'severity': Severity.CRITICAL,
                    'likelihood': 'medium',
                    'impact': 'critical',
                    'attack_vector': 'JWT algorithm confusion, weak signing',
                    'mitigations': [
                        'Use strong signing algorithms (RS256, ES256)',
                        'Validate JWT signature server-side',
                        'Set proper token expiration',
                        'Include issuer and audience claims'
                    ]
                }
            ],
            ThreatCategory.REPUDIATION: [
                {
                    'description': 'User denies performing sensitive action',
                    'severity': Severity.MEDIUM,
                    'likelihood': 'low',
                    'impact': 'medium',
                    'attack_vector': 'Lack of audit trail',
                    'mitigations': [
                        'Implement comprehensive audit logging',
                        'Include timestamp and user context in logs',
                        'Use tamper-proof log storage',
                        'Digital signatures for critical operations'
                    ]
                }
            ],
            ThreatCategory.INFORMATION_DISCLOSURE: [
                {
                    'description': 'Session tokens exposed in URLs or logs',
                    'severity': Severity.HIGH,
                    'likelihood': 'medium',
                    'impact': 'high',
                    'attack_vector': 'URL sharing, log access',
                    'mitigations': [
                        'Use HTTP-only, Secure cookies for session tokens',
                        'Never include tokens in URLs',
                        'Sanitize logs to remove sensitive data',
                        'Encrypt logs containing sensitive information'
                    ]
                }
            ],
            ThreatCategory.DENIAL_OF_SERVICE: [
                {
                    'description': 'Authentication endpoint overload',
                    'severity': Severity.MEDIUM,
                    'likelihood': 'high',
                    'impact': 'medium',
                    'attack_vector': 'DDoS, resource exhaustion',
                    'mitigations': [
                        'Rate limiting per IP and user',
                        'CAPTCHA for suspicious traffic',
                        'CDN and DDoS protection',
                        'Resource quotas and connection limits'
                    ]
                }
            ],
            ThreatCategory.ELEVATION_OF_PRIVILEGE: [
                {
                    'description': 'Session fixation attack',
                    'severity': Severity.HIGH,
                    'likelihood': 'low',
                    'impact': 'critical',
                    'attack_vector': 'Forcing user to use attacker-controlled session ID',
                    'mitigations': [
                        'Regenerate session ID after authentication',
                        'Invalidate old sessions on login',
                        'Use secure session management',
                        'Implement session binding to IP/User-Agent'
                    ]
                }
            ]
        },
        'api': {
            ThreatCategory.SPOOFING: [
                {
                    'description': 'API key theft and reuse',
                    'severity': Severity.HIGH,
                    'likelihood': 'medium',
                    'impact': 'high',
                    'attack_vector': 'Key exposure in client code, logs',
                    'mitigations': [
                        'Use short-lived access tokens',
                        'Implement token rotation',
                        'Monitor for unusual API usage patterns',
                        'IP whitelisting for sensitive APIs'
                    ]
                }
            ],
            ThreatCategory.TAMPERING: [
                {
                    'description': 'Mass assignment vulnerability',
                    'severity': Severity.HIGH,
                    'likelihood': 'high',
                    'impact': 'high',
                    'attack_vector': 'Manipulating request parameters',
                    'mitigations': [
                        'Use explicit allow-lists for parameters',
                        'Implement proper input validation',
                        'Use DTOs with specific properties',
                        'Server-side validation for all inputs'
                    ]
                }
            ],
            ThreatCategory.INFORMATION_DISCLOSURE: [
                {
                    'description': 'Excessive data exposure in API responses',
                    'severity': Severity.MEDIUM,
                    'likelihood': 'high',
                    'impact': 'medium',
                    'attack_vector': 'Analyzing API responses',
                    'mitigations': [
                        'Implement response filtering',
                        'Return only necessary data',
                        'Use field-level permissions',
                        'Implement GraphQL query depth limits'
                    ]
                }
            ],
            ThreatCategory.DENIAL_OF_SERVICE: [
                {
                    'description': 'GraphQL query complexity attack',
                    'severity': Severity.HIGH,
                    'likelihood': 'medium',
                    'impact': 'high',
                    'attack_vector': 'Deeply nested or circular queries',
                    'mitigations': [
                        'Implement query complexity analysis',
                        'Set maximum query depth',
                        'Query cost limits',
                        'Rate limiting per user/API key'
                    ]
                }
            ],
            ThreatCategory.ELEVATION_OF_PRIVILEGE: [
                {
                    'description': 'IDOR (Insecure Direct Object Reference)',
                    'severity': Severity.CRITICAL,
                    'likelihood': 'high',
                    'impact': 'critical',
                    'attack_vector': 'Manipulating object IDs in requests',
                    'mitigations': [
                        'Implement authorization checks for all resources',
                        'Use UUIDs instead of sequential IDs',
                        'Validate resource ownership',
                        'Implement proper access control'
                    ]
                }
            ]
        },
        'data': {
            ThreatCategory.TAMPERING: [
                {
                    'description': 'Unauthorized data modification',
                    'severity': Severity.CRITICAL,
                    'likelihood': 'medium',
                    'impact': 'critical',
                    'attack_vector': 'SQL injection, NoSQL injection',
                    'mitigations': [
                        'Use parameterized queries',
                        'Implement ORM security patterns',
                        'Input validation and sanitization',
                        'Least privilege database access'
                    ]
                }
            ],
            ThreatCategory.INFORMATION_DISCLOSURE: [
                {
                    'description': 'Database backup exposure',
                    'severity': Severity.CRITICAL,
                    'likelihood': 'low',
                    'impact': 'critical',
                    'attack_vector': 'Misconfigured storage, unauthorized access',
                    'mitigations': [
                        'Encrypt database backups',
                        'Secure backup storage with access controls',
                        'Regular backup integrity checks',
                        'Monitor backup access'
                    ]
                },
                {
                    'description': 'PII exposure in logs or error messages',
                    'severity': Severity.HIGH,
                    'likelihood': 'high',
                    'impact': 'high',
                    'attack_vector': 'Log analysis, error message inspection',
                    'mitigations': [
                        'Sanitize logs to remove PII',
                        'Use generic error messages',
                        'Implement log access controls',
                        'Encrypt logs containing sensitive data'
                    ]
                }
            ]
        }
    }

    # Security patterns
    SECURITY_PATTERNS = {
        'authentication': {
            'password_hashing': {
                'pattern': 'Secure Password Storage',
                'description': 'Use bcrypt or Argon2 with appropriate work factors',
                'implementation': 'bcrypt with work factor 12+, Argon2id recommended',
                'technologies': ['bcrypt', 'argon2'],
                'example': 'await bcrypt.hash(password, 12)'
            },
            'jwt_best_practices': {
                'pattern': 'Secure JWT Implementation',
                'description': 'Use strong algorithms, short expiration, proper validation',
                'implementation': 'RS256/ES256, 15min access + refresh tokens',
                'technologies': ['jsonwebtoken', 'jose'],
                'example': 'jwt.sign(payload, privateKey, {algorithm: "RS256", expiresIn: "15m"})'
            },
            'oauth2_flow': {
                'pattern': 'OAuth 2.0 Authorization Code Flow',
                'description': 'Standard OAuth 2.0 with PKCE for public clients',
                'implementation': 'Authorization Code + PKCE, state parameter',
                'technologies': ['OAuth 2.0', 'OpenID Connect'],
                'example': 'Use authorization code flow with PKCE for SPAs'
            },
            'mfa': {
                'pattern': 'Multi-Factor Authentication',
                'description': 'Time-based OTP (TOTP) or SMS-based verification',
                'implementation': 'TOTP preferred (Google Authenticator, Authy)',
                'technologies': ['speakeasy', 'otplib', 'qrcode'],
                'example': 'Generate TOTP secret, validate user-provided token'
            }
        },
        'authorization': {
            'rbac': {
                'pattern': 'Role-Based Access Control',
                'description': 'Assign permissions through roles',
                'implementation': 'User → Roles → Permissions',
                'technologies': ['CASL', 'accesscontrol'],
                'example': 'Check user.hasRole("admin") && user.hasPermission("delete:users")'
            },
            'abac': {
                'pattern': 'Attribute-Based Access Control',
                'description': 'Policy-based access using attributes',
                'implementation': 'Evaluate policies based on user/resource/environment attributes',
                'technologies': ['CASL', 'oso'],
                'example': 'allow(user, "edit", document) if user.department == document.department'
            },
            'permission_middleware': {
                'pattern': 'Authorization Middleware',
                'description': 'Centralized permission checking',
                'implementation': 'Middleware validates permissions before controller',
                'technologies': ['Express middleware', 'NestJS guards'],
                'example': '@UseGuards(PermissionGuard("edit:users"))'
            }
        },
        'input_validation': {
            'schema_validation': {
                'pattern': 'Schema-Based Validation',
                'description': 'Validate all input against schemas',
                'implementation': 'Zod/Joi schemas for all endpoints',
                'technologies': ['zod', 'joi', 'class-validator'],
                'example': 'z.object({email: z.string().email(), age: z.number().min(18)})'
            },
            'sanitization': {
                'pattern': 'Input Sanitization',
                'description': 'Remove/escape dangerous characters',
                'implementation': 'DOMPurify for HTML, validator for strings',
                'technologies': ['DOMPurify', 'validator', 'xss'],
                'example': 'DOMPurify.sanitize(userInput)'
            }
        },
        'cryptography': {
            'encryption_at_rest': {
                'pattern': 'AES-256-GCM Encryption',
                'description': 'Encrypt sensitive data at rest',
                'implementation': 'AES-256-GCM with authenticated encryption',
                'technologies': ['crypto', 'node-forge'],
                'example': 'crypto.createCipheriv("aes-256-gcm", key, iv)'
            },
            'encryption_in_transit': {
                'pattern': 'TLS 1.2+ Only',
                'description': 'Enforce TLS for all communications',
                'implementation': 'TLS 1.2 minimum, prefer TLS 1.3',
                'technologies': ['HTTPS', 'TLS'],
                'example': 'tlsOptions: {minVersion: "TLSv1.2"}'
            },
            'key_management': {
                'pattern': 'Secure Key Management',
                'description': 'Use KMS for key storage and rotation',
                'implementation': 'AWS KMS, Azure Key Vault, HashiCorp Vault',
                'technologies': ['AWS KMS', 'Azure Key Vault', 'Vault'],
                'example': 'Store keys in KMS, rotate every 90 days'
            }
        }
    }

    def __init__(self, project_path: str, context: Optional[Dict[str, Any]] = None):
        """Initialize security architect"""
        self.project_path = Path(project_path)
        self.context = context or {}

    def _calculate_risk_score(self, likelihood: str, impact: str) -> float:
        """Calculate risk score from likelihood and impact"""
        likelihood_values = {'low': 1, 'medium': 2, 'high': 3}
        impact_values = {'low': 1, 'medium': 2, 'high': 3, 'critical': 4}

        l_score = likelihood_values.get(likelihood, 2)
        i_score = impact_values.get(impact, 2)

        # Risk = Likelihood × Impact, normalized to 0-10
        risk = (l_score * i_score) / 1.2

        return round(min(10, risk), 1)

    def perform_threat_modeling(self, feature: str) -> Tuple[List[Threat], float]:
        """
        Perform STRIDE threat modeling for a feature

        Args:
            feature: Feature to threat model (authentication, api, data, payments, etc.)

        Returns:
            List of threats and overall risk score
        """
        threats = []

        # Get relevant threat patterns
        feature_patterns = self.THREAT_PATTERNS.get(feature, {})

        for category, threat_list in feature_patterns.items():
            for threat_data in threat_list:
                risk_score = self._calculate_risk_score(
                    threat_data['likelihood'],
                    threat_data['impact']
                )

                threat = Threat(
                    category=category.value,
                    description=threat_data['description'],
                    severity=threat_data['severity'].value,
                    likelihood=threat_data['likelihood'],
                    impact=threat_data['impact'],
                    risk_score=risk_score,
                    attack_vector=threat_data['attack_vector'],
                    affected_assets=[feature],
                    mitigations=threat_data['mitigations']
                )
                threats.append(threat)

        # Calculate overall risk score (average of threat scores)
        if threats:
            overall_risk = sum(t.risk_score for t in threats) / len(threats)
        else:
            overall_risk = 0.0

        # Sort by risk score
        threats.sort(key=lambda t: t.risk_score, reverse=True)

        return threats, round(overall_risk, 1)

    def analyze_attack_surface(self, feature: str) -> Dict[str, Any]:
        """Analyze attack surface for a feature"""
        attack_surface = {
            'feature': feature,
            'entry_points': [],
            'trust_boundaries': [],
            'data_flows': [],
            'external_dependencies': []
        }

        # Feature-specific attack surface analysis
        if feature == 'authentication':
            attack_surface['entry_points'] = [
                'Login endpoint (/api/auth/login)',
                'Registration endpoint (/api/auth/register)',
                'Password reset endpoint (/api/auth/reset-password)',
                'OAuth callback endpoints (/api/auth/oauth/callback)',
                'Session management endpoints'
            ]
            attack_surface['trust_boundaries'] = [
                'Client → Server (HTTPS)',
                'Server → Database',
                'Server → OAuth Provider',
                'Server → Email Service'
            ]
            attack_surface['external_dependencies'] = [
                'OAuth providers (Google, GitHub)',
                'Email service (SendGrid, SES)',
                'SMS service for MFA'
            ]

        elif feature == 'api':
            attack_surface['entry_points'] = [
                'REST API endpoints',
                'GraphQL endpoint',
                'WebSocket connections',
                'File upload endpoints'
            ]
            attack_surface['trust_boundaries'] = [
                'Client → API Gateway',
                'API Gateway → Microservices',
                'Service → Service communication',
                'Service → Database'
            ]
            attack_surface['external_dependencies'] = [
                'Third-party APIs',
                'Payment processors',
                'Analytics services'
            ]

        elif feature == 'data':
            attack_surface['entry_points'] = [
                'Database query endpoints',
                'Data export endpoints',
                'Backup/restore endpoints',
                'Admin data management'
            ]
            attack_surface['trust_boundaries'] = [
                'Application → Database',
                'Database → Backup storage',
                'Admin panel → Database'
            ]

        return attack_surface

    def design_authentication_architecture(self) -> Dict[str, Any]:
        """Design authentication architecture"""
        return {
            'primary_mechanism': 'JWT with refresh tokens',
            'password_hashing': {
                'algorithm': 'bcrypt',
                'work_factor': 12,
                'alternative': 'Argon2id (recommended for new systems)'
            },
            'session_management': {
                'access_token_lifetime': '15 minutes',
                'refresh_token_lifetime': '7 days',
                'storage': 'HTTP-only, Secure, SameSite cookies',
                'rotation': 'Rotate refresh token on use'
            },
            'multi_factor_authentication': {
                'enabled': True,
                'methods': ['TOTP (Google Authenticator)', 'SMS (backup)'],
                'enforcement': 'Required for admin roles, optional for users'
            },
            'oauth_integration': {
                'providers': ['Google', 'GitHub', 'Microsoft'],
                'flow': 'Authorization Code with PKCE',
                'scopes': ['openid', 'profile', 'email']
            },
            'security_measures': {
                'rate_limiting': '5 attempts per minute per IP',
                'account_lockout': 'After 5 failed attempts for 15 minutes',
                'password_policy': {
                    'min_length': 12,
                    'require_uppercase': True,
                    'require_lowercase': True,
                    'require_numbers': True,
                    'require_special': True,
                    'password_history': 5
                },
                'session_invalidation': 'On password change, logout, suspicious activity'
            }
        }

    def design_authorization_architecture(self) -> Dict[str, Any]:
        """Design authorization architecture"""
        return {
            'model': 'RBAC (Role-Based Access Control)',
            'roles': [
                {
                    'name': 'admin',
                    'description': 'Full system access',
                    'permissions': ['*']
                },
                {
                    'name': 'user',
                    'description': 'Standard user access',
                    'permissions': ['read:own', 'write:own', 'delete:own']
                },
                {
                    'name': 'moderator',
                    'description': 'Content moderation access',
                    'permissions': ['read:all', 'moderate:content', 'ban:users']
                }
            ],
            'permission_format': 'action:resource:scope',
            'implementation': {
                'library': 'CASL or custom middleware',
                'storage': 'Database with user_roles and role_permissions tables',
                'caching': 'Redis cache for permissions (TTL: 5 minutes)'
            },
            'security_measures': {
                'principle': 'Least privilege by default',
                'validation': 'Check permissions on every request',
                'separation_of_duties': 'Critical operations require multiple roles',
                'audit_logging': 'Log all authorization decisions'
            },
            'advanced_features': {
                'resource_based': 'Check ownership for user resources',
                'time_based': 'Temporary elevated permissions',
                'context_based': 'IP/location-based restrictions for sensitive operations'
            }
        }

    def design_encryption_architecture(self) -> Dict[str, Any]:
        """Design encryption architecture"""
        return {
            'encryption_at_rest': {
                'algorithm': 'AES-256-GCM',
                'key_size': 256,
                'mode': 'GCM (Galois/Counter Mode)',
                'use_cases': [
                    'PII in database',
                    'File storage',
                    'Backup files',
                    'Database backups'
                ],
                'implementation': 'Field-level encryption for sensitive columns'
            },
            'encryption_in_transit': {
                'protocol': 'TLS 1.3 (fallback to TLS 1.2)',
                'cipher_suites': [
                    'TLS_AES_256_GCM_SHA384',
                    'TLS_CHACHA20_POLY1305_SHA256',
                    'TLS_AES_128_GCM_SHA256'
                ],
                'certificate': 'Let\'s Encrypt or commercial CA',
                'hsts': 'Strict-Transport-Security: max-age=31536000; includeSubDomains',
                'perfect_forward_secrecy': True
            },
            'key_management': {
                'service': 'AWS KMS / Azure Key Vault / HashiCorp Vault',
                'key_rotation': 'Every 90 days automatic',
                'key_hierarchy': {
                    'master_key': 'Stored in KMS',
                    'data_keys': 'Generated from master, used for encryption',
                    'key_versioning': 'Support multiple key versions for decryption'
                },
                'access_control': 'IAM policies, least privilege'
            },
            'hashing': {
                'passwords': 'bcrypt (work factor 12) or Argon2id',
                'data_integrity': 'SHA-256 or BLAKE2',
                'message_authentication': 'HMAC-SHA256'
            }
        }

    def design_data_protection(self) -> Dict[str, Any]:
        """Design data protection architecture"""
        return {
            'data_classification': {
                'public': 'No special protection',
                'internal': 'Access control required',
                'confidential': 'Encryption + access control',
                'restricted': 'Strong encryption + MFA + audit logging'
            },
            'pii_protection': {
                'identification': 'Automated PII detection in code reviews',
                'storage': 'Encrypted at rest, field-level encryption',
                'transmission': 'TLS 1.2+ only',
                'retention': 'Data retention policies, automatic deletion',
                'access_logging': 'Log all PII access with user context',
                'masking': 'Mask PII in logs, non-production environments'
            },
            'gdpr_compliance': {
                'right_to_access': 'User data export API',
                'right_to_erasure': 'Data deletion workflow',
                'data_portability': 'Export in JSON format',
                'consent_management': 'Granular consent tracking',
                'breach_notification': '72-hour notification process'
            },
            'database_security': {
                'access_control': 'Least privilege, role-based',
                'encryption': 'Transparent data encryption (TDE)',
                'backup_encryption': 'Encrypted backups in secure storage',
                'audit_logging': 'Database activity monitoring',
                'connection_security': 'SSL/TLS for database connections'
            }
        }

    def design_api_security(self) -> Dict[str, Any]:
        """Design API security architecture"""
        return {
            'authentication': {
                'mechanism': 'API keys for service-to-service, JWT for user APIs',
                'api_key_format': 'Prefix + random (32 bytes)',
                'api_key_storage': 'Hashed in database',
                'rotation': 'Support key rotation without downtime'
            },
            'rate_limiting': {
                'global': '1000 requests per minute',
                'per_user': '100 requests per minute',
                'per_endpoint': 'Varies by sensitivity',
                'implementation': 'Redis-based rate limiter',
                'response': '429 Too Many Requests with Retry-After header'
            },
            'input_validation': {
                'schema_validation': 'Zod/Joi for all endpoints',
                'content_type': 'Validate Content-Type header',
                'request_size': 'Max 10MB for uploads, 1MB for JSON',
                'allow_list': 'Whitelist allowed fields',
                'sanitization': 'Sanitize all string inputs'
            },
            'output_security': {
                'response_filtering': 'Return only necessary fields',
                'error_handling': 'Generic error messages, detailed logs',
                'security_headers': {
                    'X-Content-Type-Options': 'nosniff',
                    'X-Frame-Options': 'DENY',
                    'Content-Security-Policy': "default-src 'self'",
                    'X-XSS-Protection': '1; mode=block'
                }
            },
            'cors': {
                'allowed_origins': 'Specific domains only',
                'allowed_methods': ['GET', 'POST', 'PUT', 'DELETE'],
                'allowed_headers': ['Content-Type', 'Authorization'],
                'credentials': True,
                'max_age': 3600
            },
            'versioning': {
                'strategy': 'URL versioning (/api/v1/)',
                'deprecation': 'Sunset header for deprecated versions',
                'support': 'Support N and N-1 versions'
            }
        }

    def generate_security_controls(self, threats: List[Threat]) -> List[SecurityControl]:
        """Generate security controls based on threats"""
        controls = []

        # Group mitigations from threats
        all_mitigations = set()
        for threat in threats:
            all_mitigations.update(threat.mitigations)

        # Convert mitigations to controls
        for mitigation in all_mitigations:
            if 'MFA' in mitigation or 'multi-factor' in mitigation.lower():
                controls.append(SecurityControl(
                    name='Multi-Factor Authentication',
                    type='preventive',
                    description='Implement TOTP-based MFA for all users',
                    implementation='Use speakeasy library for TOTP generation',
                    technologies=['speakeasy', 'qrcode'],
                    cost='medium',
                    effectiveness='high'
                ))
            elif 'rate limit' in mitigation.lower():
                controls.append(SecurityControl(
                    name='API Rate Limiting',
                    type='preventive',
                    description='Limit requests per user/IP to prevent abuse',
                    implementation='Redis-based rate limiter with sliding window',
                    technologies=['Redis', 'express-rate-limit'],
                    cost='low',
                    effectiveness='high'
                ))
            elif 'audit log' in mitigation.lower():
                controls.append(SecurityControl(
                    name='Security Audit Logging',
                    type='detective',
                    description='Log all security-relevant events',
                    implementation='Structured logging to centralized log management',
                    technologies=['Winston', 'ELK Stack', 'CloudWatch'],
                    cost='medium',
                    effectiveness='medium'
                ))

        # Deduplicate by name
        seen_names = set()
        unique_controls = []
        for control in controls:
            if control.name not in seen_names:
                seen_names.add(control.name)
                unique_controls.append(control)

        return unique_controls

    def generate_recommendations(
        self,
        threats: List[Threat],
        risk_score: float
    ) -> List[Dict[str, Any]]:
        """Generate security recommendations"""
        recommendations = []

        # High-risk threats
        critical_threats = [t for t in threats if t.severity == 'critical']
        if critical_threats:
            recommendations.append({
                'priority': 'critical',
                'category': 'threat_mitigation',
                'title': f'Address {len(critical_threats)} Critical Threats',
                'description': f'Implement mitigations for critical threats: {", ".join(t.description[:50] for t in critical_threats[:3])}',
                'action_items': [m for t in critical_threats for m in t.mitigations[:2]]
            })

        # Overall risk
        if risk_score >= 7.0:
            recommendations.append({
                'priority': 'high',
                'category': 'risk_reduction',
                'title': 'High Overall Risk Score',
                'description': f'Overall risk score is {risk_score}/10. Implement defense-in-depth.',
                'action_items': [
                    'Review and implement all critical mitigations',
                    'Conduct security architecture review',
                    'Implement security monitoring and alerting',
                    'Schedule penetration testing'
                ]
            })

        # Authentication recommendations
        recommendations.append({
            'priority': 'high',
            'category': 'authentication',
            'title': 'Implement Secure Authentication',
            'description': 'Follow authentication best practices',
            'action_items': [
                'Use bcrypt/Argon2 for password hashing (work factor 12+)',
                'Implement MFA for all users',
                'Use short-lived JWT access tokens (15 min)',
                'Implement refresh token rotation'
            ]
        })

        # Authorization recommendations
        recommendations.append({
            'priority': 'medium',
            'category': 'authorization',
            'title': 'Implement Proper Authorization',
            'description': 'Enforce least privilege and validate all access',
            'action_items': [
                'Implement RBAC or ABAC',
                'Validate authorization on every request',
                'Check resource ownership for user data',
                'Audit log authorization decisions'
            ]
        })

        # Input validation
        recommendations.append({
            'priority': 'high',
            'category': 'input_validation',
            'title': 'Comprehensive Input Validation',
            'description': 'Validate and sanitize all user input',
            'action_items': [
                'Use schema validation (Zod/Joi) for all endpoints',
                'Implement allow-lists for parameters',
                'Sanitize HTML input with DOMPurify',
                'Validate file uploads (type, size, content)'
            ]
        })

        return recommendations

    def design_security_architecture(
        self,
        feature: str,
        threat_model: bool = False,
        comprehensive: bool = False
    ) -> SecurityArchitecture:
        """
        Design comprehensive security architecture

        Args:
            feature: Feature to design security for
            threat_model: Include threat modeling
            comprehensive: Include all security aspects

        Returns:
            Complete security architecture
        """
        # Perform threat modeling
        threats = []
        risk_score = 0.0
        attack_surface = {}

        if threat_model or comprehensive:
            threats, risk_score = self.perform_threat_modeling(feature)
            attack_surface = self.analyze_attack_surface(feature)

        # Design architecture components
        authentication = self.design_authentication_architecture()
        authorization = self.design_authorization_architecture()
        encryption = self.design_encryption_architecture()
        data_protection = self.design_data_protection()
        api_security = self.design_api_security()

        # Generate controls and recommendations
        security_controls = self.generate_security_controls(threats)
        security_patterns = list(self.SECURITY_PATTERNS.get(feature, {}).keys())
        recommendations = self.generate_recommendations(threats, risk_score)

        # Create architecture
        architecture = SecurityArchitecture(
            timestamp=datetime.utcnow().isoformat(),
            project_path=str(self.project_path),
            feature=feature,
            threats=threats,
            attack_surface=attack_surface,
            risk_score=risk_score,
            authentication=authentication,
            authorization=authorization,
            encryption=encryption,
            data_protection=data_protection,
            api_security=api_security,
            security_controls=security_controls,
            security_patterns=security_patterns,
            recommendations=recommendations
        )

        return architecture


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Security Architect - Design security architectures with threat modeling'
    )
    parser.add_argument('project_path', help='Path to project directory')
    parser.add_argument('--feature', default='authentication', help='Feature to secure (authentication, api, data, payments)')
    parser.add_argument('--threat-model', action='store_true', help='Include threat modeling')
    parser.add_argument('--comprehensive', action='store_true', help='Comprehensive security architecture')
    parser.add_argument('--output', help='Output file path (JSON)')
    parser.add_argument('--context', help='Context file (JSON)')

    args = parser.parse_args()

    # Load context if provided
    context = None
    if args.context:
        with open(args.context) as f:
            context = json.load(f)

    # Create architect
    architect = SecurityArchitect(args.project_path, context)

    # Design security architecture
    architecture = architect.design_security_architecture(
        feature=args.feature,
        threat_model=args.threat_model,
        comprehensive=args.comprehensive
    )

    # Output results
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(json.dumps(asdict(architecture), indent=2, default=str))
        print(f"Security architecture written to {output_path}")
    else:
        # Print summary
        print(f"\n{'='*80}")
        print(f"Security Architecture - {architecture.feature}")
        print(f"{'='*80}\n")
        print(f"Overall Risk Score: {architecture.risk_score}/10")
        print(f"Threats Identified: {len(architecture.threats)}")

        if architecture.threats:
            print(f"\n{'='*80}")
            print(f"Top Threats (STRIDE)")
            print(f"{'='*80}\n")

            for threat in architecture.threats[:5]:
                print(f"{threat.category} - {threat.severity.upper()}")
                print(f"  {threat.description}")
                print(f"  Risk Score: {threat.risk_score}/10")
                print(f"  Attack Vector: {threat.attack_vector}")
                print(f"  Mitigations:")
                for mitigation in threat.mitigations[:3]:
                    print(f"    - {mitigation}")
                print()

        print(f"{'='*80}")
        print(f"Security Controls")
        print(f"{'='*80}\n")

        for control in architecture.security_controls[:5]:
            print(f"{control.name} ({control.type})")
            print(f"  {control.description}")
            print(f"  Technologies: {', '.join(control.technologies)}")
            print(f"  Cost: {control.cost} | Effectiveness: {control.effectiveness}")
            print()

        print(f"{'='*80}")
        print(f"Recommendations")
        print(f"{'='*80}\n")

        for rec in architecture.recommendations:
            emoji = {'critical': '🚨', 'high': '⚠️', 'medium': '📋', 'low': 'ℹ️'}.get(rec['priority'], '•')
            print(f"{emoji} **{rec['priority'].upper()}** - {rec['title']}")
            print(f"  {rec['description']}")
            print(f"  Action Items:")
            for item in rec['action_items'][:3]:
                print(f"    - {item}")
            print()


if __name__ == '__main__':
    main()
