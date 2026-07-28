"""
Reusable Metric/KPI Card Widget for Executive Dashboard.
"""

import customtkinter as ctk
from typing import Optional
from config.app_config import COLORS, FONTS

class MetricCard(ctk.CTkFrame):
    """Modern Dashboard KPI Card with icon, title, metric value, and accent border."""

    def __init__(self, master, title: str, value: str, icon_symbol: str = "📊", 
                 accent_color: str = "#3B82F6", subtext: Optional[str] = None):
        theme = COLORS.get("dark")
        
        super().__init__(
            master,
            fg_color=theme["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=theme["border"]
        )

        # Header Row (Icon + Title)
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=16, pady=(14, 4))

        icon_lbl = ctk.CTkLabel(header_frame, text=icon_symbol, font=("Segoe UI", 20))
        icon_lbl.pack(side="left", padx=(0, 8))

        title_lbl = ctk.CTkLabel(
            header_frame,
            text=title,
            font=FONTS["small"],
            text_color=theme["text_secondary"]
        )
        title_lbl.pack(side="left")

        # Value Row
        self.value_lbl = ctk.CTkLabel(
            self,
            text=value,
            font=("Segoe UI", 26, "bold"),
            text_color=accent_color
        )
        self.value_lbl.pack(anchor="w", padx=16, pady=(0, 4))

        # Subtext Row if provided
        if subtext:
            sub_lbl = ctk.CTkLabel(
                self,
                text=subtext,
                font=FONTS["small"],
                text_color=theme["text_muted"]
            )
            sub_lbl.pack(anchor="w", padx=16, pady=(0, 12))
        else:
            # Spacer padding
            ctk.CTkFrame(self, height=8, fg_color="transparent").pack()

    def update_value(self, new_value: str):
        self.value_lbl.configure(text=new_value)
