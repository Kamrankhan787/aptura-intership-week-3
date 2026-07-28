"""
Enterprise HRMS Application Entry Point.

Bootstraps the system:
  1. Sets CustomTkinter appearance defaults
  2. Shows the animated Splash Screen (initialises DB + seed)
  3. Opens the Login Window
  4. On successful auth → opens the Main Dashboard Shell
  5. On Logout → returns to Login Window
"""

import sys
import os
from pathlib import Path

# Ensure project root is on sys.path for all module imports
ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

import customtkinter as ctk

from config.app_config import THEME_MODE, THEME_COLOR
from views.splash_view import SplashScreen
from views.login_view import LoginView
from views.main_view import MainView
from utils.logger import get_logger

logger = get_logger()


def launch_main_app(session_data: dict) -> None:
    """Opens the main application window after successful login."""
    app = MainView(on_logout_callback=launch_login)
    logger.info(f"Main dashboard launched for user: {session_data['user'].username}")
    app.mainloop()


def launch_login() -> None:
    """Opens the Login window (called at startup and after logout)."""
    login = LoginView(on_login_success_callback=launch_main_app)
    logger.info("Login window opened.")
    login.mainloop()


def launch_splash() -> None:
    """Opens the Splash Screen which triggers the login window when done."""
    splash = SplashScreen(on_complete_callback=launch_login)
    logger.info("Splash screen started.")
    splash.mainloop()


if __name__ == "__main__":
    # Apply global CustomTkinter theme
    ctk.set_appearance_mode(THEME_MODE)
    ctk.set_default_color_theme(THEME_COLOR)

    logger.info("=" * 60)
    logger.info("Enterprise Employee Attendance & Payroll System — Starting")
    logger.info("=" * 60)

    launch_splash()
