"""
Reports & Export View.
Renders report selector, preview table, and CSV / PDF export buttons.
"""

import customtkinter as ctk
import subprocess
import platform
from datetime import date
from typing import List, Dict, Any

from config.app_config import COLORS, FONTS
from components.table_widget import DataTableWidget
from components.toast_notification import ToastNotification
from services.export_service import ExportService
from repositories.employee_repository import EmployeeRepository
from repositories.attendance_repository import AttendanceRepository
from repositories.payroll_repository import PayrollRepository
from repositories.leave_repository import LeaveRepository
from utils.logger import get_logger

logger = get_logger()


class ReportsView(ctk.CTkFrame):
    """Reports & Data Export Panel."""

    REPORT_TYPES = [
        "Employee Roster",
        "Attendance Summary",
        "Monthly Payroll Ledger",
        "Leave History Report",
    ]

    def __init__(self, master):
        theme = COLORS.get("dark")
        super().__init__(master, fg_color="transparent")

        self.emp_repo = EmployeeRepository()
        self.att_repo = AttendanceRepository()
        self.pay_repo = PayrollRepository()
        self.leave_repo = LeaveRepository()
        self._current_data: List[Dict[str, Any]] = []
        self._current_columns: List[Dict[str, str]] = []

        # ── Header ─────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(
            header,
            text="Reports & Data Export Centre",
            font=FONTS["title"],
            text_color=theme["text_primary"]
        ).pack(side="left")

        # ── Report Controls ─────────────────────────────────────────────────
        ctrl_frame = ctk.CTkFrame(
            self, fg_color=theme["bg_card"],
            corner_radius=10, border_width=1, border_color=theme["border"]
        )
        ctrl_frame.pack(fill="x", padx=20, pady=(0, 15))

        ctrl_inner = ctk.CTkFrame(ctrl_frame, fg_color="transparent")
        ctrl_inner.pack(fill="x", padx=16, pady=12)

        # Report type picker
        ctk.CTkLabel(ctrl_inner, text="Report:", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(side="left")
        self.report_menu = ctk.CTkOptionMenu(
            ctrl_inner, values=self.REPORT_TYPES, width=200, height=34
        )
        self.report_menu.pack(side="left", padx=8)

        ctk.CTkButton(
            ctrl_inner, text="🔍 Generate Preview",
            width=160, height=34, font=FONTS["body_bold"],
            fg_color=theme["accent"],
            command=self._generate_preview
        ).pack(side="left", padx=12)

        ctk.CTkButton(
            ctrl_inner, text="📥 Export CSV",
            width=120, height=34, font=FONTS["body_bold"],
            fg_color=theme["success"],
            command=self._export_csv
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            ctrl_inner, text="📄 Export PDF",
            width=120, height=34, font=FONTS["body_bold"],
            fg_color=theme["warning"],
            text_color="#000",
            command=self._export_pdf
        ).pack(side="left", padx=8)

        # ── Preview Table ───────────────────────────────────────────────────
        self.table_placeholder = ctk.CTkFrame(self, fg_color=theme["bg_card"], corner_radius=12,
                                               border_width=1, border_color=theme["border"])
        self.table_placeholder.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self.placeholder_lbl = ctk.CTkLabel(
            self.table_placeholder,
            text="Select a report type and click Generate Preview.",
            font=FONTS["body"],
            text_color=theme["text_muted"]
        )
        self.placeholder_lbl.pack(expand=True)

        self.table: DataTableWidget | None = None

    # ── Private helpers ─────────────────────────────────────────────────────

    def _generate_preview(self):
        report_type = self.report_menu.get()

        data: List[Dict[str, Any]] = []
        columns: List[Dict[str, str]] = []

        if report_type == "Employee Roster":
            emps = self.emp_repo.get_all()
            columns = [
                {"key": "emp_code",         "title": "Emp ID",       "width": 80},
                {"key": "name",             "title": "Full Name",    "width": 140},
                {"key": "department_name",  "title": "Department",   "width": 120},
                {"key": "designation",      "title": "Designation",  "width": 140},
                {"key": "email",            "title": "Email",        "width": 180},
                {"key": "basic_salary",     "title": "Salary ($)",   "width": 90},
                {"key": "status",           "title": "Status",       "width": 80},
            ]
            for e in emps:
                data.append({
                    "emp_code":        e.emp_code,
                    "name":            e.full_name,
                    "department_name": e.department_name or "N/A",
                    "designation":     e.designation,
                    "email":           e.email,
                    "basic_salary":    f"${e.basic_salary:,.2f}",
                    "status":          e.status,
                })

        elif report_type == "Attendance Summary":
            records = self.att_repo.get_all()
            columns = [
                {"key": "attendance_date", "title": "Date",      "width": 100},
                {"key": "emp_code",        "title": "Emp ID",    "width": 80},
                {"key": "employee_name",   "title": "Employee",  "width": 140},
                {"key": "total_hours",     "title": "Hrs",       "width": 70},
                {"key": "overtime_hours",  "title": "OT Hrs",    "width": 70},
                {"key": "status",          "title": "Status",    "width": 90},
            ]
            for r in records:
                data.append({
                    "attendance_date": r.attendance_date,
                    "emp_code":        r.emp_code or "—",
                    "employee_name":   r.employee_name or "—",
                    "total_hours":     f"{r.total_hours:.2f}",
                    "overtime_hours":  f"{r.overtime_hours:.2f}",
                    "status":          r.status,
                })

        elif report_type == "Monthly Payroll Ledger":
            today = date.today()
            records = self.pay_repo.get_by_period(today.month, today.year)
            columns = [
                {"key": "emp_code",        "title": "Emp ID",     "width": 80},
                {"key": "employee_name",   "title": "Employee",   "width": 140},
                {"key": "department_name", "title": "Dept",       "width": 110},
                {"key": "gross_salary",    "title": "Gross ($)",  "width": 90},
                {"key": "total_deductions","title": "Deductions", "width": 100},
                {"key": "net_salary",      "title": "Net ($)",    "width": 100},
                {"key": "status",          "title": "Status",     "width": 80},
            ]
            for p in records:
                data.append({
                    "emp_code":         p.emp_code or "—",
                    "employee_name":    p.employee_name or "—",
                    "department_name":  p.department_name or "—",
                    "gross_salary":     f"${p.gross_salary:,.2f}",
                    "total_deductions": f"${p.total_deductions:,.2f}",
                    "net_salary":       f"${p.net_salary:,.2f}",
                    "status":           p.status,
                })

        elif report_type == "Leave History Report":
            records = self.leave_repo.get_all()
            columns = [
                {"key": "employee_name", "title": "Employee",   "width": 140},
                {"key": "leave_type",    "title": "Type",       "width": 120},
                {"key": "start_date",    "title": "Start",      "width": 90},
                {"key": "end_date",      "title": "End",        "width": 90},
                {"key": "total_days",    "title": "Days",       "width": 60},
                {"key": "status",        "title": "Status",     "width": 80},
            ]
            for l in records:
                data.append({
                    "employee_name": l.employee_name or f"Emp #{l.employee_id}",
                    "leave_type":    l.leave_type,
                    "start_date":    l.start_date,
                    "end_date":      l.end_date,
                    "total_days":    l.total_days,
                    "status":        l.status,
                })

        self._current_data = data
        self._current_columns = columns
        self._render_table(columns, data)

    def _render_table(self, columns: List[Dict[str, str]], data: List[Dict[str, Any]]):
        for child in self.table_placeholder.winfo_children():
            child.destroy()

        self.table = DataTableWidget(self.table_placeholder, columns=columns, actions=None)
        self.table.pack(fill="both", expand=True)
        self.table.load_data(data)

    def _export_csv(self):
        if not self._current_data:
            ToastNotification(self, message="Generate a preview first.", alert_type="warning")
            return
        try:
            report_name = self.report_menu.get().replace(" ", "_")
            path = ExportService.export_to_csv(self._current_data, report_name)
            ToastNotification(self, message=f"CSV saved: {path.name}", alert_type="success")
            if platform.system() == "Windows":
                subprocess.Popen(["explorer", str(path.parent)], shell=False)
        except Exception as e:
            ToastNotification(self, message=f"Export failed: {e}", alert_type="danger")

    def _export_pdf(self):
        if not self._current_data:
            ToastNotification(self, message="Generate a preview first.", alert_type="warning")
            return
        try:
            report_name = self.report_menu.get().replace(" ", "_")
            path = ExportService.generate_summary_report_pdf(
                title=self.report_menu.get(),
                data=self._current_data,
                columns=self._current_columns,
                filename=report_name
            )
            ToastNotification(self, message=f"PDF saved: {path.name}", alert_type="success")
            if platform.system() == "Windows":
                subprocess.Popen(["start", "", str(path)], shell=True)
        except Exception as e:
            logger.error(f"Report PDF error: {e}")
            ToastNotification(self, message=f"PDF error: {e}", alert_type="danger")
