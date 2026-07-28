"""
Embedded Matplotlib Chart Component for CustomTkinter Views.
"""

import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from typing import List, Dict, Any
from config.app_config import COLORS

class EmbeddedChartWidget(ctk.CTkFrame):
    """Container for Matplotlib charts formatted in dark/light mode aesthetics."""

    def __init__(self, master, title: str, chart_type: str = "bar"):
        theme = COLORS.get("dark")
        super().__init__(
            master,
            fg_color=theme["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=theme["border"]
        )

        self.chart_type = chart_type
        
        # Title Label
        self.title_lbl = ctk.CTkLabel(
            self,
            text=title,
            font=("Segoe UI", 13, "bold"),
            text_color=theme["text_primary"]
        )
        self.title_lbl.pack(anchor="w", padx=16, pady=(12, 4))

        # Canvas Frame
        self.canvas_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.canvas_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.figure = None
        self.canvas = None

    def plot_bar_chart(self, categories: List[str], values: List[float], color: str = "#3B82F6"):
        """Plots a styled bar chart for weekly trends."""
        self._clear_canvas()

        fig, ax = plt.subplots(figsize=(5, 2.6), dpi=100)
        fig.patch.set_facecolor("#0F172A")
        ax.set_facecolor("#0F172A")

        bars = ax.bar(categories, values, color=color, width=0.55, edgecolor="none", zorder=3)
        ax.grid(axis="y", color="#334155", linestyle="--", alpha=0.7, zorder=0)

        # Style Spines and Ticks
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#64748B")
        ax.spines["bottom"].set_color("#64748B")

        ax.tick_params(axis="x", colors="#94A3B8", labelsize=9)
        ax.tick_params(axis="y", colors="#94A3B8", labelsize=9)

        # Value annotations above bars
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f"{int(height)}",
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha="center", va="bottom",
                        color="#F8FAFC", fontsize=8, fontweight="bold")

        fig.tight_layout()
        self._render_figure(fig)

    def plot_donut_chart(self, labels: List[str], sizes: List[float], colors: List[str]):
        """Plots a styled donut chart for department payroll distribution."""
        self._clear_canvas()

        fig, ax = plt.subplots(figsize=(4.2, 2.6), dpi=100)
        fig.patch.set_facecolor("#0F172A")
        ax.set_facecolor("#0F172A")

        wedges, texts, autotexts = ax.pie(
            sizes,
            labels=labels,
            autopct="%1.0f%%",
            pctdistance=0.75,
            startangle=140,
            colors=colors,
            textprops=dict(color="#94A3B8", fontsize=8),
            wedgeprops=dict(width=0.45, edgecolor="#0F172A", linewidth=2)
        )

        for autotext in autotexts:
            autotext.set_color("#FFFFFF")
            autotext.set_fontsize(8)
            autotext.set_weight("bold")

        fig.tight_layout()
        self._render_figure(fig)

    def _clear_canvas(self):
        if self.canvas:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None
        if self.figure:
            plt.close(self.figure)
            self.figure = None

    def _render_figure(self, fig):
        self.figure = fig
        self.canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
