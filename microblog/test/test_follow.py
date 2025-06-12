#test/test_follow.py
import pytest

@pytest.mark.asyncio
async def test_follow_user(async_client):
    # Создаем пользователей
    user1_response = await async_client.post(
        "/api/users",
        json={"username": "testuser1", "api_key": "testkey1"}
    )
    user2_response = await async_client.post(
        "/api/users",
        json={"username": "testuser2", "api_key": "testkey2"}
    )
    user2_id = user2_response.json()["id"]

    # Подписываемся
    response = await async_client.post(
        f"/api/users/{user2_id}/follow",
        headers={"api-key": "testkey1"}
    )
    assert response.status_code == 200
    assert response.json() == {"result": True}

@pytest.mark.asyncio
async def test_unfollow_user(async_client):
    # Создаем пользователей
    user1_response = await async_client.post(
        "/api/users",
        json={"username": "testuser1", "api_key": "testkey1"}
    )
    user2_response = await async_client.post(
        "/api/users",
        json={"username": "testuser2", "api_key": "testkey2"}
    )
    user2_id = user2_response.json()["id"]

    # Подписываемся
    await async_client.post(
        f"/api/users/{user2_id}/follow",
        headers={"api-key": "testkey1"}
    )

    # Отписываемся
    response = await async_client.delete(
        f"/api/users/{user2_id}/follow",
        headers={"api-key": "testkey1"}
    )
    assert response.status_code == 200
    assert response.json() == {"result": True}


@pytest.mark.asyncio
async def test_cannot_follow_self(async_client):
    await async_client.post("/api/users", json={"username": "solo", "api_key": "key"})
    response = await async_client.post("/api/users/1/follow", headers={"api-key": "key"})
    assert response.status_code == 400
    assert response.json()["result"] is False
