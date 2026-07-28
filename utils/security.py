"""
Security Subsystem: Password Hashing, Input Sanitization, and Validation.
"""

import re
import secrets
import bcrypt
from utils.exceptions import ValidationException

class SecurityUtils:
    """Enterprise Security Utilities using bcrypt hashing and regex validation."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hashes a plaintext password using bcrypt with a random salt."""
        if not password or len(password) < 6:
            raise ValidationException("Password must be at least 6 characters long.")
        
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verifies a plaintext password against a stored bcrypt hash."""
        if not plain_password or not hashed_password:
            return False
        try:
            return bcrypt.checkpw(
                plain_password.encode("utf-8"),
                hashed_password.encode("utf-8")
            )
        except Exception:
            return False

    @staticmethod
    def generate_session_token(length: int = 32) -> str:
        """Generates a cryptographically secure hex session token."""
        return secrets.token_hex(length)

    @staticmethod
    def validate_email(email: str) -> bool:
        """Validates standard email format."""
        if not email:
            return False
        pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        return bool(re.match(pattern, email.strip()))

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Validates phone number format (digits, optional leading +, spaces/hyphens)."""
        if not phone:
            return False
        pattern = r"^\+?[0-9\s\-]{7,15}$"
        return bool(re.match(pattern, phone.strip()))

    @staticmethod
    def sanitize_input(text: str) -> str:
        """Sanitizes user input by stripping leading/trailing whitespace and control chars."""
        if text is None:
            return ""
        # Strip ASCII control characters except newline/tab
        sanitized = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", str(text))
        return sanitized.strip()

    @staticmethod
    def validate_employee_id(emp_id: str) -> bool:
        """Validates Employee ID format (alphanumeric, e.g., EMP-001 or EMP100)."""
        if not emp_id:
            return False
        pattern = r"^[A-Za-z0-9\-]{3,20}$"
        return bool(re.match(pattern, emp_id.strip()))

    @staticmethod
    def validate_salary(salary_amount: float) -> bool:
        """Ensures salary is a positive numeric float/int."""
        try:
            val = float(salary_amount)
            return val >= 0.0
        except (ValueError, TypeError):
            return False
