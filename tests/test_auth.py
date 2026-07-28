"""
Unit tests for AuthService and SessionManager.
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.seed import seed_database
from services.auth_service import AuthService, session_manager
from utils.exceptions import AuthException, ValidationException, PermissionException

@pytest.fixture(autouse=True)
def reset_db_and_session():
    seed_database()
    session_manager.clear_session()

def test_successful_admin_login():
    auth_service = AuthService()
    result = auth_service.login("admin", "Admin@123", remember_me=False)
    
    assert result["user"].username == "admin"
    assert result["user"].role == "Administrator"
    assert session_manager.is_authenticated() is True

def test_invalid_password_login():
    auth_service = AuthService()
    with pytest.raises(AuthException):
        auth_service.login("admin", "WrongPassword123!")

def test_nonexistent_user_login():
    auth_service = AuthService()
    with pytest.raises(AuthException):
        auth_service.login("ghost_user", "Admin@123")

def test_empty_login_validation():
    auth_service = AuthService()
    with pytest.raises(ValidationException):
        auth_service.login("", "")

def test_logout():
    auth_service = AuthService()
    auth_service.login("admin", "Admin@123")
    assert session_manager.is_authenticated() is True
    
    auth_service.logout()
    assert session_manager.is_authenticated() is False

def test_rbac_check():
    auth_service = AuthService()
    auth_service.login("emp001", "Emp@123")
    
    # Employee cannot access Admin/HR features
    with pytest.raises(PermissionException):
        auth_service.check_permission(["Administrator", "HR Manager"])
