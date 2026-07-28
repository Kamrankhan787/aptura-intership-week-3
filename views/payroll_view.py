"""
Payroll Management View.
Renders payroll generation controls, ledger table, and per-employee payslip PDF export.
"""

import customtkinter as ctk
import subprocess
import platform
from datetime import date
from typing import Optional, Dict, Any

from config.app_config import COLORS, FONTS
from components.table_widget import DataTableWidget
from components.toast_notification import ToastNotification
from services.payroll_service import PayrollService
from services.auth_service import session_manager
from repositories.employee_repository import EmployeeRepository
from repositories.payroll_repository import PayrollRepository
from utils.pdf_generator import PDFGenerator
from utils.exceptions import HRMSBaseException
from utils.logger import get_logger

logger = get_logger()


class PayrollView(ctk.CTkFrame):
    """Payroll & Payslip Management Panel."""

    def __init__(self, master):
        theme = COLORS.get("dark")
        super().__init__(master, fg_color="transparent")

        self.payroll_service = PayrollService()
        self.emp_repo = EmployeeRepository()
        self.payroll_repo = PayrollRepository()
        self.user = session_manager.get_user()
        self.employee = session_manager.get_employee()

        today = date.today()
        self.current_month = today.month
        self.current_year = today.year

        # ── Header ─────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(
            header,
            text="Payroll Management & Payslips",
            font=FONTS["title"],
            text_color=theme["text_primary"]
        ).pack(side="left")

        # ── Payroll Generator Panel (HR / Admin only) ───────────────────────
        if self.user and self.user.is_hr():
            gen_frame = ctk.CTkFrame(
                self,
                fg_color=theme["bg_card"],
                corner_radius=10,
                border_width=1,
                border_color=theme["border"]
            )
            gen_frame.pack(fill="x", padx=20, pady=(0, 15))

            ctk.CTkLabel(
                gen_frame,
                text="⚙️  Payroll Generation Engine",
                font=FONTS["heading"],
                text_color=theme["text_primary"]
            ).pack(anchor="w", padx=16, pady=(12, 8))

            ctrl_row = ctk.CTkFrame(gen_frame, fg_color="transparent")
            ctrl_row.pack(fill="x", padx=16, pady=(0, 12))

            # Month Selector
            months = [
                "January", "February", "March", "April", "May", "June",
                "July", "August", "September", "October", "November", "December"
            ]
            ctk.CTkLabel(ctrl_row, text="Month:", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(side="left")
            self.month_var = ctk.StringVar(value=months[self.current_month - 1])
            self.month_menu = ctk.CTkOptionMenu(
                ctrl_row, values=months, variable=self.month_var, width=130, height=34
            )
            self.month_menu.pack(side="left", padx=8)

            # Year Selector
            years = [str(y) for y in range(2022, self.current_year + 2)]
            ctk.CTkLabel(ctrl_row, text="Year:", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(side="left", padx=(16, 4))
            self.year_var = ctk.StringVar(value=str(self.current_year))
            self.year_menu = ctk.CTkOptionMenu(
                ctrl_row, values=years, variable=self.year_var, width=90, height=34
            )
            self.year_menu.pack(side="left", padx=8)

            # Batch Process Button
            ctk.CTkButton(
                ctrl_row,
                text="🚀 Batch Process All Employees",
                width=220,
                height=34,
                font=FONTS["body_bold"],
                fg_color=theme["accent"],
                command=self._batch_generate_payroll
            ).pack(side="left", padx=16)

            # Single Employee Process
            all_emps = self.emp_repo.get_all()
            self.emp_map = {f"{e.emp_code} - {e.full_name}": e.employee_id for e in all_emps}
            self.emp_dropdown = ctk.CTkOptionMenu(
                ctrl_row, values=list(self.emp_map.keys()), width=220, height=34
            )
            self.emp_dropdown.pack(side="left", padx=8)

            ctk.CTkButton(
                ctrl_row,
                text="Process Selected",
                width=140,
                height=34,
                font=FONTS["body_bold"],
                fg_color=theme["success"],
                command=self._generate_single_payroll
            ).pack(side="left", padx=8)

        # ── Filters ────────────────────────────────────────────────────────
        filter_frame = ctk.CTkFrame(self, fg_color=theme["bg_card"], corner_radius=10)
        filter_frame.pack(fill="x", padx=20, pady=(0, 15))

        statuses = ["All", "Draft", "Processed", "Paid"]
        self.status_menu = ctk.CTkOptionMenu(
            filter_frame,
            values=statuses,
            width=130,
            height=34,
            command=lambda _: self.refresh_table()
        )
        self.status_menu.pack(side="left", padx=12, pady=10)

        ctk.CTkButton(
            filter_frame,
            text="🔄 Refresh",
            width=90,
            height=34,
            font=FONTS["body"],
            fg_color=theme["bg_hover"],
            command=self.refresh_table
        ).pack(side="left", padx=8, pady=10)

        # ── Payroll Ledger Table ────────────────────────────────────────────
        columns = [
            {"key": "payroll_id",       "title": "Pay ID",      "width": 70},
            {"key": "emp_code",         "title": "Emp ID",      "width": 90},
            {"key": "employee_name",    "title": "Employee",    "width": 160},
            {"key": "period_str",       "title": "Period",      "width": 110},
            {"key": "basic_str",        "title": "Basic ($)",   "width": 110},
            {"key": "gross_str",        "title": "Gross ($)",   "width": 110},
            {"key": "deduction_str",    "title": "Deductions",  "width": 110},
            {"key": "net_str",          "title": "Net Pay ($)", "width": 120},
            {"key": "status",           "title": "Status",      "width": 100},
        ]

        actions = [
            {
                "title": "📄 Payslip",
                "color": theme["accent"],
                "callback": self._generate_payslip_pdf
            }
        ]

        if self.user and self.user.is_hr():
            actions.append({
                "title": "Mark Paid",
                "color": theme["success"],
                "callback": self._mark_as_paid
            })

        self.table = DataTableWidget(self, columns=columns, actions=actions)
        self.table.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self.refresh_table()

    # ── Data Loading ────────────────────────────────────────────────────────
    def refresh_table(self):
        """Loads payroll records; employees only see their own."""
        if self.employee and not (self.user and self.user.is_hr()):
            records = self.payroll_repo.get_by_period(self.current_month, self.current_year)
            records = [r for r in records if r.employee_id == self.employee.employee_id]
        else:
            records = self.payroll_repo.get_all()

        status_filter = self.status_menu.get()

        data = []
        months = [
            "Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
        ]
        for p in records:
            if status_filter != "All" and p.status != status_filter:
                continue
            m_name = months[p.pay_period_month - 1] if 1 <= p.pay_period_month <= 12 else str(p.pay_period_month)
            data.append({
                "payroll_id":       p.payroll_id,
                "employee_id":      p.employee_id,
                "emp_code":         p.emp_code or f"#{p.employee_id}",
                "employee_name":    p.employee_name or "N/A",
                "department_name":  p.department_name or "—",
                "period_str":       f"{m_name} {p.pay_period_year}",
                "pay_period_month": p.pay_period_month,
                "pay_period_year":  p.pay_period_year,
                "basic_str":        f"${p.basic_salary:,.2f}",
                "gross_str":        f"${p.gross_salary:,.2f}",
                "deduction_str":    f"${p.total_deductions:,.2f}",
                "net_str":          f"${p.net_salary:,.2f}",
                "status":           p.status,
                # raw fields needed for payslip
                "basic_salary":     p.basic_salary,
                "overtime_pay":     p.overtime_pay,
                "bonus":            p.bonus,
                "allowance":        p.allowance,
                "gross_salary":     p.gross_salary,
                "tax_deduction":    p.tax_deduction,
                "late_deduction":   p.late_deduction,
                "leave_deduction":  p.leave_deduction,
                "other_deductions": p.other_deductions,
                "total_deductions": p.total_deductions,
                "net_salary":       p.net_salary,
            })

        self.table.load_data(data)

    # ── Actions ─────────────────────────────────────────────────────────────
    def _batch_generate_payroll(self):
        months = [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        month = months.index(self.month_var.get()) + 1
        year = int(self.year_var.get())
        try:
            ok, skipped, errors = self.payroll_service.batch_process_payroll(month, year)
            msg = f"Batch done: {ok} processed, {skipped} skipped."
            if errors:
                msg += f" {len(errors)} errors."
            ToastNotification(self, message=msg, alert_type="success" if not errors else "warning")
            self.refresh_table()
        except HRMSBaseException as e:
            ToastNotification(self, message=e.message, alert_type="danger")

    def _generate_single_payroll(self):
        months = [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        month = months.index(self.month_var.get()) + 1
        year = int(self.year_var.get())
        emp_key = self.emp_dropdown.get()
        emp_id = self.emp_map.get(emp_key)
        if not emp_id:
            return
        try:
            ok, msg, _ = self.payroll_service.generate_and_save_payroll(emp_id, month, year)
            ToastNotification(self, message=msg, alert_type="success")
            self.refresh_table()
        except HRMSBaseException as e:
            ToastNotification(self, message=e.message, alert_type="danger")

    def _generate_payslip_pdf(self, row_data: Dict[str, Any]):
        """Builds a Payroll entity from row dict and generates PDF payslip."""
        from models.payroll import Payroll
        pay = Payroll(
            payroll_id=row_data.get("payroll_id"),
            employee_id=row_data.get("employee_id"),
            pay_period_month=row_data.get("pay_period_month", self.current_month),
            pay_period_year=row_data.get("pay_period_year", self.current_year),
            basic_salary=row_data.get("basic_salary", 0.0),
            overtime_pay=row_data.get("overtime_pay", 0.0),
            bonus=row_data.get("bonus", 0.0),
            allowance=row_data.get("allowance", 0.0),
            gross_salary=row_data.get("gross_salary", 0.0),
            tax_deduction=row_data.get("tax_deduction", 0.0),
            late_deduction=row_data.get("late_deduction", 0.0),
            leave_deduction=row_data.get("leave_deduction", 0.0),
            other_deductions=row_data.get("other_deductions", 0.0),
            total_deductions=row_data.get("total_deductions", 0.0),
            net_salary=row_data.get("net_salary", 0.0),
            status=row_data.get("status", "Processed"),
            employee_name=row_data.get("employee_name"),
            emp_code=row_data.get("emp_code"),
            department_name=row_data.get("department_name"),
            processed_at=str(date.today())
        )
        try:
            pdf_path = PDFGenerator.generate_payslip_pdf(pay)
            ToastNotification(self, message=f"Payslip saved: {pdf_path.name}", alert_type="success")
            # Auto-open PDF
            if platform.system() == "Windows":
                subprocess.Popen(["start", "", str(pdf_path)], shell=True)
        except Exception as e:
            logger.error(f"Payslip PDF generation error: {e}")
            ToastNotification(self, message=f"PDF Error: {str(e)}", alert_type="danger")

    def _mark_as_paid(self, row_data: Dict[str, Any]):
        pay_id = row_data.get("payroll_id")
        if not pay_id:
            return
        pay = self.payroll_repo.get_by_id(pay_id)
        if pay:
            pay.status = "Paid"
            pay.paid_at = str(date.today())
            self.payroll_repo.update(pay)
            ToastNotification(self, message=f"Payroll #{pay_id} marked as Paid.", alert_type="success")
            self.refresh_table()
