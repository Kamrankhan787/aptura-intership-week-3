"""
Overtime Calculation Engine.
Calculates overtime hours and extra pay based on shift rules, weekends, and holiday multipliers.
"""

from datetime import datetime, date
from typing import Dict, Any
from config.app_config import (
    STANDARD_SHIFT_HOURS, OVERTIME_BASE_RATE_MULTIPLIER,
    OVERTIME_WEEKEND_MULTIPLIER, OVERTIME_HOLIDAY_MULTIPLIER
)

class OvertimeService:
    """Enterprise Overtime Logic Engine."""

    @staticmethod
    def calculate_overtime_hours(total_hours: float) -> float:
        """Calculates overtime hours worked beyond standard shift hours (8.0 hrs)."""
        if total_hours > STANDARD_SHIFT_HOURS:
            return round(total_hours - STANDARD_SHIFT_HOURS, 2)
        return 0.0

    @staticmethod
    def calculate_overtime_pay(hourly_rate: float, overtime_hours: float, att_date: date, is_holiday: bool = False) -> float:
        """
        Calculates overtime financial compensation applying proper multipliers:
        - Regular Overtime: 1.25x
        - Weekend Overtime (Sat/Sun): 1.50x
        - Holiday Overtime: 2.00x
        """
        if overtime_hours <= 0 or hourly_rate <= 0:
            return 0.0

        multiplier = OVERTIME_BASE_RATE_MULTIPLIER
        
        # Check weekend
        if att_date.weekday() in (5, 6):  # Saturday = 5, Sunday = 6
            multiplier = OVERTIME_WEEKEND_MULTIPLIER

        # Check holiday
        if is_holiday:
            multiplier = OVERTIME_HOLIDAY_MULTIPLIER

        pay = overtime_hours * hourly_rate * multiplier
        return round(pay, 2)
