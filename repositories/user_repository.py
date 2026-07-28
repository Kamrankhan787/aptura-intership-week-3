"""
UserRepository Implementation.
"""

from typing import List, Optional
from repositories.base_repository import BaseRepository
from models.user import User

class UserRepository(BaseRepository[User]):
    """Data Access Object for User entities."""

    def _map_row(self, row) -> User:
        return User(
            user_id=row["user_id"],
            username=row["username"],
            password_hash=row["password_hash"],
            role=row["role"],
            email=row["email"],
            is_active=bool(row["is_active"]),
            last_login=row["last_login"],
            created_at=row["created_at"]
        )

    def get_by_id(self, user_id: int) -> Optional[User]:
        row = self.db.execute_one("SELECT * FROM Users WHERE user_id = ?;", (user_id,))
        return self._map_row(row) if row else None

    def get_by_username(self, username: str) -> Optional[User]:
        row = self.db.execute_one("SELECT * FROM Users WHERE username = ?;", (username,))
        return self._map_row(row) if row else None

    def get_by_email(self, email: str) -> Optional[User]:
        row = self.db.execute_one("SELECT * FROM Users WHERE email = ?;", (email,))
        return self._map_row(row) if row else None

    def get_all(self) -> List[User]:
        rows = self.db.execute_query("SELECT * FROM Users ORDER BY username ASC;")
        return [self._map_row(row) for row in rows]

    def create(self, user: User) -> int:
        query = """
            INSERT INTO Users (username, password_hash, role, email, is_active)
            VALUES (?, ?, ?, ?, ?);
        """
        params = (user.username, user.password_hash, user.role, user.email, 1 if user.is_active else 0)
        return self.db.execute_non_query(query, params)

    def update(self, user: User) -> bool:
        query = """
            UPDATE Users 
            SET username = ?, role = ?, email = ?, is_active = ?
            WHERE user_id = ?;
        """
        params = (user.username, user.role, user.email, 1 if user.is_active else 0, user.user_id)
        return self.db.execute_non_query(query, params) > 0

    def update_password(self, user_id: int, new_password_hash: str) -> bool:
        query = "UPDATE Users SET password_hash = ? WHERE user_id = ?;"
        return self.db.execute_non_query(query, (new_password_hash, user_id)) > 0

    def update_last_login(self, user_id: int) -> None:
        query = "UPDATE Users SET last_login = CURRENT_TIMESTAMP WHERE user_id = ?;"
        self.db.execute_non_query(query, (user_id,))

    def delete(self, user_id: int) -> bool:
        return self.db.execute_non_query("DELETE FROM Users WHERE user_id = ?;", (user_id,)) > 0
