"""
Custom Exception Hierarchy for Enterprise HRMS System.
"""

class HRMSBaseException(Exception):
    """Base exception for all domain and application errors in HRMS."""
    def __init__(self, message: str, code: str = "SYS_ERR", details: dict = None):
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details or {}

class DatabaseException(HRMSBaseException):
    """Raised when a database query or transaction fails."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, code="DB_ERR", details=details)

class ValidationException(HRMSBaseException):
    """Raised when user input or data contract validation fails."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, code="VAL_ERR", details=details)

class AuthException(HRMSBaseException):
    """Raised on authentication or authorization failure."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, code="AUTH_ERR", details=details)

class PermissionException(HRMSBaseException):
    """Raised when a user attempts an action forbidden by RBAC."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, code="PERM_ERR", details=details)

class NotFoundException(HRMSBaseException):
    """Raised when a requested resource is not found."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, code="NOT_FOUND", details=details)

class DuplicateRecordException(HRMSBaseException):
    """Raised when attempting to insert a duplicate unique record."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, code="DUPLICATE_ERR", details=details)

class PayrollProcessingException(HRMSBaseException):
    """Raised when payroll calculation fails."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, code="PAYROLL_ERR", details=details)
