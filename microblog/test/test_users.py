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
