"""
EmployeeRepository Implementation.
"""

from typing import List, Optional
from repositories.base_repository import BaseRepository
from models.employee import Employee

class EmployeeRepository(BaseRepository[Employee]):
    """Data Access Object for Employee entities with Department JOIN queries."""

    def _map_row(self, row) -> Employee:
        return Employee(
            employee_id=row["employee_id"],
            emp_code=row["emp_code"],
            user_id=row["user_id"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            email=row["email"],
            phone=row["phone"],
            department_id=row["department_id"],
            department_name=row["department_name"] if "department_name" in row.keys() else None,
            designation=row["designation"],
            basic_salary=row["basic_salary"],
            hourly_rate=row["hourly_rate"],
            date_of_birth=row["date_of_birth"],
            date_of_joining=row["date_of_joining"],
            status=row["status"],
            picture_path=row["picture_path"],
            document_path=row["document_path"],
            created_at=row["created_at"]
        )

    @staticmethod
    def _base_select_query() -> str:
        return """
            SELECT e.*, d.name AS department_name 
            FROM Employees e
            LEFT JOIN Departments d ON e.department_id = d.department_id
        """

    def get_by_id(self, employee_id: int) -> Optional[Employee]:
        query = f"{self._base_select_query()} WHERE e.employee_id = ?;"
        row = self.db.execute_one(query, (employee_id,))
        return self._map_row(row) if row else None

    def get_by_code(self, emp_code: str) -> Optional[Employee]:
        query = f"{self._base_select_query()} WHERE e.emp_code = ?;"
        row = self.db.execute_one(query, (emp_code,))
        return self._map_row(row) if row else None

    def get_by_user_id(self, user_id: int) -> Optional[Employee]:
        query = f"{self._base_select_query()} WHERE e.user_id = ?;"
        row = self.db.execute_one(query, (user_id,))
        return self._map_row(row) if row else None

    def get_by_email(self, email: str) -> Optional[Employee]:
        query = f"{self._base_select_query()} WHERE e.email = ?;"
        row = self.db.execute_one(query, (email,))
        return self._map_row(row) if row else None

    def get_all(self) -> List[Employee]:
        query = f"{self._base_select_query()} ORDER BY e.employee_id DESC;"
        rows = self.db.execute_query(query)
        return [self._map_row(row) for row in rows]

    def search(self, search_term: str = "", department_id: Optional[int] = None, status: Optional[str] = None) -> List[Employee]:
        query = f"{self._base_select_query()} WHERE 1=1"
        params = []

        if search_term:
            query += " AND (e.emp_code LIKE ? OR e.first_name LIKE ? OR e.last_name LIKE ? OR e.email LIKE ? OR e.designation LIKE ?)"
            term = f"%{search_term.strip()}%"
            params.extend([term, term, term, term, term])

        if department_id:
            query += " AND e.department_id = ?"
            params.append(department_id)

        if status and status != "All":
            query += " AND e.status = ?"
            params.append(status)

        query += " ORDER BY e.employee_id DESC;"
        rows = self.db.execute_query(query, tuple(params))
        return [self._map_row(row) for row in rows]

    def count_by_status(self, status: str = "Active") -> int:
        row = self.db.execute_one("SELECT COUNT(*) as count FROM Employees WHERE status = ?;", (status,))
        return row["count"] if row else 0

    def count_total(self) -> int:
        row = self.db.execute_one("SELECT COUNT(*) as count FROM Employees;")
        return row["count"] if row else 0

    def create(self, emp: Employee) -> int:
        query = """
            INSERT INTO Employees (emp_code, user_id, first_name, last_name, email, phone,
                                   department_id, designation, basic_salary, hourly_rate, 
                                   date_of_birth, date_of_joining, status, picture_path, document_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """
        params = (
            emp.emp_code, emp.user_id, emp.first_name, emp.last_name, emp.email, emp.phone,
            emp.department_id, emp.designation, emp.basic_salary, emp.hourly_rate,
            emp.date_of_birth, emp.date_of_joining, emp.status, emp.picture_path, emp.document_path
        )
        return self.db.execute_non_query(query, params)

    def update(self, emp: Employee) -> bool:
        query = """
            UPDATE Employees
            SET first_name = ?, last_name = ?, email = ?, phone = ?, department_id = ?,
                designation = ?, basic_salary = ?, hourly_rate = ?, date_of_birth = ?,
                date_of_joining = ?, status = ?, picture_path = ?, document_path = ?
            WHERE employee_id = ?;
        """
        params = (
            emp.first_name, emp.last_name, emp.email, emp.phone, emp.department_id,
            emp.designation, emp.basic_salary, emp.hourly_rate, emp.date_of_birth,
            emp.date_of_joining, emp.status, emp.picture_path, emp.document_path,
            emp.employee_id
        )
        return self.db.execute_non_query(query, params) > 0

    def delete(self, employee_id: int) -> bool:
        return self.db.execute_non_query("DELETE FROM Employees WHERE employee_id = ?;", (employee_id,)) > 0
