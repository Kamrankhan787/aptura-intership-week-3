"""
Splash Screen View.
Displays corporate branding, initializes runtime databases, and loads resources before opening Login.
"""

import customtkinter as ctk
from PIL import Image, ImageDraw
import os
import sys
from pathlib import Path

from config.app_config import COLORS, FONTS, APP_NAME, APP_VERSION, COMPANY_NAME
from database.seed import seed_database
from utils.logger import get_logger

logger = get_logger()

class SplashScreen(ctk.CTk):
    """Animated Splash Window for system bootstrapping."""

    def __init__(self, on_complete_callback):
        super().__init__()
        self.on_complete_callback = on_complete_callback
        
        # Configure Window
        self.title(f"{APP_NAME} - Starting...")
        self.geometry("620x380")
        self.resizable(False, False)

        # Center on screen
        self.eval("tk::PlaceWindow . center")
        
        # Frameless / Splash style
        self.overrideredirect(True)

        theme = COLORS.get("dark")
        self.configure(fg_color=theme["bg_primary"])

        # Main Card Frame
        self.main_frame = ctk.CTkFrame(
            self,
            fg_color=theme["bg_card"],
            corner_radius=16,
            border_width=1,
            border_color=theme["border"]
        )
        self.main_frame.pack(fill="both", expand=True, padx=12, pady=12)

        # Logo / Badge Icon
        self.logo_label = ctk.CTkLabel(
            self.main_frame,
            text="⚡ HRMS PRO",
            font=("Segoe UI", 28, "bold"),
            text_color=theme["accent_light"]
        )
        self.logo_label.pack(pady=(45, 5))

        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text=APP_NAME,
            font=FONTS["heading"],
            text_color=theme["text_primary"]
        )
        self.title_label.pack(pady=(0, 2))

        self.company_label = ctk.CTkLabel(
            self.main_frame,
            text=f"{COMPANY_NAME} • Version {APP_VERSION}",
            font=FONTS["small"],
            text_color=theme["text_muted"]
        )
        self.company_label.pack(pady=(0, 40))

        # Progress Bar
        self.progress_bar = ctk.CTkProgressBar(
            self.main_frame,
            width=460,
            height=10,
            corner_radius=5,
            progress_color=theme["accent"],
            fg_color=theme["bg_hover"]
        )
        self.progress_bar.pack(pady=(10, 10))
        self.progress_bar.set(0.0)

        # Status Label
        self.status_label = ctk.CTkLabel(
            self.main_frame,
            text="Initializing Enterprise HRMS Engine...",
            font=FONTS["small"],
            text_color=theme["text_secondary"]
        )
        self.status_label.pack(pady=(0, 20))

        # Start loading sequence
        self.after(200, self._step_1_init_db)

    def _step_1_init_db(self):
        self.status_label.configure(text="Connecting to database and initializing schema...")
        self.progress_bar.set(0.35)
        try:
            seed_database()
        except Exception as e:
            logger.error(f"Error during splash database seed: {e}")
        self.after(400, self._step_2_load_resources)

    def _step_2_load_resources(self):
        self.status_label.configure(text="Loading configuration and security tokens...")
        self.progress_bar.set(0.75)
        self.after(400, self._step_3_finish)

    def _step_3_finish(self):
        self.status_label.configure(text="System ready. Launching login module...")
        self.progress_bar.set(1.0)
        self.after(300, self._close_and_open_login)

    def _close_and_open_login(self):
        self.destroy()
        if self.on_complete_callback:
            self.on_complete_callback()
