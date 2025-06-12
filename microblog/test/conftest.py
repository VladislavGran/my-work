#test/conftest.py
import pytest
import pytest_asyncio
import httpx
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
import sys
import os

# Диагностика путей
print(f"Current working directory: {os.getcwd()}")
print(f"sys.path: {sys.path}")

# Убедимся, что корень проекта в sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from app.main import app, get_db
except ImportError as e:
    print(f"ImportError: {e}")
    raise

from app.database import Base

# Подавление предупреждений
def pytest_configure():
    import warnings
    warnings.filterwarnings("ignore", category=DeprecationWarning, module="pydantic_core")
    warnings.filterwarnings("ignore", category=DeprecationWarning, module="fastapi")
    warnings.filterwarnings("ignore", message="Support for class-based", category=UserWarning, module="pydantic")
    warnings.filterwarnings("ignore", message="relationship '.*' will copy column", category=Warning)

# Настройка тестовой базы данных
DATABASE_URL = "sqlite+aiosqlite:///:memory:"
engine = create_async_engine(DATABASE_URL, echo=True)
TestingSessionLocal = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db

@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
def client():
    return TestClient(app)

@pytest_asyncio.fixture
async def async_client():
    async with httpx.AsyncClient(app=app, base_url="http://test") as client:
        yield client
