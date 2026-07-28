"""
Main View Container for Enterprise HRMS Desktop Application.
Includes Sidebar navigation, Header, Status Bar, and View switching logic.
"""

import customtkinter as ctk
from typing import Callable, Optional
from datetime import datetime

from config.app_config import COLORS, FONTS, APP_NAME, COMPANY_NAME
from services.auth_service import session_manager, AuthService
from views.dashboard_view import DashboardView
from components.toast_notification import ToastNotification
from utils.logger import get_logger

logger = get_logger()

class MainView(ctk.CTk):
    """Main Application Window."""

    def __init__(self, on_logout_callback: Callable):
        super().__init__()
        self.on_logout_callback = on_logout_callback
        self.auth_service = AuthService()

        self.user = session_manager.get_user()
        self.employee = session_manager.get_employee()

        # Window Setup
        self.title(f"{APP_NAME} - {COMPANY_NAME}")
        self.geometry("1280x780")
        self.minsize(1100, 680)

        theme = COLORS.get("dark")
        self.configure(fg_color=theme["bg_primary"])

        # Grid Layout (0: Sidebar, 1: Content Area)
        self.grid_columnconfigure(0, weight=0)  # Sidebar fixed
        self.grid_columnconfigure(1, weight=1)  # Content area expands
        self.grid_rowconfigure(0, weight=0)     # Header
        self.grid_rowconfigure(1, weight=1)     # Content Area
        self.grid_rowconfigure(2, weight=0)     # Footer Status Bar

        # Current active tab button tracking
        self.nav_buttons = {}
        self.active_view = None

        # Build UI Shell
        self._build_header()
        self._build_sidebar()
        self._build_footer()

        # Workspace Container Frame
        self.content_container = ctk.CTkFrame(self, fg_color="transparent")
        self.content_container.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)

        # Default to Dashboard View
        self.switch_to_tab("Dashboard")

    def _build_header(self):
        theme = COLORS.get("dark")
        self.header_frame = ctk.CTkFrame(
            self,
            fg_color=theme["bg_secondary"],
            height=60,
            corner_radius=0,
            border_width=1,
            border_color=theme["border"]
        )
        self.header_frame.grid(row=0, column=0, columnspan=2, sticky="ew")

        # Company Title
        brand_lbl = ctk.CTkLabel(
            self.header_frame,
            text="⚡ APEX HRMS ENTERPRISE",
            font=("Segoe UI", 18, "bold"),
            text_color=theme["accent_light"]
        )
        brand_lbl.pack(side="left", padx=20)

        # User Badge & Action Buttons on Right
        right_box = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        right_box.pack(side="right", padx=20)

        role_str = self.user.role if self.user else "Guest"
        user_name = self.user.username if self.user else "User"

        # User Badge
        badge_frame = ctk.CTkFrame(right_box, fg_color=theme["bg_card"], corner_radius=20)
        badge_frame.pack(side="left", padx=(0, 15))

        user_icon = ctk.CTkLabel(badge_frame, text="👤", font=("Segoe UI", 14))
        user_icon.pack(side="left", padx=(10, 4), pady=4)

        user_info = ctk.CTkLabel(
            badge_frame,
            text=f"{user_name} ({role_str})",
            font=FONTS["body_bold"],
            text_color=theme["text_primary"]
        )
        user_info.pack(side="left", padx=(0, 10), pady=4)

        # Quick Clock In Button for Employees
        if self.employee:
            self.clock_btn = ctk.CTkButton(
                right_box,
                text="⏱️ Check In",
                width=100,
                height=32,
                font=FONTS["small"],
                fg_color=theme["success"],
                command=self._quick_clock_in
            )
            self.clock_btn.pack(side="left", padx=(0, 15))

        # Logout Button
        logout_btn = ctk.CTkButton(
            right_box,
            text="🔒 Logout",
            width=90,
            height=32,
            font=FONTS["small"],
            fg_color=theme["danger"],
            hover_color="#DC2626",
            command=self._execute_logout
        )
        logout_btn.pack(side="left")

    def _build_sidebar(self):
        theme = COLORS.get("dark")
        self.sidebar_frame = ctk.CTkFrame(
            self,
            fg_color=theme["bg_secondary"],
            width=220,
            corner_radius=0,
            border_width=1,
            border_color=theme["border"]
        )
        self.sidebar_frame.grid(row=1, column=0, sticky="nsew")

        title_lbl = ctk.CTkLabel(
            self.sidebar_frame,
            text="NAVIGATION",
            font=FONTS["small"],
            text_color=theme["text_muted"]
        )
        title_lbl.pack(anchor="w", padx=20, pady=(20, 10))

        # Define Navigation Items based on Role Access
        all_navs = [
            ("Dashboard", "📊 Overview", ["Administrator", "HR Manager", "Employee"]),
            ("Employees", "👥 Employees", ["Administrator", "HR Manager"]),
            ("Attendance", "⏱️ Attendance", ["Administrator", "HR Manager", "Employee"]),
            ("Leave", "🏖️ Leave Requests", ["Administrator", "HR Manager", "Employee"]),
            ("Payroll", "💵 Payroll & Payslips", ["Administrator", "HR Manager", "Employee"]),
            ("Reports", "📈 Reports & Export", ["Administrator", "HR Manager"]),
            ("Audit Logs", "🛡️ Security & Audit", ["Administrator"])
        ]

        user_role = self.user.role if self.user else "Employee"

        for key, label, allowed_roles in all_navs:
            if user_role in allowed_roles:
                btn = ctk.CTkButton(
                    self.sidebar_frame,
                    text=label,
                    anchor="w",
                    height=42,
                    font=FONTS["body_bold"],
                    fg_color="transparent",
                    text_color=theme["text_secondary"],
                    hover_color=theme["bg_hover"],
                    command=lambda k=key: self.switch_to_tab(k)
                )
                btn.pack(fill="x", padx=10, pady=4)
                self.nav_buttons[key] = btn

    def _build_footer(self):
        theme = COLORS.get("dark")
        self.footer_frame = ctk.CTkFrame(
            self,
            fg_color=theme["bg_card"],
            height=28,
            corner_radius=0
        )
        self.footer_frame.grid(row=2, column=0, columnspan=2, sticky="ew")

        status_txt = f"Connected: SQLite WAL Mode | User: {self.user.username if self.user else 'Guest'} | Session Active"
        self.status_lbl = ctk.CTkLabel(
            self.footer_frame,
            text=status_txt,
            font=FONTS["small"],
            text_color=theme["text_muted"]
        )
        self.status_lbl.pack(side="left", padx=20)

        self.time_lbl = ctk.CTkLabel(
            self.footer_frame,
            text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            font=FONTS["small"],
            text_color=theme["text_muted"]
        )
        self.time_lbl.pack(side="right", padx=20)
        self._update_clock()

    def _update_clock(self):
        self.time_lbl.configure(text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.after(1000, self._update_clock)

    def switch_to_tab(self, tab_name: str):
        theme = COLORS.get("dark")

        # Highlight Active Nav Button
        for k, btn in self.nav_buttons.items():
            if k == tab_name:
                btn.configure(fg_color=theme["accent"], text_color="#FFFFFF")
            else:
                btn.configure(fg_color="transparent", text_color=theme["text_secondary"])

        # Clear Content Container
        for child in self.content_container.winfo_children():
            child.destroy()

        # Instantiate Selected View Module
        if tab_name == "Dashboard":
            self.active_view = DashboardView(self.content_container)
            self.active_view.pack(fill="both", expand=True)
        elif tab_name == "Employees":
            from views.employee_view import EmployeeView
            self.active_view = EmployeeView(self.content_container)
            self.active_view.pack(fill="both", expand=True)
        elif tab_name == "Attendance":
            from views.attendance_view import AttendanceView
            self.active_view = AttendanceView(self.content_container)
            self.active_view.pack(fill="both", expand=True)
        elif tab_name == "Leave":
            from views.leave_view import LeaveView
            self.active_view = LeaveView(self.content_container)
            self.active_view.pack(fill="both", expand=True)
        elif tab_name == "Payroll":
            from views.payroll_view import PayrollView
            self.active_view = PayrollView(self.content_container)
            self.active_view.pack(fill="both", expand=True)
        elif tab_name == "Reports":
            from views.reports_view import ReportsView
            self.active_view = ReportsView(self.content_container)
            self.active_view.pack(fill="both", expand=True)
        elif tab_name == "Audit Logs":
            from views.audit_view import AuditView
            self.active_view = AuditView(self.content_container)
            self.active_view.pack(fill="both", expand=True)

    def _quick_clock_in(self):
        if not self.employee:
            return
        from services.attendance_service import AttendanceService
        att_service = AttendanceService()
        success, msg = att_service.quick_clock_in_out(self.employee.employee_id)
        if success:
            ToastNotification(self, message=msg, alert_type="success")
            if isinstance(self.active_view, DashboardView):
                self.active_view.refresh_dashboard()
        else:
            ToastNotification(self, message=msg, alert_type="warning")

    def _execute_logout(self):
        self.auth_service.logout()
        self.destroy()
        if self.on_logout_callback:
            self.on_logout_callback()
