import pytest

@pytest.mark.asyncio
async def test_get_feed(async_client):
    # Создаем пользователя и твит
    await async_client.post("/api/users", json={"username": "user", "api_key": "key"})
    await async_client.post("/api/tweets", json={"tweet_data": "Hello", "tweet_media_ids": []}, headers={"api-key": "key"})

    # Получаем ленту
    response = await async_client.get("/api/tweets", headers={"api-key": "key"})
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert isinstance(data["tweets"], list)
    assert len(data["tweets"]) == 1
    assert data["tweets"][0]["content"] == "Hello"
