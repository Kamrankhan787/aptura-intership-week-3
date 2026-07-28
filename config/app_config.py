"""
Application Configuration and Design Tokens for Enterprise HRMS System.
"""

import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
LOGS_DIR = BASE_DIR / "logs"
EXPORTS_DIR = BASE_DIR / "exports"
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
IMAGES_DIR = ASSETS_DIR / "images"

# Ensure runtime directories exist
for folder in [DATABASE_DIR, LOGS_DIR, EXPORTS_DIR, ASSETS_DIR, ICONS_DIR, IMAGES_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# Database Configuration
DATABASE_PATH = DATABASE_DIR / "hrms_enterprise.db"

# Application Metadata
APP_NAME = "Enterprise Employee Attendance & Payroll System"
APP_VERSION = "1.0.0"
COMPANY_NAME = "Apex Global Enterprises Inc."

# Session Configuration
SESSION_TIMEOUT_MINUTES = 60
REMEMBER_ME_FILE = BASE_DIR / ".remember_me"

# Attendance & Shift Configuration
DEFAULT_WORK_START_TIME = "09:00"  # 9:00 AM
DEFAULT_WORK_END_TIME = "17:00"    # 5:00 PM
LATE_THRESHOLD_MINUTES = 15        # Late after 9:15 AM
EARLY_LEAVE_THRESHOLD_MINUTES = 15 # Early before 4:45 PM
HALF_DAY_MIN_HOURS = 4.0
FULL_DAY_MIN_HOURS = 7.5

# Overtime Rules
STANDARD_SHIFT_HOURS = 8.0
OVERTIME_BASE_RATE_MULTIPLIER = 1.25
OVERTIME_WEEKEND_MULTIPLIER = 1.50
OVERTIME_HOLIDAY_MULTIPLIER = 2.00

# Color Design System (Support CustomTkinter Dark/Light modes)
THEME_MODE = "dark"  # "dark" or "light"
THEME_COLOR = "blue"

COLORS = {
    "dark": {
        "bg_primary": "#121824",
        "bg_secondary": "#1E293B",
        "bg_card": "#0F172A",
        "bg_hover": "#334155",
        "accent": "#3B82F6",
        "accent_hover": "#2563EB",
        "accent_light": "#60A5FA",
        "text_primary": "#F8FAFC",
        "text_secondary": "#94A3B8",
        "text_muted": "#64748B",
        "success": "#10B981",
        "success_bg": "rgba(16, 185, 129, 0.15)",
        "warning": "#F59E0B",
        "warning_bg": "rgba(245, 158, 11, 0.15)",
        "danger": "#EF4444",
        "danger_bg": "rgba(239, 68, 68, 0.15)",
        "info": "#06B6D4",
        "border": "#334155",
        "divider": "#1E293B"
    },
    "light": {
        "bg_primary": "#F8FAFC",
        "bg_secondary": "#FFFFFF",
        "bg_card": "#F1F5F9",
        "bg_hover": "#E2E8F0",
        "accent": "#2563EB",
        "accent_hover": "#1D4ED8",
        "accent_light": "#93C5FD",
        "text_primary": "#0F172A",
        "text_secondary": "#475569",
        "text_muted": "#94A3B8",
        "success": "#059669",
        "success_bg": "#ECFDF5",
        "warning": "#D97706",
        "warning_bg": "#FFFBEB",
        "danger": "#DC2626",
        "danger_bg": "#FEF2F2",
        "info": "#0891B2",
        "border": "#E2E8F0",
        "divider": "#CBD5E1"
    }
}

# Typography
FONTS = {
    "title": ("Segoe UI", 24, "bold"),
    "subtitle": ("Segoe UI", 18, "bold"),
    "heading": ("Segoe UI", 14, "bold"),
    "body_bold": ("Segoe UI", 12, "bold"),
    "body": ("Segoe UI", 12, "normal"),
    "small": ("Segoe UI", 10, "normal"),
    "monospace": ("Consolas", 11, "normal")
}
