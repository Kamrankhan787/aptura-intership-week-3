"""
Authentication & Session Management Service.
Handles user authentication, password verification, session state, remember me tokens, and RBAC authorization.
"""

import json
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from config.app_config import REMEMBER_ME_FILE, SESSION_TIMEOUT_MINUTES
from models.user import User
from models.employee import Employee
from repositories.user_repository import UserRepository
from repositories.employee_repository import EmployeeRepository
from repositories.audit_repository import AuditRepository
from utils.security import SecurityUtils
from utils.exceptions import AuthException, ValidationException, PermissionException
from utils.logger import get_logger, get_security_logger

logger = get_logger()
sec_logger = get_security_logger()

class SessionManager:
    """Singleton session container tracking currently logged-in user."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SessionManager, cls).__new__(cls)
            cls._instance.current_user: Optional[User] = None
            cls._instance.current_employee: Optional[Employee] = None
            cls._instance.login_time: Optional[datetime] = None
            cls._instance.session_token: Optional[str] = None
        return cls._instance

    def create_session(self, user: User, employee: Optional[Employee] = None) -> str:
        self.current_user = user
        self.current_employee = employee
        self.login_time = datetime.now()
        self.session_token = SecurityUtils.generate_session_token()
        return self.session_token

    def clear_session(self) -> None:
        self.current_user = None
        self.current_employee = None
        self.login_time = None
        self.session_token = None

    def is_authenticated(self) -> bool:
        if not self.current_user or not self.login_time:
            return False
        # Check timeout
        if datetime.now() - self.login_time > timedelta(minutes=SESSION_TIMEOUT_MINUTES):
            self.clear_session()
            return False
        return True

    def get_user(self) -> Optional[User]:
        return self.current_user if self.is_authenticated() else None

    def get_employee(self) -> Optional[Employee]:
        return self.current_employee if self.is_authenticated() else None

session_manager = SessionManager()

class AuthService:
    """Service handling enterprise authentication workflows."""

    def __init__(self, user_repo: Optional[UserRepository] = None, 
                 employee_repo: Optional[EmployeeRepository] = None,
                 audit_repo: Optional[AuditRepository] = None):
        self.user_repo = user_repo or UserRepository()
        self.employee_repo = employee_repo or EmployeeRepository()
        self.audit_repo = audit_repo or AuditRepository()

    def login(self, username: str, password: str, remember_me: bool = False) -> Dict[str, Any]:
        """Authenticates user credentials, sets up session, and logs audit record."""
        clean_user = SecurityUtils.sanitize_input(username)
        
        if not clean_user or not password:
            sec_logger.warning(f"Failed login attempt - empty fields from input: '{username}'")
            raise ValidationException("Username and password are required.")

        user = self.user_repo.get_by_username(clean_user)
        if not user:
            self.audit_repo.log("LOGIN_FAILED", "Authentication", details=f"Invalid username: {clean_user}")
            sec_logger.warning(f"Failed login attempt for non-existent user: {clean_user}")
            raise AuthException("Invalid username or password.")

        if not user.is_active:
            self.audit_repo.log("LOGIN_BLOCKED", "Authentication", user_id=user.user_id, username=user.username, details="Account is disabled")
            sec_logger.warning(f"Blocked login attempt for inactive user: {user.username}")
            raise AuthException("Your account has been disabled. Contact system administrator.")

        if not SecurityUtils.verify_password(password, user.password_hash):
            self.audit_repo.log("LOGIN_FAILED", "Authentication", user_id=user.user_id, username=user.username, details="Invalid password")
            sec_logger.warning(f"Failed login attempt - wrong password for user: {user.username}")
            raise AuthException("Invalid username or password.")

        # Update last login timestamp
        self.user_repo.update_last_login(user.user_id)

        # Retrieve linked employee profile if any
        employee = self.employee_repo.get_by_user_id(user.user_id)

        # Create active session
        token = session_manager.create_session(user, employee)

        # Handle Remember Me persistence
        if remember_me:
            self._save_remember_me(user.username)
        else:
            self._clear_remember_me()

        # Audit log success
        self.audit_repo.log("LOGIN_SUCCESS", "Authentication", user_id=user.user_id, username=user.username, details=f"Role: {user.role}")
        sec_logger.info(f"User '{user.username}' successfully logged in with role '{user.role}'.")

        return {
            "user": user,
            "employee": employee,
            "token": token
        }

    def logout(self) -> bool:
        """Logs out active user session."""
        user = session_manager.current_user
        if user:
            self.audit_repo.log("LOGOUT", "Authentication", user_id=user.user_id, username=user.username, details="User initiated logout")
            sec_logger.info(f"User '{user.username}' logged out.")
        session_manager.clear_session()
        return True

    def check_permission(self, required_roles: list[str]) -> bool:
        """Enforces RBAC permissions."""
        user = session_manager.get_user()
        if not user:
            raise AuthException("Session expired or user not logged in.")
        if user.role not in required_roles:
            self.audit_repo.log("UNAUTHORIZED_ACCESS", "RBAC", user_id=user.user_id, username=user.username, details=f"Attempted role '{user.role}' required '{required_roles}'")
            raise PermissionException(f"Access denied. Requires role: {', '.join(required_roles)}")
        return True

    def get_remembered_username(self) -> Optional[str]:
        """Loads remembered username from file if exists."""
        try:
            if REMEMBER_ME_FILE.exists():
                with open(REMEMBER_ME_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data.get("username")
        except Exception as e:
            logger.warning(f"Error reading remember me file: {e}")
        return None

    def _save_remember_me(self, username: str) -> None:
        try:
            with open(REMEMBER_ME_FILE, "w", encoding="utf-8") as f:
                json.dump({"username": username}, f)
        except Exception as e:
            logger.warning(f"Error saving remember me file: {e}")

    def _clear_remember_me(self) -> None:
        try:
            if REMEMBER_ME_FILE.exists():
                REMEMBER_ME_FILE.unlink()
        except Exception as e:
            logger.warning(f"Error removing remember me file: {e}")
