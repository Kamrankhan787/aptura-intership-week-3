"""
Login View.
Modern CustomTkinter Login Window supporting Authentication, Remember Me, Show Password, and Role selection.
"""

import customtkinter as ctk
from typing import Callable, Optional
from config.app_config import COLORS, FONTS, APP_NAME, COMPANY_NAME
from controllers.auth_controller import AuthController
from components.toast_notification import ToastNotification
from utils.logger import get_logger

logger = get_logger()

class LoginView(ctk.CTk):
    """Modern Enterprise Login Window."""

    def __init__(self, on_login_success_callback: Callable):
        super().__init__()
        self.on_login_success = on_login_success_callback
        self.auth_controller = AuthController()

        # Window Config
        self.title(f"Login - {APP_NAME}")
        self.geometry("900x580")
        self.resizable(False, False)
        self.eval("tk::PlaceWindow . center")

        theme = COLORS.get("dark")
        self.configure(fg_color=theme["bg_primary"])

        # Main Layout (Left: Hero Panel, Right: Login Form)
        self.grid_columnconfigure(0, weight=4)
        self.grid_columnconfigure(1, weight=5)
        self.grid_rowconfigure(0, weight=1)

        # ---------------- Left Branding Panel ----------------
        self.hero_frame = ctk.CTkFrame(
            self,
            fg_color=theme["bg_secondary"],
            corner_radius=0
        )
        self.hero_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)

        self.hero_title = ctk.CTkLabel(
            self.hero_frame,
            text="APEX HRMS",
            font=("Segoe UI", 32, "bold"),
            text_color=theme["accent_light"]
        )
        self.hero_title.pack(pady=(110, 10))

        self.hero_subtitle = ctk.CTkLabel(
            self.hero_frame,
            text="Enterprise Attendance & Payroll\nAutomation System",
            font=FONTS["heading"],
            text_color=theme["text_primary"],
            justify="center"
        )
        self.hero_subtitle.pack(pady=(0, 20))

        self.hero_desc = ctk.CTkLabel(
            self.hero_frame,
            text="• Role-Based Access Control\n• Automated Overtime Engine\n• Instant Payslip Generator\n• Comprehensive Analytics",
            font=FONTS["body"],
            text_color=theme["text_muted"],
            justify="left"
        )
        self.hero_desc.pack(pady=(10, 30))

        # Demo Autofill Quick Buttons (for reviewer convenience)
        self.demo_frame = ctk.CTkFrame(self.hero_frame, fg_color=theme["bg_card"], corner_radius=10)
        self.demo_frame.pack(padx=30, pady=10, fill="x")

        ctk.CTkLabel(self.demo_frame, text="Quick Demo Logins:", font=FONTS["small"], text_color=theme["text_secondary"]).pack(pady=(8, 4))
        
        btn_box = ctk.CTkFrame(self.demo_frame, fg_color="transparent")
        btn_box.pack(pady=(0, 8))

        ctk.CTkButton(btn_box, text="Admin", width=75, height=26, font=FONTS["small"],
                       fg_color=theme["accent"], command=lambda: self._fill_demo("admin", "Admin@123")).pack(side="left", padx=4)
        ctk.CTkButton(btn_box, text="HR Manager", width=85, height=26, font=FONTS["small"],
                       fg_color=theme["warning"], text_color="#000", command=lambda: self._fill_demo("hr_manager", "HR@123")).pack(side="left", padx=4)
        ctk.CTkButton(btn_box, text="Employee", width=80, height=26, font=FONTS["small"],
                       fg_color=theme["success"], command=lambda: self._fill_demo("emp001", "Emp@123")).pack(side="left", padx=4)

        # ---------------- Right Form Panel ----------------
        self.form_frame = ctk.CTkFrame(
            self,
            fg_color=theme["bg_card"],
            corner_radius=0
        )
        self.form_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)

        self.form_title = ctk.CTkLabel(
            self.form_frame,
            text="Account Login",
            font=FONTS["title"],
            text_color=theme["text_primary"]
        )
        self.form_title.pack(pady=(60, 5))

        self.form_sub = ctk.CTkLabel(
            self.form_frame,
            text="Sign in to access your HR portal",
            font=FONTS["body"],
            text_color=theme["text_muted"]
        )
        self.form_sub.pack(pady=(0, 30))

        # Username Input
        self.username_label = ctk.CTkLabel(
            self.form_frame, text="Username / Email", font=FONTS["body_bold"], text_color=theme["text_secondary"]
        )
        self.username_label.pack(anchor="w", padx=60, pady=(10, 2))

        self.username_entry = ctk.CTkEntry(
            self.form_frame,
            width=340,
            height=42,
            placeholder_text="Enter your username",
            font=FONTS["body"]
        )
        self.username_entry.pack(padx=60, pady=(0, 15))

        # Password Input
        self.password_label = ctk.CTkLabel(
            self.form_frame, text="Password", font=FONTS["body_bold"], text_color=theme["text_secondary"]
        )
        self.password_label.pack(anchor="w", padx=60, pady=(5, 2))

        self.password_entry = ctk.CTkEntry(
            self.form_frame,
            width=340,
            height=42,
            placeholder_text="••••••••••••",
            show="•",
            font=FONTS["body"]
        )
        self.password_entry.pack(padx=60, pady=(0, 10))

        # Checkboxes (Show Password & Remember Me)
        self.options_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        self.options_frame.pack(fill="x", padx=60, pady=(0, 25))

        self.show_pass_var = ctk.BooleanVar(value=False)
        self.show_pass_chk = ctk.CTkCheckBox(
            self.options_frame,
            text="Show Password",
            variable=self.show_pass_var,
            command=self._toggle_password_visibility,
            font=FONTS["small"],
            text_color=theme["text_muted"]
        )
        self.show_pass_chk.pack(side="left")

        self.remember_var = ctk.BooleanVar(value=False)
        self.remember_chk = ctk.CTkCheckBox(
            self.options_frame,
            text="Remember Me",
            variable=self.remember_var,
            font=FONTS["small"],
            text_color=theme["text_muted"]
        )
        self.remember_chk.pack(side="right")

        # Submit Login Button
        self.login_button = ctk.CTkButton(
            self.form_frame,
            text="SIGN IN",
            width=340,
            height=46,
            font=FONTS["heading"],
            fg_color=theme["accent"],
            hover_color=theme["accent_hover"],
            command=self._execute_login
        )
        self.login_button.pack(padx=60, pady=(10, 20))

        # Check remembered username
        remembered = self.auth_controller.get_remembered_user()
        if remembered:
            self.username_entry.insert(0, remembered)
            self.remember_var.set(True)
            self.password_entry.focus()
        else:
            self.username_entry.focus()

        # Bind Enter key to submit
        self.bind("<Return>", lambda event: self._execute_login())

    def _fill_demo(self, user: str, pwd: str):
        self.username_entry.delete(0, "end")
        self.username_entry.insert(0, user)
        self.password_entry.delete(0, "end")
        self.password_entry.insert(0, pwd)

    def _toggle_password_visibility(self):
        if self.show_pass_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="•")

    def _execute_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        remember_me = self.remember_var.get()

        success, msg, session_data = self.auth_controller.handle_login(username, password, remember_me)

        if success:
            ToastNotification(self, message=msg, alert_type="success", duration_ms=1500)
            self.after(800, lambda: self._on_success_finish(session_data))
        else:
            ToastNotification(self, message=msg, alert_type="danger", duration_ms=3000)

    def _on_success_finish(self, session_data):
        self.destroy()
        if self.on_login_success:
            self.on_login_success(session_data)
