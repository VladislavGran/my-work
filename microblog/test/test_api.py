import pytest
from httpx import AsyncClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app import models, crud, schemas

@pytest.fixture
async def client():
    """Создаёт HTTP-клиент для тестирования."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

@pytest.fixture
async def db():
    """Создаёт временную базу данных для тестов."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with SessionLocal() as session:
        yield session
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.mark.asyncio
async def test_create_user(client, db):
    """Тестирует создание пользователя."""
    user_data = {"username": "testuser", "api_key": "1"}
    response = await client.post("/api/users", json=user_data)
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

@pytest.mark.asyncio
async def test_create_tweet(client, db):
    """Тестирует создание твита."""
    user = await crud.create_user(db, schemas.UserCreate(username="testuser", api_key="1"))
    response = await client.post(
        "/api/tweets",
        json={"tweet_data": "Test tweet", "tweet_media_ids": []},
        headers={"api-key": "1"}
    )
    assert response.status_code == 200
    assert response.json()["result"] is True
    assert "tweet_id" in response.json()

@pytest.mark.asyncio
async def test_delete_tweet(client, db):
    """Тестирует удаление твита."""
    user = await crud.create_user(db, schemas.UserCreate(username="testuser", api_key="1"))
    tweet = await crud.create_tweet(db, user.id, schemas.TweetCreate(tweet_data="Test tweet"))
    response = await client.delete(f"/api/tweets/{tweet.id}", headers={"api-key": "1"})
    assert response.status_code == 200
    assert response.json() == {"result": True}

@pytest.mark.asyncio
async def test_follow_user(client, db):
    """Тестирует подписку на пользователя."""
    await crud.create_user(db, schemas.UserCreate(username="user1", api_key="1"))
    await crud.create_user(db, schemas.UserCreate(username="user2", api_key="2"))
    response = await client.post("/api/users/2/follow", headers={"api-key": "1"})
    assert response.status_code == 200
    assert response.json() == {"result": True}

@pytest.mark.asyncio
async def test_get_feed(client, db):
    """Тестирует получение ленты твитов."""
    user1 = await crud.create_user(db, schemas.UserCreate(username="user1", api_key="1"))
    user2 = await crud.create_user(db, schemas.UserCreate(username="user2", api_key="2"))
    await crud.follow_user(db, user1.id, user2.id)
    await crud.create_tweet(db, user2.id, schemas.TweetCreate(tweet_data="Test tweet"))
    response = await client.get("/api/tweets", headers={"api-key": "1"})
    assert response.status_code == 200
    assert response.json()["result"] is True
    assert len(response.json()["tweets"]) == 1

@pytest.mark.asyncio
async def test_get_user_profile(client, db):
    """Тестирует получение профиля пользователя."""
    await crud.create_user(db, schemas.UserCreate(username="testuser", api_key="1"))
    response = await client.get("/api/users/me", headers={"api-key": "1"})
    assert response.status_code == 200
    assert response.json()["result"] is True
    assert response.json()["user"]["name"] == "testuser"