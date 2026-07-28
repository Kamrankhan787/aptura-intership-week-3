"""
Database Seeding Script for Enterprise HRMS System.
Populates initial schema with default Roles, Departments, Users, Employees, Attendance, and Payroll.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import datetime, date, timedelta
from database.connection import db_manager
from utils.security import SecurityUtils
from utils.logger import get_logger

logger = get_logger()

def seed_database() -> None:
    """Populates default dataset for testing and enterprise demonstration."""
    # 1. Initialize Schema
    db_manager.initialize_database()

    # 2. Seed Departments
    departments = [
        ("Engineering", "ENG", "Software design, DevOps, and technical R&D."),
        ("Human Resources", "HR", "People operations, talent, and compliance."),
        ("Finance", "FIN", "Financial planning, accounting, and payroll."),
        ("Sales & Marketing", "SLS", "Business development and growth operations."),
        ("Operations", "OPS", "Logistics, support, and infrastructure.")
    ]

    for name, code, desc in departments:
        db_manager.execute_non_query(
            "INSERT OR IGNORE INTO Departments (name, code, description) VALUES (?, ?, ?);",
            (name, code, desc)
        )
    logger.info("Departments seeded.")

    # 3. Seed Users (Admin, HR Manager, Employees)
    users_data = [
        ("admin", SecurityUtils.hash_password("Admin@123"), "Administrator", "admin@apex.com"),
        ("hr_manager", SecurityUtils.hash_password("HR@123"), "HR Manager", "hr@apex.com"),
        ("emp001", SecurityUtils.hash_password("Emp@123"), "Employee", "john.doe@apex.com"),
        ("emp002", SecurityUtils.hash_password("Emp@123"), "Employee", "jane.smith@apex.com"),
        ("emp003", SecurityUtils.hash_password("Emp@123"), "Employee", "robert.johnson@apex.com")
    ]

    user_ids = {}
    for username, pwd_hash, role, email in users_data:
        existing = db_manager.execute_one("SELECT user_id FROM Users WHERE username = ?", (username,))
        if not existing:
            user_id = db_manager.execute_non_query(
                "INSERT INTO Users (username, password_hash, role, email) VALUES (?, ?, ?, ?);",
                (username, pwd_hash, role, email)
            )
            user_ids[username] = user_id
        else:
            user_ids[username] = existing["user_id"]
    logger.info("Users seeded.")

    # Get department IDs
    dept_rows = db_manager.execute_query("SELECT department_id, code FROM Departments;")
    dept_map = {row["code"]: row["department_id"] for row in dept_rows}

    # 4. Seed Employees
    employees_data = [
        ("EMP-001", user_ids.get("emp001"), "John", "Doe", "john.doe@apex.com", "+1-555-0101", dept_map["ENG"], "Senior Software Engineer", 8500.0, 45.0, "1990-05-15", "2022-01-10"),
        ("EMP-002", user_ids.get("emp002"), "Jane", "Smith", "jane.smith@apex.com", "+1-555-0102", dept_map["HR"], "HR Specialist", 6200.0, 32.0, "1993-08-22", "2022-03-15"),
        ("EMP-003", user_ids.get("emp003"), "Robert", "Johnson", "robert.johnson@apex.com", "+1-555-0103", dept_map["FIN"], "Senior Accountant", 7100.0, 38.0, "1988-11-30", "2021-06-01"),
        ("EMP-004", None, "Emily", "Davis", "emily.davis@apex.com", "+1-555-0104", dept_map["SLS"], "Account Executive", 5800.0, 30.0, "1995-02-18", "2023-02-01"),
        ("EMP-005", None, "Michael", "Brown", "michael.brown@apex.com", "+1-555-0105", dept_map["OPS"], "Operations Manager", 7800.0, 40.0, "1987-09-05", "2020-09-15")
    ]

    emp_ids = {}
    for code, u_id, fname, lname, email, phone, d_id, desig, sal, h_rate, dob, doj in employees_data:
        existing = db_manager.execute_one("SELECT employee_id FROM Employees WHERE emp_code = ?", (code,))
        if not existing:
            e_id = db_manager.execute_non_query(
                """INSERT INTO Employees (emp_code, user_id, first_name, last_name, email, phone, 
                   department_id, designation, basic_salary, hourly_rate, date_of_birth, date_of_joining) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                (code, u_id, fname, lname, email, phone, d_id, desig, sal, h_rate, dob, doj)
            )
            emp_ids[code] = e_id
            # Seed Leave Balances for 2026
            db_manager.execute_non_query(
                """INSERT OR IGNORE INTO LeaveBalances (employee_id, year, sick_leave_balance, 
                   annual_leave_balance, casual_leave_balance, emergency_leave_balance) 
                   VALUES (?, 2026, 10, 15, 10, 5);""",
                (e_id,)
            )
        else:
            emp_ids[code] = existing["employee_id"]
    logger.info("Employees and leave balances seeded.")

    # 5. Seed Historical Attendance for past 10 working days
    today = date.today()
    all_emp_rows = db_manager.execute_query("SELECT employee_id FROM Employees;")
    for row in all_emp_rows:
        e_id = row["employee_id"]
        for days_back in range(1, 11):
            att_date = today - timedelta(days=days_back)
            if att_date.weekday() >= 5:  # Skip weekends for standard attendance
                continue
            
            # Check if already exists
            existing = db_manager.execute_one(
                "SELECT attendance_id FROM Attendance WHERE employee_id = ? AND attendance_date = ?",
                (e_id, str(att_date))
            )
            if not existing:
                if days_back == 1:
                    status = "Present"
                    check_in = f"{att_date} 08:55:00"
                    check_out = f"{att_date} 17:30:00"
                    tot_hrs = 8.58
                    ot_hrs = 0.58
                elif days_back == 2:
                    status = "Late"
                    check_in = f"{att_date} 09:25:00"
                    check_out = f"{att_date} 17:00:00"
                    tot_hrs = 7.58
                    ot_hrs = 0.0
                elif days_back == 3 and e_id == 2:
                    status = "On Leave"
                    check_in = None
                    check_out = None
                    tot_hrs = 0.0
                    ot_hrs = 0.0
                else:
                    status = "Present"
                    check_in = f"{att_date} 09:00:00"
                    check_out = f"{att_date} 17:00:00"
                    tot_hrs = 8.0
                    ot_hrs = 0.0

                db_manager.execute_non_query(
                    """INSERT INTO Attendance (employee_id, attendance_date, check_in_time, check_out_time, 
                       total_hours, overtime_hours, status, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?);""",
                    (e_id, str(att_date), check_in, check_out, tot_hrs, ot_hrs, status, "Regular check-in")
                )

    # Today's live check-ins for demo dashboard
    for row in all_emp_rows[:3]:
        e_id = row["employee_id"]
        existing = db_manager.execute_one(
            "SELECT attendance_id FROM Attendance WHERE employee_id = ? AND attendance_date = ?",
            (e_id, str(today))
        )
        if not existing:
            db_manager.execute_non_query(
                """INSERT INTO Attendance (employee_id, attendance_date, check_in_time, check_out_time, 
                   total_hours, overtime_hours, status, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?);""",
                (e_id, str(today), f"{today} 08:58:00", None, 0.0, 0.0, "Present", "Active Shift")
            )

    logger.info("Attendance records seeded.")

    # 6. Seed Sample Leave Request
    sample_emp_id = emp_ids.get("EMP-002", 2)
    existing_leave = db_manager.execute_one("SELECT leave_id FROM Leave WHERE employee_id = ?", (sample_emp_id,))
    if not existing_leave:
        db_manager.execute_non_query(
            """INSERT INTO Leave (employee_id, leave_type, start_date, end_date, total_days, reason, status, approved_by, manager_note) 
               VALUES (?, 'Annual Leave', ?, ?, 2, 'Personal family vacation', 'Approved', ?, 'Approved as per policy');""",
            (sample_emp_id, str(today - timedelta(days=5)), str(today - timedelta(days=4)), user_ids.get("hr_manager"))
        )

    # 7. Seed Sample Payroll for Previous Month
    prev_month = 6 if today.month == 7 else (12 if today.month == 1 else today.month - 1)
    prev_year = today.year if today.month > 1 else today.year - 1

    for code, e_id in emp_ids.items():
        existing_pay = db_manager.execute_one(
            "SELECT payroll_id FROM Payroll WHERE employee_id = ? AND pay_period_month = ? AND pay_period_year = ?",
            (e_id, prev_month, prev_year)
        )
        if not existing_pay:
            emp = db_manager.execute_one("SELECT basic_salary FROM Employees WHERE employee_id = ?", (e_id,))
            b_sal = emp["basic_salary"]
            allowance = round(b_sal * 0.10, 2)
            bonus = 200.0 if code == "EMP-001" else 0.0
            ot_pay = 150.0 if code == "EMP-001" else 0.0
            gross = b_sal + allowance + bonus + ot_pay
            tax = round(gross * 0.12, 2)
            deductions = tax
            net = round(gross - deductions, 2)

            db_manager.execute_non_query(
                """INSERT INTO Payroll (employee_id, pay_period_month, pay_period_year, basic_salary, 
                   overtime_pay, bonus, allowance, gross_salary, tax_deduction, total_deductions, net_salary, status, processed_at, paid_at) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Paid', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);""",
                (e_id, prev_month, prev_year, b_sal, ot_pay, bonus, allowance, gross, tax, deductions, net)
            )

    # 8. Seed Audit Log Initialization Entry
    db_manager.execute_non_query(
        """INSERT INTO AuditLogs (user_id, username, action, module, details) 
           VALUES (?, 'system', 'SYSTEM_INITIALIZATION', 'Database', 'Enterprise HRMS Database Seeded Successfully');""",
        (user_ids.get("admin"),)
    )

    logger.info("Enterprise Database Seeding Completed Successfully.")

if __name__ == "__main__":
    seed_database()
