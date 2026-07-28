"""
Payroll Domain Entity.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class Payroll:
    """Represents a monthly payroll ledger entry for an employee."""
    payroll_id: Optional[int]
    employee_id: int
    pay_period_month: int
    pay_period_year: int
    basic_salary: float
    overtime_pay: float
    bonus: float
    allowance: float
    gross_salary: float
    tax_deduction: float
    late_deduction: float
    leave_deduction: float
    other_deductions: float
    total_deductions: float
    net_salary: float
    status: str = "Draft"  # Draft, Processed, Paid
    employee_name: Optional[str] = None
    emp_code: Optional[str] = None
    department_name: Optional[str] = None
    processed_at: Optional[str] = None
    paid_at: Optional[str] = None
    created_at: Optional[str] = None
