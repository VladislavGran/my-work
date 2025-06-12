#test/test_likes.py
import pytest

@pytest.mark.asyncio
async def test_like_tweet(async_client):
    # Создаем пользователя
    user_response = await async_client.post(
        "/api/users",
        json={"username": "testuser", "api_key": "testkey"}
    )
    user_id = user_response.json()["id"]

    # Создаем твит
    tweet_response = await async_client.post(
        "/api/tweets",
        json={"tweet_data": "Test tweet", "tweet_media_ids": []},
        headers={"api-key": "testkey"}
    )
    tweet_id = tweet_response.json()["tweet_id"]

    # Лайкаем твит
    response = await async_client.post(
        f"/api/tweets/{tweet_id}/likes",
        headers={"api-key": "testkey"}
    )
    assert response.status_code == 200
    assert response.json() == {"result": True}

    # Проверяем ленту
    feed_response = await async_client.get(
        "/api/tweets",
        headers={"api-key": "testkey"}
    )
    assert feed_response.status_code == 200
    tweets = feed_response.json()["tweets"]
    assert any(t["id"] == tweet_id and any(l["user_id"] == user_id for l in t["likes"]) for t in tweets)

@pytest.mark.asyncio
async def test_unlike_tweet(async_client):
    # Создаем пользователя
    user_response = await async_client.post(
        "/api/users",
        json={"username": "testuser", "api_key": "testkey"}
    )
    user_id = user_response.json()["id"]

    # Создаем твит
    tweet_response = await async_client.post(
        "/api/tweets",
        json={"tweet_data": "Test tweet", "tweet_media_ids": []},
        headers={"api-key": "testkey"}
    )
    tweet_id = tweet_response.json()["tweet_id"]

    # Лайкаем твит
    await async_client.post(
        f"/api/tweets/{tweet_id}/likes",
        headers={"api-key": "testkey"}
    )

    # Снимаем лайк
    response = await async_client.delete(
        f"/api/tweets/{tweet_id}/likes",
        headers={"api-key": "testkey"}
    )
    assert response.status_code == 200
    assert response.json() == {"result": True}
