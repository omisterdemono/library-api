from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, field_validator

class AuthorBase(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    birth_date: Optional[date] = None
    biography: Optional[str] = Field(None, max_length=1000)

class AuthorCreate(AuthorBase):
    pass

class AuthorUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    biography: Optional[str] = Field(None, max_length=1000)

class AuthorResponse(AuthorBase):
    id: int

    class Config:
        from_attributes = True