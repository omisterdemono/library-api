Лабораторна робота 3. Інтеграція бази даних

ПІБ: [Здрок Д.О.]
Група: [КНІТ-63М]
Дата: [04.12.2025]

# Library Manager API

REST API для управління базою даних бібліотеки, з реляційними зв'язками між книгами, авторами та користувачами

## Опис проєкту

Цей проєкт реалізує повноцінний CRUD API для управління невеликою бібліотекою.
API дозволяє створювати, переглядати, оновлювати та видаляти авторів, книги та користувачів,
а також фільтрувати їх за статусом і датою народження письменників.

## Функціональність

- Створення нових авторів, книг та користувачів
- Перегляд списку авторів, книг та користувачів з фільтрацією та пагінацією
- Отримання конкретного автора, книги чи користувача за ID
- Оновлення даних автора, книги чи користувача
- Видалення автора, книги чи користувача
- Валідація вхідних даних
- Автоматична документація API

## Технології

- Python 3.11+
- FastAPI - вебфреймворк для створення API
- Pydantic - валідація даних
- Uvicorn - ASGI сервер
- PostgreSQL - база даних
- Docker - контейнер для бази даних
- SQLAlchemy 2.0 - асинхронне виконання запитів
- Alembic - міграції, версіонування бази даних

## Встановлення

1. Клонуйте репозиторій:

```bash
git clone https://github.com/omisterdemono/library-api.git
cd library-api
```

2. Створіть віртуальне середовище:

```bash
python -m venv venv
```

3. Активуйте віртуальне середовище:

- Windows: `venv\Scripts\activate`
- Linux/Mac: `source venv/bin/activate`

4. Встановіть залежності:

```bash
pip install -r requirements.txt
```

5. Створіть локальний .env з полем `DATABASE_URL`
6. Встановіть і запустіть PostgreSQL за допомогою Docker:

```bash
docker run --name library-postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=library -p 5432:5432 -d postgres:15
```

Перевірте підключення до бази даних:

```bash
docker exec -it library-postgres psql -U postgres -d library
```

7. Застосуйте міграцію:

```bash
alembic upgrade head
```

## Запуск

```bash
uvicorn app.main:app --reload
```

Застосунок буде доступний за адресою: http://localhost:8000

## Документація API

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

# 1. Аналіз предметної області

## Таблиця ресурсів

| Ресурс | Основні атрибути                                        | Типи даних                                      |
| ------ | ------------------------------------------------------- | ----------------------------------------------- |
| Author | id, first_name,last_name, birth_date, biography         | UUID, string, string, date, string              |
| Book   | id, title, author_id, isbn, publication_year, is_available | UUID, string, UUID, string, integer, boolean    |
| User   | id, first_name, last_name, email, is_active             | UUID, string, string, string, datetime, boolean |

## Обов'язкові та необов'язкові поля

### **Author**

- **Обов'язкові:** first_name,last_name,
- **Необов'язкові:** birth_date, biography
- **Автоматично згенеровані:** id

### **Book**

- **Обов'язковкові:** title, author_id, isbn, publication_year
- **Автоматично:** id, is_available (true)

### **User**

- **Обов'язкові:** first_name,last_name, email
- **Автоматично:** id, is_active(true)

## API Endpoints

**Authors**

| Method | Endpoint               | Description                                         |
| ------ | ---------------------- | --------------------------------------------------- |
| POST   | `/authors/`            | Create a new author                                 |
| GET    | `/authors/`            | Get list of authors (pagination, birth_date filter) |
| GET    | `/authors/{author_id}` | Get author by ID                                    |
| PATCH  | `/authors/{author_id}` | Update author                                       |
| DELETE | `/authors/{author_id}` | Delete author                                       |

---

**Books**

| Method | Endpoint                    | Description                                           |
| ------ | --------------------------- | ----------------------------------------------------- |
| POST   | `/books/`                   | Create a new book                                     |
| GET    | `/books/`                   | Get list of books (pagination, available_only filter) |
| GET    | `/books/author/{author_id}` | Get all books of a specific author                    |
| GET    | `/books/{book_id}`          | Get book by ID                                        |
| PATCH  | `/books/{book_id}`          | Update book                                           |
| DELETE | `/books/{book_id}`          | Delete book                                           |

---

**Users**

| Method | Endpoint           | Description                                      |
| ------ | ------------------ | ------------------------------------------------ |
| POST   | `/users/`          | Create a new user                                |
| GET    | `/users/`          | Get list of users (pagination, is_active filter) |
| GET    | `/users/{user_id}` | Get user by ID                                   |
| PATCH  | `/users/{user_id}` | Update user                                      |
| DELETE | `/users/{user_id}` | Delete user                                      |

## Таблиця endpoints

| HTTP метод | Шлях URI                      | Опис                            | Статус-коди   |
| ---------- | ----------------------------- | ------------------------------- | ------------- |
| GET        | /api/authors                  | Отримати список авторів         | 200           |
| GET        | /api/authors/{author_id}      | Отримати автора                 | 200, 404      |
| POST       | /api/authors                  | Створити автора                 | 201, 400, 409 |
| PATCH      | /api/authors/{author_id}      | Оновити автора                  | 200, 400, 404 |
| DELETE     | /api/authors/{id}             | Видалити автора                 | 204, 404      |
| GET        | /api/books                    | Список книг з фільтрами         | 200           |
| GET        | /api/books/author/{author_id} | Список книг за автором          | 200           |
| GET        | /api/books/{book_id}          | Отримати книгу                  | 200, 404      |
| POST       | /api/books                    | Створити книгу                  | 201, 400, 409 |
| PATCH      | /api/books/{book_id}          | Оновити книгу                   | 200, 400, 404 |
| DELETE     | /api/books/{book_id}          | Видалити книгу                  | 204, 404      |
| GET        | /api/users                    | Список користувачів з фільтрами | 200           |
| GET        | /api/users/{user_id}          | Отримати користувача            | 200, 404      |
| POST       | /api/users                    | Створити користувача            | 201, 400, 409 |
| PATCH      | /api/users /{user_id}         | Оновити користувача             | 200, 400, 404 |
| DELETE     | /api/users /{user_id}         | Видалити користувача            | 204, 404      |

## Обґрунтування

- Іменники у множині — стандарт REST.
- GET — безпечний та ідемпотентний.
- POST → 201 Created.
- PATCH використовується для часткового оновлення.
- DELETE → 204 No Content.
- 400 — некоректні дані, 404 — ресурс не знайдено, 409 — конфлікт (наприклад, ISBN).
- Query-фільтри масштабовані та відповідають REST.

### Приклади використання

#### Створення автора

```json
POST /authors/
{
  "first_name": "J.K.",
  "last_name": "Rowling",
  "birth_date": "1965-07-31",
  "biography": "J.K. Rowling is a British author, best known for writing the Harry Potter fantasy series. The books have won multiple awards and sold over 500 million copies worldwide, making them the best-selling book series in history."
}
```

#### Редагування автора

```json
PATCH /authors/1
{
  "first_name": "J.K.",
  "last_name": "Rowling",
  "biography": "J.K. Rowling is a British author, best known for writing the Harry Potter fantasy series. The books have won multiple awards and sold over 500 million copies worldwide, making them the best-selling book series in history."
}
```

**Пояснення**: При створенні автора, обов'язково слід ввести `first_name` та `last_name`, поля `birth_date` та `biography` є опціональними, а `id` генерується автоматично. При редагуванні автора, усі поля є опціональними.

#### Фільтрація авторів

```
GET http://localhost:8000/authors/?skip=0&limit=100&birth_date=1890-09-15
GET http://localhost:8000/authors/1
```

**Пояснення**: При отриманні масиву авторів, користувач може вказати скільки пропустити (за умовчанням 0), скільки повернути на сторінку, а також відфільтрувати за датою народження. Для отримання одного користувача потрібно ввести його `id`.

#### Створення книги

```json
{
  "title": "Pride and Prejudice",
  "isbn": "9780141439518",
  "publication_year": 1813,
  "author_id": 3
}
```

#### Редагування книги

```json
{
  "title": "Pride and Prejudice",
  "isbn": "9780141439518",
  "publication_year": 1000,
  "author_id": 2,
  "is_available": true
}
```
**Пояснення**: при створенні книги, обов'язковими є поля `title`, `author_id`, `isbn`, `publication_year`, поля `id`, `is_available` (за умовчанням true) генеруються автоматично. При редагуванні, кожне поле є опціональним, користувач повинен ввести `id` книги, яку хоче оновити.

#### Фільтрація книг

```
GET http://localhost:8000/books/author/3
GET http://localhost:8000/books/?skip=0&limit=100&available_only=true
```

**Пояснення**: Користувач може отримати перелік книг за автором, ввівши `id` автора, а також відфільтрувати усі наявні книги, ввівши кількість для пропуску (за умовчанням skip = 0), скільки показати на сторінці й за статусом `available_only` (за умовчанням не передається).

#### Створення користувача

```json
{
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Dou"
}
```

#### Редагування користувача

```json
{
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Dou",
  "is_active": true
}
```
**Пояснення**: Для створення користувача потрібно ввести унікальний `email`, а також `first_name`, `last_name`, поля `id`, `is_active` (за умовчанням true) створяться автоматично. При редагуванні усі поля є опціональними, потрібно ввести `id` користувача.

#### Фільтрація користувачів

```
GET http://localhost:8000/users/1
GET http://localhost:8000/users/?skip=0&limit=100&is_active=true
```
**Пояснення**: Для отримання інформації про одного користувача слід ввести `id`. Для отримання списку користувачів можна ввести кільсть для пропуску `skip` (за умовчанням 0), `limit` (кількість виведення на сторінку) або відфільтрувати за статусом `is_active`.

## Скріншоти

1.  Створення автора (POST /authors/)
    ![Створення автора (POST /authors/)](screenshots/create_author.jpg)

2.  Редагування автора (PATCH /authors/{author_id})
    ![Редагування автора (PATCH /authors/{author_id})](screenshots/update_author.jpg)

3.  Отримання авторів (GET /authors/)
    ![Отримання авторів (GET /authors/)](screenshots/get_authors.jpg)

4.  Bad Request при створенні автора (POST /authors/)
    ![Bad Request при створенні автора )](screenshots/author_bad_request.jpg)

5.  Conflict при створенні автора (POST /authors/)
    ![Conflict при створенні автора](screenshots/author_exists.jpg)

6.  Фільтрація авторів за датою народження (GET /authors/?birth_date=1890-09-15)
    ![Отримання авторів (GET /authors/)](screenshots/author_by_date.jpg)

7.  Видалення автора (DELETE /authors/)
    ![Видалення автора (DELETE /authors/)](screenshots/delete_author.jpg)

8.  Отримання одного автора (GET /authors/1)
    ![Отримання одного автора (GET /authors/1)](screenshots/get_author_by_id.jpg)

9.  Додавання книги (POST /books/)
    ![Додавання книги (POST /books/))](screenshots/create_book.jpg)

10. Отримання книг (GET /books/?skip=0&limit=100&available_only=true)
    ![ Отримання книг)](screenshots/get_books.jpg)

11. Отримання однієї книги (GET /books/2)
    ![Отримання однієї книги (GET /books/2)](screenshots/book_by_id.jpg)

12. Книга вже існує (POST /books/)
    ![Книга вже існує (POST /books/)](screenshots/book_exists.jpg)

13. Книгу не знайдено (GET /books/1)
    ![Книгу не знайдено (GET /books/1)](screenshots/book_not_found.jpg)

14. Редагування книги (PATCH /books/1)
    ![Редагування книги (PATCH /books/1)](screenshots/update_book.jpg)

15. Видалення книги (DELETE /books/1)
    ![Видалення книги (DELETE /books/1)](screenshots/delete_book.jpg)

16. Отримання книг за автором (GET /books/author/{author_id})
    ![Отримання книг за автором (GET /books/author/{author_id})](screenshots/get_book_by_author_id.jpg)

17. Створення користувача (POST /users/)
    ![Створення користувача (POST /users/)](screenshots/create_user.jpg)

18. Редагування користувача (PATCH /users/1)
    ![Редагування користувача (PATCH /users/1)](screenshots/edit_user.jpg)

19. Неправильний формат емейлу (POST /users/)
    ![Неправильний формат емейлу (POST /users/)](screenshots/email_not_valid.jpg)

20. Отримання одного користувача (GET /users/1)
    ![Отримання одного користувача (GET /users/1)](screenshots/get_one_user.jpg)

21. Фільтрація користувачів (POST /users/?skip=0&limit=100&is_active=true)
    ![Фільтрація користувачів (POST /users/?skip=0&limit=100&is_active=true)](screenshots/get_users.jpg)

22. Користувач вже існує (POST /users/)
    ![Користувач вже існує (POST /users/)](screenshots/user_exists.jpg)
23. Видалення користувача (DELETE /users/)
    ![Видалення користувача (DELETE /users/)](screenshots/delete_user.jpg)

## Реалізовані особливості

- **Валідація даних**: використано Pydantic Field з обмеженнями min_length, max_length
- **Пагінація**: параметри skip та limit для GET /autors/,  GET /books/,  GET /users/
- **Фільтрація**: можливість фільтрувати за статусом is_available, is_active
- **Документація**: детальні описи всіх ендпоінтів
- **Обробка помилок**: коректні HTTP статус коди та повідомлення
- **Робота з реляційною базою даних**: використовується PostgreSQL
- **Робота з Docker**: база даних контейнеризована
- **Реалізація Repository Pattern**: архітектурний шаблон інкапсулює логіку доступу до даних
- **Асинхронність**: використовується SQLAlchemy для асинхронного виконання запитів
- **Версіонування схеми бази даних**: використовується Alembic для міграцій з автоматичною генерацією

