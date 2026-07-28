-- Enterprise HRMS SQLite Database Schema
PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- 1. Departments Table
CREATE TABLE IF NOT EXISTS Departments (
    department_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    code TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Users Table (Authentication & RBAC)
CREATE TABLE IF NOT EXISTS Users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('Administrator', 'HR Manager', 'Employee')),
    email TEXT UNIQUE,
    is_active INTEGER DEFAULT 1 CHECK(is_active IN (0, 1)),
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Employees Table
CREATE TABLE IF NOT EXISTS Employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_code TEXT NOT NULL UNIQUE, -- e.g. EMP-001
    user_id INTEGER UNIQUE,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL,
    department_id INTEGER,
    designation TEXT NOT NULL,
    basic_salary REAL NOT NULL DEFAULT 0.0,
    hourly_rate REAL NOT NULL DEFAULT 0.0,
    date_of_birth DATE,
    date_of_joining DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'Active' CHECK(status IN ('Active', 'On Leave', 'Terminated', 'Resigned')),
    picture_path TEXT,
    document_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (department_id) REFERENCES Departments(department_id) ON DELETE SET NULL
);

-- 4. Attendance Table
CREATE TABLE IF NOT EXISTS Attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    attendance_date DATE NOT NULL,
    check_in_time TIMESTAMP,
    check_out_time TIMESTAMP,
    total_hours REAL DEFAULT 0.0,
    overtime_hours REAL DEFAULT 0.0,
    status TEXT NOT NULL CHECK(status IN ('Present', 'Late', 'Early Leave', 'Half Day', 'Absent', 'On Leave')),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES Employees(employee_id) ON DELETE CASCADE,
    UNIQUE(employee_id, attendance_date)
);

-- 5. Leave Table
CREATE TABLE IF NOT EXISTS Leave (
    leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    leave_type TEXT NOT NULL CHECK(leave_type IN ('Sick Leave', 'Annual Leave', 'Casual Leave', 'Emergency Leave')),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_days INTEGER NOT NULL CHECK(total_days > 0),
    reason TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending', 'Approved', 'Rejected')),
    approved_by INTEGER,
    manager_note TEXT,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES Employees(employee_id) ON DELETE CASCADE,
    FOREIGN KEY (approved_by) REFERENCES Users(user_id) ON DELETE SET NULL
);

-- 6. Leave Balance Table
CREATE TABLE IF NOT EXISTS LeaveBalances (
    balance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    year INTEGER NOT NULL,
    sick_leave_balance INTEGER DEFAULT 10,
    annual_leave_balance INTEGER DEFAULT 15,
    casual_leave_balance INTEGER DEFAULT 10,
    emergency_leave_balance INTEGER DEFAULT 5,
    FOREIGN KEY (employee_id) REFERENCES Employees(employee_id) ON DELETE CASCADE,
    UNIQUE(employee_id, year)
);

-- 7. Payroll Table
CREATE TABLE IF NOT EXISTS Payroll (
    payroll_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    pay_period_month INTEGER NOT NULL CHECK(pay_period_month BETWEEN 1 AND 12),
    pay_period_year INTEGER NOT NULL,
    basic_salary REAL NOT NULL,
    overtime_pay REAL DEFAULT 0.0,
    bonus REAL DEFAULT 0.0,
    allowance REAL DEFAULT 0.0,
    gross_salary REAL NOT NULL,
    tax_deduction REAL DEFAULT 0.0,
    late_deduction REAL DEFAULT 0.0,
    leave_deduction REAL DEFAULT 0.0,
    other_deductions REAL DEFAULT 0.0,
    total_deductions REAL NOT NULL,
    net_salary REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'Draft' CHECK(status IN ('Draft', 'Processed', 'Paid')),
    processed_at TIMESTAMP,
    paid_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES Employees(employee_id) ON DELETE CASCADE,
    UNIQUE(employee_id, pay_period_month, pay_period_year)
);

-- 8. Settings Table
CREATE TABLE IF NOT EXISTS Settings (
    setting_id INTEGER PRIMARY KEY AUTOINCREMENT,
    key_name TEXT NOT NULL UNIQUE,
    value TEXT NOT NULL,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 9. Audit Logs Table
CREATE TABLE IF NOT EXISTS AuditLogs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    username TEXT,
    action TEXT NOT NULL,
    module TEXT NOT NULL,
    details TEXT,
    ip_address TEXT DEFAULT '127.0.0.1',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE SET NULL
);

-- Indexes for performance optimization
CREATE INDEX IF NOT EXISTS idx_users_username ON Users(username);
CREATE INDEX IF NOT EXISTS idx_employees_emp_code ON Employees(emp_code);
CREATE INDEX IF NOT EXISTS idx_employees_dept ON Employees(department_id);
CREATE INDEX IF NOT EXISTS idx_attendance_emp_date ON Attendance(employee_id, attendance_date);
CREATE INDEX IF NOT EXISTS idx_leave_emp_status ON Leave(employee_id, status);
CREATE INDEX IF NOT EXISTS idx_payroll_emp_period ON Payroll(employee_id, pay_period_month, pay_period_year);
CREATE INDEX IF NOT EXISTS idx_audit_user_action ON AuditLogs(user_id, action);
