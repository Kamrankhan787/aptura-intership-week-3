"""
Security & Audit Logs View — Admin Only.
Displays a searchable, paginated table of system audit events.
"""

import customtkinter as ctk
from config.app_config import COLORS, FONTS
from components.table_widget import DataTableWidget
from repositories.audit_repository import AuditRepository
from utils.logger import get_logger

logger = get_logger()


class AuditView(ctk.CTkFrame):
    """System Audit Trail & Security Monitor Panel."""

    def __init__(self, master):
        theme = COLORS.get("dark")
        super().__init__(master, fg_color="transparent")

        self.audit_repo = AuditRepository()

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(
            header,
            text="Security & Audit Trail",
            font=FONTS["title"],
            text_color=theme["text_primary"]
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="🔄 Refresh",
            width=90, height=34,
            font=FONTS["body"],
            fg_color=theme["bg_hover"],
            command=self.refresh_table
        ).pack(side="right")

        # Module Filter
        filter_frame = ctk.CTkFrame(self, fg_color=theme["bg_card"], corner_radius=10)
        filter_frame.pack(fill="x", padx=20, pady=(0, 15))

        modules = ["All Modules", "Authentication", "Employee Management", "Attendance", "Payroll", "Leave Management", "RBAC", "Database"]
        self.module_menu = ctk.CTkOptionMenu(
            filter_frame, values=modules, width=200, height=34,
            command=lambda _: self.refresh_table()
        )
        self.module_menu.pack(side="left", padx=12, pady=10)

        # Table
        columns = [
            {"key": "log_id",      "title": "Log ID",   "width": 70},
            {"key": "created_at",  "title": "Timestamp","width": 160},
            {"key": "username",    "title": "User",     "width": 110},
            {"key": "module",      "title": "Module",   "width": 150},
            {"key": "action",      "title": "Action",   "width": 180},
            {"key": "details",     "title": "Details",  "width": 280},
        ]

        self.table = DataTableWidget(self, columns=columns, actions=None)
        self.table.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self.refresh_table()

    def refresh_table(self):
        module_filter = self.module_menu.get()
        logs = self.audit_repo.get_all()

        data = []
        for log in logs:
            if module_filter != "All Modules" and log.module != module_filter:
                continue
            data.append({
                "log_id":     log.log_id,
                "created_at": log.created_at or "—",
                "username":   log.username or "system",
                "module":     log.module,
                "action":     log.action,
                "details":    (log.details or "")[:80],
            })

        self.table.load_data(data)
