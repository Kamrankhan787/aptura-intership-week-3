"""
Attendance Management Service.
Handles Check In, Check Out, Working Hours, Late Arrival, Early Leave, and Manual Adjustments.
"""

from datetime import datetime, date, time
from typing import List, Optional, Tuple, Dict, Any
from models.attendance import Attendance
from repositories.attendance_repository import AttendanceRepository
from repositories.employee_repository import EmployeeRepository
from repositories.audit_repository import AuditRepository
from services.overtime_service import OvertimeService
from services.auth_service import session_manager
from config.app_config import (
    DEFAULT_WORK_START_TIME, DEFAULT_WORK_END_TIME,
    LATE_THRESHOLD_MINUTES, EARLY_LEAVE_THRESHOLD_MINUTES,
    HALF_DAY_MIN_HOURS, FULL_DAY_MIN_HOURS
)
from utils.exceptions import ValidationException, NotFoundException, HRMSBaseException
from utils.logger import get_logger

logger = get_logger()

class AttendanceService:
    """Service orchestrating daily attendance tracking and rules enforcement."""

    def __init__(self, att_repo: Optional[AttendanceRepository] = None,
                 emp_repo: Optional[EmployeeRepository] = None,
                 audit_repo: Optional[AuditRepository] = None):
        self.att_repo = att_repo or AttendanceRepository()
        self.emp_repo = emp_repo or EmployeeRepository()
        self.audit_repo = audit_repo or AuditRepository()

    def get_filtered_attendance(self, employee_id: Optional[int] = None,
                                start_date: Optional[str] = None,
                                end_date: Optional[str] = None,
                                status: Optional[str] = None) -> List[Attendance]:
        return self.att_repo.get_filtered(employee_id, start_date, end_date, status)

    def quick_clock_in_out(self, employee_id: int) -> Tuple[bool, str]:
        """Toggles Clock In or Clock Out for current date."""
        today_str = str(date.today())
        now_dt = datetime.now()
        now_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")

        emp = self.emp_repo.get_by_id(employee_id)
        if not emp:
            raise NotFoundException(f"Employee {employee_id} not found.")

        existing = self.att_repo.get_by_employee_and_date(employee_id, today_str)

        if not existing:
            # 1. Clock In Action
            shift_start_dt = datetime.strptime(f"{today_str} {DEFAULT_WORK_START_TIME}", "%Y-%m-%d %H:%M")
            late_limit_dt = shift_start_dt.replace(minute=LATE_THRESHOLD_MINUTES)

            status = "Late" if now_dt > late_limit_dt else "Present"

            att = Attendance(
                attendance_id=None,
                employee_id=employee_id,
                attendance_date=today_str,
                check_in_time=now_str,
                check_out_time=None,
                total_hours=0.0,
                overtime_hours=0.0,
                status=status,
                notes=f"Clocked in via terminal at {now_dt.strftime('%I:%M %p')}"
            )
            self.att_repo.create(att)

            user = session_manager.get_user()
            self.audit_repo.log("CHECK_IN", "Attendance", user_id=user.user_id if user else None,
                                username=user.username if user else "system",
                                details=f"Employee '{emp.full_name}' Checked In at {now_str} (Status: {status})")

            return True, f"Checked In successfully at {now_dt.strftime('%I:%M %p')} ({status})"

        elif existing.check_out_time is None:
            # 2. Clock Out Action
            check_in_dt = datetime.strptime(existing.check_in_time, "%Y-%m-%d %H:%M:%S")
            diff_seconds = (now_dt - check_in_dt).total_seconds()
            total_hours = round(diff_seconds / 3600.0, 2)

            overtime_hours = OvertimeService.calculate_overtime_hours(total_hours)

            # Re-evaluate status
            status = existing.status
            if total_hours < HALF_DAY_MIN_HOURS:
                status = "Half Day"
            elif total_hours < FULL_DAY_MIN_HOURS and status == "Present":
                status = "Early Leave"

            existing.check_out_time = now_str
            existing.total_hours = total_hours
            existing.overtime_hours = overtime_hours
            existing.status = status
            existing.notes = (existing.notes or "") + f" | Checked out at {now_dt.strftime('%I:%M %p')}"

            self.att_repo.update(existing)

            user = session_manager.get_user()
            self.audit_repo.log("CHECK_OUT", "Attendance", user_id=user.user_id if user else None,
                                username=user.username if user else "system",
                                details=f"Employee '{emp.full_name}' Checked Out (Total: {total_hours} hrs, OT: {overtime_hours} hrs)")

            return True, f"Checked Out successfully. Total Hours: {total_hours} hrs (OT: {overtime_hours} hrs)"

        else:
            return False, "You have already completed check-in and check-out for today."

    def manual_attendance_entry(self, data: Dict[str, Any]) -> bool:
        """Allows HR/Admin to manually log or update attendance for any date."""
        emp_id = data["employee_id"]
        att_date = data["attendance_date"]
        check_in = data.get("check_in_time")
        check_out = data.get("check_out_time")
        status = data.get("status", "Present")
        notes = data.get("notes", "Manual adjustment by HR")

        tot_hours = 0.0
        ot_hours = 0.0

        if check_in and check_out:
            c_in_dt = datetime.strptime(check_in, "%Y-%m-%d %H:%M:%S")
            c_out_dt = datetime.strptime(check_out, "%Y-%m-%d %H:%M:%S")
            tot_hours = round((c_out_dt - c_in_dt).total_seconds() / 3600.0, 2)
            ot_hours = OvertimeService.calculate_overtime_hours(tot_hours)

        existing = self.att_repo.get_by_employee_and_date(emp_id, att_date)

        if existing:
            existing.check_in_time = check_in
            existing.check_out_time = check_out
            existing.total_hours = tot_hours
            existing.overtime_hours = ot_hours
            existing.status = status
            existing.notes = notes
            success = self.att_repo.update(existing)
        else:
            att = Attendance(
                attendance_id=None,
                employee_id=emp_id,
                attendance_date=att_date,
                check_in_time=check_in,
                check_out_time=check_out,
                total_hours=tot_hours,
                overtime_hours=ot_hours,
                status=status,
                notes=notes
            )
            success = self.att_repo.create(att) > 0

        user = session_manager.get_user()
        self.audit_repo.log("MANUAL_ATTENDANCE_ADJUSTMENT", "Attendance",
                            user_id=user.user_id if user else None,
                            username=user.username if user else "system",
                            details=f"Manual attendance for emp #{emp_id} on {att_date} set to {status}")
        return success
