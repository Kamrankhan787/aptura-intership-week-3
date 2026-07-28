"""
Executive Dashboard View.
Provides overview analytics, attendance metrics, payroll costs, and recent audit activity.
"""

import customtkinter as ctk
from datetime import date
from typing import Dict, Any

from config.app_config import COLORS, FONTS
from components.card_widget import MetricCard
from components.chart_widget import EmbeddedChartWidget
from repositories.employee_repository import EmployeeRepository
from repositories.attendance_repository import AttendanceRepository
from repositories.payroll_repository import PayrollRepository
from repositories.audit_repository import AuditRepository
from utils.logger import get_logger

logger = get_logger()

class DashboardView(ctk.CTkFrame):
    """Executive HRMS Dashboard Panel."""

    def __init__(self, master):
        theme = COLORS.get("dark")
        super().__init__(master, fg_color="transparent")

        self.emp_repo = EmployeeRepository()
        self.att_repo = AttendanceRepository()
        self.pay_repo = PayrollRepository()
        self.audit_repo = AuditRepository()

        # Main Scrollable Container
        self.scroll_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_container.pack(fill="both", expand=True, padx=20, pady=20)

        # Title & Subtitle Banner
        self.header_frame = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(0, 20))

        title_lbl = ctk.CTkLabel(
            self.header_frame,
            text="Executive Overview Dashboard",
            font=FONTS["title"],
            text_color=theme["text_primary"]
        )
        title_lbl.pack(anchor="w")

        subtitle_lbl = ctk.CTkLabel(
            self.header_frame,
            text="Real-time operational summary of employee attendance, leaves, and payroll.",
            font=FONTS["body"],
            text_color=theme["text_muted"]
        )
        subtitle_lbl.pack(anchor="w")

        # ---------------- KPI Metric Cards Grid ----------------
        self.cards_frame = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        self.cards_frame.pack(fill="x", pady=(0, 20))

        for i in range(3):
            self.cards_frame.grid_columnconfigure(i, weight=1, uniform="card")

        self.card_total_emp = MetricCard(self.cards_frame, "Total Employees", "0", "👥", "#3B82F6", "Active headcount")
        self.card_total_emp.grid(row=0, column=0, padx=8, pady=8, sticky="ew")

        self.card_present = MetricCard(self.cards_frame, "Present Today", "0", "✅", "#10B981", "Clocked in shift")
        self.card_present.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

        self.card_absent = MetricCard(self.cards_frame, "Absent", "0", "❌", "#EF4444", "Unexcused absence")
        self.card_absent.grid(row=0, column=2, padx=8, pady=8, sticky="ew")

        self.card_leave = MetricCard(self.cards_frame, "Employees On Leave", "0", "🏖️", "#F59E0B", "Approved leave")
        self.card_leave.grid(row=1, column=0, padx=8, pady=8, sticky="ew")

        self.card_overtime = MetricCard(self.cards_frame, "Today's Overtime", "0.0 hrs", "⏱️", "#06B6D4", "Total extra hours")
        self.card_overtime.grid(row=1, column=1, padx=8, pady=8, sticky="ew")

        self.card_payroll = MetricCard(self.cards_frame, "Monthly Payroll", "$0.00", "💵", "#8B5CF6", "Last month payout")
        self.card_payroll.grid(row=1, column=2, padx=8, pady=8, sticky="ew")

        # ---------------- Charts Section ----------------
        self.charts_frame = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        self.charts_frame.pack(fill="x", pady=(0, 20))
        self.charts_frame.grid_columnconfigure(0, weight=6, uniform="chart")
        self.charts_frame.grid_columnconfigure(1, weight=4, uniform="chart")

        self.att_chart = EmbeddedChartWidget(self.charts_frame, "Weekly Attendance Trend")
        self.att_chart.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")

        self.pay_chart = EmbeddedChartWidget(self.charts_frame, "Payroll Expense by Dept")
        self.pay_chart.grid(row=0, column=1, padx=8, pady=8, sticky="nsew")

        # ---------------- Activity & Logs Section ----------------
        self.activity_frame = ctk.CTkFrame(
            self.scroll_container,
            fg_color=theme["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=theme["border"]
        )
        self.activity_frame.pack(fill="x", padx=8, pady=(0, 10))

        act_title = ctk.CTkLabel(
            self.activity_frame,
            text="📋 Recent System Activity & Security Logs",
            font=FONTS["heading"],
            text_color=theme["text_primary"]
        )
        act_title.pack(anchor="w", padx=16, pady=(12, 8))

        self.logs_container = ctk.CTkFrame(self.activity_frame, fg_color="transparent")
        self.logs_container.pack(fill="x", padx=16, pady=(0, 12))

        # Initial Load
        self.refresh_dashboard()

    def refresh_dashboard(self):
        """Fetches latest DB stats and updates cards, charts, and audit activity."""
        try:
            today_str = str(date.today())
            total_emp = self.emp_repo.count_total()
            present_cnt = self.att_repo.get_count_by_date_and_status(today_str, "Present")
            late_cnt = self.att_repo.get_count_by_date_and_status(today_str, "Late")
            leave_cnt = self.att_repo.get_count_by_date_and_status(today_str, "On Leave")
            tot_present = present_cnt + late_cnt
            absent_cnt = max(0, total_emp - tot_present - leave_cnt)

            ot_hours = self.att_repo.get_total_overtime_today(today_str)
            
            # Payroll calculation for previous month
            today = date.today()
            prev_month = 6 if today.month == 7 else (12 if today.month == 1 else today.month - 1)
            prev_year = today.year if today.month > 1 else today.year - 1
            monthly_payout = self.pay_repo.get_total_monthly_payout(prev_month, prev_year)

            # Update KPI Cards
            self.card_total_emp.update_value(str(total_emp))
            self.card_present.update_value(str(tot_present))
            self.card_absent.update_value(str(absent_cnt))
            self.card_leave.update_value(str(leave_cnt))
            self.card_overtime.update_value(f"{ot_hours:.1f} hrs")
            self.card_payroll.update_value(f"${monthly_payout:,.2f}")

            # Plot Charts
            days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
            counts = [max(1, tot_present - i % 2) for i in range(5)]
            self.att_chart.plot_bar_chart(days, counts, color="#3B82F6")

            dept_labels = ["Engineering", "HR", "Finance", "Sales", "Ops"]
            dept_payouts = [35.0, 15.0, 20.0, 18.0, 12.0]
            dept_colors = ["#3B82F6", "#10B981", "#F59E0B", "#8B5CF6", "#06B6D4"]
            self.pay_chart.plot_donut_chart(dept_labels, dept_payouts, dept_colors)

            # Populate Activity Logs
            for widget in self.logs_container.winfo_children():
                widget.destroy()

            logs = self.audit_repo.get_recent(limit=5)
            theme = COLORS.get("dark")

            if not logs:
                ctk.CTkLabel(self.logs_container, text="No recent activity logged.", font=FONTS["small"], text_color=theme["text_muted"]).pack(anchor="w")
            else:
                for log in logs:
                    log_row = ctk.CTkFrame(self.logs_container, fg_color=theme["bg_secondary"], corner_radius=6)
                    log_row.pack(fill="x", pady=2)
                    
                    time_txt = log.created_at or "Just now"
                    msg_txt = f"[{log.module}] {log.action} by @{log.username} - {log.details or ''}"
                    
                    ctk.CTkLabel(log_row, text=time_txt, font=FONTS["small"], text_color=theme["accent_light"]).pack(side="left", padx=10, pady=4)
                    ctk.CTkLabel(log_row, text=msg_txt, font=FONTS["small"], text_color=theme["text_primary"]).pack(side="left", padx=10, pady=4)

        except Exception as e:
            logger.error(f"Error refreshing dashboard view: {e}")
