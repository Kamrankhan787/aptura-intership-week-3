"""
Unit tests for PayrollService — tax brackets, payroll calculation, and batch generation.
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.seed import seed_database
from services.payroll_service import PayrollService
from services.auth_service import session_manager, AuthService
from utils.exceptions import DuplicateRecordException

@pytest.fixture(autouse=True)
def setup():
    seed_database()
    session_manager.clear_session()
    AuthService().login("admin", "Admin@123")

# ── Tax Bracket Tests ─────────────────────────────────────────────────────────

def test_tax_zero_income():
    tax = PayrollService.calculate_income_tax(0.0)
    assert tax == 0.0

def test_tax_low_income():
    # $1500 — below $2000 bracket → 0% tax
    tax = PayrollService.calculate_income_tax(1500.0)
    assert tax == 0.0

def test_tax_mid_bracket():
    # $3500 → $1500 at 8% = $120
    tax = PayrollService.calculate_income_tax(3500.0)
    assert tax == pytest.approx(120.0, abs=0.01)

def test_tax_high_income():
    # $12000 → full brackets up to $12k
    tax = PayrollService.calculate_income_tax(12000.0)
    # 0 + 240 + 600 + 360 = $1200
    assert tax == pytest.approx(1200.0, abs=0.01)

# ── Payroll Calculation Tests ─────────────────────────────────────────────────

def test_payroll_calculation_structure():
    """Ensures all payroll fields are present and mathematically correct."""
    from repositories.employee_repository import EmployeeRepository
    emp = EmployeeRepository().get_by_code("EMP-001")
    assert emp is not None

    service = PayrollService()
    result = service.calculate_payroll(emp.employee_id, month=6, year=2026)

    assert result["gross_salary"] == pytest.approx(
        result["basic_salary"] + result["allowance"] + result["overtime_pay"] + result["bonus"],
        abs=0.01
    )
    assert result["net_salary"] == pytest.approx(
        result["gross_salary"] - result["total_deductions"],
        abs=0.01
    )
    assert result["net_salary"] >= 0.0

def test_payroll_generates_and_saves():
    """End-to-end payroll generation for EMP-004."""
    from repositories.employee_repository import EmployeeRepository
    emp = EmployeeRepository().get_by_code("EMP-004")
    assert emp is not None

    service = PayrollService()
    # Use a month that has no existing record
    ok, msg, pay_id = service.generate_and_save_payroll(emp.employee_id, month=5, year=2026)

    assert ok is True
    assert pay_id > 0
    assert "Net Salary" in msg

def test_payroll_duplicate_prevention():
    """Generating payroll twice for same period raises DuplicateRecordException."""
    from repositories.employee_repository import EmployeeRepository
    emp = EmployeeRepository().get_by_code("EMP-005")
    assert emp is not None

    service = PayrollService()
    service.generate_and_save_payroll(emp.employee_id, month=4, year=2026)

    with pytest.raises(DuplicateRecordException):
        service.generate_and_save_payroll(emp.employee_id, month=4, year=2026)
