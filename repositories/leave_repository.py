"""
LeaveRepository Implementation.
"""

from typing import List, Optional, Dict
from repositories.base_repository import BaseRepository
from models.leave import Leave

class LeaveRepository(BaseRepository[Leave]):
    """Data Access Object for Leave entities and Leave Balances."""

    def _map_row(self, row) -> Leave:
        return Leave(
            leave_id=row["leave_id"],
            employee_id=row["employee_id"],
            leave_type=row["leave_type"],
            start_date=row["start_date"],
            end_date=row["end_date"],
            total_days=row["total_days"],
            reason=row["reason"],
            status=row["status"],
            approved_by=row["approved_by"],
            manager_note=row["manager_note"],
            employee_name=f"{row['first_name']} {row['last_name']}" if "first_name" in row.keys() else None,
            emp_code=row["emp_code"] if "emp_code" in row.keys() else None,
            applied_at=row["applied_at"]
        )

    @staticmethod
    def _base_select_query() -> str:
        return """
            SELECT l.*, e.first_name, e.last_name, e.emp_code
            FROM Leave l
            JOIN Employees e ON l.employee_id = e.employee_id
        """

    def get_by_id(self, leave_id: int) -> Optional[Leave]:
        query = f"{self._base_select_query()} WHERE l.leave_id = ?;"
        row = self.db.execute_one(query, (leave_id,))
        return self._map_row(row) if row else None

    def get_all(self) -> List[Leave]:
        query = f"{self._base_select_query()} ORDER BY l.applied_at DESC;"
        rows = self.db.execute_query(query)
        return [self._map_row(row) for row in rows]

    def get_by_employee(self, employee_id: int) -> List[Leave]:
        query = f"{self._base_select_query()} WHERE l.employee_id = ? ORDER BY l.applied_at DESC;"
        rows = self.db.execute_query(query, (employee_id,))
        return [self._map_row(row) for row in rows]

    def get_by_status(self, status: str) -> List[Leave]:
        query = f"{self._base_select_query()} WHERE l.status = ? ORDER BY l.applied_at DESC;"
        rows = self.db.execute_query(query, (status,))
        return [self._map_row(row) for row in rows]

    def get_leave_balance(self, employee_id: int, year: int) -> Dict[str, int]:
        row = self.db.execute_one(
            "SELECT * FROM LeaveBalances WHERE employee_id = ? AND year = ?;",
            (employee_id, year)
        )
        if not row:
            # Default balances if not found
            return {"Sick Leave": 10, "Annual Leave": 15, "Casual Leave": 10, "Emergency Leave": 5}
        return {
            "Sick Leave": row["sick_leave_balance"],
            "Annual Leave": row["annual_leave_balance"],
            "Casual Leave": row["casual_leave_balance"],
            "Emergency Leave": row["emergency_leave_balance"]
        }

    def deduct_leave_balance(self, employee_id: int, year: int, leave_type: str, days: int) -> bool:
        column_map = {
            "Sick Leave": "sick_leave_balance",
            "Annual Leave": "annual_leave_balance",
            "Casual Leave": "casual_leave_balance",
            "Emergency Leave": "emergency_leave_balance"
        }
        col = column_map.get(leave_type)
        if not col:
            return False

        query = f"UPDATE LeaveBalances SET {col} = MAX(0, {col} - ?) WHERE employee_id = ? AND year = ?;"
        return self.db.execute_non_query(query, (days, employee_id, year)) > 0

    def create(self, leave: Leave) -> int:
        query = """
            INSERT INTO Leave (employee_id, leave_type, start_date, end_date, total_days, reason, status)
            VALUES (?, ?, ?, ?, ?, ?, ?);
        """
        params = (
            leave.employee_id, leave.leave_type, leave.start_date, leave.end_date,
            leave.total_days, leave.reason, leave.status
        )
        return self.db.execute_non_query(query, params)

    def update_status(self, leave_id: int, status: str, approved_by: Optional[int], manager_note: Optional[str]) -> bool:
        query = """
            UPDATE Leave
            SET status = ?, approved_by = ?, manager_note = ?
            WHERE leave_id = ?;
        """
        return self.db.execute_non_query(query, (status, approved_by, manager_note, leave_id)) > 0

    def update(self, leave: Leave) -> bool:
        query = """
            UPDATE Leave
            SET leave_type = ?, start_date = ?, end_date = ?, total_days = ?, 
                reason = ?, status = ?, approved_by = ?, manager_note = ?
            WHERE leave_id = ?;
        """
        params = (
            leave.leave_type, leave.start_date, leave.end_date, leave.total_days,
            leave.reason, leave.status, leave.approved_by, leave.manager_note, leave.leave_id
        )
        return self.db.execute_non_query(query, params) > 0

    def delete(self, leave_id: int) -> bool:
        return self.db.execute_non_query("DELETE FROM Leave WHERE leave_id = ?;", (leave_id,)) > 0
