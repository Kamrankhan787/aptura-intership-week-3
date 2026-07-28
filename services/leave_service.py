"""
Leave Management Service.
Handles leave applications, date validations, balance enforcement, and HR approval workflow.
"""

from datetime import datetime, date
from typing import List, Optional, Tuple, Dict, Any
from models.leave import Leave
from repositories.leave_repository import LeaveRepository
from repositories.employee_repository import EmployeeRepository
from repositories.audit_repository import AuditRepository
from services.auth_service import session_manager
from utils.exceptions import ValidationException, NotFoundException, HRMSBaseException
from utils.logger import get_logger

logger = get_logger()

class LeaveService:
    """Service handling Leave Applications and Approvals."""

    def __init__(self, leave_repo: Optional[LeaveRepository] = None,
                 emp_repo: Optional[EmployeeRepository] = None,
                 audit_repo: Optional[AuditRepository] = None):
        self.leave_repo = leave_repo or LeaveRepository()
        self.emp_repo = emp_repo or EmployeeRepository()
        self.audit_repo = audit_repo or AuditRepository()

    def get_leaves_for_user(self, user_role: str, employee_id: Optional[int] = None, status: Optional[str] = None) -> List[Leave]:
        """Returns leaves based on user permissions."""
        if user_role in ("Administrator", "HR Manager"):
            if status and status != "All":
                return self.leave_repo.get_by_status(status)
            return self.leave_repo.get_all()
        else:
            if employee_id:
                return self.leave_repo.get_by_employee(employee_id)
            return []

    def get_employee_leave_balance(self, employee_id: int, year: int = 2026) -> Dict[str, int]:
        return self.leave_repo.get_leave_balance(employee_id, year)

    def apply_for_leave(self, employee_id: int, leave_type: str, start_date_str: str, end_date_str: str, reason: str) -> Tuple[bool, str, int]:
        """Validates dates, balance availability, and registers pending leave request."""
        if not reason or len(reason.strip()) < 5:
            raise ValidationException("Please provide a valid reason for your leave request (at least 5 characters).")

        try:
            d_start = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            d_end = datetime.strptime(end_date_str, "%Y-%m-%d").date()
        except ValueError:
            raise ValidationException("Invalid date format. Use YYYY-MM-DD.")

        if d_end < d_start:
            raise ValidationException("End date cannot be prior to start date.")

        total_days = (d_end - d_start).days + 1

        # Check balance
        current_year = d_start.year
        balances = self.leave_repo.get_leave_balance(employee_id, current_year)
        available = balances.get(leave_type, 0)

        if available < total_days:
            raise ValidationException(f"Insufficient {leave_type} balance. Requested: {total_days} days, Available: {available} days.")

        leave = Leave(
            leave_id=None,
            employee_id=employee_id,
            leave_type=leave_type,
            start_date=start_date_str,
            end_date=end_date_str,
            total_days=total_days,
            reason=reason.strip(),
            status="Pending"
        )

        leave_id = self.leave_repo.create(leave)

        user = session_manager.get_user()
        self.audit_repo.log("LEAVE_APPLIED", "Leave Management",
                            user_id=user.user_id if user else None,
                            username=user.username if user else "system",
                            details=f"Employee #{employee_id} applied for {total_days} days {leave_type}")

        return True, f"Leave application for {total_days} days submitted successfully.", leave_id

    def update_leave_status(self, leave_id: int, status: str, manager_note: Optional[str] = None) -> bool:
        """Approves or rejects a leave request and updates leave balances."""
        leave = self.leave_repo.get_by_id(leave_id)
        if not leave:
            raise NotFoundException(f"Leave request #{leave_id} not found.")

        active_user = session_manager.get_user()
        approver_user_id = active_user.user_id if active_user else None

        if status == "Approved" and leave.status != "Approved":
            # Deduct balance
            year = datetime.strptime(leave.start_date, "%Y-%m-%d").year
            self.leave_repo.deduct_leave_balance(leave.employee_id, year, leave.leave_type, leave.total_days)

        success = self.leave_repo.update_status(leave_id, status, approver_user_id, manager_note)

        self.audit_repo.log(f"LEAVE_{status.upper()}", "Leave Management",
                            user_id=approver_user_id,
                            username=active_user.username if active_user else "system",
                            details=f"Leave request #{leave_id} {status}. Note: {manager_note or ''}")

        return success
