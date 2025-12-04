from typing import Optional
from pydantic import BaseModel, Field

class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    isbn: str = Field(..., min_length=13, max_length=13)
    publication_year: int = Field(..., ge=1000, le=9999)
    author_id: int

class BookCreate(BookBase):
    pass

class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    isbn: Optional[str] = Field(None, min_length=13, max_length=13)
    publication_year: Optional[int] = Field(None, ge=1000, le=9999)
    author_id: Optional[int] = None
    is_available: Optional[bool] = None

class BookResponse(BookBase):
    id: int
    is_available: bool

    class Config:
        from_attributes = True