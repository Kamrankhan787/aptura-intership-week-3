"""
Employee Domain Entity.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class Employee:
    """Represents an employee record in the organization."""
    employee_id: Optional[int]
    emp_code: str
    first_name: str
    last_name: str
    email: str
    phone: str
    designation: str
    basic_salary: float
    hourly_rate: float
    date_of_joining: str
    user_id: Optional[int] = None
    department_id: Optional[int] = None
    department_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    status: str = "Active"  # Active, On Leave, Terminated, Resigned
    picture_path: Optional[str] = None
    document_path: Optional[str] = None
    created_at: Optional[str] = None

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
