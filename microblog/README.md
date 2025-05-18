Это простое приложение на FastAPI с использованием PostgreSQL и Docker. Реализована базовая функциональность микроблога:

- Создание пользователей
- Добавление постов пользователями
- Получение всех постов

---

##  Запуск проекта

###  Необходимые зависимости:

- Docker
- Docker Compose
- Python (для локальной работы вне Docker)

###  Запуск с Docker:

```
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

Открой в браузере:

```
http://localhost:5000/docs
```

---

##  API эндпоинты

| Метод   | URL                                 | Описание                      |
|---------|-------------------------------------|-------------------------------|
| `POST`  | `/users/`                           | Создать пользователя          |
| `POST`  | `/users/{user_id}/posts/`           | Создать пост для пользователя |
| `GET`   | `/posts/`                           | Получить список всех постов   |
| `DELETE` | `/users/{user_id}/posts/{posts_id}` | Удалить пост                  |

Пример тела запроса для создания пользователя:

```json
{
  "username": "vlad"
}
```

Пример тела запроса для создания поста:

```json
{
  "title": "Мой первый пост",
  "content": "Текст поста"
}
```

---

##  Стек технологий

- Python 3.11
- FastAPI
- SQLAlchemy (async)
- PostgreSQL
- Docker / Docker Compose
- Uvicorn

---

##  Структура проекта

```
microblog/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   └── crud.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── wait-for-it.sh
└── README.md
```

---