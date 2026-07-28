"""
Unit tests for SecurityUtils (bcrypt hashing, verification, input validation).
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.security import SecurityUtils
from utils.exceptions import ValidationException

def test_hash_and_verify_password():
    password = "AdminSecretPassword123!"
    hashed = SecurityUtils.hash_password(password)
    
    assert hashed != password
    assert SecurityUtils.verify_password(password, hashed) is True
    assert SecurityUtils.verify_password("WrongPassword", hashed) is False

def test_short_password_validation():
    with pytest.raises(ValidationException):
        SecurityUtils.hash_password("123")

def test_email_validation():
    assert SecurityUtils.validate_email("user@enterprise.com") is True
    assert SecurityUtils.validate_email("invalid-email") is False
    assert SecurityUtils.validate_email("") is False

def test_phone_validation():
    assert SecurityUtils.validate_phone("+1-555-0192") is True
    assert SecurityUtils.validate_phone("5551234567") is True
    assert SecurityUtils.validate_phone("abc") is False

def test_sanitize_input():
    dirty = "   Clean text \x00 with control chars  \x07  "
    sanitized = SecurityUtils.sanitize_input(dirty)
    assert sanitized == "Clean text  with control chars"
