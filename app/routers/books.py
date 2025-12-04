from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.book import Book
from app.repositories.book import BookRepository
from app.schemas.book import BookCreate, BookResponse, BookUpdate

router = APIRouter(prefix="/books", tags=["books"])

@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
    book_data: BookCreate,
    db: AsyncSession = Depends(get_db)
):
    repo = BookRepository(Book, db)

    existing = await repo.get_by_isbn(book_data.isbn)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Книга з таким ISBN вже існує"
        )

    book = Book(**book_data.model_dump())
    return await repo.create(book)

@router.get("/", response_model=List[BookResponse])
async def get_books(
    skip: int = Query(default=0, ge=0, description="Кількість книг для пропуску"),
    limit: int = Query(default=100, ge=1, le=100, description="Максимальна кількість книг"),
    available_only: bool | None = Query(default=None, description="Фільтр за наявністю"),
    db: AsyncSession = Depends(get_db)
):
    repo = BookRepository(Book, db)
    if available_only:
        return await repo.get_available_books(skip=skip, limit=limit)
    return await repo.get_all(skip=skip, limit=limit)

@router.get("/author/{author_id}", response_model=List[BookResponse])
async def get_books_by_author(
    author_id: int,
    db: AsyncSession = Depends(get_db)
):
    repo = BookRepository(Book, db)
    return await repo.get_books_by_author(author_id)

@router.get("/{book_id}", response_model=BookResponse)
async def get_book(
    book_id: int,
    db: AsyncSession = Depends(get_db)
):
    repo = BookRepository(Book, db)
    book = await repo.get_by_id(book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Книгу не знайдено"
        )
    return book

@router.patch("/{book_id}", response_model=BookResponse)
async def update_book(
    book_id: int,
    book_data: BookUpdate,
    db: AsyncSession = Depends(get_db)
):
    repo = BookRepository(Book, db)
    book = await repo.get_by_id(book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Книгу не знайдено"
        )

    update_data = book_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(book, field, value)

    return await repo.update(book)

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: int,
    db: AsyncSession = Depends(get_db)
):
    repo = BookRepository(Book, db)
    deleted = await repo.delete(book_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Книгу не знайдено"
        )