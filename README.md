# Enterprise Employee Attendance & Payroll Automation System

> **Apex Global Enterprises Inc.** | Version 1.0.0  
> A production-grade, enterprise HRMS desktop application built with Python 3.13+, CustomTkinter, and SQLite.

---

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Features](#features)
- [Installation](#installation)
- [Usage & Default Credentials](#usage--default-credentials)
- [Project Structure](#project-structure)
- [Running Tests](#running-tests)
- [Exporting Data](#exporting-data)
- [Database Schema](#database-schema)

---

## Project Overview

This system automates employee attendance, payroll processing, overtime calculation, leave management, monthly reporting, and security auditing for medium-to-large organizations. It is designed as a **production-quality enterprise application** demonstrating:

- Clean Architecture (MVC + Service Layer + Repository Pattern)
- SOLID Principles and Domain-Driven Design
- Enterprise Security (bcrypt, RBAC, Audit Logging, Session Management)
- Professional UI/UX with CustomTkinter, dark theme, and embedded Matplotlib analytics

---

## Technology Stack

| Layer | Technology |
|---|---|
| Language | Python 3.13+ |
| GUI Framework | CustomTkinter 6.x |
| Charts | Matplotlib (TkAgg backend) |
| Database | SQLite 3 (WAL Mode) |
| Security | bcrypt 5.x |
| PDF Generation | ReportLab 5.x |
| Testing | pytest 9.x |
| Logging | Python `logging` (RotatingFileHandler) |

---

## Architecture

```
Views (CustomTkinter)
    └─ Controllers (Flow Orchestration)
         └─ Services (Business Logic & Domain Rules)
              └─ Repositories (Data Access / SQLite DAO)
                   └─ SQLite Database (WAL Mode, FK Constraints, Indexes)
```

---

## Features

### 🔐 Authentication & Security
- bcrypt password hashing (12 rounds)
- Role-Based Access Control: **Administrator**, **HR Manager**, **Employee**
- Session management with configurable timeout (60 min)
- "Remember Me" credential persistence
- Full security audit trail

### 📊 Executive Dashboard
- Live KPI Cards: Total Employees, Present Today, Absent, On Leave, Today's OT, Monthly Payroll
- Embedded Matplotlib charts (Weekly Attendance Trend, Payroll by Department donut)
- Recent Audit Activity stream

### 👥 Employee Management
- Full CRUD with business validations
- Duplicate Employee ID / Email prevention
- Phone format validation, salary positivity checks
- Auto User Account provisioning on new employee creation
- Department & Designation management

### ⏱️ Attendance & Overtime Engine
- One-click Clock In / Clock Out from header or Attendance panel
- Automatic status detection: Present, Late (>15 min), Early Leave (<4.5 hrs), Half Day, Absent
- Overtime calculation: 1.25× standard | 1.50× weekends | 2.00× holidays
- HR manual attendance adjustment
- Full history table with date/status filters

### 🏖️ Leave Management
- Leave types: Sick (10d), Annual (15d), Casual (10d), Emergency (5d) per year
- Balance enforcement — cannot apply beyond available days
- HR/Admin Approval workflow with manager notes
- Auto balance deduction on approval

### 💵 Payroll Engine
- Progressive income tax brackets (0% → 25%)
- Late arrival deductions ($15/instance)
- Unpaid leave deductions (pro-rated)
- Batch Process All Employees or individual generation
- Professional PDF Payslip generation (auto-opens after download)
- Mark Payroll as Paid

### 📈 Reports & Export
- Employee Roster, Attendance Summary, Monthly Payroll Ledger, Leave History
- Export to **CSV** and **PDF** (styled enterprise layout)
- PDF reports auto-open after export

### 🛡️ Security & Audit Trail
- Every significant action logged (Login, Logout, CRUD, Payroll, Exports)
- Admin-only Audit Trail viewer with module filter

---

## Installation

```powershell
# 1. Clone / Copy project to your machine

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application (Database is seeded automatically on first launch)
python main.py
```

---

## Usage & Default Credentials

| Role | Username | Password |
|---|---|---|
| Administrator | `admin` | `Admin@123` |
| HR Manager | `hr_manager` | `HR@123` |
| Employee | `emp001` | `Emp@123` |

> ℹ️ The Login screen includes **Quick Demo Login** buttons for convenience.

---

## Project Structure

```
Employee_Attendance_Payroll_System/
├── main.py                    ← Application entry point
├── requirements.txt
├── config/
│   └── app_config.py          ← Design tokens, paths, shift rules
├── database/
│   ├── schema.sql             ← DDL schema with indexes & constraints
│   ├── connection.py          ← DatabaseManager (WAL, transactions)
│   └── seed.py                ← Initial data population
├── models/                    ← Domain entities (dataclasses)
├── repositories/              ← SQLite DAOs (BaseRepository + specifics)
├── services/                  ← Business logic (Auth, Payroll, Attendance, Leave, Export)
├── controllers/               ← Presentation flow coordination
├── views/                     ← CustomTkinter UI windows & panels
├── components/                ← Reusable widgets (Cards, Tables, Charts, Toasts)
├── utils/                     ← Logger, Security, PDFGenerator, Exceptions
├── exports/                   ← Generated CSV and PDF files
├── logs/                      ← app.log + security.log (rotating)
└── tests/                     ← pytest test suites
```

---

## Running Tests

```powershell
pytest -v tests/
```

**Test Coverage:**
- `test_security.py` — bcrypt hashing, email/phone validation, sanitization
- `test_auth.py` — Login, logout, RBAC, session timeout
- `test_repositories.py` — CRUD integration tests for all repositories
- `test_attendance.py` — Overtime engine, clock-in/out cycle, double-checkout prevention
- `test_payroll.py` — Tax brackets, payroll calculation integrity, duplicate prevention

---

## Exporting Data

All exports are saved to the `exports/` directory:

| Type | Format | Location |
|---|---|---|
| Employee Roster | CSV / PDF | `exports/` |
| Attendance Summary | CSV / PDF | `exports/` |
| Monthly Payroll Ledger | CSV / PDF | `exports/` |
| Leave History | CSV / PDF | `exports/` |
| Individual Payslips | PDF | `exports/` |

---

## Database Schema

| Table | Purpose |
|---|---|
| `Users` | Authentication & RBAC |
| `Employees` | Employee master records |
| `Departments` | Organizational structure |
| `Attendance` | Daily check-in/out records |
| `Leave` | Leave applications & approvals |
| `LeaveBalances` | Per-employee per-year leave balance tracking |
| `Payroll` | Monthly payroll ledger |
| `Settings` | Application key-value configuration |
| `AuditLogs` | Immutable security & activity audit trail |

---

*This system is designed as a production-quality submission for enterprise HRMS internship evaluation.*
