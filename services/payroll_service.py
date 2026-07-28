"""
Payroll Processing Service - Enterprise Payroll Engine.
Calculates Gross Salary, Tax Deductions, Overtime Pay, Leave/Late Deductions, and Net Salary.
"""

from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime, date
from models.payroll import Payroll
from repositories.payroll_repository import PayrollRepository
from repositories.attendance_repository import AttendanceRepository
from repositories.employee_repository import EmployeeRepository
from repositories.leave_repository import LeaveRepository
from repositories.audit_repository import AuditRepository
from services.overtime_service import OvertimeService
from services.auth_service import session_manager
from config.app_config import STANDARD_SHIFT_HOURS
from utils.exceptions import (
    ValidationException, NotFoundException, DuplicateRecordException, PayrollProcessingException
)
from utils.logger import get_logger

logger = get_logger()

# ─── Tax Brackets (Simple Progressive Tax Model) ────────────────────────
TAX_BRACKETS = [
    (0, 2000, 0.0),
    (2000, 5000, 0.08),
    (5000, 10000, 0.12),
    (10000, 20000, 0.18),
    (20000, float("inf"), 0.25)
]

LATE_PENALTY_PER_INSTANCE = 15.0   # $ per late arrival
UNPAID_LEAVE_DAILY_RATE = 1 / 22   # fraction of monthly salary per unpaid day
ALLOWANCE_RATE = 0.10              # 10% of basic salary


class PayrollService:
    """Enterprise Payroll Calculation and Processing Engine."""

    def __init__(self,
                 payroll_repo: Optional[PayrollRepository] = None,
                 att_repo: Optional[AttendanceRepository] = None,
                 emp_repo: Optional[EmployeeRepository] = None,
                 leave_repo: Optional[LeaveRepository] = None,
                 audit_repo: Optional[AuditRepository] = None):
        self.payroll_repo = payroll_repo or PayrollRepository()
        self.att_repo = att_repo or AttendanceRepository()
        self.emp_repo = emp_repo or EmployeeRepository()
        self.leave_repo = leave_repo or LeaveRepository()
        self.audit_repo = audit_repo or AuditRepository()

    # ─── Tax Calculation ──────────────────────────────────────────────────
    @staticmethod
    def calculate_income_tax(gross_salary: float) -> float:
        """Progressive income tax using defined brackets."""
        tax = 0.0
        for lower, upper, rate in TAX_BRACKETS:
            if gross_salary <= lower:
                break
            taxable = min(gross_salary, upper) - lower
            tax += taxable * rate
        return round(tax, 2)

    # ─── Payroll Calculation ─────────────────────────────────────────────
    def calculate_payroll(self, employee_id: int, month: int, year: int, bonus: float = 0.0, other_deductions: float = 0.0) -> Dict[str, Any]:
        """
        Computes full payroll for one employee for the given month/year.

        Returns a breakdown dict ready for persistence and display.
        """
        emp = self.emp_repo.get_by_id(employee_id)
        if not emp:
            raise NotFoundException(f"Employee {employee_id} not found.")

        if not (1 <= month <= 12):
            raise ValidationException("Month must be between 1 and 12.")

        # 1. Attendance aggregates for the period
        start_str = f"{year}-{month:02d}-01"
        # Last day of month
        if month == 12:
            end_str = f"{year}-12-31"
        else:
            end_str = f"{year}-{month + 1:02d}-01"  # exclusive upper bound handled by date range filter

        att_records = self.att_repo.get_filtered(employee_id=employee_id, start_date=start_str, end_date=end_str)

        total_ot_hours = sum(r.overtime_hours for r in att_records)
        late_count = sum(1 for r in att_records if r.status == "Late")

        # 2. Unpaid leave deductions (leaves beyond balance already at 0)
        approved_leaves = self.leave_repo.get_by_employee(employee_id)
        unpaid_leave_days = 0

        for leave in approved_leaves:
            if leave.status == "Approved":
                try:
                    l_start = datetime.strptime(leave.start_date, "%Y-%m-%d").date()
                    if l_start.year == year and l_start.month == month:
                        balance = self.leave_repo.get_leave_balance(employee_id, year)
                        if balance.get(leave.leave_type, 0) == 0:
                            unpaid_leave_days += leave.total_days
                except Exception:
                    pass

        # 3. Salary Components
        basic_salary = emp.basic_salary
        hourly_rate = emp.hourly_rate if emp.hourly_rate else round(basic_salary / 160.0, 2)
        allowance = round(basic_salary * ALLOWANCE_RATE, 2)
        overtime_pay = OvertimeService.calculate_overtime_pay(
            hourly_rate, total_ot_hours,
            date(year, month, 1)  # approximate date for multiplier check
        )

        gross_salary = round(basic_salary + allowance + overtime_pay + bonus, 2)

        # 4. Deductions
        tax_deduction = self.calculate_income_tax(gross_salary)
        late_deduction = round(late_count * LATE_PENALTY_PER_INSTANCE, 2)
        leave_deduction = round(basic_salary * UNPAID_LEAVE_DAILY_RATE * unpaid_leave_days, 2)
        total_deductions = round(tax_deduction + late_deduction + leave_deduction + other_deductions, 2)

        # 5. Net Salary
        net_salary = round(gross_salary - total_deductions, 2)

        return {
            "employee_id": employee_id,
            "emp_code": emp.emp_code,
            "employee_name": emp.full_name,
            "department_name": emp.department_name,
            "pay_period_month": month,
            "pay_period_year": year,
            "basic_salary": basic_salary,
            "overtime_pay": overtime_pay,
            "bonus": bonus,
            "allowance": allowance,
            "gross_salary": gross_salary,
            "tax_deduction": tax_deduction,
            "late_deduction": late_deduction,
            "leave_deduction": leave_deduction,
            "other_deductions": other_deductions,
            "total_deductions": total_deductions,
            "net_salary": net_salary,
            "late_instances": late_count,
            "overtime_hours": total_ot_hours
        }

    def generate_and_save_payroll(self, employee_id: int, month: int, year: int, bonus: float = 0.0, other_deductions: float = 0.0) -> Tuple[bool, str, int]:
        """Calculates, validates, and persists a Payroll record."""
        # Check for duplicate
        existing = self.payroll_repo.get_by_employee_and_period(employee_id, month, year)
        if existing:
            raise DuplicateRecordException(f"Payroll for Employee #{employee_id} — {month}/{year} already exists.")

        breakdown = self.calculate_payroll(employee_id, month, year, bonus, other_deductions)

        pay = Payroll(
            payroll_id=None,
            employee_id=employee_id,
            pay_period_month=month,
            pay_period_year=year,
            basic_salary=breakdown["basic_salary"],
            overtime_pay=breakdown["overtime_pay"],
            bonus=breakdown["bonus"],
            allowance=breakdown["allowance"],
            gross_salary=breakdown["gross_salary"],
            tax_deduction=breakdown["tax_deduction"],
            late_deduction=breakdown["late_deduction"],
            leave_deduction=breakdown["leave_deduction"],
            other_deductions=breakdown["other_deductions"],
            total_deductions=breakdown["total_deductions"],
            net_salary=breakdown["net_salary"],
            status="Processed"
        )

        payroll_id = self.payroll_repo.create(pay)

        user = session_manager.get_user()
        self.audit_repo.log(
            "PAYROLL_GENERATED",
            "Payroll",
            user_id=user.user_id if user else None,
            username=user.username if user else "system",
            details=f"Payroll for Employee #{employee_id} ({month}/{year}): Net ${breakdown['net_salary']:.2f}"
        )

        return True, f"Payroll processed. Net Salary: ${breakdown['net_salary']:,.2f}", payroll_id

    def batch_process_payroll(self, month: int, year: int, bonus_map: Optional[Dict[int, float]] = None) -> Tuple[int, int, List[str]]:
        """Processes payroll for all active employees in one batch."""
        all_emps = self.emp_repo.search(status="Active")
        success_count = 0
        skip_count = 0
        errors: List[str] = []

        for emp in all_emps:
            try:
                bonus = bonus_map.get(emp.employee_id, 0.0) if bonus_map else 0.0
                self.generate_and_save_payroll(emp.employee_id, month, year, bonus)
                success_count += 1
            except DuplicateRecordException:
                skip_count += 1
            except Exception as e:
                errors.append(f"EMP #{emp.employee_id} ({emp.full_name}): {str(e)}")
                logger.error(f"Payroll batch error for emp #{emp.employee_id}: {e}")

        logger.info(f"Batch payroll {month}/{year}: {success_count} processed, {skip_count} skipped, {len(errors)} errors.")
        return success_count, skip_count, errors

    def get_payroll_history(self, employee_id: Optional[int] = None, month: Optional[int] = None, year: Optional[int] = None):
        """Retrieves payroll records with optional filters."""
        if employee_id:
            if month and year:
                rec = self.payroll_repo.get_by_employee_and_period(employee_id, month, year)
                return [rec] if rec else []
            return self.payroll_repo.get_by_period(month or date.today().month, year or date.today().year)
        if month and year:
            return self.payroll_repo.get_by_period(month, year)
        return self.payroll_repo.get_all()
