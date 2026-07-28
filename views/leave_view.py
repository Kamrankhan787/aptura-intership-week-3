"""
Leave Management View.
Renders leave balance overview cards, leave request table, and approval dialogs.
"""

import customtkinter as ctk
from datetime import date
from typing import Optional, Dict, Any

from config.app_config import COLORS, FONTS
from components.card_widget import MetricCard
from components.table_widget import DataTableWidget
from components.toast_notification import ToastNotification
from services.leave_service import LeaveService
from services.auth_service import session_manager
from utils.exceptions import HRMSBaseException
from utils.logger import get_logger

logger = get_logger()

class LeaveView(ctk.CTkFrame):
    """Leave Management Panel."""

    def __init__(self, master):
        theme = COLORS.get("dark")
        super().__init__(master, fg_color="transparent")

        self.leave_service = LeaveService()
        self.user = session_manager.get_user()
        self.employee = session_manager.get_employee()

        # Header Title Bar
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(self.header_frame, text="Leave Management & Requests", font=FONTS["title"], text_color=theme["text_primary"]).pack(side="left")

        if self.employee:
            ctk.CTkButton(
                self.header_frame,
                text="➕ Apply for Leave",
                width=160,
                height=36,
                font=FONTS["body_bold"],
                fg_color=theme["accent"],
                command=self._open_apply_leave_modal
            ).pack(side="right")

        # Leave Balances Cards Frame (for logged in employee)
        if self.employee:
            self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
            self.cards_frame.pack(fill="x", padx=20, pady=(0, 15))

            for i in range(4):
                self.cards_frame.grid_columnconfigure(i, weight=1, uniform="lcard")

            balances = self.leave_service.get_employee_leave_balance(self.employee.employee_id)

            self.card_sick = MetricCard(self.cards_frame, "Sick Leave", f"{balances.get('Sick Leave', 10)} days", "🤒", "#3B82F6")
            self.card_sick.grid(row=0, column=0, padx=6, pady=4, sticky="ew")

            self.card_annual = MetricCard(self.cards_frame, "Annual Leave", f"{balances.get('Annual Leave', 15)} days", "🏖️", "#10B981")
            self.card_annual.grid(row=0, column=1, padx=6, pady=4, sticky="ew")

            self.card_casual = MetricCard(self.cards_frame, "Casual Leave", f"{balances.get('Casual Leave', 10)} days", "☕", "#F59E0B")
            self.card_casual.grid(row=0, column=2, padx=6, pady=4, sticky="ew")

            self.card_emergency = MetricCard(self.cards_frame, "Emergency Leave", f"{balances.get('Emergency Leave', 5)} days", "🚨", "#EF4444")
            self.card_emergency.grid(row=0, column=3, padx=6, pady=4, sticky="ew")

        # Status Filter Toolbar
        self.filter_frame = ctk.CTkFrame(self, fg_color=theme["bg_card"], corner_radius=10)
        self.filter_frame.pack(fill="x", padx=20, pady=(0, 15))

        statuses = ["All Statuses", "Pending", "Approved", "Rejected"]
        self.status_menu = ctk.CTkOptionMenu(
            self.filter_frame,
            values=statuses,
            width=160,
            height=36,
            font=FONTS["body"],
            command=lambda val: self.refresh_table()
        )
        self.status_menu.pack(side="left", padx=12, pady=10)

        # Table Columns & Actions
        columns = [
            {"key": "leave_id", "title": "Req ID", "width": 80},
            {"key": "employee_name", "title": "Employee", "width": 160},
            {"key": "leave_type", "title": "Leave Type", "width": 130},
            {"key": "start_date", "title": "Start Date", "width": 100},
            {"key": "end_date", "title": "End Date", "width": 100},
            {"key": "days_str", "title": "Days", "width": 70},
            {"key": "reason", "title": "Reason", "width": 200},
            {"key": "status", "title": "Status", "width": 100}
        ]

        actions = None
        if self.user and self.user.is_hr():
            actions = [
                {"title": "Approve", "color": theme["success"], "callback": lambda r: self._handle_approval(r, "Approved")},
                {"title": "Reject", "color": theme["danger"], "callback": lambda r: self._handle_approval(r, "Rejected")}
            ]

        self.table = DataTableWidget(self, columns=columns, actions=actions)
        self.table.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self.refresh_table()

    def refresh_table(self):
        status_val = self.status_menu.get()
        emp_id = self.employee.employee_id if self.employee else None
        role = self.user.role if self.user else "Employee"

        leaves = self.leave_service.get_leaves_for_user(role, emp_id, status_val)

        data = []
        for l in leaves:
            data.append({
                "leave_id": l.leave_id,
                "employee_name": l.employee_name or f"Emp #{l.employee_id}",
                "leave_type": l.leave_type,
                "start_date": l.start_date,
                "end_date": l.end_date,
                "days_str": f"{l.total_days} d",
                "reason": l.reason,
                "status": l.status
            })

        self.table.load_data(data)

    def _open_apply_leave_modal(self):
        ApplyLeaveModal(self, on_save=self._save_leave_request)

    def _save_leave_request(self, data: Dict[str, Any], modal_win):
        try:
            emp_id = self.employee.employee_id
            self.leave_service.apply_for_leave(emp_id, data["leave_type"], data["start_date"], data["end_date"], data["reason"])
            ToastNotification(self, message="Leave application submitted.", alert_type="success")
            modal_win.destroy()
            self.refresh_table()
        except HRMSBaseException as e:
            ToastNotification(modal_win, message=e.message, alert_type="danger")

    def _handle_approval(self, row_data: Dict[str, Any], new_status: str):
        leave_id = row_data["leave_id"]
        try:
            self.leave_service.update_leave_status(leave_id, new_status, f"Decision by {self.user.username}")
            ToastNotification(self, message=f"Leave request #{leave_id} marked as {new_status}.", alert_type="success")
            self.refresh_table()
        except HRMSBaseException as e:
            ToastNotification(self, message=e.message, alert_type="danger")

class ApplyLeaveModal(ctk.CTkToplevel):
    """Modal for Employees to submit Leave Requests."""

    def __init__(self, master, on_save):
        super().__init__(master)
        self.on_save = on_save

        self.title("Apply for Leave")
        self.geometry("460x480")
        self.resizable(False, False)
        self.grab_set()

        theme = COLORS.get("dark")
        self.configure(fg_color=theme["bg_card"])

        ctk.CTkLabel(self, text="New Leave Request Application", font=FONTS["heading"], text_color=theme["text_primary"]).pack(pady=(16, 12))

        form_box = ctk.CTkFrame(self, fg_color="transparent")
        form_box.pack(fill="both", expand=True, padx=24)

        # Leave Type
        ctk.CTkLabel(form_box, text="Leave Type", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(anchor="w", pady=(8, 2))
        types = ["Sick Leave", "Annual Leave", "Casual Leave", "Emergency Leave"]
        self.type_dropdown = ctk.CTkOptionMenu(form_box, values=types, width=380)
        self.type_dropdown.pack(pady=(0, 10))

        # Start Date
        ctk.CTkLabel(form_box, text="Start Date (YYYY-MM-DD)", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(anchor="w", pady=(4, 2))
        self.start_date_entry = ctk.CTkEntry(form_box, width=380, font=FONTS["body"])
        self.start_date_entry.insert(0, str(date.today()))
        self.start_date_entry.pack(pady=(0, 10))

        # End Date
        ctk.CTkLabel(form_box, text="End Date (YYYY-MM-DD)", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(anchor="w", pady=(4, 2))
        self.end_date_entry = ctk.CTkEntry(form_box, width=380, font=FONTS["body"])
        self.end_date_entry.insert(0, str(date.today()))
        self.end_date_entry.pack(pady=(0, 10))

        # Reason
        ctk.CTkLabel(form_box, text="Reason for Leave", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(anchor="w", pady=(4, 2))
        self.reason_entry = ctk.CTkEntry(form_box, width=380, font=FONTS["body"], placeholder_text="Detailed reason...")
        self.reason_entry.pack(pady=(0, 15))

        # Buttons
        btn_box = ctk.CTkFrame(self, fg_color="transparent")
        btn_box.pack(fill="x", padx=24, pady=16)

        ctk.CTkButton(btn_box, text="Cancel", width=110, fg_color=theme["bg_hover"], command=self.destroy).pack(side="left")
        ctk.CTkButton(btn_box, text="Submit Request", width=150, fg_color=theme["accent"], command=self._submit).pack(side="right")

    def _submit(self):
        data = {
            "leave_type": self.type_dropdown.get(),
            "start_date": self.start_date_entry.get().strip(),
            "end_date": self.end_date_entry.get().strip(),
            "reason": self.reason_entry.get().strip()
        }
        self.on_save(data, self)
