"""
Attendance Management View.
Renders daily attendance log table, clock in/out trigger, filters, and manual adjustments.
"""

import customtkinter as ctk
from datetime import date, datetime
from typing import Optional, Dict, Any

from config.app_config import COLORS, FONTS
from components.table_widget import DataTableWidget
from components.toast_notification import ToastNotification
from services.attendance_service import AttendanceService
from services.auth_service import session_manager
from repositories.employee_repository import EmployeeRepository
from utils.exceptions import HRMSBaseException
from utils.logger import get_logger

logger = get_logger()

class AttendanceView(ctk.CTkFrame):
    """Attendance Tracking & Overtime Management Panel."""

    def __init__(self, master):
        theme = COLORS.get("dark")
        super().__init__(master, fg_color="transparent")

        self.att_service = AttendanceService()
        self.emp_repo = EmployeeRepository()
        self.user = session_manager.get_user()
        self.employee = session_manager.get_employee()

        # Title & Action Bar
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(self.header_frame, text="Attendance & Overtime Management", font=FONTS["title"], text_color=theme["text_primary"]).pack(side="left")

        btn_box = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        btn_box.pack(side="right")

        if self.employee:
            self.clock_btn = ctk.CTkButton(
                btn_box,
                text="⏱️ Quick Clock In / Out",
                width=160,
                height=36,
                font=FONTS["body_bold"],
                fg_color=theme["success"],
                command=self._quick_clock
            )
            self.clock_btn.pack(side="left", padx=4)

        if self.user and self.user.is_hr():
            ctk.CTkButton(
                btn_box,
                text="✏️ Manual Entry",
                width=130,
                height=36,
                font=FONTS["body_bold"],
                fg_color=theme["warning"],
                text_color="#000",
                command=self._open_manual_entry_modal
            ).pack(side="left", padx=4)

        # Filters Toolbar
        self.filter_frame = ctk.CTkFrame(self, fg_color=theme["bg_card"], corner_radius=10)
        self.filter_frame.pack(fill="x", padx=20, pady=(0, 15))

        # Status Dropdown Filter
        statuses = ["All Statuses", "Present", "Late", "Early Leave", "Half Day", "Absent", "On Leave"]
        self.status_menu = ctk.CTkOptionMenu(
            self.filter_frame,
            values=statuses,
            width=160,
            height=36,
            font=FONTS["body"],
            command=lambda val: self.refresh_table()
        )
        self.status_menu.pack(side="left", padx=12, pady=10)

        # Employee Filter if HR/Admin
        if self.user and self.user.is_hr():
            self.employees = self.emp_repo.get_all()
            self.emp_map = {f"{e.emp_code} - {e.full_name}": e.employee_id for e in self.employees}
            emp_list = ["All Employees"] + list(self.emp_map.keys())
            self.emp_menu = ctk.CTkOptionMenu(
                self.filter_frame,
                values=emp_list,
                width=220,
                height=36,
                font=FONTS["body"],
                command=lambda val: self.refresh_table()
            )
            self.emp_menu.pack(side="left", padx=8, pady=10)

        # Table Columns
        columns = [
            {"key": "attendance_date", "title": "Date", "width": 110},
            {"key": "emp_code", "title": "Emp ID", "width": 90},
            {"key": "employee_name", "title": "Employee Name", "width": 160},
            {"key": "check_in_fmt", "title": "Check In", "width": 130},
            {"key": "check_out_fmt", "title": "Check Out", "width": 130},
            {"key": "total_hours_str", "title": "Total Hrs", "width": 90},
            {"key": "overtime_str", "title": "OT Hrs", "width": 90},
            {"key": "status", "title": "Status", "width": 110}
        ]

        self.table = DataTableWidget(self, columns=columns, actions=None)
        self.table.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self.refresh_table()

    def refresh_table(self):
        """Loads attendance entries based on user permissions and selected filters."""
        status_val = self.status_menu.get()
        status_filter = status_val if status_val != "All Statuses" else None

        emp_filter_id = None
        if self.user and self.user.is_hr():
            emp_val = getattr(self, "emp_menu", None)
            if emp_val and emp_val.get() != "All Employees":
                emp_filter_id = self.emp_map.get(emp_val.get())
        elif self.employee:
            # Regular employee only views their own attendance history
            emp_filter_id = self.employee.employee_id

        records = self.att_service.get_filtered_attendance(employee_id=emp_filter_id, status=status_filter)

        data = []
        for r in records:
            c_in = datetime.strptime(r.check_in_time, "%Y-%m-%d %H:%M:%S").strftime("%I:%M %p") if r.check_in_time else "--:--"
            c_out = datetime.strptime(r.check_out_time, "%Y-%m-%d %H:%M:%S").strftime("%I:%M %p") if r.check_out_time else "--:--"

            data.append({
                "attendance_id": r.attendance_id,
                "attendance_date": r.attendance_date,
                "emp_code": r.emp_code or f"EMP-{r.employee_id}",
                "employee_name": r.employee_name or "Employee",
                "check_in_fmt": c_in,
                "check_out_fmt": c_out,
                "total_hours_str": f"{r.total_hours:.2f} hrs",
                "overtime_str": f"{r.overtime_hours:.2f} hrs",
                "status": r.status
            })

        self.table.load_data(data)

    def _quick_clock(self):
        if not self.employee:
            return
        success, msg = self.att_service.quick_clock_in_out(self.employee.employee_id)
        if success:
            ToastNotification(self, message=msg, alert_type="success")
            self.refresh_table()
        else:
            ToastNotification(self, message=msg, alert_type="warning")

    def _open_manual_entry_modal(self):
        ManualAttendanceModal(self, on_save=self._save_manual_entry)

    def _save_manual_entry(self, data: Dict[str, Any], modal_win):
        try:
            self.att_service.manual_attendance_entry(data)
            ToastNotification(self, message="Attendance entry saved.", alert_type="success")
            modal_win.destroy()
            self.refresh_table()
        except HRMSBaseException as e:
            ToastNotification(modal_win, message=e.message, alert_type="danger")

class ManualAttendanceModal(ctk.CTkToplevel):
    """Modal for HR/Admin to manually log attendance."""

    def __init__(self, master, on_save):
        super().__init__(master)
        self.on_save = on_save
        self.emp_repo = EmployeeRepository()
        self.employees = self.emp_repo.get_all()
        self.emp_map = {f"{e.emp_code} - {e.full_name}": e.employee_id for e in self.employees}

        self.title("Manual Attendance Adjustment")
        self.geometry("480x520")
        self.resizable(False, False)
        self.grab_set()

        theme = COLORS.get("dark")
        self.configure(fg_color=theme["bg_card"])

        ctk.CTkLabel(self, text="Manual Attendance Adjustment", font=FONTS["heading"], text_color=theme["text_primary"]).pack(pady=(16, 12))

        form_box = ctk.CTkFrame(self, fg_color="transparent")
        form_box.pack(fill="both", expand=True, padx=24)

        # Employee Dropdown
        ctk.CTkLabel(form_box, text="Select Employee", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(anchor="w", pady=(8, 2))
        self.emp_dropdown = ctk.CTkOptionMenu(form_box, values=list(self.emp_map.keys()), width=400)
        self.emp_dropdown.pack(pady=(0, 10))

        # Date Entry
        ctk.CTkLabel(form_box, text="Date (YYYY-MM-DD)", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(anchor="w", pady=(4, 2))
        self.date_entry = ctk.CTkEntry(form_box, width=400, font=FONTS["body"])
        self.date_entry.insert(0, str(date.today()))
        self.date_entry.pack(pady=(0, 10))

        # Check In Time
        ctk.CTkLabel(form_box, text="Check In Time (HH:MM:SS 24h)", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(anchor="w", pady=(4, 2))
        self.check_in_entry = ctk.CTkEntry(form_box, width=400, font=FONTS["body"])
        self.check_in_entry.insert(0, "09:00:00")
        self.check_in_entry.pack(pady=(0, 10))

        # Check Out Time
        ctk.CTkLabel(form_box, text="Check Out Time (HH:MM:SS 24h)", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(anchor="w", pady=(4, 2))
        self.check_out_entry = ctk.CTkEntry(form_box, width=400, font=FONTS["body"])
        self.check_out_entry.insert(0, "17:00:00")
        self.check_out_entry.pack(pady=(0, 10))

        # Status Dropdown
        ctk.CTkLabel(form_box, text="Attendance Status", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(anchor="w", pady=(4, 2))
        self.status_menu = ctk.CTkOptionMenu(form_box, values=["Present", "Late", "Early Leave", "Half Day", "Absent", "On Leave"], width=400)
        self.status_menu.pack(pady=(0, 15))

        # Buttons
        btn_box = ctk.CTkFrame(self, fg_color="transparent")
        btn_box.pack(fill="x", padx=24, pady=16)

        ctk.CTkButton(btn_box, text="Cancel", width=110, fg_color=theme["bg_hover"], command=self.destroy).pack(side="left")
        ctk.CTkButton(btn_box, text="Save Entry", width=150, fg_color=theme["accent"], command=self._submit).pack(side="right")

    def _submit(self):
        emp_key = self.emp_dropdown.get()
        emp_id = self.emp_map.get(emp_key)
        att_date = self.date_entry.get().strip()
        c_in = self.check_in_entry.get().strip()
        c_out = self.check_out_entry.get().strip()

        data = {
            "employee_id": emp_id,
            "attendance_date": att_date,
            "check_in_time": f"{att_date} {c_in}" if c_in else None,
            "check_out_time": f"{att_date} {c_out}" if c_out else None,
            "status": self.status_menu.get(),
            "notes": "Manual adjustment by HR Manager"
        }
        self.on_save(data, self)
