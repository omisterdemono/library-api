from fastapi import FastAPI
from app.routers import authors, books, users

app = FastAPI(
    title="Library API",
    description="API для управління бібліотечною системою",
    version="1.0.0"
)

app.include_router(authors.router)
app.include_router(books.router)
app.include_router(users.router)

@app.get("/")
async def root():
    return {"message": "Library API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}