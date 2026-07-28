"""
Employee Management Service.
Enforces business rules, validations (duplicate ID/email, phone regex, salary), and user account provisioning.
"""

from typing import List, Optional, Tuple, Dict, Any
from models.employee import Employee
from models.user import User
from repositories.employee_repository import EmployeeRepository
from repositories.user_repository import UserRepository
from repositories.audit_repository import AuditRepository
from services.auth_service import session_manager
from utils.security import SecurityUtils
from utils.exceptions import ValidationException, DuplicateRecordException, NotFoundException
from utils.logger import get_logger

logger = get_logger()

class EmployeeService:
    """Service handling Employee lifecycle management."""

    def __init__(self, emp_repo: Optional[EmployeeRepository] = None,
                 user_repo: Optional[UserRepository] = None,
                 audit_repo: Optional[AuditRepository] = None):
        self.emp_repo = emp_repo or EmployeeRepository()
        self.user_repo = user_repo or UserRepository()
        self.audit_repo = audit_repo or AuditRepository()

    def get_all_employees(self) -> List[Employee]:
        return self.emp_repo.get_all()

    def search_employees(self, search_term: str = "", department_id: Optional[int] = None, status: Optional[str] = None) -> List[Employee]:
        return self.emp_repo.search(search_term, department_id, status)

    def get_employee_by_id(self, employee_id: int) -> Employee:
        emp = self.emp_repo.get_by_id(employee_id)
        if not emp:
            raise NotFoundException(f"Employee with ID {employee_id} not found.")
        return emp

    def create_employee(self, data: Dict[str, Any], create_user_account: bool = True) -> Tuple[bool, str, int]:
        """Validates input, creates Employee record, and optionally provisions a User account."""
        emp_code = SecurityUtils.sanitize_input(data.get("emp_code", ""))
        first_name = SecurityUtils.sanitize_input(data.get("first_name", ""))
        last_name = SecurityUtils.sanitize_input(data.get("last_name", ""))
        email = SecurityUtils.sanitize_input(data.get("email", ""))
        phone = SecurityUtils.sanitize_input(data.get("phone", ""))
        designation = SecurityUtils.sanitize_input(data.get("designation", ""))
        basic_salary = float(data.get("basic_salary", 0.0))
        hourly_rate = float(data.get("hourly_rate", 0.0))
        date_of_joining = data.get("date_of_joining", "")
        department_id = data.get("department_id")
        date_of_birth = data.get("date_of_birth")
        status = data.get("status", "Active")
        role = data.get("role", "Employee")

        # 1. Validation Rules
        if not SecurityUtils.validate_employee_id(emp_code):
            raise ValidationException("Invalid Employee Code format (3-20 alphanumeric chars, hyphens allowed).")

        if not first_name or not last_name:
            raise ValidationException("First Name and Last Name are required.")

        if not SecurityUtils.validate_email(email):
            raise ValidationException("Invalid email address format.")

        if not SecurityUtils.validate_phone(phone):
            raise ValidationException("Invalid phone number format.")

        if not SecurityUtils.validate_salary(basic_salary):
            raise ValidationException("Basic Salary must be a positive number.")

        # 2. Check Duplicate Constraints
        if self.emp_repo.get_by_code(emp_code):
            raise DuplicateRecordException(f"Employee ID / Code '{emp_code}' already exists.")

        if self.emp_repo.get_by_email(email):
            raise DuplicateRecordException(f"Email address '{email}' is already registered to another employee.")

        user_id = None
        if create_user_account:
            # Provision linked User
            username = data.get("username") or emp_code.lower().replace("-", "")
            if self.user_repo.get_by_username(username):
                username = f"{username}_{SecurityUtils.generate_session_token(2)}"

            raw_password = data.get("password") or "Emp@123"
            pwd_hash = SecurityUtils.hash_password(raw_password)

            user = User(
                user_id=None,
                username=username,
                password_hash=pwd_hash,
                role=role,
                email=email,
                is_active=True
            )
            user_id = self.user_repo.create(user)

        # 3. Create Employee entity
        emp = Employee(
            employee_id=None,
            emp_code=emp_code,
            user_id=user_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            department_id=department_id,
            designation=designation,
            basic_salary=basic_salary,
            hourly_rate=hourly_rate if hourly_rate > 0 else round(basic_salary / 160.0, 2),
            date_of_birth=date_of_birth,
            date_of_joining=date_of_joining,
            status=status,
            picture_path=data.get("picture_path"),
            document_path=data.get("document_path")
        )

        new_emp_id = self.emp_repo.create(emp)

        active_user = session_manager.get_user()
        self.audit_repo.log(
            "EMPLOYEE_CREATED",
            "Employee Management",
            user_id=active_user.user_id if active_user else None,
            username=active_user.username if active_user else "system",
            details=f"Created Employee '{emp.full_name}' ({emp_code})"
        )

        return True, f"Employee '{emp.full_name}' added successfully.", new_emp_id

    def update_employee(self, employee_id: int, data: Dict[str, Any]) -> bool:
        """Updates an existing employee record with validation."""
        existing = self.emp_repo.get_by_id(employee_id)
        if not existing:
            raise NotFoundException(f"Employee {employee_id} not found.")

        first_name = SecurityUtils.sanitize_input(data.get("first_name", existing.first_name))
        last_name = SecurityUtils.sanitize_input(data.get("last_name", existing.last_name))
        email = SecurityUtils.sanitize_input(data.get("email", existing.email))
        phone = SecurityUtils.sanitize_input(data.get("phone", existing.phone))
        basic_salary = float(data.get("basic_salary", existing.basic_salary))

        if not SecurityUtils.validate_email(email):
            raise ValidationException("Invalid email address format.")

        if not SecurityUtils.validate_phone(phone):
            raise ValidationException("Invalid phone number format.")

        # Check unique email if modified
        if email != existing.email:
            other = self.emp_repo.get_by_email(email)
            if other and other.employee_id != employee_id:
                raise DuplicateRecordException(f"Email '{email}' is used by another employee.")

        existing.first_name = first_name
        existing.last_name = last_name
        existing.email = email
        existing.phone = phone
        existing.department_id = data.get("department_id", existing.department_id)
        existing.designation = SecurityUtils.sanitize_input(data.get("designation", existing.designation))
        existing.basic_salary = basic_salary
        existing.hourly_rate = float(data.get("hourly_rate", round(basic_salary / 160.0, 2)))
        existing.status = data.get("status", existing.status)
        existing.picture_path = data.get("picture_path", existing.picture_path)
        existing.document_path = data.get("document_path", existing.document_path)

        success = self.emp_repo.update(existing)

        active_user = session_manager.get_user()
        self.audit_repo.log(
            "EMPLOYEE_UPDATED",
            "Employee Management",
            user_id=active_user.user_id if active_user else None,
            username=active_user.username if active_user else "system",
            details=f"Updated Employee #{employee_id} ({existing.full_name})"
        )

        return success

    def delete_employee(self, employee_id: int) -> bool:
        """Deletes an employee record and linked user account."""
        emp = self.emp_repo.get_by_id(employee_id)
        if not emp:
            raise NotFoundException(f"Employee {employee_id} not found.")

        # Delete linked user account if exists
        if emp.user_id:
            self.user_repo.delete(emp.user_id)

        success = self.emp_repo.delete(employee_id)

        active_user = session_manager.get_user()
        self.audit_repo.log(
            "EMPLOYEE_DELETED",
            "Employee Management",
            user_id=active_user.user_id if active_user else None,
            username=active_user.username if active_user else "system",
            details=f"Deleted Employee #{employee_id} ({emp.full_name})"
        )

        return success
