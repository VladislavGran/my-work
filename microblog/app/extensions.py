from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_swagger_ui import get_swaggerui_blueprint

# Инициализация расширений
db = SQLAlchemy()
migrate = Migrate()
swagger = get_swaggerui_blueprint('/swagger', '/static/swagger.json')
