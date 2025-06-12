#test/test_users.py
import pytest

# Тест создания пользователя
@pytest.mark.asyncio
async def test_create_user(async_client):
    response = await async_client.post(
        "/api/users",
        json={"username": "testuser", "api_key": "testkey"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert data["api_key"] == "testkey"
    assert "id" in data

# Тест получения профиля пользователя
@pytest.mark.asyncio
async def test_get_user_profile(async_client):
    # Создаем пользователя
    user_response = await async_client.post(
        "/api/users",
        json={"username": "testuser", "api_key": "testkey"}
    )
    user_id = user_response.json()["id"]

    # Получаем профиль
    response = await async_client.get(
        "/api/users/me",
        headers={"api-key": "testkey"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert data["user"]["id"] == user_id
    assert data["user"]["name"] == "testuser"
    assert data["user"]["followers"] == []
    assert data["user"]["following"] == []

@pytest.mark.asyncio
async def test_get_other_user_profile(async_client):
    # Создаем двух пользователей
    user1_response = await async_client.post(
        "/api/users",
        json={"username": "user1", "api_key": "key1"}
    )
    user2_response = await async_client.post(
        "/api/users",
        json={"username": "user2", "api_key": "key2"}
    )
    user2_id = user2_response.json()["id"]

    # Получаем профиль user2, авторизуясь как user1
    response = await async_client.get(
        f"/api/users/{user2_id}",
        headers={"api-key": "key1"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert data["user"]["id"] == user2_id
    assert data["user"]["name"] == "user2"
    assert data["user"]["followers"] == []
    assert data["user"]["following"] == []


@pytest.mark.asyncio
async def test_get_user_tweets(async_client):
    await async_client.post("/api/users", json={"username": "user", "api_key": "key"})
    await async_client.post("/api/tweets", json={"tweet_data": "My tweet", "tweet_media_ids": []}, headers={"api-key": "key"})

    response = await async_client.get("/api/users/1/tweets", headers={"api-key": "key"})
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert len(data["tweets"]) == 1


@pytest.mark.asyncio
async def test_invalid_api_key(async_client):
    response = await async_client.get("/api/tweets", headers={"api-key": "wrong"})
    assert response.status_code == 401
    assert response.json()["result"] is False
