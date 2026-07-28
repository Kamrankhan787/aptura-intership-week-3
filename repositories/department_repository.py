"""
DepartmentRepository Implementation.
"""

from typing import List, Optional
from repositories.base_repository import BaseRepository
from models.department import Department

class DepartmentRepository(BaseRepository[Department]):
    """Data Access Object for Department entities."""

    def _map_row(self, row) -> Department:
        return Department(
            department_id=row["department_id"],
            name=row["name"],
            code=row["code"],
            description=row["description"],
            created_at=row["created_at"]
        )

    def get_by_id(self, department_id: int) -> Optional[Department]:
        row = self.db.execute_one("SELECT * FROM Departments WHERE department_id = ?;", (department_id,))
        return self._map_row(row) if row else None

    def get_all(self) -> List[Department]:
        rows = self.db.execute_query("SELECT * FROM Departments ORDER BY name ASC;")
        return [self._map_row(row) for row in rows]

    def create(self, dept: Department) -> int:
        query = "INSERT INTO Departments (name, code, description) VALUES (?, ?, ?);"
        return self.db.execute_non_query(query, (dept.name, dept.code, dept.description))

    def update(self, dept: Department) -> bool:
        query = "UPDATE Departments SET name = ?, code = ?, description = ? WHERE department_id = ?;"
        return self.db.execute_non_query(query, (dept.name, dept.code, dept.description, dept.department_id)) > 0

    def delete(self, department_id: int) -> bool:
        return self.db.execute_non_query("DELETE FROM Departments WHERE department_id = ?;", (department_id,)) > 0
