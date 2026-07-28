"""
Abstract Base Repository Pattern Interface.
"""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional, Any
from database.connection import db_manager, DatabaseManager

T = TypeVar("T")

class BaseRepository(ABC, Generic[T]):
    """Abstract Base Repository providing standard CRUD interfaces."""

    def __init__(self, db: DatabaseManager = db_manager):
        self.db = db

    @abstractmethod
    def get_by_id(self, entity_id: int) -> Optional[T]:
        """Retrieves an entity by primary key ID."""
        pass

    @abstractmethod
    def get_all(self) -> List[T]:
        """Retrieves all entities."""
        pass

    @abstractmethod
    def create(self, entity: T) -> int:
        """Persists a new entity and returns the generated primary key ID."""
        pass

    @abstractmethod
    def update(self, entity: T) -> bool:
        """Updates an existing entity record."""
        pass

    @abstractmethod
    def delete(self, entity_id: int) -> bool:
        """Deletes an entity record by primary key ID."""
        pass
