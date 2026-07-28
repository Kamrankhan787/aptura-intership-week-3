"""
AttendanceRepository Implementation.
"""

from typing import List, Optional
from repositories.base_repository import BaseRepository
from models.attendance import Attendance

class AttendanceRepository(BaseRepository[Attendance]):
    """Data Access Object for Attendance entities."""

    def _map_row(self, row) -> Attendance:
        return Attendance(
            attendance_id=row["attendance_id"],
            employee_id=row["employee_id"],
            attendance_date=row["attendance_date"],
            check_in_time=row["check_in_time"],
            check_out_time=row["check_out_time"],
            total_hours=row["total_hours"],
            overtime_hours=row["overtime_hours"],
            status=row["status"],
            notes=row["notes"],
            employee_name=f"{row['first_name']} {row['last_name']}" if "first_name" in row.keys() else None,
            emp_code=row["emp_code"] if "emp_code" in row.keys() else None,
            created_at=row["created_at"]
        )

    @staticmethod
    def _base_select_query() -> str:
        return """
            SELECT a.*, e.first_name, e.last_name, e.emp_code
            FROM Attendance a
            JOIN Employees e ON a.employee_id = e.employee_id
        """

    def get_by_id(self, attendance_id: int) -> Optional[Attendance]:
        query = f"{self._base_select_query()} WHERE a.attendance_id = ?;"
        row = self.db.execute_one(query, (attendance_id,))
        return self._map_row(row) if row else None

    def get_by_employee_and_date(self, employee_id: int, date_str: str) -> Optional[Attendance]:
        query = f"{self._base_select_query()} WHERE a.employee_id = ? AND a.attendance_date = ?;"
        row = self.db.execute_one(query, (employee_id, date_str))
        return self._map_row(row) if row else None

    def get_all(self) -> List[Attendance]:
        query = f"{self._base_select_query()} ORDER BY a.attendance_date DESC, a.attendance_id DESC;"
        rows = self.db.execute_query(query)
        return [self._map_row(row) for row in rows]

    def get_filtered(self, employee_id: Optional[int] = None, start_date: Optional[str] = None, 
                     end_date: Optional[str] = None, status: Optional[str] = None) -> List[Attendance]:
        query = f"{self._base_select_query()} WHERE 1=1"
        params = []

        if employee_id:
            query += " AND a.employee_id = ?"
            params.append(employee_id)

        if start_date:
            query += " AND a.attendance_date >= ?"
            params.append(start_date)

        if end_date:
            query += " AND a.attendance_date <= ?"
            params.append(end_date)

        if status and status != "All":
            query += " AND a.status = ?"
            params.append(status)

        query += " ORDER BY a.attendance_date DESC;"
        rows = self.db.execute_query(query, tuple(params))
        return [self._map_row(row) for row in rows]

    def get_count_by_date_and_status(self, date_str: str, status: str) -> int:
        query = "SELECT COUNT(*) as count FROM Attendance WHERE attendance_date = ? AND status = ?;"
        row = self.db.execute_one(query, (date_str, status))
        return row["count"] if row else 0

    def get_total_overtime_today(self, date_str: str) -> float:
        query = "SELECT SUM(overtime_hours) as sum_ot FROM Attendance WHERE attendance_date = ?;"
        row = self.db.execute_one(query, (date_str,))
        return float(row["sum_ot"]) if row and row["sum_ot"] else 0.0

    def create(self, att: Attendance) -> int:
        query = """
            INSERT INTO Attendance (employee_id, attendance_date, check_in_time, check_out_time, 
                                   total_hours, overtime_hours, status, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """
        params = (
            att.employee_id, att.attendance_date, att.check_in_time, att.check_out_time,
            att.total_hours, att.overtime_hours, att.status, att.notes
        )
        return self.db.execute_non_query(query, params)

    def update(self, att: Attendance) -> bool:
        query = """
            UPDATE Attendance
            SET check_in_time = ?, check_out_time = ?, total_hours = ?, 
                overtime_hours = ?, status = ?, notes = ?
            WHERE attendance_id = ?;
        """
        params = (
            att.check_in_time, att.check_out_time, att.total_hours,
            att.overtime_hours, att.status, att.notes, att.attendance_id
        )
        return self.db.execute_non_query(query, params) > 0

    def delete(self, attendance_id: int) -> bool:
        return self.db.execute_non_query("DELETE FROM Attendance WHERE attendance_id = ?;", (attendance_id,)) > 0
