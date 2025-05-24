from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from flask_restx import Api
from app.routes import register_routes  # Импортируем функцию для регистрации маршрутов

# Инициализация базы данных и Marshmallow
db = SQLAlchemy()
ma = Marshmallow()

# Инициализация API для Swagger
api = Api()

def create_app(config_filename):
    app = Flask(__name__)
    app.config.from_object(config_filename)

    # Инициализация db и Marshmallow с приложением
    db.init_app(app)
    ma.init_app(app)

    # Подключение API к Flask-приложению
    api.init_app(app)

    # Регистрируем маршруты, передавая db
    register_routes(app, db)

    return app
