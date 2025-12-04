from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.models.book import Book
from app.repositories.base import BaseRepository

class BookRepository(BaseRepository[Book]):
    async def get_by_isbn(self, isbn: str) -> Optional[Book]:
        result = await self.db.execute(
            select(Book).where(Book.isbn == isbn)
        )
        return result.scalar_one_or_none()

    async def get_available_books(self, skip: int = 0, limit: int = 100) -> List[Book]:
        result = await self.db.execute(
            select(Book)
            .where(Book.is_available == True)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_books_by_author(self, author_id: int) -> List[Book]:
        result = await self.db.execute(
            select(Book)
            .where(Book.author_id == author_id)
            .options(selectinload(Book.author))
        )
        return list(result.scalars().all())