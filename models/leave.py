"""
Leave Domain Entity.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class Leave:
    """Represents a leave request or approved leave record."""
    leave_id: Optional[int]
    employee_id: int
    leave_type: str  # Sick Leave, Annual Leave, Casual Leave, Emergency Leave
    start_date: str
    end_date: str
    total_days: int
    reason: str
    status: str = "Pending"  # Pending, Approved, Rejected
    approved_by: Optional[int] = None
    manager_note: Optional[str] = None
    employee_name: Optional[str] = None
    emp_code: Optional[str] = None
    applied_at: Optional[str] = None
