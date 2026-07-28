"""
Employee Management View.
Renders Search filter bar, Employee data table, Add/Edit Employee Modals, and Profile viewer.
"""

import customtkinter as ctk
from typing import Optional, Dict, Any, Callable

from config.app_config import COLORS, FONTS
from components.table_widget import DataTableWidget
from components.toast_notification import ToastNotification
from services.employee_service import EmployeeService
from repositories.department_repository import DepartmentRepository
from utils.exceptions import HRMSBaseException
from utils.logger import get_logger

logger = get_logger()

class EmployeeView(ctk.CTkFrame):
    """Employee Roster Management Panel."""

    def __init__(self, master):
        theme = COLORS.get("dark")
        super().__init__(master, fg_color="transparent")

        self.emp_service = EmployeeService()
        self.dept_repo = DepartmentRepository()
        self.departments = self.dept_repo.get_all()
        self.dept_map = {d.name: d.department_id for d in self.departments}

        # Header Title Bar
        self.title_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.title_frame.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(self.title_frame, text="Employee Management Roster", font=FONTS["title"], text_color=theme["text_primary"]).pack(side="left")

        ctk.CTkButton(
            self.title_frame,
            text="➕ Add New Employee",
            width=160,
            height=36,
            font=FONTS["body_bold"],
            fg_color=theme["accent"],
            command=self._open_add_employee_modal
        ).pack(side="right")

        # Search and Filter Toolbar
        self.filter_frame = ctk.CTkFrame(self, fg_color=theme["bg_card"], corner_radius=10)
        self.filter_frame.pack(fill="x", padx=20, pady=(0, 15))

        self.search_entry = ctk.CTkEntry(
            self.filter_frame,
            placeholder_text="Search by name, ID, email, designation...",
            width=320,
            height=36,
            font=FONTS["body"]
        )
        self.search_entry.pack(side="left", padx=12, pady=10)
        self.search_entry.bind("<KeyRelease>", lambda event: self.refresh_table())

        # Department Filter Dropdown
        dept_options = ["All Departments"] + list(self.dept_map.keys())
        self.dept_dropdown = ctk.CTkOptionMenu(
            self.filter_frame,
            values=dept_options,
            width=180,
            height=36,
            font=FONTS["body"],
            command=lambda val: self.refresh_table()
        )
        self.dept_dropdown.pack(side="left", padx=8, pady=10)

        # Status Filter Dropdown
        status_options = ["All Statuses", "Active", "On Leave", "Terminated", "Resigned"]
        self.status_dropdown = ctk.CTkOptionMenu(
            self.filter_frame,
            values=status_options,
            width=150,
            height=36,
            font=FONTS["body"],
            command=lambda val: self.refresh_table()
        )
        self.status_dropdown.pack(side="left", padx=8, pady=10)

        # Data Table
        columns = [
            {"key": "emp_code", "title": "Emp ID", "width": 100},
            {"key": "name", "title": "Full Name", "width": 160},
            {"key": "department_name", "title": "Department", "width": 140},
            {"key": "designation", "title": "Designation", "width": 160},
            {"key": "email", "title": "Email Address", "width": 200},
            {"key": "salary_str", "title": "Salary", "width": 100},
            {"key": "status", "title": "Status", "width": 100}
        ]

        actions = [
            {"title": "Edit", "color": theme["warning"], "callback": self._open_edit_employee_modal},
            {"title": "Delete", "color": theme["danger"], "callback": self._confirm_delete_employee}
        ]

        self.table = DataTableWidget(self, columns=columns, actions=actions)
        self.table.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self.refresh_table()

    def refresh_table(self):
        """Fetches filtered employee list and renders rows."""
        search_txt = self.search_entry.get().strip()
        dept_val = self.dept_dropdown.get()
        dept_id = self.dept_map.get(dept_val) if dept_val != "All Departments" else None
        status_val = self.status_dropdown.get()
        status_filter = status_val if status_val != "All Statuses" else None

        employees = self.emp_service.search_employees(search_txt, dept_id, status_filter)

        data = []
        for emp in employees:
            data.append({
                "employee_id": emp.employee_id,
                "emp_code": emp.emp_code,
                "name": emp.full_name,
                "first_name": emp.first_name,
                "last_name": emp.last_name,
                "department_name": emp.department_name or "N/A",
                "department_id": emp.department_id,
                "designation": emp.designation,
                "email": emp.email,
                "phone": emp.phone,
                "basic_salary": emp.basic_salary,
                "salary_str": f"${emp.basic_salary:,.2f}",
                "status": emp.status,
                "date_of_joining": emp.date_of_joining
            })

        self.table.load_data(data)

    def _open_add_employee_modal(self):
        EmployeeFormModal(self, title="Add New Employee", on_save=self._save_new_employee)

    def _open_edit_employee_modal(self, row_data: Dict[str, Any]):
        EmployeeFormModal(self, title=f"Edit Employee #{row_data['emp_code']}", employee_data=row_data, on_save=self._save_updated_employee)

    def _save_new_employee(self, form_data: Dict[str, Any], dialog_win):
        try:
            dept_id = self.dept_map.get(form_data.get("department_name"))
            form_data["department_id"] = dept_id
            
            success, msg, _ = self.emp_service.create_employee(form_data)
            ToastNotification(self, message=msg, alert_type="success")
            dialog_win.destroy()
            self.refresh_table()
        except HRMSBaseException as e:
            ToastNotification(dialog_win, message=e.message, alert_type="danger")

    def _save_updated_employee(self, form_data: Dict[str, Any], dialog_win):
        try:
            emp_id = form_data.get("employee_id")
            dept_id = self.dept_map.get(form_data.get("department_name"))
            form_data["department_id"] = dept_id

            self.emp_service.update_employee(emp_id, form_data)
            ToastNotification(self, message="Employee updated successfully.", alert_type="success")
            dialog_win.destroy()
            self.refresh_table()
        except HRMSBaseException as e:
            ToastNotification(dialog_win, message=e.message, alert_type="danger")

    def _confirm_delete_employee(self, row_data: Dict[str, Any]):
        emp_id = row_data["employee_id"]
        emp_name = row_data["name"]
        
        try:
            self.emp_service.delete_employee(emp_id)
            ToastNotification(self, message=f"Employee '{emp_name}' deleted.", alert_type="success")
            self.refresh_table()
        except HRMSBaseException as e:
            ToastNotification(self, message=e.message, alert_type="danger")

class EmployeeFormModal(ctk.CTkToplevel):
    """Add / Edit Employee Dialog Window."""

    def __init__(self, master, title: str, on_save: Callable, employee_data: Optional[Dict[str, Any]] = None):
        super().__init__(master)
        self.on_save = on_save
        self.employee_data = employee_data or {}

        self.title(title)
        self.geometry("540x640")
        self.resizable(False, False)
        self.grab_set()

        theme = COLORS.get("dark")
        self.configure(fg_color=theme["bg_card"])

        ctk.CTkLabel(self, text=title, font=FONTS["heading"], text_color=theme["text_primary"]).pack(pady=(16, 10))

        form_box = ctk.CTkScrollableFrame(self, fg_color="transparent")
        form_box.pack(fill="both", expand=True, padx=24, pady=10)

        # Fields
        self.emp_code_entry = self._add_field(form_box, "Employee Code (e.g. EMP-006)", self.employee_data.get("emp_code", ""))
        if employee_data:
            self.emp_code_entry.configure(state="disabled")

        self.fname_entry = self._add_field(form_box, "First Name", self.employee_data.get("first_name", ""))
        self.lname_entry = self._add_field(form_box, "Last Name", self.employee_data.get("last_name", ""))
        self.email_entry = self._add_field(form_box, "Email Address", self.employee_data.get("email", ""))
        self.phone_entry = self._add_field(form_box, "Phone Number", self.employee_data.get("phone", "+1-555-0199"))

        # Department Dropdown
        ctk.CTkLabel(form_box, text="Department", font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(anchor="w", pady=(8, 2))
        depts = ["Engineering", "Human Resources", "Finance", "Sales & Marketing", "Operations"]
        cur_dept = self.employee_data.get("department_name", "Engineering")
        self.dept_menu = ctk.CTkOptionMenu(form_box, values=depts, width=440)
        self.dept_menu.set(cur_dept if cur_dept in depts else "Engineering")
        self.dept_menu.pack(pady=(0, 8))

        self.desig_entry = self._add_field(form_box, "Designation", self.employee_data.get("designation", "Software Engineer"))
        self.salary_entry = self._add_field(form_box, "Basic Salary ($)", str(self.employee_data.get("basic_salary", 5000.0)))
        self.doj_entry = self._add_field(form_box, "Date of Joining (YYYY-MM-DD)", self.employee_data.get("date_of_joining", "2024-01-15"))

        # Action Buttons
        btn_box = ctk.CTkFrame(self, fg_color="transparent")
        btn_box.pack(fill="x", padx=24, pady=16)

        ctk.CTkButton(btn_box, text="Cancel", width=120, fg_color=theme["bg_hover"], command=self.destroy).pack(side="left")
        ctk.CTkButton(btn_box, text="Save Employee", width=160, fg_color=theme["accent"], command=self._submit).pack(side="right")

    def _add_field(self, parent, label: str, default_val: str):
        theme = COLORS.get("dark")
        ctk.CTkLabel(parent, text=label, font=FONTS["body_bold"], text_color=theme["text_secondary"]).pack(anchor="w", pady=(8, 2))
        entry = ctk.CTkEntry(parent, width=440, font=FONTS["body"])
        entry.insert(0, default_val)
        entry.pack(pady=(0, 8))
        return entry

    def _submit(self):
        data = {
            "employee_id": self.employee_data.get("employee_id"),
            "emp_code": self.emp_code_entry.get().strip(),
            "first_name": self.fname_entry.get().strip(),
            "last_name": self.lname_entry.get().strip(),
            "email": self.email_entry.get().strip(),
            "phone": self.phone_entry.get().strip(),
            "department_name": self.dept_menu.get(),
            "designation": self.desig_entry.get().strip(),
            "basic_salary": self.salary_entry.get().strip(),
            "date_of_joining": self.doj_entry.get().strip(),
            "status": "Active"
        }
        self.on_save(data, self)
