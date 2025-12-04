from typing import Optional, List
from sqlalchemy import select
from app.models.author import Author
from app.repositories.base import BaseRepository
from datetime import date

class AuthorRepository(BaseRepository[Author]):
    async def get_by_name(self, first_name: str, last_name: str) -> Optional[Author]:
        result = await self.db.execute(
            select(Author).where(
                Author.first_name == first_name,
                Author.last_name == last_name
            )
        )
        return result.scalar_one_or_none()
    
    async def get_all_filtered(
        self,
        skip: int = 0,
        limit: int = 100,
        birth_date: Optional[date] = None
    ) -> List[Author]:

        query = select(Author).offset(skip).limit(limit)

        if birth_date:
            query = query.where(Author.birth_date == birth_date)

        result = await self.db.execute(query)
        return list(result.scalars().all())