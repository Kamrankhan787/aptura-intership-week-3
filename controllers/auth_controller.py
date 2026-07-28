"""
Authentication Controller.
Connects UI views with AuthService.
"""

from typing import Tuple, Optional, Dict, Any
from services.auth_service import AuthService
from utils.exceptions import HRMSBaseException
from utils.logger import get_logger

logger = get_logger()

class AuthController:
    """Controller handling authentication presentation logic and exception handling."""

    def __init__(self, auth_service: Optional[AuthService] = None):
        self.auth_service = auth_service or AuthService()

    def handle_login(self, username: str, password: str, remember_me: bool) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Processes login attempt and returns (success_flag, message, session_data)."""
        try:
            session_data = self.auth_service.login(username, password, remember_me)
            user = session_data["user"]
            return True, f"Welcome back, {user.username}!", session_data
        except HRMSBaseException as e:
            logger.warning(f"Auth controller login failed: {e.message}")
            return False, e.message, None
        except Exception as e:
            logger.error(f"Unexpected login error: {e}")
            return False, "An unexpected system error occurred. Please contact IT support.", None

    def handle_logout(self) -> Tuple[bool, str]:
        """Processes user logout."""
        try:
            self.auth_service.logout()
            return True, "Successfully logged out."
        except Exception as e:
            logger.error(f"Logout error: {e}")
            return False, "Error logging out."

    def get_remembered_user(self) -> Optional[str]:
        """Returns saved username for 'Remember Me'."""
        return self.auth_service.get_remembered_username()
