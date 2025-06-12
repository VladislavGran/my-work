#test/test_tweets.py
import pytest

@pytest.mark.asyncio
async def test_create_tweet(async_client):
    # Создаем пользователя
    user_response = await async_client.post(
        "/api/users",
        json={"username": "testuser", "api_key": "testkey"}
    )

    # Создаем твит
    response = await async_client.post(
        "/api/tweets",
        json={"tweet_data": "Test tweet", "tweet_media_ids": []},
        headers={"api-key": "testkey"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["result"] is True
    assert "tweet_id" in data

@pytest.mark.asyncio
async def test_delete_tweet(async_client):
    # Создаем пользователя
    user_response = await async_client.post(
        "/api/users",
        json={"username": "testuser", "api_key": "testkey"}
    )

    # Создаем твит
    tweet_response = await async_client.post(
        "/api/tweets",
        json={"tweet_data": "Test tweet", "tweet_media_ids": []},
        headers={"api-key": "testkey"}
    )
    tweet_id = tweet_response.json()["tweet_id"]

    # Удаляем твит
    response = await async_client.delete(
        f"/api/tweets/{tweet_id}",
        headers={"api-key": "testkey"}
    )
    assert response.status_code == 200
    assert response.json() == {"result": True}


