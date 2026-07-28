"""
AuditLog Entity Model.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class AuditLog:
    """Represents a system audit log entry."""
    log_id: Optional[int]
    action: str
    module: str
    user_id: Optional[int] = None
    username: Optional[str] = "system"
    details: Optional[str] = None
    ip_address: str = "127.0.0.1"
    created_at: Optional[str] = None
