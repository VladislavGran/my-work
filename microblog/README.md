Microblog Service
Описание проекта
Это бэкенд для корпоративного сервиса микроблогов, аналогичного Twitter. Сервис позволяет пользователям создавать и удалять твиты, подписываться на других пользователей, ставить и убирать лайки, загружать медиафайлы и просматривать ленту твитов. Приложение разработано с использованием FastAPI, PostgreSQL и SQLAlchemy, развертывается через Docker Compose и предоставляет документацию API через Swagger.
Требования

Docker и Docker Compose
Python 3.11 (для локального запуска без Docker)
PostgreSQL (если не используется Docker)

Установка и запуск

Клонируйте репозиторий:git clone <repository-url>
cd microblog


Создайте файл .env (пример уже есть в проекте):DATABASE_URL=postgresql://user:password@db:5432/microblog


Запустите приложение с помощью Docker Compose:docker-compose up -d


Откройте браузер и перейдите по адресу http://localhost для доступа к фронтенду или http://localhost/docs для Swagger-документации.

Использование API
API принимает заголовок api-key для аутентификации. Пример запроса для создания твита:
curl -X POST "http://localhost/api/tweets" \
  -H "api-key: 1" \
  -H "Content-Type: application/json" \
  -d '{"tweet_data": "Hello, world!", "tweet_media_ids": []}'

Основные эндпоинты

POST /api/users: Создание пользователя.
POST /api/tweets: Создание твита.
DELETE /api/tweets/{id}: Удаление твита.
POST /api/users/{id}/follow: Подписка на пользователя.
DELETE /api/users/{id}/follow: Отписка от пользователя.
POST /api/tweets/{id}/likes: Лайк твита.
DELETE /api/tweets/{id}/likes: Снятие лайка.
GET /api/tweets: Получение ленты твитов.
POST /api/medias: Загрузка медиафайла.
GET /api/users/me: Получение профиля пользователя.

Полная документация доступна по адресу /docs.
Тестирование
Для запуска юнит-тестов:
pip install -r requirements.txt
pytest tests/

Для проверки покрытия кода тестами:
coverage run -m pytest
coverage report

Разработка

Используйте mypy для проверки статической типизации: mypy app/.
Используйте flake8 для проверки стиля кода: flake8 app/.

