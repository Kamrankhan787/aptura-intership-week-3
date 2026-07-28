"""
Integration tests for Database Repositories.
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.seed import seed_database
from repositories.user_repository import UserRepository
from repositories.employee_repository import EmployeeRepository
from repositories.attendance_repository import AttendanceRepository
from repositories.payroll_repository import PayrollRepository

@pytest.fixture(autouse=True)
def setup_test_db():
    seed_database()

def test_user_repository():
    user_repo = UserRepository()
    admin_user = user_repo.get_by_username("admin")
    
    assert admin_user is not None
    assert admin_user.role == "Administrator"
    assert admin_user.is_admin() is True

def test_employee_repository():
    emp_repo = EmployeeRepository()
    emp = emp_repo.get_by_code("EMP-001")
    
    assert emp is not None
    assert emp.first_name == "John"
    assert emp.full_name == "John Doe"
    assert emp.basic_salary == 8500.0

def test_attendance_repository():
    att_repo = AttendanceRepository()
    records = att_repo.get_all()
    
    assert len(records) > 0
    assert records[0].attendance_id is not None

def test_payroll_repository():
    payroll_repo = PayrollRepository()
    records = payroll_repo.get_all()
    
    assert len(records) > 0
    assert records[0].gross_salary > 0
