from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.author import Author
from app.repositories.author import AuthorRepository
from app.schemas.author import AuthorCreate, AuthorResponse, AuthorUpdate
from datetime import date


router = APIRouter(prefix="/authors", tags=["authors"])

@router.post("/", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
async def create_author(    
    author_data: AuthorCreate,
    db: AsyncSession = Depends(get_db)
):
    if author_data.birth_date and author_data.birth_date > date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Дата народження автора не може бути в майбутньому"
        )
    
    repo = AuthorRepository(Author, db)

    existing = await repo.get_by_name(author_data.first_name, author_data.last_name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Автор з таким іменем вже існує"
        )

    author = Author(**author_data.model_dump())
    return await repo.create(author)

@router.get("/", response_model=List[AuthorResponse])
async def get_authors(
    skip: int = Query(default=0, ge=0, description="Кількість авторів для пропуску"),
    limit: int = Query(default=100, ge=1, le=100, description="Максимальна кількість авторів"),
    birth_date: Optional[date] = Query(
        default=None,
        description="Фільтр за датою народження у форматі YYYY-MM-DD"
    ),
    db: AsyncSession = Depends(get_db)
):
    repo = AuthorRepository(Author, db)
    return await repo.get_all_filtered(skip=skip, limit=limit, birth_date=birth_date)

@router.get("/{author_id}", response_model=AuthorResponse)
async def get_author(
    author_id: int,
    db: AsyncSession = Depends(get_db)
):
    repo = AuthorRepository(Author, db)
    author = await repo.get_by_id(author_id)
    if not author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Автора не знайдено"
        )
    return author

@router.patch("/{author_id}", response_model=AuthorResponse)
async def update_author(
    author_id: int,
    author_data: AuthorUpdate,
    db: AsyncSession = Depends(get_db)
):
    repo = AuthorRepository(Author, db)
    author = await repo.get_by_id(author_id)
    if not author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Автора не знайдено"
        )

    update_data = author_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(author, field, value)

    return await repo.update(author)

@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_author(
    author_id: int,
    db: AsyncSession = Depends(get_db)
):
    repo = AuthorRepository(Author, db)
    deleted = await repo.delete(author_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Автора не знайдено"
        )