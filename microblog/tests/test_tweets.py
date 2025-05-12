import pytest
from app import create_app, db

@pytest.fixture
def app():
    # Создание приложения с конфигурацией для тестов
    app = create_app('app.config.Config')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    # Использование контекста приложения
    with app.app_context():
        db.create_all()  # Создание всех таблиц
        yield app  # Возвращаем объект приложения для теста
        db.session.remove()  # Закрытие сессии после тестов
        db.drop_all()  # Удаление всех таблиц после теста

    return app

@pytest.fixture
def client(app):
    # Возвращаем тестовый клиент для запросов
    return app.test_client()

