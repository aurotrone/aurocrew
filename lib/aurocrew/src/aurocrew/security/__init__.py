"""
Aurocrew security module.

This module provides security-related functionality for Aurocrew, including:
- Fingerprinting for component identity and tracking
- Security configuration for controlling access and permissions
- Future: authentication, scoping, and delegation mechanisms
"""

from aurocrew.security.fingerprint import Fingerprint
from aurocrew.security.security_config import SecurityConfig


__all__ = ["Fingerprint", "SecurityConfig"]
