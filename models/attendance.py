"""
Attendance Domain Entity.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class Attendance:
    """Represents daily attendance log for an employee."""
    attendance_id: Optional[int]
    employee_id: int
    attendance_date: str
    status: str  # Present, Late, Early Leave, Half Day, Absent, On Leave
    check_in_time: Optional[str] = None
    check_out_time: Optional[str] = None
    total_hours: float = 0.0
    overtime_hours: float = 0.0
    notes: Optional[str] = None
    employee_name: Optional[str] = None
    emp_code: Optional[str] = None
    created_at: Optional[str] = None
