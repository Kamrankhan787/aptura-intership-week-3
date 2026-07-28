"""
User Domain Entity.
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class User:
    """Represents an authenticated user in the system."""
    user_id: Optional[int]
    username: str
    password_hash: str
    role: str  # 'Administrator', 'HR Manager', 'Employee'
    email: Optional[str] = None
    is_active: bool = True
    last_login: Optional[str] = None
    created_at: Optional[str] = None

    def is_admin(self) -> bool:
        return self.role == "Administrator"

    def is_hr(self) -> bool:
        return self.role in ("Administrator", "HR Manager")
