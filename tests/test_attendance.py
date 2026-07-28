"""
Unit tests for AttendanceService and OvertimeService.
"""

import pytest
import sys
from pathlib import Path
from datetime import date

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.seed import seed_database
from services.attendance_service import AttendanceService
from services.overtime_service import OvertimeService
from services.auth_service import session_manager, AuthService

@pytest.fixture(autouse=True)
def setup():
    seed_database()
    session_manager.clear_session()
    AuthService().login("admin", "Admin@123")

# ── Overtime Engine Tests ─────────────────────────────────────────────────────

def test_overtime_zero_for_standard_shift():
    ot = OvertimeService.calculate_overtime_hours(8.0)
    assert ot == 0.0

def test_overtime_calculated_correctly():
    ot = OvertimeService.calculate_overtime_hours(10.5)
    assert ot == 2.5

def test_overtime_pay_standard():
    pay = OvertimeService.calculate_overtime_pay(
        hourly_rate=40.0,
        overtime_hours=2.0,
        att_date=date(2026, 7, 21)  # Monday
    )
    # 2 hrs * $40 * 1.25 multiplier
    assert pay == pytest.approx(100.0, abs=0.01)

def test_overtime_pay_weekend():
    pay = OvertimeService.calculate_overtime_pay(
        hourly_rate=40.0,
        overtime_hours=2.0,
        att_date=date(2026, 7, 25)  # Saturday
    )
    # 2 hrs * $40 * 1.50 multiplier
    assert pay == pytest.approx(120.0, abs=0.01)

def test_overtime_pay_holiday():
    pay = OvertimeService.calculate_overtime_pay(
        hourly_rate=40.0,
        overtime_hours=2.0,
        att_date=date(2026, 7, 21),
        is_holiday=True
    )
    # 2 hrs * $40 * 2.00 multiplier
    assert pay == pytest.approx(160.0, abs=0.01)

# ── AttendanceService Tests ───────────────────────────────────────────────────

def test_attendance_clock_in_first_time(tmp_path):
    """Quick clock in for emp #1 should return True on a fresh DB."""
    from repositories.attendance_repository import AttendanceRepository
    from repositories.employee_repository import EmployeeRepository

    emp_repo = EmployeeRepository()
    emp = emp_repo.get_by_code("EMP-001")
    assert emp is not None

    att_repo = AttendanceRepository()
    today_str = str(date.today())

    # Delete today's record to force fresh clock-in
    existing = att_repo.get_by_employee_and_date(emp.employee_id, today_str)
    if existing:
        att_repo.delete(existing.attendance_id)

    att_service = AttendanceService()
    success, msg = att_service.quick_clock_in_out(emp.employee_id)
    assert success is True
    assert "Checked In" in msg

def test_attendance_double_checkout_rejected():
    """After full clock-in/out cycle, another attempt should fail."""
    from repositories.attendance_repository import AttendanceRepository
    from repositories.employee_repository import EmployeeRepository
    from models.attendance import Attendance

    emp_repo = EmployeeRepository()
    emp = emp_repo.get_by_code("EMP-003")
    assert emp is not None

    today_str = str(date.today())
    att_repo = AttendanceRepository()

    # Ensure a completed record exists
    existing = att_repo.get_by_employee_and_date(emp.employee_id, today_str)
    if existing and existing.check_out_time is None:
        att_service = AttendanceService()
        att_service.quick_clock_in_out(emp.employee_id)   # clock out
    elif not existing:
        # Create a completed record manually
        from database.connection import db_manager
        db_manager.execute_non_query(
            """INSERT INTO Attendance (employee_id, attendance_date, check_in_time, check_out_time,
               total_hours, overtime_hours, status, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?);""",
            (emp.employee_id, today_str, f"{today_str} 09:00:00", f"{today_str} 17:00:00", 8.0, 0.0, "Present", "test")
        )

    att_service = AttendanceService()
    success, msg = att_service.quick_clock_in_out(emp.employee_id)
    assert success is False
    assert "already completed" in msg.lower()
