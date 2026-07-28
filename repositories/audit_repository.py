"""
AuditRepository Implementation.
"""

from typing import List, Optional
from repositories.base_repository import BaseRepository
from models.audit_log import AuditLog

class AuditRepository(BaseRepository[AuditLog]):
    """Data Access Object for system Audit Logs."""

    def _map_row(self, row) -> AuditLog:
        return AuditLog(
            log_id=row["log_id"],
            user_id=row["user_id"],
            username=row["username"],
            action=row["action"],
            module=row["module"],
            details=row["details"],
            ip_address=row["ip_address"],
            created_at=row["created_at"]
        )

    def get_by_id(self, log_id: int) -> Optional[AuditLog]:
        row = self.db.execute_one("SELECT * FROM AuditLogs WHERE log_id = ?;", (log_id,))
        return self._map_row(row) if row else None

    def get_all(self) -> List[AuditLog]:
        rows = self.db.execute_query("SELECT * FROM AuditLogs ORDER BY created_at DESC LIMIT 500;")
        return [self._map_row(row) for row in rows]

    def get_recent(self, limit: int = 15) -> List[AuditLog]:
        rows = self.db.execute_query("SELECT * FROM AuditLogs ORDER BY created_at DESC LIMIT ?;", (limit,))
        return [self._map_row(row) for row in rows]

    def log(self, action: str, module: str, user_id: Optional[int] = None, username: Optional[str] = "system", details: Optional[str] = None) -> int:
        query = """
            INSERT INTO AuditLogs (user_id, username, action, module, details)
            VALUES (?, ?, ?, ?, ?);
        """
        return self.db.execute_non_query(query, (user_id, username, action, module, details))

    def create(self, log_item: AuditLog) -> int:
        return self.log(log_item.action, log_item.module, log_item.user_id, log_item.username, log_item.details)

    def update(self, log_item: AuditLog) -> bool:
        # Audit logs are immutable
        return False

    def delete(self, log_id: int) -> bool:
        # Audit logs are read-only except retention cleanups
        return self.db.execute_non_query("DELETE FROM AuditLogs WHERE log_id = ?;", (log_id,)) > 0
