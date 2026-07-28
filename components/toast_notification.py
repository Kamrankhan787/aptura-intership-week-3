"""
Reusable Toast Notification Component for CustomTkinter.
Displays transient success, warning, or error alerts.
"""

import customtkinter as ctk
from config.app_config import COLORS, FONTS

class ToastNotification(ctk.CTkFrame):
    """Floating alert notification banner."""

    def __init__(self, master, message: str, alert_type: str = "info", duration_ms: int = 3500):
        theme = COLORS.get("dark")
        
        bg_color = theme["bg_secondary"]
        text_color = theme["text_primary"]
        border_color = theme["info"]

        if alert_type == "success":
            border_color = theme["success"]
        elif alert_type == "danger" or alert_type == "error":
            border_color = theme["danger"]
        elif alert_type == "warning":
            border_color = theme["warning"]

        super().__init__(
            master,
            fg_color=bg_color,
            border_color=border_color,
            border_width=2,
            corner_radius=8
        )

        self.message_label = ctk.CTkLabel(
            self,
            text=message,
            font=FONTS["body_bold"],
            text_color=text_color,
            wraplength=350,
            justify="center"
        )
        self.message_label.pack(padx=20, pady=12)

        # Place toast near bottom center of master
        self.place(relx=0.5, rely=0.92, anchor="center")

        # Auto dismiss
        self.after(duration_ms, self.destroy)
