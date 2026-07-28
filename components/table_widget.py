"""
Reusable CustomTkinter Data Table Component.
Displays paginated, styled data tables with custom row actions.
"""

import customtkinter as ctk
from typing import List, Dict, Any, Callable, Optional
from config.app_config import COLORS, FONTS

class DataTableWidget(ctk.CTkFrame):
    """Modern Scrollable Data Table Component."""

    def __init__(self, master, columns: List[Dict[str, Any]], actions: Optional[List[Dict[str, Any]]] = None):
        """
        columns: List of dicts, e.g. [{"key": "emp_code", "title": "Emp ID", "width": 100}]
        actions: List of dicts, e.g. [{"title": "Edit", "color": "#3B82F6", "callback": fn}]
        """
        theme = COLORS.get("dark")
        super().__init__(
            master,
            fg_color=theme["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=theme["border"]
        )

        self.columns = columns
        self.actions = actions or []

        # Table Header
        self.header_frame = ctk.CTkFrame(self, fg_color=theme["bg_secondary"], height=40, corner_radius=0)
        self.header_frame.pack(fill="x", padx=2, pady=(2, 0))

        for col in self.columns:
            lbl = ctk.CTkLabel(
                self.header_frame,
                text=col["title"],
                font=FONTS["body_bold"],
                text_color=theme["text_primary"],
                width=col.get("width", 120),
                anchor=col.get("anchor", "w")
            )
            lbl.pack(side="left", padx=8, pady=8)

        if self.actions:
            lbl = ctk.CTkLabel(
                self.header_frame,
                text="Actions",
                font=FONTS["body_bold"],
                text_color=theme["text_primary"],
                width=140,
                anchor="center"
            )
            lbl.pack(side="right", padx=12, pady=8)

        # Scrollable Data Rows Frame
        self.rows_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.rows_frame.pack(fill="both", expand=True, padx=2, pady=2)

    def load_data(self, data_list: List[Dict[str, Any]]):
        """Renders rows into table."""
        theme = COLORS.get("dark")

        # Clear existing rows
        for child in self.rows_frame.winfo_children():
            child.destroy()

        if not data_list:
            empty_lbl = ctk.CTkLabel(
                self.rows_frame,
                text="No records found.",
                font=FONTS["body"],
                text_color=theme["text_muted"]
            )
            empty_lbl.pack(pady=40)
            return

        for idx, row_data in enumerate(data_list):
            row_bg = theme["bg_primary"] if idx % 2 == 0 else theme["bg_secondary"]
            row_frame = ctk.CTkFrame(self.rows_frame, fg_color=row_bg, height=44, corner_radius=4)
            row_frame.pack(fill="x", pady=2)

            for col in self.columns:
                key = col["key"]
                val = str(row_data.get(key, ""))
                
                # Format currency or status colors if specified
                text_color = theme["text_primary"]
                if val in ["Active", "Present", "Approved", "Paid"]:
                    text_color = theme["success"]
                elif val in ["Late", "Pending", "Draft", "Early Leave"]:
                    text_color = theme["warning"]
                elif val in ["Absent", "Rejected", "Terminated"]:
                    text_color = theme["danger"]

                lbl = ctk.CTkLabel(
                    row_frame,
                    text=val,
                    font=FONTS["body"],
                    text_color=text_color,
                    width=col.get("width", 120),
                    anchor=col.get("anchor", "w")
                )
                lbl.pack(side="left", padx=8, pady=8)

            # Action Buttons on Right
            if self.actions:
                action_box = ctk.CTkFrame(row_frame, fg_color="transparent")
                action_box.pack(side="right", padx=8, pady=4)

                for act in self.actions:
                    btn = ctk.CTkButton(
                        action_box,
                        text=act["title"],
                        width=act.get("width", 60),
                        height=28,
                        font=FONTS["small"],
                        fg_color=act.get("color", theme["accent"]),
                        command=lambda a=act, r=row_data: a["callback"](r)
                    )
                    btn.pack(side="left", padx=4)
