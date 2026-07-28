"""
Department Entity Model.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class Department:
    """Represents an organizational department."""
    department_id: Optional[int]
    name: str
    code: str
    description: Optional[str] = None
    created_at: Optional[str] = None
